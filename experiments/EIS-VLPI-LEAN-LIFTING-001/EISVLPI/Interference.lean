import Mathlib

/-
  EIS-VLPI-LEAN-LIFTING-001
  Abstract coordinate model for a complex field envelope.
  This is not a physical device model or detector calibration.
-/

namespace EISVLPI

structure Field2 where
  re : ℝ
  im : ℝ
  deriving DecidableEq, Repr

def zeroField : Field2 := ⟨0, 0⟩

def conjugateField (a : Field2) : Field2 :=
  ⟨a.re, -a.im⟩

/-- Signed balanced-interference cross-term: 2 * Re(a * conj(b)). -/
def crossTerm (a b : Field2) : ℝ :=
  2 * (a.re * b.re + a.im * b.im)

theorem crossTerm_symm (a b : Field2) :
    crossTerm a b = crossTerm b a := by
  simp [crossTerm, mul_comm, add_comm]

theorem crossTerm_conjugate_invariant (a b : Field2) :
    crossTerm (conjugateField a) (conjugateField b) =
      crossTerm a b := by
  simp [crossTerm, conjugateField]
  ring

theorem crossTerm_zero_left (a : Field2) :
    crossTerm zeroField a = 0 := by
  simp [crossTerm, zeroField]

theorem crossTerm_zero_right (a : Field2) :
    crossTerm a zeroField = 0 := by
  simp [crossTerm, zeroField]

end EISVLPI
