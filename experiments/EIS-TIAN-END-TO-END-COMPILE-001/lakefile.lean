import Lake
open Lake DSL

package «eis-tian-end-to-end-compile-001» where
  leanOptions := #[⟨`autoImplicit, false⟩]

require mathlib from git
  "https://github.com/leanprover-community/mathlib4" @ "v4.36.0"

lean_lib EISKKA where
  roots := #[`EISKKA.CompileGate, `EISKKA.Photonics.RefinementCore]
