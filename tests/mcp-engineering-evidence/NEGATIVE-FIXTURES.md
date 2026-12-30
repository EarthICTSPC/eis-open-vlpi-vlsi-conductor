# Negative validation fixtures

The validator constructs seven adversarial mutations against the positive example set:
1. missing submitter identity (schema)
2. malformed SHA-256 field (schema)
3. invalid examination disposition (schema)
4. assignment linkage mismatch (semantic)
5. submission linkage mismatch (semantic)
6. submitter/examiner identity collision (semantic)
7. submitter/acceptance-authority identity collision (semantic)

Each fixture must be rejected for the intended layer. These are record-validation tests, not runtime authorization tests. Runtime permission enforcement requires separate integration tests with distinct principals and denied write operations.
