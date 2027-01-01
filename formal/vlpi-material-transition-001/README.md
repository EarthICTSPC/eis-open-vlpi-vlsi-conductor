# VLPI Material Transition Lean Prototype

Pinned toolchain: Lean 4.36.0.

This package defines an abstract, PDK-independent first-class material transition:

`EIS.VLPI.MaterialTransition`

It models the EIS primary role allocation of silicon for computational integration and silicon nitride for low-loss interconnection. It requires explicit, direction-specific Si-to-SiN and SiN-to-Si interface constructors.

The package currently formalizes:
- material and architectural-role enums;
- role/material consistency for photonic regions;
- material-indexed optical interface constructors;
- a transition specification with explicit units and a non-empty wavelength interval;
- a material transition with a proof that endpoint materials differ;
- parameterized Si-to-SiN and SiN-to-Si constructors.

The package does **not** establish foundry availability, physical realizability, mode conversion, insertion loss, reflection, thermal behavior, layout correctness or measured performance. Transition limits are supplied as parameters; no default physical values are invented.

Run from this directory:

```sh
lake build
```

Compilation and CI evidence are pending until the workflow runs successfully against the exact branch commit.
