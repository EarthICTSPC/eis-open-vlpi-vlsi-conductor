# KKA formal model (Lean 4)

This isolated Lake project is pinned to Lean 4.36.0 and has no Mathlib
dependency. The initial scope is deliberately small: define versioned
parameter lifecycle state and state the scheduler read-legality invariant.

## Build

From this directory:

```sh
lake build
```

## Scope and evidence

- `EISKKA/Parameters.lean` defines the abstract parameter lifecycle,
  well-formedness, readability predicate, schedule legality, and first
  invariant theorem.
- `referenceFixtureState` is a synthetic logical fixture, not measured
  hardware state.
- The theorem is conditional on `ScheduleLegal`; it does not prove that
  hardware actually commits, settles, or calibrates at the declared times.
- This is the first formal model probe, not a physical qualification claim.
