# G2 contract compilation

The supplied `EISKKA/Contracts/VLPIContract.lean` is intentionally compiled unchanged and separately from G1.

The Lake project currently declares `EISKKA` with an explicit root list containing only `EISKKA.CompileGate` and `EISKKA.Photonics.RefinementCore`. Therefore `EISKKA.Contracts.VLPIContract` is not a declared Lake library target, and `lake build EISKKA.Contracts.VLPIContract` fails before Lean reads the contract.

G2 uses `lake env lean EISKKA/Contracts/VLPIContract.lean` instead. This invokes the pinned Lean toolchain with the project's resolved package environment and typechecks the supplied source as a standalone module. It does not edit the contract or broaden the G1 root set.

Acceptance requires the GitHub Actions G2 step to complete successfully. A successful standalone compile establishes typechecking only; it does not establish that the contract's assumptions are empirically supported or that its energy/CO2e model is dimensionally complete.
