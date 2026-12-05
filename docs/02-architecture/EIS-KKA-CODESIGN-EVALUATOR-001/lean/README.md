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
- `EISKKA/Transitions.lean` models the abstract commit transition and proves
  preservation of version identity and timestamp well-formedness.
- `EISKKA/Versions.lean` models a collection with unique version identities
  and proves exactly-one read resolution when a readable matching version exists.
- `EISKKA/Concurrency.lean` models one observed interleaving of commit/read
  events, unique event IDs, and the requirement that each read follows a
  matching commit event.
- These theorems are conditional on their stated model invariants. They do not
  prove that physical hardware commits, settles, calibrates, or enforces event
  ordering at the declared times.
- This is the first formal model probe, not a physical qualification claim.
