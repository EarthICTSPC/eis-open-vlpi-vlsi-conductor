# Lean Action experiment notes

The first two workflow attempts exposed two requirements that are now handled in the workflow:

1. `leanprover/lean-action` v1.7.1 requires `lake-manifest.json` before it configures its build. A minimal Lake package therefore needs `lake update` first.
2. The action's `build-status` output is empty when configuration fails before the build step. A workflow must not treat the composite action's job-step conclusion as proof that the build ran.
3. Do not put `continue-on-error: true` on the build action in the positive gate. Capture evidence with a separate `if: always()` step, but let a failed build fail the job.
4. `test: false` and `lint: false` deliberately disable those features. Their empty output values mean NOT_RUN, not PASS.
5. Keep evaluation separate from proof compilation. The library build checks the theorem declarations; `Observe.lean` is only an executable observation.

The bootstrap uses the pinned `lean-toolchain` file, installs elan, adds its bin directory to the current shell PATH, and runs `lake update`. The official action then performs the explicit build.

This document records workflow behavior, not a claim that a particular proof has been accepted by EIS.
