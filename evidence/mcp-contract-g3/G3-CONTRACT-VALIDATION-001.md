# EIS MCP G3 — Contract Validation Evidence

**Artifact:** EIS-MCP-INTEROPERABILITY-TEST-001  
**Gate:** G3 — EIS contract validation  
**Disposition:** **PASS — synthetic schema and cross-record validation scope only**  
**Tested commit:** `4e260b4670f15db5bd6bd8642924ed51133cc3c2`  
**Workflow:** [GitHub Actions run 51598539244](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/51598539244)  
**Job ID:** `159481236769`  
**Artifact ID:** `17774115449`  
**Artifact SHA-256:** `84c20f0e5bca55abb0863a12e48fca62052e241afc598f30aba431f1ce195a76`  
**Runtime:** CPython 3.13.18; `jsonschema==4.25.1`; JSON Schema Draft 2020-12

## Result

**13 tests passed; 0 failures; 0 errors.** The workflow log records all 13 named tests as `ok`, followed by `Ran 13 tests` and `OK`. The workflow uploaded `G3-RESULT.json` as the run artifact.

### Positive cases

- Complete task / service-task / current-attempt / artifact-manifest binding.
- A task with no inputs and no produced artifacts is valid without an artifact manifest.

### Adversarial rejection cases

1. Artifact manifest omits `attempt_id`.
2. Producer supplies `eis_acceptance`.
3. Producer supplies `examiner_assessment`.
4. Sidecar omits capability declaration.
5. Status mapping does not preserve the observed remote status.
6. Idempotency declaration omits its required policy.
7. Artifact-producing service omits its conditional artifact-manifest reference.
8. Sidecar input bindings do not match canonical task inputs.
9. Manifest attempt ID does not match the current EIS attempt.
10. A remote `completed` status is mapped to EIS `failed`.
11. Manifest service-task ID does not match the sidecar service-task ID.

## Contract changes

- Sidecar requires capability declarations, scoped idempotency declaration, canonical input bindings, creation timestamp, at least one attempt, current-attempt identity, and explicit versioned status mapping.
- Sidecar requires `artifact_manifest_ref` when `capabilities.produces_artifacts=true`, and forbids it when false.
- Attempts bind `attempt_id`, `service_task_id`, `worker_id`, `worker_version`, and status.
- Artifact manifest requires `attempt_id` and `input_bindings`; execution identity includes attempt, worker, and worker version.
- Producer artifact manifest no longer permits `eis_acceptance` or `examiner_assessment`. Producer self-assessment remains separate. Acceptance and examiner decisions belong to their respective independent authority records.
- Both schemas retain `additionalProperties: false`, so removed authority fields are rejected rather than silently ignored.

## Preserved diagnostic history

- Initial CI run #1 failed because the positive test helper was invoked without passing its manifest. This was a test-harness defect; the failure is preserved.
- An intermediate passing run #3 did not upload a report because unittest discovery did not execute the script's report writer.
- The workflow command was corrected to execute the report-producing runner directly. Final run #10 is the authoritative passing run cited above.

## Evidence boundary and remaining work

This PASS establishes that the pinned JSON Schemas are meta-valid and that the synthetic positive/negative records are accepted or rejected as specified by the test harness. It does **not** establish:

- a production Conductor validator or durable ledger enforcing these rules;
- runtime idempotency/deduplication behavior against repeated submissions or side effects;
- retrieval of real artifact bytes or independent recomputation of artifact digests;
- real MCP service event correlation to Conductor ledger sequence numbers;
- service restart/recovery, distributed leases/fencing, or provider conformance;
- EIS acceptance of any engineering result.

Those are separate runtime/Conductor gates. G3 PASS must not be promoted into G4 or production readiness.
