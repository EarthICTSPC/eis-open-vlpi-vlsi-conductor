# EIS Conductor Capability Registry 001

Version 0.1.0 is the first machine-readable inventory of tools and services
that the Conductor may govern. It is an inventory and admission record, not
a plugin loader, scheduler, permission grant, or autonomous execution policy.

## Governing rule

**A registry entry does not authorize execution.** Every entry has
`execution_authority: not-granted`. Runtime invocation remains subject to
the relevant workflow, user approval, credentials, sandbox, and contract.
Paid compute and licensed services require explicit authorization outside
this registry.

## Status vocabulary

- `verified-limited-scope`: a cited experiment passed only within its stated
  acceptance boundary; not a general reliability or qualification claim.
- `configured-not-verified`: integration details are known but its required
  acceptance test has not passed.
- `experimental`: a test or integration is in progress or has unresolved
  acceptance conditions.
- `planned`: proposed capability; not installed or operational.
- `unavailable`: not presently accessible.
- `not-authorized`: access or execution is explicitly withheld.

A citation is a traceability pointer, not proof that the evidence supports
claims beyond the cited experiment. The validator checks structural and
policy invariants; it does not validate external links, package authenticity,
tool behavior, physical correctness, or the truth of a status claim.

## Entry requirements

Every capability declares its purpose and pipeline stage, exact version
information (or an explicit unknown/not-pinned value), input/output interface,
runtime environment, permissions, cost/licensing, failure modes, validation
obligations, evidence pointers, owner, and execution authority.

Admission should reduce human effort, uncertainty, cost, or add a demonstrably
useful validated capability. Do not admit a tool merely because it is novel.

## Initial scope

The initial inventory records the pinned Lean compiler, a narrowly scoped
single-session Lean LSP MCP concurrency experiment, GitHub Actions, the
currently failing Tian compile experiment, and planned PhotonForge headless
integration. It does not imply that PhotonForge is installed, that the Tian
proof is green, or that any physical device is qualified.

## Validation

Run locally or in CI:

```sh
python conductor/capabilities/validate_registry.py
```

The validator uses only the Python standard library. The JSON Schema is
provided for future editor and service integration; CI currently enforces
the registry invariants with the dependency-free validator.
