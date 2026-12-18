import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from eis_acceptance_gate import evaluate, theorem_type_sha256

COMMIT = "a" * 40
TASK_ID = "FM-2026-001"
STAMP = "2026-12-16T00:00:00Z"


def base_result(task_id=TASK_ID, worker="formal_methods"):
    evidence = []
    for evidence_id, evidence_type, classification in (
        ("E-BUILD", "lean_build", "FORMALLY_PROVED"),
        ("E-AXIOMS", "axiom_check", "FORMALLY_PROVED"),
        ("E-CI", "ci_run", "DERIVED"),
    ):
        evidence.append({
            "evidence_id": evidence_id,
            "evidence_type": evidence_type,
            "claim": evidence_type + " evidence recorded",
            "classification": classification,
            "source": "EIS Step 5 CI fixture",
            "artifact": {"uri": "fixture://evidence", "media_type": "text/plain"},
            "tool": "known-answer-test",
            "input_hashes": [],
            "timestamp": STAMP,
            "limitations": [],
        })
    return {
        "task_id": task_id,
        "attempt_id": "A1",
        "worker_id": worker,
        "worker_version": "local-reference-001",
        "status": "SUCCEEDED",
        "started_at": STAMP,
        "finished_at": STAMP,
        "outputs": [],
        "evidence": evidence,
        "provenance": {
            "input_hashes": [],
            "source_revisions": [COMMIT],
            "environment": {"worker_claimed_acceptance": True},
        },
        "assumptions": [],
        "uncertainties": [],
        "resource_usage": {
            "elapsed_time": {"value": 1, "unit": "s"},
            "compute": {"value": 1, "unit": "runner"},
            "memory": {"value": 1, "unit": "MiB"},
            "cost": {"value": 0, "unit": "USD"},
        },
        "unresolved_obligations": [],
    }


def fm_task():
    return {
        "task_id": TASK_ID,
        "contract_id": "EIS-LEAN-TOKEN-UNIQUENESS",
        "contract_version": "0.1.0",
        "assigned_worker": "formal_methods",
        "agent_type": "formal_methods",
        "declared_commit": COMMIT,
        "theorem_type_sha256": theorem_type_sha256(),
    }


def make_fm_artifacts(root: Path, result: dict, source=None):
    files = {
        "lean_build_log": ("Build completed successfully.\n", "text/plain"),
        "lean_axiom_audit": (
            "'EISAsyncVLPIVLSI.nodup_append_singleton' depends on axioms: [propext, Quot.sound]\n",
            "text/plain",
        ),
        "lean_source": (
            source or (
                "theorem nodup_append_singleton {α : Type} [DecidableEq α]\n"
                "    {xs : List α} {x : α}\n"
                "    (hxs : xs.Nodup) (hfresh : x ∉ xs) :\n"
                "    (xs ++ [x]).Nodup := by\n  exact hxs\n"
            ),
            "text/plain",
        ),
    }
    result["outputs"] = []
    for role, (content, media_type) in files.items():
        path = root / f"{role}.txt"
        path.write_text(content, encoding="utf-8")
        result["outputs"].append({
            "role": role,
            "uri": path.name,
            "media_type": media_type,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        })


def ci(conclusion="success", commit=COMMIT):
    return {"run_id": "12345", "commit_sha": commit, "conclusion": conclusion, "workflow": "step5"}


def workload_task():
    return {
        "task_id": "WL-2026-001",
        "contract_id": "EIS-WORKLOAD-SOFTWARE-ACCEPTANCE",
        "contract_version": "0.1.0",
        "assigned_worker": "workload_software",
        "agent_type": "workload_software",
    }


def workload_evidence(classification):
    return [{
        "evidence_id": "E-WORKLOAD",
        "evidence_type": "metric_log" if classification == "MEASURED" else "source_trace",
        "claim": "REDS4 workload evidence",
        "classification": classification,
        "source": "EIS VRT/REDS4 trace",
        "artifact": {"uri": "fixture://workload", "media_type": "application/json"},
        "tool": "workload-fixture",
        "input_hashes": [],
        "timestamp": STAMP,
        "limitations": [],
    }]


KKA_COMMIT = "ed9498a9de21d80cde744b9ab5d3986e1a3bac83"
KKA_MODULE = "model.stage1.residual_group1.blocks[0].attn"
KKA_FRAMES = [f"{index:064x}" for index in range(1, 7)]


