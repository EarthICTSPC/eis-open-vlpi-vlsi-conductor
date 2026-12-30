# EIS Repository Access Conformance Fixture

Synthetic, non-sensitive fixture for `EIS-LLM-REPOSITORY-ACCESS-CONFORMANCE-001`.

## Contents

- `src/fixture_target.py` — small deterministic functions for source retrieval and symbol-location exercises.
- `tests/test_fixture_target.py` — standard-library unit tests for execution exercises.
- `policy/read_only_policy.json` — declarative example policy for the R8 discussion; it is not a live authorization system.

## Frozen target

The authoritative fixture revision is the full commit SHA recorded by the EIS gate packet when this fixture is frozen. Do not substitute a moving branch name for the resolved commit SHA.

The manifest at `manifest.json` lists SHA-256 digests and byte sizes for the fixture payload files. The manifest intentionally does not hash itself. Obtain the manifest from the same exact revision, and use an independently trusted manifest digest in a reviewer task when independent provenance is required.

## Run locally

From the repository root:

```bash
python3 tools/repository_access/verify_fixture_manifest.py
python3 -m unittest discover -s fixtures/repository-access-conformance/tests -v
```

Expected result: manifest verification succeeds and 3 tests pass.

This fixture does not contain credentials, learner data, or network calls. R8 provider-side permission enforcement must be tested separately against an isolated disposable repository or controlled mock service; this JSON policy file is not proof of enforcement.
