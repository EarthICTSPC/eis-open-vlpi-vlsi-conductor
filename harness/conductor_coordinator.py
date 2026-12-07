"""Single-process coordinator joining the MCP request contract to the scheduler.

No authentication provider is implemented here. Callers must inject a
TrustedPrincipal obtained from a trusted resolver. The dataclass is a testable
boundary object, not a cryptographic credential.
"""
from __future__ import annotations

import hashlib
import json
import re
import threading
from dataclasses import dataclass
from typing import Any, Callable

from harness.runtime_scheduler import RuntimeScheduler

_DIGEST = re.compile(r"^sha256:[0-9a-f]{64}$")
_WORKLOAD_CLASSES = {"validation", "layout_export", "simulation"}


@dataclass(frozen=True)
class TrustedPrincipal:
    issuer: str
    subject: str
    tenant_id: str
    authenticated: bool = True


class ConductorCoordinator:
    """Owns canonical job IDs, idempotency, policy resolution and scheduler admission."""

    def __init__(
        self,
        scheduler: RuntimeScheduler,
        *,
        policy_resolver: Callable[[str, str, str], dict[str, Any]] | None = None,
    ) -> None:
        self.scheduler = scheduler
        self.policy_resolver = policy_resolver or self._default_policy
        self._lock = threading.RLock()
        self._jobs: dict[str, dict[str, Any]] = {}
        self._idempotency: dict[str, tuple[str, str]] = {}
        self._sequence = 0

    @staticmethod
    def _default_policy(manifest_digest: str, workload_class: str, tenant_id: str) -> dict[str, Any]:
        del manifest_digest, tenant_id
        return {"cpu_units": 1, "paid": False, "authorization": {}}

    @staticmethod
    def _principal_tenant(principal: TrustedPrincipal) -> str:
        if not isinstance(principal, TrustedPrincipal):
            raise PermissionError("trusted authenticated principal is required")
        if principal.authenticated is not True or not principal.issuer or not principal.subject or not principal.tenant_id:
            raise PermissionError("trusted authenticated principal is required")
        return principal.tenant_id

    @staticmethod
    def _authorization_binding(policy: dict[str, Any]) -> str:
        encoded = json.dumps(policy.get("authorization", {}), sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(encoded.encode("utf-8")).hexdigest()

    def _fingerprint(self, manifest_digest, workload_class, tenant_id, policy):
        payload = {
            "manifest_digest": manifest_digest,
            "workload_class": workload_class,
            "trusted_tenant_id": tenant_id,
            "cpu_units": policy["cpu_units"],
            "paid": policy["paid"],
            "authorization_binding_digest": self._authorization_binding(policy),
        }
        return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

    def _commit_record(self, job_id: str, record: dict[str, Any], key: str, fingerprint: str) -> None:
        """Isolated for deterministic compensation testing."""
        self._jobs[job_id] = record
        self._idempotency[key] = (fingerprint, job_id)

    def submit_workload(
        self,
        manifest_digest: str,
        workload_class: str,
        idempotency_key: str,
        *,
        principal: TrustedPrincipal,
    ) -> dict[str, Any]:
        if not isinstance(manifest_digest, str) or not _DIGEST.fullmatch(manifest_digest):
            raise ValueError("manifest_digest must be sha256 followed by 64 lowercase hexadecimal characters")
        if workload_class not in _WORKLOAD_CLASSES:
            raise ValueError(f"unsupported workload_class: {workload_class}")
        if not isinstance(idempotency_key, str) or not 1 <= len(idempotency_key) <= 128:
            raise ValueError("idempotency_key must contain 1 to 128 characters")

        tenant_id = self._principal_tenant(principal)
        policy = self.policy_resolver(manifest_digest, workload_class, tenant_id)
        if not isinstance(policy, dict) or not isinstance(policy.get("cpu_units"), int) or policy["cpu_units"] <= 0:
            raise ValueError("policy resolver must return a positive integer cpu_units")
        if not isinstance(policy.get("paid"), bool):
            raise ValueError("policy resolver must return a boolean paid decision")
        policy = {
            "cpu_units": policy["cpu_units"],
            "paid": policy["paid"],
            "authorization": dict(policy.get("authorization") or {}),
        }
        fingerprint = self._fingerprint(manifest_digest, workload_class, tenant_id, policy)

        with self._lock:
            prior = self._idempotency.get(idempotency_key)
            if prior:
                prior_fingerprint, prior_job_id = prior
                if prior_fingerprint != fingerprint:
                    raise ValueError("idempotency_key was already used for a different request")
                replay = self.inspect_job(prior_job_id)
                replay["idempotent_replay"] = True
                return replay

            self._sequence += 1
            job_id = f"EIS-JOB-{self._sequence:06d}"
            # Scheduler admission is the first state mutation. Invalid paid
            # authorization and capacity failures therefore leave no coordinator record.
            self.scheduler.submit(
                job_id,
                tenant_id,
                cpu_units=policy["cpu_units"],
                paid=policy["paid"],
                authorization=policy["authorization"],
            )
            record = {
                "job_id": job_id,
                "manifest_digest": manifest_digest,
                "workload_class": workload_class,
                "tenant_id": tenant_id,
                "idempotency_key": idempotency_key,
                "resource_profile": {"cpu_units": policy["cpu_units"]},
                "paid": policy["paid"],
                "status": "QUEUED",
                "execution_performed": False,
            }
            try:
                self._commit_record(job_id, record, idempotency_key, fingerprint)
            except Exception as exc:
                # Remove either half if an injected/exceptional commit failed
                # between the two dictionary writes.
                self._jobs.pop(job_id, None)
                self._idempotency.pop(idempotency_key, None)
                try:
                    self.scheduler.cancel(job_id)
                except Exception as rollback_exc:
                    raise RuntimeError(
                        f"RECONCILIATION_REQUIRED: coordinator commit failed ({exc}); "
                        f"scheduler compensation failed ({rollback_exc}); job_id={job_id}"
                    ) from rollback_exc
                raise RuntimeError(
                    f"coordinator commit failed; scheduler admission compensated; job_id={job_id}"
                ) from exc
            return self.inspect_job(job_id)

    def dispatch_next(self) -> dict[str, Any] | None:
        """Internal reservation operation; it does not start worker execution."""
        with self._lock:
            reservation = self.scheduler.dispatch_next()
            if reservation is None:
                return None
            job_id = reservation["job_id"]
            self._jobs[job_id]["status"] = "SCHEDULER_RESERVED"
            return self.inspect_job(job_id)

    def inspect_job(self, job_id: str) -> dict[str, Any]:
        with self._lock:
            record = self._jobs.get(job_id)
            if record is None:
                raise ValueError(f"unknown job_id: {job_id}")
            scheduler_record = self.scheduler.inspect(job_id)
            result = dict(record)
            result["status"] = scheduler_record["status"]
            if result["status"] == "RUNNING":
                # Defensive projection for adapters from the pre-v1 vocabulary.
                result["status"] = "SCHEDULER_RESERVED"
            result["scheduler_assigned"] = scheduler_record["scheduler_assigned"]
            result["execution_performed"] = False
            result["durability"] = False
            return result

    def cancel_job(self, job_id: str, reason: str) -> dict[str, Any]:
        if not isinstance(reason, str) or not 1 <= len(reason) <= 256:
            raise ValueError("reason must contain 1 to 256 characters")
        with self._lock:
            current = self.inspect_job(job_id)
            if current["status"] == "RETRY_WAIT":
                raise ValueError("retry-wait cancellation is unsupported in contract v1.0.0")
            if current["status"] == "CANCELLED":
                current["cancellation_reason"] = reason
                return current
            cancelled = self.scheduler.cancel(job_id)
            self._jobs[job_id]["status"] = cancelled["status"]
            self._jobs[job_id]["cancellation_reason"] = reason
            return self.inspect_job(job_id)

    def retrieve_evidence(self, job_id: str) -> dict[str, Any]:
        job = self.inspect_job(job_id)
        return {
            "job_id": job_id,
            "evidence_kind": "scheduler_admission_receipt",
            "contract_id": "EIS-MCP-RUNTIME-SCHEDULER-INTEGRATION-001",
            "contract_version": "1.0.0",
            "manifest_digest": job["manifest_digest"],
            "job_status": job["status"],
            "scheduler_assigned": job["scheduler_assigned"],
            "execution_performed": False,
            "simulation_performed": False,
            "physical_qualification": False,
            "foundry_qualification": False,
            "durability": False,
            "evidence_limit": "In-memory admission/reservation receipt only; no worker execution, simulation, or physical evidence exists.",
        }

    def debug_counts(self) -> dict[str, int]:
        """Test observability; not exposed as an MCP tool."""
        with self._lock:
            return {"jobs": len(self._jobs), "idempotency_records": len(self._idempotency)}