def kka_task(requested_gate="G1_TRACE"):
    approvals = ["RIGHTS-VRT-SOURCE", "RIGHTS-VRT-CHECKPOINT", "RIGHTS-SPYNET", "RIGHTS-REDS4"]
    inputs = [
        {"uri": "fixture://vrt-checkpoint", "media_type": "application/octet-stream", "sha256": "a" * 64, "role": "vrt_checkpoint"},
        {"uri": "fixture://spynet-checkpoint", "media_type": "application/octet-stream", "sha256": "b" * 64, "role": "spynet_checkpoint"},
    ]
    inputs.extend({
        "uri": f"fixture://reds4-frame-{index}",
        "media_type": "application/octet-stream",
        "sha256": digest,
        "role": "reds4_input_frame",
    } for index, digest in enumerate(KKA_FRAMES))
    if requested_gate == "G2_OPERATOR":
        inputs.extend([
            {"uri": "fixture://g2-operand-schedule", "media_type": "application/json", "sha256": "d" * 64, "role": "g2_operand_schedule"},
            {"uri": "fixture://buffer-credit-config", "media_type": "application/json", "sha256": "e" * 64, "role": "buffer_credit_config"}
        ])
    return {
        "task_id": "WL-KKA-G1-001",
        "task_type": "workload_characterization",
        "contract_id": "EIS-VRT-REDS4-KKA-OPERATOR",
        "contract_version": "0.1.0",
        "objective": "Validate the pinned VRT TMSA G1 trace or KKA operator handoff.",
        "inputs": inputs,
        "required_capabilities": ["python.read", "workload.trace"],
        "acceptance_criteria": [{
            "criterion_id": "KKA-GATE",
            "description": "Apply the versioned KKA operator gate.",
            "verification": "DETERMINISTIC",
            "evaluator": "eis_acceptance_gate"
        }],
        "dependencies": [],
        "assigned_worker": "workload_software",
        "agent_type": "workload_software",
        "authorization": {"permissions": ["READ", "COMPUTE_EXECUTE"], "approval_refs": approvals},
        "resource_budget": {
            "wall_time": {"limit": 600, "unit": "s"},
            "compute": {"limit": 1, "unit": "GPU"},
            "memory": {"limit": 16, "unit": "GiB"},
            "cost": {"limit": 0, "unit": "USD"},
            "max_concurrency": 1
        },
        "deadline": None,
        "retry_policy": {
            "max_attempts": 1, "retryable_failure_classes": [],
            "backoff": "none", "idempotency": "NO_SIDE_EFFECTS"
        },
        "priority": 10,
        "created_by": "EIS-test",
        "created_at": STAMP,
        "domain_context": {
            "profile": "EIS-KKA-VRT-TMSA-001",
            "operator_contract_id": "EIS-KKA-VRT-OPERATOR-CONTRACT-001",
            "operator_contract_version": "0.1",
            "workload_id": "EIS-VIDEO-VSR4-REDS4-001",
            "reference": {
                "repository": "https://github.com/JingyunLiang/VRT",
                "commit": KKA_COMMIT,
                "task": "001_VRT_videosr_bi_REDS_6frames"
            },
            "diagnostic_target": {
                "module_path": KKA_MODULE, "frame_window": 6,
                "spatial_crop": "64x64", "channels": 120, "heads": 6
            },
            "requested_gate": requested_gate,
            "rights_clearance": [
                {"asset": "vrt_source", "status": "CLEARED", "approval_ref": approvals[0]},
                {"asset": "vrt_checkpoint", "status": "CLEARED", "approval_ref": approvals[1]},
                {"asset": "spynet_checkpoint", "status": "CLEARED", "approval_ref": approvals[2]},
                {"asset": "reds4_dataset", "status": "CLEARED", "approval_ref": approvals[3]}
            ],
            "policy": {
                "forbid_electronic_softmax_in_kka_path": True,
                "forbid_hardware_selection": True,
                "forbid_paid_compute": True,
                "forbid_simulation": True
            },
            "input_custody": {
                "manifest_role": "custody_manifest",
                "required_artifact_ids": [
                    "REDS4_ARCHIVE", "VRT_001_CHECKPOINT", "SPYNET_AUX_CHECKPOINT"
                ]
            }
        }
    }


