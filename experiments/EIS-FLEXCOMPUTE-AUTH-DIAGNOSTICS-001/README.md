# EIS-FLEXCOMPUTE-AUTH-DIAGNOSTICS-001

**Status:** PROTOTYPE  
**Version:** 0.1.0  
**Branch:** `eis-flexcompute-auth-diagnostics-001`

## Objective

Establish a no-simulation diagnostic path for Tidy3D API authentication and FlexAgent MCP connectivity. The experiment classifies failures so CONDUCTOR can distinguish credential problems from endpoint, network, provider, rate-limit, and account-entitlement failures.

## Security rule

The API key previously pasted into a chat is considered compromised. Revoke/rotate it. Do not test it to decide whether it is compromised, and do not reuse it. A successful request would only prove that the key is accepted at that moment; it would not show whether another party used it.

Store the replacement only in the hosted notebook's secret facility or GitHub Actions Secrets. Never put it in source, notebook output, workflow YAML, issue comments, or artifacts.

## Trial sequence (no FlexCredits)

### A. Positive Tidy3D API authentication probe

After rotating the key, configure the replacement as `SIMCLOUD_APIKEY` in the notebook's protected environment, restart the kernel, then run:

```python
import os
import tidy3d
import tidy3d.web as web

assert bool(os.environ.get("SIMCLOUD_APIKEY")), "SIMCLOUD_APIKEY is not configured"
print("Tidy3D version:", tidy3d.__version__)
print("API key present:", True)  # presence only; never print the value

try:
    web.test()
    print("EIS_AUTH_OUTCOME=AUTHENTICATED")
except Exception as exc:
    # Do not dump request headers, environment, config objects, or full tracebacks
    # until reviewed for secrets. Capture type and a manually sanitized message.
    print("EIS_AUTH_OUTCOME=UNKNOWN_FAILURE")
    print("EXCEPTION_TYPE:", type(exc).__name__)
    print("MESSAGE_REQUIRES_SANITIZATION")
    raise
```

FlexCompute documents `web.test()` as an authentication check that retrieves the task list. It does not submit a simulation. Expected success text is `Authentication configured successfully!`.

### B. Negative credential test

Do not use the exposed key. In an isolated test process, supply a deliberately invalid synthetic value (for example, a random non-secret test string) and confirm the client reports an authentication failure. Keep the synthetic value out of logs too. This validates CONDUCTOR's error handling, not the status of the exposed key.

### C. MCP endpoint probe

Test the FlexAgent MCP endpoint separately:

`https://flexagent.simulation.cloud/mcp`

A failed MCP handshake must not be reported as a failed Tidy3D API key. Preserve separate probe names and outcome codes.

### D. Stop conditions

- Do not call `web.run`, `web.start`, or any simulation-submission method.
- Do not spend FlexCredits.
- Do not disable TLS verification.
- Do not retry authentication failures in a loop.
- Stop on 401/403 pending credential/account review.

## Outcome taxonomy

See [contract.json](contract.json) for the machine-readable classifications. The key distinction is:

- `CREDENTIAL_REJECTED`: provider rejects the credential.
- `CREDENTIAL_FORBIDDEN` / `ACCOUNT_ENTITLEMENT`: identity may be recognized but access is not permitted.
- `ENDPOINT_MISCONFIGURED`, `DNS_FAILURE`, `TLS_FAILURE`, and timeout outcomes: connectivity/configuration, not proof of a bad key.
- `RATE_LIMITED` and `PROVIDER_UNAVAILABLE`: transient provider conditions; bounded retries only where safe.

## Evidence record

Record timestamp, package/Python versions, probe name, sanitized endpoint, outcome code, HTTP status if exposed, exception type, sanitized message, and explicit `simulation_submitted=false`, `flexcredits_spent=0`.

Never record credential values, authorization headers, signed URLs, or unredacted environment/configuration dumps.

## Current execution status

This branch contains the diagnostic contract only. No live FlexCompute endpoint was contacted, no API key was tested, no notebook kernel was restarted, no simulation was submitted, and no FlexCredits were spent. Live execution requires the user's hosted notebook and newly rotated secret.
