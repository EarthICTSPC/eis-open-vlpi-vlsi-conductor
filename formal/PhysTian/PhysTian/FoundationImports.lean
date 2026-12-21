import Physlib.Optics.Frequency
import Physlib.Optics.Wavelength
import PhyslibAlpha.Optics.Interference

/-!
# PhysTian foundation import smoke test

This module intentionally reuses the pinned Physlib frequency/wavelength
definitions and the branch-pinned, CI-audited interference identities.
It introduces no duplicate optical cross-term or interference theorem.

The import boundary is a dependency/build smoke test, not a physical model.
-/

#check Physlib.Optics.Frequency
#check Physlib.Optics.Wavelength
#check Optics.opticalCrossTerm
#check Optics.normSq_add_eq_normSq_add_normSq_add_two_mul_crossTerm
#check Optics.opticalCrossTerm_comm
#check Optics.abs_opticalCrossTerm_le_norm_mul_norm
