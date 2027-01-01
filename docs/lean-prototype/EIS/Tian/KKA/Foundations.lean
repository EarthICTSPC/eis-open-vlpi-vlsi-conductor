import Mathlib.Data.Complex.Basic

/-!
# EIS Tian KKA foundational interface prototype

Status: DRAFT / NOT BUILD-VERIFIED.
Purpose: make category boundaries explicit before integration into the canonical
PhysTianLib project. This file is deliberately self-contained and does not
modify any existing EIS Lean declaration.

The detector parameters below are abstract coefficients. Their physical units,
calibration meaning, port convention, and relation to a particular chip remain
external obligations.
-/

namespace EIS.Tian.KKA

/-- A scalar complex optical field amplitude. This is not, by itself, power. -/
abbrev OpticalField := ℂ

/-- Algebraic two-field intensity in the chosen normalized field convention. -/
def totalIntensity (a b : OpticalField) : ℝ :=
  Complex.normSq (a + b)

/-- Tian's coefficient-one real-part operator, matching the printed Eq. (1) form. -/
def tianOperator (a b : OpticalField) : ℝ :=
  (a * star b).re

/-- EIS's coefficient-two interference cross term. -/
def eisCrossTerm (a b : OpticalField) : ℝ :=
  2 * (a * star b).re

/-- The two named algebraic conventions differ by exactly a factor of two. -/
theorem eisCrossTerm_eq_two_tianOperator (a b : OpticalField) :
    eisCrossTerm a b = 2 * tianOperator a b := by
  rfl

/--
Detector parameters are abstract until responsivity, gain, offset, units,
calibration, and port/readout conventions are supplied by evidence.
-/
structure DetectorParameters where
  responsivity : ℝ
  gain : ℝ
  offset : ℝ

/--
A parameterized readout expression. This is an interface placeholder, not a
claim that a specific Tian balanced photodetector has this exact calibration.
-/
def detectorReadout (p : DetectorParameters)
    (a b : OpticalField) : ℝ :=
  p.gain * p.responsivity * eisCrossTerm a b + p.offset

/-- An abstract control-to-field encoding. No physical reachability is implied. -/
structure Encoding (Control : Type) where
  encode : Control → OpticalField

/-- A raw mathematical score, kept distinct from any optical encoding. -/
structure Score where
  value : ℝ

/-- A score represented as a complex optical field; its encoding is unspecified. -/
structure EncodedScore where
  field : OpticalField

/--
A generic score-conditioned value operation. Its type deliberately does not
assert that the score is SoftMax, a scalar optical amplitude, or a detector
measurement. Those semantics require separate source evidence.
-/
structure ScoreValueOperation (Value Output : Type) where
  apply : Score → Value → Output

/-- An optical score encoder is a separate map, not an identification of types. -/
structure ScoreEncoder where
  encode : Score → EncodedScore

/--
The two source-level attention candidates are tagged separately. Their
implementations and equivalence are intentionally not supplied here.
-/
inductive AttentionCandidate
  | mainTextTwoInterference
  | si13InterferenceThenAlphaValue
  deriving DecidableEq, Repr

/-- α is not assigned a mathematical or physical interpretation in this prototype. -/
inductive AlphaStatus
  | unresolved
  deriving DecidableEq, Repr

end EIS.Tian.KKA