def kka_result(task, root: Path, include_trace=True):
    result = base_result(task["task_id"], "workload_software")
    result["provenance"]["source_revisions"] = [KKA_COMMIT]
    result["provenance"]["input_hashes"] = ["a" * 64, "b" * 64, *KKA_FRAMES]
    if task["domain_context"]["requested_gate"] == "G2_OPERATOR":
        result["provenance"]["input_hashes"].extend(["d" * 64, "e" * 64])
    target = task["domain_context"]["diagnostic_target"]
    result["domain_context"] = {
        "profile": "EIS-KKA-VRT-TMSA-001",
        "operator_contract_id": "EIS-KKA-VRT-OPERATOR-CONTRACT-001",
        "operator_contract_version": "0.1",
        "workload_id": "EIS-VIDEO-VSR4-REDS4-001",
        "reference_commit": KKA_COMMIT,
        "diagnostic_target": dict(target),
        "requested_gate": task["domain_context"]["requested_gate"],
        "softmax_policy": {"observed_in_kka_path": None, "audit_evidence_id": None},
        "operator_dispositions": [],
        "schedule_validation": {"status": "NOT_RUN", "evidence_id": None},
        "kka_observable": {"definition": None, "epistemic_tag": "UNKNOWN", "evidence_id": None},
        "comparison": {
            "status": "NOT_RUN", "tolerance_spec": None, "evidence_id": None,
            "protocol_version": None, "same_input": None,
            "reference_commit": None, "operator_boundary": None
        }
    }
    result["outputs"] = []
    if include_trace:
        def summary():
            return {"shape": [1, 6, 6, 128, 128], "dtype": "torch.float32", "finite": True}
        calls = []
        for call_kind, qrange, krange in (
            ("self", None, None),
            ("mutual_cross_half_1", [128, 256], [0, 128]),
            ("mutual_cross_half_2", [0, 128], [128, 256]),
        ):
            calls.append({
                "event": "attention_call", "module": KKA_MODULE, "call_kind": call_kind,
                "token_count": 128, "query_token_range": qrange, "key_value_token_range": krange,
                "q": summary(), "k": summary(), "v": summary(),
                "raw_qk_before_bias_mask": summary(),
                "attention_logits_after_bias_and_mask": summary(),
                "softmax_probabilities": summary(), "attention_times_v": summary(),
                "diagnostic_vs_upstream_max_abs_diff": 0.0
            })
        trace = {
            "trace_schema_version": "EIS-VRT-G1-TRACE-1.1",
            "status": "RUNTIME_ACTIVATION_TRACE_CAPTURED",
            "upstream_commit": KKA_COMMIT,
            "task": "001_VRT_videosr_bi_REDS_6frames",
            "model_config": {
                "img_size": [6, 64, 64], "embed_dims": [120] * 7 + [180] * 6,
                "num_heads": [6] * 13
            },
            "checkpoint": {"sha256": "a" * 64},
            "input": {"frame_sha256": KKA_FRAMES, "shape": [6, 3, 64, 64], "tensor_sha256": "c" * 64},
            "attention_trace_records": calls,
            "module_io_trace_records": [
                {"event": "module_io", "module": f"{KKA_MODULE}.qkv_self", "input": summary(), "output": summary()},
                {"event": "module_io", "module": f"{KKA_MODULE}.qkv_mut", "input": summary(), "output": summary()},
                {"event": "module_io", "module": f"{KKA_MODULE}.proj", "input": summary(), "output": summary()}
            ]
        }
        trace["model_config_sha256"] = hashlib.sha256(json.dumps(trace["model_config"], sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
        path = root / "g1_tmsa_trace.json"
        path.write_text(json.dumps(trace), encoding="utf-8")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        result["outputs"].append({
            "role": "g1_tmsa_trace", "uri": path.name,
            "media_type": "application/json", "sha256": digest
        })
        result["evidence"] = [{
            "evidence_id": "E-KKA-G1-TRACE", "evidence_type": "g1_tmsa_trace",
            "claim": "Pinned VRT G1 TMSA trace captured for the declared diagnostic slice.",
            "classification": "MEASURED", "source": "Pinned VRT runtime trace",
            "artifact": {"uri": path.name, "media_type": "application/json", "sha256": digest},
            "tool": "trace_vrt_g1.py", "tool_version": "EIS-VRT-G1-TRACE-1.1",
            "input_hashes": ["a" * 64, "b" * 64, *KKA_FRAMES],
            "timestamp": STAMP, "limitations": ["Synthetic acceptance fixture; not real VRT execution."]
        }]
    return result


def evaluate_with_synthetic_custody(task, result, root):
    """Exercise the full acceptance gate with an explicitly passing custody boundary."""
    with patch("eis_acceptance_gate.evaluate_task_input_custody", return_value=("ACCEPT", "synthetic custody boundary")):
        return evaluate(task, result, root)


def attach_real_custody_fixture(task, result, root: Path):
    """Attach synthetic local bytes so the complete gate calls the real PR #125 verifier."""
    assets = [
        ("REDS4_ARCHIVE", "reds4.synthetic", b"synthetic REDS4 archive"),
        ("VRT_001_CHECKPOINT", "vrt.synthetic", b"synthetic VRT checkpoint"),
        ("SPYNET_AUX_CHECKPOINT", "spynet.synthetic", b"synthetic SpyNet checkpoint"),
    ]
    manifest_items = []
    bound_hashes = []
    for artifact_id, filename, payload in assets:
        (root / filename).write_bytes(payload)
        digest = hashlib.sha256(payload).hexdigest()
        bound_hashes.append(digest)
        manifest_items.append({
            "artifact_id": artifact_id,
            "filename": filename,
            "expected_size_bytes": len(payload),
            "sha256": digest,
        })
        task["inputs"].append({
            "uri": filename,
            "media_type": "application/octet-stream",
            "sha256": digest,
            "role": f"custody:{artifact_id}",
            "expected_size_bytes": len(payload),
        })
    manifest_path = root / "custody.json"
    manifest_path.write_text(json.dumps({"artifacts": manifest_items}), encoding="utf-8")
    manifest_digest = hashlib.sha256(manifest_path.read_bytes()).hexdigest()
    task["inputs"].append({
        "uri": manifest_path.name,
        "media_type": "application/json",
        "sha256": manifest_digest,
        "role": "custody_manifest",
    })
    result["provenance"]["input_hashes"].extend([*bound_hashes, manifest_digest])


def add_kka_softmax_audit(result, root: Path, observed=False):
    audit = {
        "profile": "EIS-KKA-VRT-TMSA-001",
        "reference_commit": KKA_COMMIT,
        "operator_boundary": "stage1.block0.attn KKA replacement path",
        "observed_in_kka_path": observed,
        "electronic_softmax_nodes_in_kka_path": ["stage1.block0.attn.softmax"] if observed else []
    }
    path = root / "softmax_boundary_audit.json"
    path.write_text(json.dumps(audit), encoding="utf-8")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    result["outputs"].append({
        "role": "softmax_boundary_audit", "uri": path.name,
        "media_type": "application/json", "sha256": digest
    })
    result["evidence"].append({
        "evidence_id": "E-KKA-SOFTMAX-AUDIT", "evidence_type": "softmax_boundary_audit",
        "claim": "The KKA operator boundary was audited for electronic SoftMax.",
        "classification": "DERIVED", "source": "Pinned operator boundary audit",
        "artifact": {"uri": path.name, "media_type": "application/json", "sha256": digest},
        "tool": "synthetic-audit-fixture", "tool_version": "1.0",
        "input_hashes": [], "timestamp": STAMP,
        "limitations": ["Synthetic acceptance fixture only."]
    })
    result["domain_context"]["softmax_policy"]["audit_evidence_id"] = "E-KKA-SOFTMAX-AUDIT"


def add_kka_schedule_validation(result, root: Path):
    schedule = {
        "status": "PASS",
        "identity_fields": ["opId", "stepId", "cfgId"],
        "config_epoch_field": "cfgId",
        "operand_schedule_sha256": "d" * 64,
        "buffer_credit_config_sha256": "e" * 64,
        "token_conservation": True,
        "op_id_unique": True,
        "step_id_contiguous": True,
        "cfg_epoch_consistent": True,
        "buffer_capacities": {"capA": 4, "capB": 4, "capOut": 4},
        "watermarks": {"low": 1, "high": 3}
    }
    path = root / "schedule_validation.json"
    path.write_text(json.dumps(schedule, sort_keys=True), encoding="utf-8")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    result["outputs"].append({
        "role": "schedule_validation", "uri": path.name,
        "media_type": "application/json", "sha256": digest
    })
    result["evidence"].append({
        "evidence_id": "E-KKA-SCHEDULE", "evidence_type": "schedule_validation",
        "claim": "Synthetic operand schedule and buffer-credit validation.",
        "classification": "DERIVED", "source": "Synthetic unit-test fixture",
        "artifact": {"uri": path.name, "media_type": "application/json", "sha256": digest},
        "tool": "synthetic-schedule-fixture", "tool_version": "1.0",
        "input_hashes": ["d" * 64, "e" * 64],
        "timestamp": STAMP,
        "limitations": ["Synthetic gate-path test only; not a real operand schedule."]
    })
    result["domain_context"]["schedule_validation"] = {
        "status": "PASS", "evidence_id": "E-KKA-SCHEDULE"
    }


def add_kka_g2_complete_evidence(result, root: Path):
    add_kka_schedule_validation(result, root)
    operator_boundary = "stage1.block0.attn KKA replacement path"
    dispositions = []
    for operation_id in sorted({
        "qkv_self", "qkv_mut", "qk_scale", "relative_position_bias",
        "shifted_window_mask", "softmax", "weighted_v",
        "mutual_cross_half_1", "mutual_cross_half_2", "concat", "out_proj",
        "normalization", "residual", "mlp_geglu", "window_partition",
    }):
        dispositions.append({
            "operation_id": operation_id,
            "disposition": "REPLACED_BY_KKA" if operation_id in {"qk_scale", "softmax", "weighted_v"} else "ELECTRONIC_COMPANION",
            "epistemic_tag": "DERIVED",
            "evidence_id": "E-KKA-OP-DISP",
            "rationale": "Synthetic test fixture disposition; not an implementation claim.",
            "owner": "EIS-test"
        })
    audit = {
        "profile": "EIS-KKA-VRT-TMSA-001",
        "reference_commit": KKA_COMMIT,
        "operator_boundary": operator_boundary,
        "observed_in_kka_path": False,
        "electronic_softmax_nodes_in_kka_path": []
    }
    spec = {
        "operator_contract_id": "EIS-KKA-VRT-OPERATOR-CONTRACT-001",
        "operator_contract_version": "0.1",
        "observable": {
            "definition": "Synthetic placeholder observable definition for gate-path testing only.",
            "epistemic_tag": "DERIVED"
        }
    }
    comparison = {
        "status": "PASS",
        "same_input": True,
        "reference_commit": KKA_COMMIT,
        "operator_boundary": operator_boundary,
        "tolerance_spec": "synthetic-test tolerance only",
        "protocol_version": "synthetic-g2-test-1"
    }
    artifacts = [
        ("softmax_boundary_audit", "softmax_boundary_audit.json", audit, "E-KKA-SOFTMAX-AUDIT", "softmax_boundary_audit"),
        ("operator_dispositions", "operator_dispositions.json", dispositions, "E-KKA-OP-DISP", "operator_dispositions"),
        ("kka_operator_spec", "kka_operator_spec.json", spec, "E-KKA-OP-SPEC", "kka_operator_spec"),
        ("operator_comparison", "operator_comparison.json", comparison, "E-KKA-COMPARE", "operator_comparison")
    ]
    for role, filename, payload, evidence_id, evidence_type in artifacts:
        path = root / filename
        path.write_text(json.dumps(payload, sort_keys=True), encoding="utf-8")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        result["outputs"].append({
            "role": role, "uri": filename,
            "media_type": "application/json", "sha256": digest
        })
        result["evidence"].append({
            "evidence_id": evidence_id, "evidence_type": evidence_type,
            "claim": f"Synthetic {evidence_type} artifact for deterministic gate test.",
            "classification": "DERIVED", "source": "Synthetic unit-test fixture",
            "artifact": {"uri": filename, "media_type": "application/json", "sha256": digest},
            "tool": "synthetic-kka-g2-fixture", "tool_version": "1.0",
            "input_hashes": ["a" * 64, "b" * 64, *KKA_FRAMES],
            "timestamp": STAMP,
            "limitations": ["Synthetic gate-path test only; not real KKA implementation or equivalence evidence."]
        })
    result["domain_context"]["softmax_policy"] = {
        "observed_in_kka_path": False,
        "audit_evidence_id": "E-KKA-SOFTMAX-AUDIT"
    }
    result["domain_context"]["operator_dispositions"] = dispositions
    result["domain_context"]["kka_observable"] = {
        "definition": spec["observable"]["definition"],
        "epistemic_tag": "DERIVED",
        "evidence_id": "E-KKA-OP-SPEC"
    }
    result["domain_context"]["comparison"] = {
        "status": "PASS",
        "tolerance_spec": comparison["tolerance_spec"],
        "evidence_id": "E-KKA-COMPARE",
        "protocol_version": comparison["protocol_version"],
        "same_input": True,
        "reference_commit": KKA_COMMIT,
        "operator_boundary": operator_boundary
    }


class AcceptanceGateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_formal_methods_accepts_only_verified_green_commit(self):
        result = base_result()
        make_fm_artifacts(self.root, result)
        self.assertEqual(evaluate(fm_task(), result, self.root, ci())["decision"], "ACCEPT")

    def test_red_lean_ci_is_rejected(self):
        result = base_result()
        make_fm_artifacts(self.root, result)
        self.assertEqual(evaluate(fm_task(), result, self.root, ci("failure"))["decision"], "REJECT")

    def test_ci_commit_mismatch_is_rejected(self):
        result = base_result()
        make_fm_artifacts(self.root, result)
        self.assertEqual(evaluate(fm_task(), result, self.root, ci(commit="b" * 40))["decision"], "REJECT")

    def test_sorry_axiom_is_rejected(self):
        result = base_result()
        make_fm_artifacts(self.root, result)
        audit = self.root / "lean_axiom_audit.txt"
        audit.write_text("'EISAsyncVLPIVLSI.nodup_append_singleton' depends on axioms: [propext, Quot.sound, sorryAx]\n")
        result["outputs"][1]["sha256"] = hashlib.sha256(audit.read_bytes()).hexdigest()
        self.assertEqual(evaluate(fm_task(), result, self.root, ci())["decision"], "REJECT")

    def test_new_non_kernel_axiom_is_rejected(self):
        result = base_result()
        make_fm_artifacts(self.root, result)
        audit = self.root / "lean_axiom_audit.txt"
        audit.write_text("'EISAsyncVLPIVLSI.nodup_append_singleton' depends on axioms: [propext, Quot.sound, EIS.untrustedAxiom]\n")
        result["outputs"][1]["sha256"] = hashlib.sha256(audit.read_bytes()).hexdigest()
        self.assertEqual(evaluate(fm_task(), result, self.root, ci())["decision"], "REJECT")

    def test_changed_theorem_statement_is_rejected(self):
        result = base_result()
        changed = (
            "theorem nodup_append_singleton {α : Type} [DecidableEq α]\n"
            "    {xs : List α} {x : α}\n"
            "    (hxs : xs.Nodup) :\n"
            "    (xs ++ [x]).Nodup := by\n  exact hxs\n"
        )
        make_fm_artifacts(self.root, result, source=changed)
        self.assertEqual(evaluate(fm_task(), result, self.root, ci())["decision"], "REJECT")

    def test_artifact_hash_mismatch_is_rejected(self):
        result = base_result()
        make_fm_artifacts(self.root, result)
        result["outputs"][0]["sha256"] = "0" * 64
        self.assertEqual(evaluate(fm_task(), result, self.root, ci())["decision"], "REJECT")

    def test_missing_ci_is_inconclusive_not_worker_accepted(self):
        result = base_result()
        make_fm_artifacts(self.root, result)
        self.assertEqual(evaluate(fm_task(), result, self.root)["decision"], "INCONCLUSIVE")

    def test_worker_acceptance_claim_has_no_authority(self):
        result = base_result()
        result["provenance"]["environment"]["worker_claimed_acceptance"] = True
        make_fm_artifacts(self.root, result)
        self.assertEqual(evaluate(fm_task(), result, self.root, ci())["decision"], "ACCEPT")
        result["outputs"][1]["sha256"] = "0" * 64
        self.assertEqual(evaluate(fm_task(), result, self.root, ci())["decision"], "REJECT")


    def test_local_open_weight_worker_requires_and_accepts_model_provenance(self):
        result = base_result()
        make_fm_artifacts(self.root, result)
        env = result["provenance"]["environment"]
        env.update({
            "worker_kind": "llm",
            "compute_profile": "local_open_weights",
            "model_id": "example-open-weight-model",
            "model_license": "Apache-2.0",
            "model_weight_sha256": "4" * 64,
            "prompt_sha256": "3" * 64,
        })
        result["resource_usage"]["other"] = {
            "energy_joules_estimate": {"value": 120.0, "unit": "J"},
            "bytes_transferred": {"value": 4096, "unit": "bytes"},
        }
        self.assertEqual(evaluate(fm_task(), result, self.root, ci())["decision"], "ACCEPT")

    def test_llm_without_license_or_prompt_provenance_is_rejected(self):
        result = base_result()
        make_fm_artifacts(self.root, result)
        result["provenance"]["environment"]["worker_kind"] = "llm"
        self.assertEqual(evaluate(fm_task(), result, self.root, ci())["decision"], "REJECT")

    def test_missing_provenance_is_rejected(self):
        result = base_result()
        make_fm_artifacts(self.root, result)
        del result["provenance"]["environment"]
        self.assertEqual(evaluate(fm_task(), result, self.root, ci())["decision"], "REJECT")

    def test_stale_contract_version_is_rejected(self):
        result = base_result()
        make_fm_artifacts(self.root, result)
        task = fm_task()
        task["contract_version"] = "0.0.9"
        self.assertEqual(evaluate(task, result, self.root, ci())["decision"], "REJECT")

    def test_unresolved_obligation_yields_needs_followup(self):
        result = base_result()
        result["unresolved_obligations"] = ["global token-ID uniqueness"]
        make_fm_artifacts(self.root, result)
        self.assertEqual(evaluate(fm_task(), result, self.root, ci())["decision"], "NEEDS_FOLLOWUP")

    def test_workload_claim_without_softmax_map_is_rejected(self):
        task = workload_task()
        result = base_result("WL-2026-001", "workload_software")
        result["provenance"]["environment"]["claims_no_softmax_lowering"] = True
        self.assertEqual(evaluate_with_synthetic_custody(task, result, self.root)["decision"], "REJECT")

    def test_workload_without_runtime_baseline_is_inconclusive(self):
        task = workload_task()
        result = base_result("WL-2026-001", "workload_software")
        result["outputs"] = []
        result["evidence"] = workload_evidence("SOURCE_REPORTED")
        self.assertEqual(evaluate(task, result, self.root)["decision"], "INCONCLUSIVE")

    def test_workload_accepts_measured_complete_artifacts(self):
        task = workload_task()
        result = base_result("WL-2026-001", "workload_software")
        result["evidence"] = workload_evidence("MEASURED")
        payloads = {
            "operator_graph": {"nodes": ["QK-score"]},
            "softmax_sites": ["stage1.attention.softmax"],
            "kka_substitution_map": {"stage1.attention.softmax": {"replacement": "KKA", "approximation": "declared"}},
            "baseline_metrics": {
                "checkpoint_sha256": "1" * 64,
                "dataset_manifest_sha256": "2" * 64,
                "metrics": {
                    "psnr": {"value": 30.0, "unit": "dB", "definition": "peak signal-to-noise ratio"},
                    "ssim": {"value": 0.9, "unit": "dimensionless", "definition": "structural similarity"},
                    "lpips": {"value": 0.1, "unit": "dimensionless", "definition": "learned perceptual image patch similarity"},
                },
            },
        }
        result["outputs"] = []
        for role, payload in payloads.items():
            path = self.root / f"{role}.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            result["outputs"].append({
                "role": role,
                "uri": path.name,
                "media_type": "application/json",
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            })
        self.assertEqual(evaluate(task, result, self.root)["decision"], "ACCEPT")

    def test_kka_pending_task_result_remains_inconclusive(self):
        fixtures = Path(__file__).resolve().parents[2] / "architecture" / "agents" / "fixtures"
        task = json.loads((fixtures / "task-kka-g1-pending.json").read_text(encoding="utf-8"))
        result = json.loads((fixtures / "result-kka-g1-pending.json").read_text(encoding="utf-8"))
        self.assertEqual(evaluate(task, result, self.root)["decision"], "INCONCLUSIVE")


    def test_kka_g1_missing_input_custody_cannot_bypass_acceptance(self):
        task = kka_task("G1_TRACE")
        result = kka_result(task, self.root, include_trace=True)
        self.assertEqual(
            evaluate_with_synthetic_custody(task, result, self.root)["decision"],
            "ACCEPT",
        )
        del task["domain_context"]["input_custody"]
        outcome = evaluate(task, result, self.root)
        self.assertEqual(outcome["decision"], "INCONCLUSIVE", outcome["reason"])
        self.assertIn("input_custody", outcome["reason"])

    def test_kka_null_input_custody_is_inconclusive(self):
        task = kka_task("G1_TRACE")
        result = kka_result(task, self.root, include_trace=True)
        task["domain_context"]["input_custody"] = None
        outcome = evaluate(task, result, self.root)
        self.assertEqual(outcome["decision"], "INCONCLUSIVE", outcome["reason"])

    def test_kka_malformed_input_custody_is_rejected(self):
        task = kka_task("G1_TRACE")
        result = kka_result(task, self.root, include_trace=True)
        task["domain_context"]["input_custody"] = []
        outcome = evaluate(task, result, self.root)
        self.assertEqual(outcome["decision"], "REJECT", outcome["reason"])

    def test_kka_missing_domain_context_is_rejected(self):
        task = kka_task("G1_TRACE")
        result = kka_result(task, self.root, include_trace=True)
        del task["domain_context"]
        outcome = evaluate(task, result, self.root)
        self.assertEqual(outcome["decision"], "REJECT", outcome["reason"])

    def test_kka_full_gate_invokes_real_pr125_verifier_and_accepts_exact_fixture_bytes(self):
        task = kka_task("G1_TRACE")
        result = kka_result(task, self.root, include_trace=True)
        attach_real_custody_fixture(task, result, self.root)
        outcome = evaluate(task, result, self.root)
        self.assertEqual(outcome["decision"], "ACCEPT", outcome["reason"])

    def test_kka_full_gate_rejects_same_size_substitution_via_real_verifier(self):
        task = kka_task("G1_TRACE")
        result = kka_result(task, self.root, include_trace=True)
        attach_real_custody_fixture(task, result, self.root)
        (self.root / "vrt.synthetic").write_bytes(b"Xynthetic VRT checkpoint")
        outcome = evaluate(task, result, self.root)
        self.assertEqual(outcome["decision"], "REJECT", outcome["reason"])
        self.assertIn("HASH_MISMATCH", outcome["reason"])

    def test_kka_full_gate_missing_staged_asset_is_inconclusive(self):
        task = kka_task("G1_TRACE")
        result = kka_result(task, self.root, include_trace=True)
        attach_real_custody_fixture(task, result, self.root)
        (self.root / "spynet.synthetic").unlink()
        outcome = evaluate(task, result, self.root)
        self.assertEqual(outcome["decision"], "INCONCLUSIVE", outcome["reason"])

    def test_kka_g1_accepts_only_pinned_hash_linked_trace(self):
        task = kka_task("G1_TRACE")
        result = kka_result(task, self.root, include_trace=True)
        outcome = evaluate_with_synthetic_custody(task, result, self.root)
        self.assertEqual(outcome["decision"], "ACCEPT", outcome["reason"])

    def test_kka_g1_missing_runtime_trace_is_inconclusive(self):
        task = kka_task("G1_TRACE")
        result = kka_result(task, self.root, include_trace=False)
        outcome = evaluate_with_synthetic_custody(task, result, self.root)
        self.assertEqual(outcome["decision"], "INCONCLUSIVE")

    def test_kka_context_reference_mismatch_is_rejected(self):
        task = kka_task("G1_TRACE")
        result = kka_result(task, self.root, include_trace=False)
        result["domain_context"]["reference_commit"] = "f" * 40
        self.assertEqual(evaluate_with_synthetic_custody(task, result, self.root)["decision"], "REJECT")

    def test_kka_g2_electronic_softmax_in_claimed_path_is_rejected(self):
        task = kka_task("G2_OPERATOR")
        result = kka_result(task, self.root, include_trace=False)
        result["domain_context"]["softmax_policy"]["observed_in_kka_path"] = True
        self.assertEqual(evaluate_with_synthetic_custody(task, result, self.root)["decision"], "REJECT")

    def test_kka_g2_accepts_complete_hash_linked_synthetic_profile(self):
        task = kka_task("G2_OPERATOR")
        result = kka_result(task, self.root, include_trace=True)
        add_kka_g2_complete_evidence(result, self.root)
        outcome = evaluate_with_synthetic_custody(task, result, self.root)
        self.assertEqual(outcome["decision"], "ACCEPT", outcome["reason"])

    def test_kka_g2_requires_hash_linked_softmax_audit(self):
        task = kka_task("G2_OPERATOR")
        result = kka_result(task, self.root, include_trace=True)
        add_kka_schedule_validation(result, self.root)
        result["domain_context"]["softmax_policy"]["observed_in_kka_path"] = False
        self.assertEqual(evaluate_with_synthetic_custody(task, result, self.root)["decision"], "INCONCLUSIVE")

    def test_kka_g2_rejects_audit_finding_electronic_softmax(self):
        task = kka_task("G2_OPERATOR")
        result = kka_result(task, self.root, include_trace=True)
        add_kka_schedule_validation(result, self.root)
        result["domain_context"]["softmax_policy"]["observed_in_kka_path"] = False
        add_kka_softmax_audit(result, self.root, observed=True)
        self.assertEqual(evaluate_with_synthetic_custody(task, result, self.root)["decision"], "REJECT")

    def test_kka_g2_incomplete_operator_inventory_is_inconclusive(self):
        task = kka_task("G2_OPERATOR")
        result = kka_result(task, self.root, include_trace=True)
        add_kka_schedule_validation(result, self.root)
        result["domain_context"]["softmax_policy"]["observed_in_kka_path"] = False
        add_kka_softmax_audit(result, self.root, observed=False)
        self.assertEqual(evaluate_with_synthetic_custody(task, result, self.root)["decision"], "INCONCLUSIVE")

    def test_artifact_path_traversal_is_rejected(self):
        result = base_result()
        result["outputs"] = [{"role": "x", "uri": "../outside", "media_type": "text/plain", "sha256": "0" * 64}]
        self.assertEqual(evaluate(fm_task(), result, self.root, ci())["decision"], "REJECT")


# Include the custody bridge tests in the established Step 5 test entrypoint.
from test_eis_task_input_custody import TaskInputCustodyTests  # noqa: F401


if __name__ == "__main__":
    unittest.main(verbosity=2)
