import Mathlib

/-!
# EIS Tian end-to-end compile gate — G0 toolchain probe

This module deliberately contains no Tian theorem and makes no hardware claim.
It checks that the isolated Lean/Mathlib project resolves and elaborates with
the pinned toolchain before imported proof modules are introduced.
-/

namespace EISKKA.CompileGate

#check Real.sqrt
#check Complex.normSq
#check Fin.sum_univ_add

theorem norm_nonneg_probe (z : ℂ) : 0 ≤ ‖z‖ := norm_nonneg z

end EISKKA.CompileGate
