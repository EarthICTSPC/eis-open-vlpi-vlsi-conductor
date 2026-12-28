module

import EISKKA.Scalar

/-!
# EIS KKA attention contract — bounded first-stage candidate

This module exposes a candidate feature-reduced pairwise interference score
using the scalar primitive already formalized by EIS. It does not define the
complete KKA attention operator, normalization, or value-composition rule.

The exact tensor shapes and source-to-equation mapping remain open.
-/

namespace EISKKA

/-- Candidate sum of scalar interference cross terms over a declared feature
dimension. Query row i and key row j are distinct; the feature reduction is
explicit. Source review must confirm this is the intended first-stage mapping.
-/
def pairwiseInterferenceScoreCandidate {n d : Nat}
    (query key : Fin n → Fin d → Field) (i j : Fin n) : ℝ :=
  ∑ feature : Fin d,
    Field.crossTerm (query i feature) (key j feature)

/-- The candidate real pairwise score is symmetric under exchanging query
and key while transposing their row indices. -/
theorem pairwiseInterferenceScoreCandidate_transpose {n d : Nat}
    (query key : Fin n → Fin d → Field) (i j : Fin n) :
    pairwiseInterferenceScoreCandidate query key i j =
      pairwiseInterferenceScoreCandidate key query j i := by
  simp only [pairwiseInterferenceScoreCandidate]
  apply Finset.sum_congr rfl
  intro feature hfeature
  exact Field.crossTerm_symm _ _

end EISKKA
