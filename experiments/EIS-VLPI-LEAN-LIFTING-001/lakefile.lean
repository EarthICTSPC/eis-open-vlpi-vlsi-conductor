import Lake
open Lake DSL

package «eis-vlpi-lean-lifting» where
  -- Isolated experiment; no existing project contracts are modified.

require mathlib from git
  "https://github.com/leanprover-community/mathlib4" @ "v4.36.0"

lean_lib EISVLPI
