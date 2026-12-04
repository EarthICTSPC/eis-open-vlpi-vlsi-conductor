import PhyslibAlpha.Optics.Interference

/-!
# EIS Tian PIC single-channel interface — formal obligations

This project imports the exact Physlib PR #2 head commit. It proves only the
frozen logical reference interface; it makes no claim about a fabricated MMI.
-/

namespace EIS.TianPIC

/-- The monitor-port norm-square identity, derived from the Physlib addition theorem. -/
theorem normSq_sub_eq_normSq_add_normSq_sub_two_mul_crossTerm (a b : ℂ) :
    Complex.normSq (a - b) =
      Complex.normSq a + Complex.normSq b -
        2 * Optics.opticalCrossTerm a b := by
  have h := Optics.normSq_add_eq_normSq_add_normSq_add_two_mul_crossTerm a (-b)
  have hcross : Optics.opticalCrossTerm a (-b) =
      - Optics.opticalCrossTerm a b := by
    simp [Optics.opticalCrossTerm]
  calc
    Complex.normSq (a - b) = Complex.normSq (a + -b) := by congr 1 <;> ring
    _ = Complex.normSq a + Complex.normSq (-b) +
        2 * Optics.opticalCrossTerm a (-b) := h
    _ = Complex.normSq a + Complex.normSq b -
        2 * Optics.opticalCrossTerm a b := by
          simp [hcross]
          ring

/-- Balanced difference of the two ideal logical output powers. -/
theorem balanced_difference (a b : ℂ) :
    (Complex.normSq (a + b) / 2) -
      (Complex.normSq (a - b) / 2) =
        2 * Optics.opticalCrossTerm a b := by
  rw [Optics.normSq_add_eq_normSq_add_normSq_add_two_mul_crossTerm a b,
    normSq_sub_eq_normSq_add_normSq_sub_two_mul_crossTerm a b]
  ring

/-- Total output power is conserved by the ideal logical two-port transform. -/
theorem total_power_conservation (a b : ℂ) :
    (Complex.normSq (a + b) / 2) +
      (Complex.normSq (a - b) / 2) =
        Complex.normSq a + Complex.normSq b := by
  rw [Optics.normSq_add_eq_normSq_add_normSq_add_two_mul_crossTerm a b,
    normSq_sub_eq_normSq_add_normSq_sub_two_mul_crossTerm a b]
  ring

end EIS.TianPIC
