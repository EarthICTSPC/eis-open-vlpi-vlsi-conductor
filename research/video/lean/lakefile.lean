import Lake
open Lake DSL

package «eis-video-kka-spec» where
  leanOptions := #[⟨`autoImplicit, false⟩]

require mathlib from git
  "https://github.com/leanprover-community/mathlib4" @ "v4.36.0"

lean_lib EISVideoKKA where
  roots := #[`EISVideoKKA.Spec]
