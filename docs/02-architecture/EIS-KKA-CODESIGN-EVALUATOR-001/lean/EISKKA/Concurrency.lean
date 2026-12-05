import EISKKA.Versions

namespace EISKKA

/-- Events in the abstract parameter-version protocol. The model treats a
    schedule as one observed interleaving of otherwise concurrent operations. -/
inductive LifecycleEvent where
  | commit (eventId versionId : String) (timeNs : Nat)
  | read (eventId versionId : String) (timeNs : Nat)
  deriving DecidableEq, Repr

namespace LifecycleEvent

def eventId : LifecycleEvent → String
  | .commit id _ _ => id
  | .read id _ _ => id

def versionId : LifecycleEvent → String
  | .commit _ version _ => version
  | .read _ version _ => version

def timeNs : LifecycleEvent → Nat
  | .commit _ _ time => time
  | .read _ _ time => time

def isCommit : LifecycleEvent → Bool
  | .commit _ _ _ => true
  | .read _ _ _ => false

def isRead : LifecycleEvent → Bool
  | .commit _ _ _ => false
  | .read _ _ _ => true

end LifecycleEvent

/-- Event identifiers are unique within one observed schedule. -/
def EventIdsUnique (events : List LifecycleEvent) : Prop :=
  events.map LifecycleEvent.eventId |>.Nodup

/-- One event occurs before another in the observed interleaving. -/
def OccursBefore
    (events : List LifecycleEvent)
    (first second : LifecycleEvent) : Prop :=
  ∃ pre middle suffix,
    events = pre ++ [first] ++ middle ++ [second] ++ suffix

/-- A read has a prior commit for the same immutable parameter version,
    both earlier in the observed event order and no later in logical time. -/
def HasPriorCommit
    (events : List LifecycleEvent)
    (readEvent : LifecycleEvent) : Prop :=
  ∃ commitEvent,
    commitEvent ∈ events ∧
    commitEvent.isCommit = true ∧
    commitEvent.versionId = readEvent.versionId ∧
    commitEvent.timeNs ≤ readEvent.timeNs ∧
    OccursBefore events commitEvent readEvent

/-- A legal concurrent interleaving has unique event IDs and every read
    observes a matching commit earlier in the interleaving. -/
def ConcurrentScheduleLegal (events : List LifecycleEvent) : Prop :=
  EventIdsUnique events ∧
  ∀ event, event ∈ events → event.isRead = true →
    HasPriorCommit events event

/-- Core concurrency invariant: a legal schedule never reads a version
    before a matching commit event has occurred. -/
theorem concurrent_read_has_prior_commit
    (events : List LifecycleEvent)
    (hlegal : ConcurrentScheduleLegal events)
    (readEvent : LifecycleEvent)
    (hmem : readEvent ∈ events)
    (hisRead : readEvent.isRead = true) :
    HasPriorCommit events readEvent :=
  hlegal.2 readEvent hmem hisRead

/-- Synthetic event sequence for two immutable versions. The sequence is one
    possible interleaving; it is not a hardware timing measurement. -/
def fixtureCommitV1 : LifecycleEvent :=
  .commit "KKA-COMMIT-0001" "KKA-REF-STATE-0001" 10

def fixtureReadV1 : LifecycleEvent :=
  .read "KKA-READ-0001" "KKA-REF-STATE-0001" 25

def fixtureCommitV2 : LifecycleEvent :=
  .commit "KKA-COMMIT-0002" "KKA-REF-STATE-0002" 30

def fixtureReadV2 : LifecycleEvent :=
  .read "KKA-READ-0002" "KKA-REF-STATE-0002" 45

def concurrentFixtureEvents : List LifecycleEvent :=
  [fixtureCommitV1, fixtureReadV1, fixtureCommitV2, fixtureReadV2]

/-- The fixture uses distinct operation/event identifiers. -/
theorem concurrent_fixture_event_ids_unique :
    EventIdsUnique concurrentFixtureEvents := by
  simp [EventIdsUnique, concurrentFixtureEvents, fixtureCommitV1,
    fixtureReadV1, fixtureCommitV2, fixtureReadV2, LifecycleEvent.eventId]

/-- The fixture's first read follows the commit of version 0001. -/
theorem fixture_read_v1_has_prior_commit :
    HasPriorCommit concurrentFixtureEvents fixtureReadV1 := by
  refine ⟨fixtureCommitV1, ?_, rfl, rfl, ?_, ?_⟩
  · simp [concurrentFixtureEvents]
  · decide
  · exact ⟨[], [], [fixtureCommitV2, fixtureReadV2], rfl⟩

/-- The fixture's second read follows the commit of version 0002. -/
theorem fixture_read_v2_has_prior_commit :
    HasPriorCommit concurrentFixtureEvents fixtureReadV2 := by
  refine ⟨fixtureCommitV2, ?_, rfl, rfl, ?_, ?_⟩
  · simp [concurrentFixtureEvents]
  · decide
  · exact ⟨[fixtureCommitV1, fixtureReadV1], [], [], rfl⟩

/-- Lean test: the two-version event fixture satisfies the concurrency
    ordering invariant. -/
theorem concurrent_fixture_schedule_legal :
    ConcurrentScheduleLegal concurrentFixtureEvents := by
  constructor
  · exact concurrent_fixture_event_ids_unique
  · intro event hmem hisRead
    cases event with
    | commit id version time =>
        simp [LifecycleEvent.isRead] at hisRead
    | read id version time =>
        simp only [concurrentFixtureEvents, List.mem_cons, List.not_mem_nil,
          or_false] at hmem
        rcases hmem with h1 | h2 | h3 | h4
        · cases h1
        · cases h2
          exact fixture_read_v1_has_prior_commit
        · cases h3
        · cases h4
          exact fixture_read_v2_has_prior_commit

end EISKKA
