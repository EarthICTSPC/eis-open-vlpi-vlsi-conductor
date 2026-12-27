# Agentized Learning Conformance

Start with [EIS-AGENTIZED-LEARNING-CONFORMANCE-001](EIS-AGENTIZED-LEARNING-CONFORMANCE-001.md).

- `fixtures/` contains synthetic task, mentor assignment, evidence receipt, and adversarial requests.
- `tests/` contains a Python standard-library reference-policy test harness.
- The harness is a contract-level check, not proof of deployed authorization or data isolation.

Run from repository root:

```bash
python -m unittest discover -s docs/learning/agentized/conformance/tests -v
```
