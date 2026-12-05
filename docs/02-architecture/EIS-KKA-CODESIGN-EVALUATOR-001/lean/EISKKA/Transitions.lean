import EISKKA.Parameters

namespace EISKKA

/-- Abstract commit operation. All version metadata is immutable at commit. -/
def ParameterState.commit (s : ParameterState) : ParameterState :=
  { s with committed := true }

/-- A commit transition is permitted only from an uncommitted state. -/
def CommitTransition (before after : ParameterState) : Prop :=
  before.committed = false ∧ after = before.commit

/-- Commit preserves the parameter version identity. -/
theorem commit_preserves_version
    (before after : ParameterState)
    (h : CommitTransition before after) :
    after.versionId = before.versionId := by
  rcases h with ⟨_, rfl⟩
  rfl

/-- Commit preserves the lifecycle timestamp ordering invariant. -/
theorem commit_preserves_well_formed
    (before after : ParameterState)
    (hwell : before.WellFormed)
    (h : CommitTransition before after) :
    after.WellFormed := by
  rcases h with ⟨_, rfl⟩
  simpa [ParameterState.WellFormed, ParameterState.commit] using hwell

/-- A successful commit produces a committed state. -/
theorem commit_sets_committed
    (before after : ParameterState)
    (h : CommitTransition before after) :
    after.committed = true := by
  rcases h with ⟨_, rfl⟩
  rfl

/-- Concrete staged fixture, derived from the existing logical reference state. -/
def stagedFixtureState : ParameterState :=
  { referenceFixtureState with committed := false }

def committedFixtureState : ParameterState :=
  stagedFixtureState.commit

/-- Lean test: the fixture transition satisfies the transition relation. -/
theorem fixture_commit_transition :
    CommitTransition stagedFixtureState committedFixtureState := by
  constructor
  · rfl
  · rfl

/-- Lean test: committing the fixture preserves its timestamp invariant. -/
theorem fixture_commit_preserves_well_formed :
    committedFixtureState.WellFormed := by
  apply commit_preserves_well_formed stagedFixtureState committedFixtureState
  · simp [ParameterState.WellFormed, stagedFixtureState, referenceFixtureState]
  · exact fixture_commit_transition

/-- Lean test: a committed version cannot be committed a second time. -/
theorem committed_fixture_cannot_be_committed_again :
    ¬ CommitTransition committedFixtureState committedFixtureState.commit := by
  intro h
  rcases h with ⟨h_uncommitted, _⟩
  simp [committedFixtureState, stagedFixtureState,
    ParameterState.commit, referenceFixtureState] at h_uncommitted

end EISKKA
