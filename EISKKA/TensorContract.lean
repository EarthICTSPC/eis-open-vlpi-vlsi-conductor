module

import EISKKA.Scalar

namespace EISKKA
/-- Full coherent intensity for one pair of complex field envelopes. -/
def scalarInterferenceIntensity (a b : Field) : ℝ := Field.totalIntensity a b
/-- Signed scalar component retained by ideal balanced detection. -/
def scalarBalancedInterference (a b : Field) : ℝ := Field.crossTerm a b
/-- Candidate tensor lift: pair operands along the shared index, then sum balanced-detected scalar outputs. The result is an m-by-n real tensor. -/
def tensorInterferenceContractCandidate {m k n : Nat}
    (a : Fin m → Fin k → Field) (b : Fin k → Fin n → Field) :
    Fin m → Fin n → ℝ :=
  fun i j => ∑ t : Fin k, scalarBalancedInterference (a i t) (b t j)
/-- Candidate contraction is transposition-symmetric when both operands and their free indices are transposed and exchanged. -/
theorem tensorInterferenceContractCandidate_transpose {m k n : Nat}
    (a : Fin m → Fin k → Field) (b : Fin k → Fin n → Field)
    (i : Fin m) (j : Fin n) :
    tensorInterferenceContractCandidate a b i j =
      tensorInterferenceContractCandidate (fun j t => b t j) (fun t i => a i t) j i := by
  simp only [tensorInterferenceContractCandidate, scalarBalancedInterference]
  apply Finset.sum_congr rfl
  intro t ht
  exact Field.crossTerm_symm _ _
/-- Reported first-head shapes: Q,K,V each 10-by-5. Under the candidate shared-index contraction Qᵀ□K has shape 5-by-5. -/
abbrev HeadQuery := Fin 10 → Fin 5 → Field
abbrev HeadKey := Fin 10 → Fin 5 → Field
abbrev HeadValue := Fin 10 → Fin 5 → Field
def headScoreCandidate (q : HeadQuery) (k : HeadKey) : Fin 5 → Fin 5 → ℝ :=
  tensorInterferenceContractCandidate (fun feature token => q token feature) k
end EISKKA
