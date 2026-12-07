"""Bounded, in-memory EIS CONDUCTOR MCP interface reference.

This module admits and records inert requests only. It does not execute,
dispatch, persist, simulate, generate layouts, or qualify physical artifacts.
"""
from __future__ import annotations

import re
import threading
from typing import Any

CONTRACT_ID = "EIS-MCP-CONDUCTOR-INTERFACE-001"
CONTRACT_VERSION = "0.1.0"
MAX_OUTSTANDING_JOBS = 4
WORKLOAD_CLASSES = ("validation", "layout_export", "simulation")
_DIGEST = re.compile(r"^sha256:[0-9a-f]{64}$")


class ConductorInterface:
    def __init__(self, capacity: int = MAX_OUTSTANDING_JOBS) -> None:
        if capacity < 1:
            raise ValueError("capacity must be positive")
        self.capacity = capacity
        self._lock = threading.RLock()
        self._jobs: dict[str, dict[str, Any]] = {}
        self._idempotency: dict[str, tuple[tuple[str, str], str]] = {}
        self._sequence = 0

    def get_capabilities(self) -> dict[str, Any]:
        return {
            "contract_id": CONTRACT_ID,
            "contract_version": CONTRACT_VERSION,
            "transport": "streamable-http",
            "protocol_spec_target": "2025-11-25",
            "execution_enabled": False,
            "durability": False,
            "remote_dispatch_enabled": False,
            "max_outstanding_jobs": self.capacity,
            "workload_classes": list(WORKLOAD_CLASSES),
            "authentication_configured": False,
            "production_security_claim": False,
        }

    def submit_workload(
        self, manifest_digest: str, workload_class: str, idempotency_key: str
    ) -> dict[str, Any]:
        if not isinstance(manifest_digest, str) or not _DIGEST.fullmatch(manifest_digest):
            raise ValueError("manifest_digest must be sha256 followed by 64 lowercase hexadecimal characters")
        if workload_class not in WORKLOAD_CLASSES:
            raise ValueError(f"unsupported workload_class: {workload_class}")
        if not isinstance(idempotency_key, str) or not 1 <= len(idempotency_key) <= 128:
            raise ValueError("idempotency_key must contain 1 to 128 characters")

        request_fingerprint = (manifest_digest, workload_class)
        with self._lock:
            prior = self._idempotency.get(idempotency_key)
            if prior:
                prior_fingerprint, prior_job_id = prior
                if prior_fingerprint != request_fingerprint:
                    raise ValueError("idempotency_key was already used for a different request")
                replay = dict(self._jobs[prior_job_id])
                replay["idempotent_replay"] = True
                return replay

            outstanding = sum(job["status"] == "QUEUED" for job in self._jobs.values())
            if outstanding >= self.capacity:
                raise RuntimeError("admission capacity exhausted")

            self._sequence += 1
            job_id = f"EIS-JOB-{self._sequence:06d}"
            job = {
                "job_id": job_id,
                "status": "QUEUED",
                "manifest_digest": manifest_digest,
                "workload_class": workload_class,
                "idempotency_key": idempotency_key,
                "idempotent_replay": False,
                "execution_performed": False,
                "dispatch_performed": False,
            }
            self._jobs[job_id] = job
            self._idempotency[idempotency_key] = (request_fingerprint, job_id)
            return dict(job)

    def inspect_job(self, job_id: str) -> dict[str, Any]:
        with self._lock:
            job = self._jobs.get(job_id)
            if job is None:
                raise ValueError(f"unknown job_id: {job_id}")
            return dict(job)

    def cancel_job(self, job_id: str, reason: str) -> dict[str, Any]:
        if not isinstance(reason, str) or not 1 <= len(reason) <= 256:
            raise ValueError("reason must contain 1 to 256 characters")
        with self._lock:
            job = self._jobs.get(job_id)
            if job is None:
                raise ValueError(f"unknown job_id: {job_id}")
            if job["status"] == "QUEUED":
                job["status"] = "CANCELLED"
                job["cancellation_reason"] = reason
            elif job["status"] != "CANCELLED":
                raise ValueError(f"job cannot be cancelled from status {job['status']}")
            return dict(job)

    def retrieve_evidence(self, job_id: str) -> dict[str, Any]:
        job = self.inspect_job(job_id)
        return {
            "job_id": job_id,
            "evidence_kind": "submission_receipt",
            "contract_id": CONTRACT_ID,
            "job_status": job["status"],
            "manifest_digest": job["manifest_digest"],
            "execution_performed": False,
            "simulation_performed": False,
            "physical_qualification": False,
            "foundry_qualification": False,
            "evidence_limit": "Interface/admission receipt only; no execution or physical evidence exists.",
        }
