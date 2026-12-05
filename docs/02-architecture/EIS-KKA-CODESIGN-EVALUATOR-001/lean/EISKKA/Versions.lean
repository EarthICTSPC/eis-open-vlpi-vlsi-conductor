import EISKKA.Parameters

namespace EISKKA

/-- Exactly one element satisfies a predicate: existence plus uniqueness. -/
def ExactlyOne {α : Type} (p : α → Prop) : Prop :=
  ∃ x, p x ∧ ∀ y, p y → y = x

/-- A collection of parameter-state records with at most one record for each
    immutable version identity. A later parameter update receives a new ID;
    it does not mutate the record associated with an earlier ID. -/
def VersionIdsUnique (states : List ParameterState) : Prop :=
  ∀ s₁ s₂, s₁ ∈ states → s₂ ∈ states →
    s₁.versionId = s₂.versionId → s₁ = s₂

/-- A read resolves to a state only when the state is in the version
    collection, has the requested identity, and is readable at the read time. -/
def ResolvesRead
    (states : List ParameterState) (op : Operation)
    (s : ParameterState) : Prop :=
  s ∈ states ∧
  s.versionId = op.parameterVersionId ∧
  s.ReadableAt op.timeNs

/-- Under unique version identities, a read cannot resolve to two
    different state records. -/
theorem read_resolution_unique
    (states : List ParameterState) (op : Operation)
    (hunique : VersionIdsUnique states)
    (s₁ s₂ : ParameterState)
    (h₁ : ResolvesRead states op s₁)
    (h₂ : ResolvesRead states op s₂) :
    s₁ = s₂ := by
  apply hunique s₁ s₂ h₁.1 h₂.1
  exact h₁.2.1.trans h₂.2.1.symm

/-- If a readable matching version exists, unique identities make it the
    exactly-one resolution of the read. -/
theorem read_resolves_exactly_one
    (states : List ParameterState) (op : Operation)
    (hunique : VersionIdsUnique states)
    (hexists : ∃ s, ResolvesRead states op s) :
    ExactlyOne (ResolvesRead states op) := by
  obtain ⟨s, hs⟩ := hexists
  refine ⟨s, hs, ?_⟩
  intro t ht
  exact (read_resolution_unique states op hunique s t hs ht).symm

/-- Synthetic second version used to exercise version identity uniqueness.
    This is a logical fixture, not a physical device measurement or a claim
    about a hardware update protocol. -/
def referenceFixtureStateV2 : ParameterState :=
  { referenceFixtureState with
    versionId := "KKA-REF-STATE-0002"
    commitTimeNs := 30
    settlingCompleteTimeNs := 40
    validFromNs := 40
    validUntilNs := 120 }

def referenceFixtureVersions : List ParameterState :=
  [referenceFixtureState, referenceFixtureStateV2]

def referenceFixtureRead : Operation :=
  { operationId := "KKA-REF-READ-0001"
    parameterVersionId := referenceFixtureState.versionId
    timeNs := 25 }

/-- Lean test: the two fixture records have distinct immutable identities. -/
theorem reference_fixture_versions_unique :
    VersionIdsUnique referenceFixtureVersions := by
  intro s₁ s₂ h₁ h₂ hid
  simp [referenceFixtureVersions] at h₁ h₂
  rcases h₁ with h₁ | h₁
  · rcases h₂ with h₂ | h₂
    · subst s₁
      subst s₂
      rfl
    · subst s₁
      subst s₂
      simp [referenceFixtureState, referenceFixtureStateV2] at hid
  · rcases h₂ with h₂ | h₂
    · subst s₁
      subst s₂
      simp [referenceFixtureState, referenceFixtureStateV2] at hid
    · subst s₁
      subst s₂
      rfl

/-- Lean test: the read of version 0001 at t=25 resolves to exactly one
    committed, settled, calibrated, in-window version. -/
theorem reference_fixture_read_resolves_exactly_one :
    ExactlyOne (ResolvesRead referenceFixtureVersions referenceFixtureRead) := by
  apply read_resolves_exactly_one
  · exact reference_fixture_versions_unique
  · refine ⟨referenceFixtureState, ?_⟩
    refine ⟨by simp [referenceFixtureVersions], ?_, ?_⟩
    · rfl
    · exact reference_fixture_state_readable

end EISKKA
