module

import EISKKA.Scalar

/-!
# EIS KKA attention contract — bounded candidate interface

This module composes the already-proved scalar interference primitive into a
feature-reduced pairwise score, then makes score-to-weight normalization an
explicit input contract. It does not choose SoftMax or claim that this
candidate equation is identical to Tian et al.'s complete PTC implementation.

The source-to-equation mapping, optical/electrical partition, and physical
amplitude–phase realization remain separate obligations.
-/

namespace EISKKA

/-- Sum of scalar interference cross terms over a declared feature dimension.

The query row i and key row j are distinct. The feature index is reduced
explicitly; this avoids confusing a matrix element with a vector inner product.
-/
def pairwiseInterferenceScore {n d : Nat}
    (query key : Fin n → Fin d → Field) (i j : Fin n) : ℝ :=
  ∑ feature : Fin d,
    Field.crossTerm (query i feature) (key j feature)

/-- Transposing query and key indices preserves this real pairwise score. -/
theorem pairwiseInterferenceScore_transpose {n d : Nat}
    (query key : Fin n → Fin d → Field) (i j : Fin n) :
    pairwiseInterferenceScore query key i j =
      pairwiseInterferenceScore key query j i := by
  simp only [pairwiseInterferenceScore]
  apply Finset.sum_congr rfl
  intro feature hfeature
  exact Field.crossTerm_symm _ _

/-- A row-normalized, nonnegative score-to-weight result. -/
structure ScoreWeights (n : Nat) where
  weight : Fin n → Fin n → ℝ
  nonnegative : ∀ i j, 0 ≤ weight i j
  row_sum_one : ∀ i, (∑ j : Fin n, weight i j) = 1

/-- The score-to-weight rule is an explicit parameter, not an implicit SoftMax. -/
structure ScoreNormalizer (n : Nat) where
  normalize : (Fin n → Fin n → ℝ) → ScoreWeights n

/-- Row-normalization obligation exposed by the selected normalizer. -/
theorem scoreNormalizer_row_sum_one {n : Nat}
    (normalizer : ScoreNormalizer n)
    (scores : Fin n → Fin n → ℝ) (i : Fin n) :
    (∑ j : Fin n, (normalizer.normalize scores).weight i j) = 1 :=
  (normalizer.normalize scores).row_sum_one i

/-- Nonnegativity obligation exposed by the selected normalizer. -/
theorem scoreNormalizer_nonnegative {n : Nat}
    (normalizer : ScoreNormalizer n)
    (scores : Fin n → Fin n → ℝ) (i j : Fin n) :
    0 ≤ (normalizer.normalize scores).weight i j :=
  (normalizer.normalize scores).nonnegative i j

/-- Weighted aggregation of complex-valued fields, in Cartesian coordinates. -/
def weightedFieldValue {n : Nat}
    (weights : ScoreWeights n) (values : Fin n → Field)
    (row : Fin n) : Field :=
  ⟨(∑ j : Fin n, weights.weight row j * (values j).re),
   (∑ j : Fin n, weights.weight row j * (values j).im)⟩

/-- Candidate score-driven weighted-value operator.

This definition is conditional on a caller-supplied ScoreNormalizer; it
does not prescribe how the physical system realizes that map.
-/
def scoreDrivenAttentionCandidate {n d : Nat}
    (normalizer : ScoreNormalizer n)
    (query key values : Fin n → Fin d → Field)
    (row : Fin n) (feature : Fin d) : Field :=
  weightedFieldValue
    (normalizer.normalize (pairwiseInterferenceScore query key))
    (fun j => values j feature) row

end EISKKA
