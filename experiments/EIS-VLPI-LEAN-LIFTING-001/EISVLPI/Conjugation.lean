import EISVLPI.Interference

namespace EISVLPI

/-- Conjugation is an involution in the two-coordinate field model. -/
theorem conjugateField_involutive (a : Field2) :
    conjugateField (conjugateField a) = a := by
  cases a
  simp [conjugateField]

end EISVLPI
