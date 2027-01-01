# EIS Lean Independent CI Gate 001

**Status:** CI harness for the current KKA interface prototype. Not a certification of Claude's separate local branch or of the complete Tian KKA mathematics.

## Purpose

Run the exact Lean source committed to the pull request on a clean GitHub-hosted runner, using Lean 4.36.0 and a pinned Mathlib revision. The runner does not trust Claude's local build report.

## Pinned environment

- Lean: `leanprover/lean4:v4.36.0`
- Mathlib repository: `leanprover-community/mathlib4`
- Mathlib revision: `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`
- Project: this directory's `lakefile.toml` and `lean-toolchain`

The Mathlib revision is the exact v4.36.0 revision recorded in the EIS `physlib` master manifest when this gate was prepared. It is pinned by commit, not a moving branch or tag.

## Checks

1. Checkout exact PR commit.
2. Resolve the pinned Lean toolchain and Mathlib dependency/cache.
3. Run `lake build`.
4. Fail on source-level `sorry`, `admit`, or unapproved `axiom` declarations in the prototype library.
5. Print the kernel-reported axiom dependencies of the coefficient identity theorem.

## Independence boundary

This gate independently executes the committed prototype. It does not independently review:
- whether the abstraction matches Tian's paper;
- whether physical detector assumptions are valid;
- whether the two source-level attention candidates are equivalent;
- whether the score encoding factor claims are correct;
- whether Claude's separate `213f73a` work is the same source as this prototype.

When Claude's full commit and canonical repository/branch are supplied, a follow-on gate must checkout that exact repository and commit (or a pinned PR head SHA), build the canonical Lean project, and compare the prior declaration inventory. Do not copy Claude's code into this prototype and call that an independent check.

## Required future acceptance evidence

- Exact source repository, branch, and full commit SHA.
- Exact Lean and Mathlib dependency lock.
- Successful hosted build log and exit code.
- Declaration inventory before/after.
- Kernel axiom report for named critical theorems.
- Explicit scan/report for `sorry` and new axioms.
- Independent reviewer statement covering proof semantics and source fidelity.

A green CI badge is execution evidence only. It is not a Conductor ACCEPT verdict.
