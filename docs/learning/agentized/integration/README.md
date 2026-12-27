# Learner integration gate

This directory defines EIS-AGENTIZED-LEARNING-INTEGRATION-001 and its black-box test harness.

- Read the integration gate for the service contract, roles, gates, and acceptance criteria.
- Run the harness only against an explicitly designated synthetic test tenant.
- The harness is intentionally not run on ordinary pull requests. A maintainer must dispatch the dedicated workflow with execute_live=true after the real services and distinct test credentials are ready.
- Missing configuration is a hard failure / BLOCKED condition, not a successful skipped test.
- Never use real learner data or production credentials.

The Python harness uses only the standard library and makes authenticated HTTPS requests to the configured service. It is a black-box integration client, not a substitute service or mock implementation.
