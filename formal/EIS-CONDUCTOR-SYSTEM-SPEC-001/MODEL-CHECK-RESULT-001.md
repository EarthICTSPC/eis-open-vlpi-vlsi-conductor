# MODEL-CHECK-RESULT-001

**Model:** `EISConductorRecovery.tla`  
**Configuration:** `EISConductorRecovery.cfg`  
**Result:** PASS for the configured finite instance only  
**Workflow:** [GitHub Actions run #12](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/47666189584)  
**Checked commit:** `4d834e083a370b36c0a7ea9c56cc39d475e4cff1`

## Toolchain

- TLA+ TLC release asset: `v1.8.0/tla2tools.jar`
- Runtime: Eclipse Temurin Java 17
- TLC runtime banner: `TLC2 Version 2026.12.06.053005 (rev: ee917f6)`
- JAR SHA-256: `28db9aefb82351b746c3d87cfab58a9c82ae704ebcc9ee7544b79e68462d6f1b`

## TLC result

TLC reported: **“Model checking completed. No error has been found.”**

- States generated: 534
- Distinct states found: 169
- States remaining on queue: 0
- Complete state graph depth: 15
- All configured invariants passed:
  - TypeOK
  - AdmissionBound
  - ConcurrencyBound
  - ResourceBound
  - ReservationAccounting
  - QueueStatusConsistency
  - ActiveStatusConsistency
  - CommitConsistency
  - NoTerminalWork
  - SingleLogicalCommit
  - PaidExecutionAuthorized

The checked instance uses two finite jobs, one of which is a paid-operation fixture whose approval, budget authorization, operation, and input digest match. No paid operation was invoked. The model includes worker loss, bounded retry/requeue, duplicate completion delivery, queued/running cancellation, and explicit stuttering.

## Interpretation and limits

This result is finite-state model-checking evidence for the exact model/configuration and commit above. It is not a general proof over unbounded jobs, attempts, tenants, workers, resource dimensions, or time. It does not establish distributed consensus, durable ledger correctness, real-world idempotency across services, fairness, starvation freedom, tenant isolation, cloud autoscaling, or implementation conformance.

The model remains experimental and the system specification remains DRAFT. Counterexamples from earlier runs were retained as engineering feedback:
- Run #7: TLC configuration syntax error.
- Run #9: terminal-state deadlock detected when every finite job was cancelled.
- Run #10: stuttering action was referenced before declaration.
- Run #11: finite model checked successfully; CI workflow passed.
- Run #12: same model checked successfully, with TLC log and checksum included in the uploaded artifact.

## Reproducibility

Run the workflow on `eis-conductor-async-scale-001`. The uploaded artifact for run #12 is named `eis-conductor-async-scale-47666189584` and includes:
- TLC execution log
- TLC JAR SHA-256 record
- async benchmark JSON/CSV evidence
- environment manifest
