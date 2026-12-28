# Runbook

From this directory:

```bash
lake build
lake env lean --run Observe.lean
```

Expected observation output: `42`.

The library build and observation are separate checks. The observation file defines `main` so Lean's executable runner has an entry point. The build's theorem checks do not depend on the observation.
