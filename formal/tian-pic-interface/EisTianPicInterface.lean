module
public import PhyslibAlpha.Optics.Interference
public import Mathlib.LinearAlgebra.UnitaryGroup

/-!
# EIS Tian PIC single-channel interface — formal obligations

This project imports the exact Physlib PR #2 head commit. It proves only the
frozen logical reference interface; it makes no claim about a fabricated MMI.
-/

@[expose] public section

namespace EIS.TianPIC

/-- The real normalization coefficient used by the logical 50:50 reference transform. -/
noncomputable def q : ℝ := (Real.sqrt 2)⁻¹

theorem q_sq : q ^ 2 = (1 / 2 : ℝ) := by
  dsimp [q]
  have hsqrt : Real.sqrt 2 * Real.sqrt 2 = 2 := by
    nlinarith [Real.sq_sqrt (show (0 : ℝ) ≤ 2 by norm_num)]
  have hsqrt_pos : 0 < Real.sqrt 2 := Real.sqrt_pos.2 (by norm_num)
  field_simp [ne_of_gt hsqrt_pos]
  nlinarith [hsqrt]

/-- The frozen ideal logical reference matrix, with input order [A,B] and output order [S,M]. -/
noncomputable def referenceMatrix : Matrix (Fin 2) (Fin 2) ℂ :=
  !![(q : ℂ), (q : ℂ); (q : ℂ), (-(q : ℂ))]

/-- The real normalization identity, stated after coercion to the complex field. -/
theorem q_mul_q_complex : (q : ℂ) * (q : ℂ) = (1 / 2 : ℂ) := by
  have hq : q * q = (1 / 2 : ℝ) := by
    nlinarith [q_sq]
  exact_mod_cast hq

/-- The ideal reference matrix is unitary (star-transpose times matrix is identity). -/
theorem referenceMatrix_isUnitary :
    referenceMatrix ∈ Matrix.unitaryGroup (Fin 2) ℂ := by
  rw [Matrix.mem_unitaryGroup_iff']
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [referenceMatrix, Matrix.mul_apply, q_mul_q_complex] <;> norm_num

/-- The signal field S=(A+B)/sqrt(2), represented by the real coefficient q. -/
noncomputable def signalField (a b : ℂ) : ℂ := (q : ℂ) * (a + b)

/-- The monitor field M=(A-B)/sqrt(2), represented by the real coefficient q. -/
noncomputable def monitorField (a b : ℂ) : ℂ := (q : ℂ) * (a - b)

theorem signal_power_eq (a b : ℂ) :
    Complex.normSq (signalField a b) = Complex.normSq (a + b) / 2 := by
  change Complex.normSq ((q : ℂ) * (a + b)) = _
  rw [Complex.normSq_mul, Complex.normSq_ofReal]
  rw [← pow_two, q_sq]
  ring

theorem monitor_power_eq (a b : ℂ) :
    Complex.normSq (monitorField a b) = Complex.normSq (a - b) / 2 := by
  change Complex.normSq ((q : ℂ) * (a - b)) = _
  rw [Complex.normSq_mul, Complex.normSq_ofReal]
  rw [← pow_two, q_sq]
  ring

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

/-- Balanced difference of the two normalized logical output powers. -/
theorem balanced_difference (a b : ℂ) :
    Complex.normSq (signalField a b) -
      Complex.normSq (monitorField a b) =
        2 * Optics.opticalCrossTerm a b := by
  rw [signal_power_eq, monitor_power_eq,
    Optics.normSq_add_eq_normSq_add_normSq_add_two_mul_crossTerm a b,
    normSq_sub_eq_normSq_add_normSq_sub_two_mul_crossTerm a b]
  ring

/-- Total normalized output power is conserved by the logical two-port transform. -/
theorem total_power_conservation (a b : ℂ) :
    Complex.normSq (signalField a b) +
      Complex.normSq (monitorField a b) =
        Complex.normSq a + Complex.normSq b := by
  rw [signal_power_eq, monitor_power_eq,
    Optics.normSq_add_eq_normSq_add_normSq_add_two_mul_crossTerm a b,
    normSq_sub_eq_normSq_add_normSq_sub_two_mul_crossTerm a b]
  ring

end EIS.TianPIC
