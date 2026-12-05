import Lean

namespace EISKKA

/-- Abstract parameter lifecycle state.
    Times are monotonic integer nanoseconds in this model. -/
structure ParameterState where
  versionId : String
  committed : Bool
  commitTimeNs : Nat
  settlingCompleteTimeNs : Nat
  calibrationRequired : Bool
  calibrationPassed : Bool
  validFromNs : Nat
  validUntilNs : Nat
  deriving DecidableEq, Repr

/-- Internal consistency of the declared lifecycle timestamps. -/
def ParameterState.WellFormed (s : ParameterState) : Prop :=
  s.commitTimeNs ≤ s.settlingCompleteTimeNs ∧
  s.settlingCompleteTimeNs ≤ s.validFromNs ∧
  s.validFromNs ≤ s.validUntilNs

/-- The abstract conditions under which a computation may read a version. -/
def ParameterState.ReadableAt (s : ParameterState) (timeNs : Nat) : Prop :=
  s.WellFormed ∧
  s.committed = true ∧
  s.commitTimeNs ≤ timeNs ∧
  s.settlingCompleteTimeNs ≤ timeNs ∧
  s.validFromNs ≤ timeNs ∧
  timeNs ≤ s.validUntilNs ∧
  (s.calibrationRequired = true → s.calibrationPassed = true)

/-- One scheduled operation that consumes a versioned parameter state. -/
structure Operation where
  operationId : String
  parameterVersionId : String
  timeNs : Nat
  deriving DecidableEq, Repr

/-- A schedule is legal relative to this abstract state when every operation
    that reads this version does so only at a time when it is readable. -/
def ScheduleLegal (s : ParameterState) (operations : List Operation) : Prop :=
  ∀ op, op ∈ operations →
    op.parameterVersionId = s.versionId →
    s.ReadableAt op.timeNs

/-- Core invariant: a legal schedule cannot read this version before its
    commit, settling, calibration (when required), and validity conditions. -/
theorem legal_schedule_reads_only_readable_versions
    (s : ParameterState) (operations : List Operation)
    (hlegal : ScheduleLegal s operations)
    (op : Operation) (hop : op ∈ operations)
    (hversion : op.parameterVersionId = s.versionId) :
    s.ReadableAt op.timeNs :=
  hlegal op hop hversion

/-- Concrete logical fixture state; these values are assumptions for the
    software reference fixture, not measurements of a physical PIC. -/
def referenceFixtureState : ParameterState :=
  { versionId := "KKA-REF-STATE-0001"
    committed := true
    commitTimeNs := 10
    settlingCompleteTimeNs := 20
    calibrationRequired := true
    calibrationPassed := true
    validFromNs := 20
    validUntilNs := 100 }

/-- The fixture's parameter version is readable at its declared compute time. -/
theorem reference_fixture_state_readable :
    referenceFixtureState.ReadableAt 25 := by
  simp [ParameterState.ReadableAt, ParameterState.WellFormed, referenceFixtureState]

end EISKKA
