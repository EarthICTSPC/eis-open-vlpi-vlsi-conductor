import Std

/-!
# EIS-ASYNC-VLPI-VLSI-INTERFACE-001

M0/M1 abstract protocol model.

The model defines typed A/B operand tokens, explicit operation identity,
finite ingress queues, a single outstanding-operation slot, capacity-guarded
enqueue transitions, and matching-pair acceptance.

No optical payload semantics, physical timing, CDC, or hardware refinement
is modeled here.
-/

namespace EISAsyncVLPIVLSI

/-- Stable identity for one logical operation at the VLPI/VLSI boundary. -/
structure OperationKey where
  workloadId : Nat
  activationId : Nat
  operationId : Nat
  configEpoch : Nat
  deriving DecidableEq, Repr

/-- A-side token. The payload is abstract and intentionally uninterpreted. -/
structure AToken where
  key : OperationKey
  payload : Nat
  deriving DecidableEq, Repr

/-- B-side token. A separate type prevents accidental role interchange. -/
structure BToken where
  key : OperationKey
  payload : Nat
  deriving DecidableEq, Repr

/-- Configured finite capacities for the two ingress queues. -/
structure ProtocolConfig where
  aCapacity : Nat
  bCapacity : Nat
  deriving DecidableEq, Repr

/-- One accepted operation, retaining the identity shared by A and B. -/
structure InFlight where
  key : OperationKey
  deriving DecidableEq, Repr

/-- Abstract interface state. Lists model queue order, head first. -/
structure ProtocolState where
  config : ProtocolConfig
  aQueue : List AToken
  bQueue : List BToken
  inFlight : Option InFlight
  deriving Repr

/-- The state satisfies the configured finite queue bounds. -/
def WithinCapacity (s : ProtocolState) : Prop :=
  s.aQueue.length ≤ s.config.aCapacity ∧
  s.bQueue.length ≤ s.config.bCapacity

/-- Empty initial state for a selected queue-capacity configuration. -/
def initialState (config : ProtocolConfig) : ProtocolState :=
  { config := config, aQueue := [], bQueue := [], inFlight := none }

/-- The initial state respects every natural-number queue capacity. -/
theorem initial_state_within_capacity (config : ProtocolConfig) :
    WithinCapacity (initialState config) := by
  simp [WithinCapacity, initialState]

/--
The pair-acceptance relation is kept separate from ordinary queue movement so
its identity theorem cannot accidentally quantify over enqueue transitions.
-/
inductive PairAcceptance : ProtocolState → ProtocolState → Prop where
  | mk
      {s : ProtocolState}
      {a : AToken}
      {aTail : List AToken}
      {b : BToken}
      {bTail : List BToken}
      (idle : s.inFlight = none)
      (aHead : s.aQueue = a :: aTail)
      (bHead : s.bQueue = b :: bTail)
      (matching : a.key = b.key) :
      PairAcceptance s
        { s with
          aQueue := aTail
          bQueue := bTail
          inFlight := some ⟨a.key⟩ }

/--
Legal protocol transitions. Enqueue is permitted only when the corresponding
finite queue has room. Pair acceptance consumes exactly the matching heads.
-/
inductive Step : ProtocolState → ProtocolState → Prop where
  | enqueueA
      {s : ProtocolState}
      (a : AToken)
      (room : s.aQueue.length < s.config.aCapacity) :
      Step s { s with aQueue := s.aQueue ++ [a] }
  | enqueueB
      {s : ProtocolState}
      (b : BToken)
      (room : s.bQueue.length < s.config.bCapacity) :
      Step s { s with bQueue := s.bQueue ++ [b] }
  | acceptPair
      {s s' : ProtocolState}
      (accepted : PairAcceptance s s') :
      Step s s'

/--
Pair-identity theorem: every pair-acceptance transition consumes matching
A/B heads and assigns their common key to the in-flight operation.
-/
theorem accepted_pair_identity
    {s s' : ProtocolState}
    (hAccept : PairAcceptance s s') :
    ∃ (a : AToken) (aTail : List AToken)
      (b : BToken) (bTail : List BToken),
      s.aQueue = a :: aTail ∧
      s.bQueue = b :: bTail ∧
      a.key = b.key ∧
      s'.inFlight = some ⟨a.key⟩ := by
  cases hAccept with
  | mk idle aHead bHead matching =>
      exact ⟨_, _, _, _, aHead, bHead, matching, rfl⟩

/-- Accepted A/B operands necessarily belong to the same configuration epoch. -/
theorem accepted_pair_epoch_matches
    {s s' : ProtocolState}
    (hAccept : PairAcceptance s s') :
    ∃ (a : AToken) (aTail : List AToken)
      (b : BToken) (bTail : List BToken),
      s.aQueue = a :: aTail ∧
      s.bQueue = b :: bTail ∧
      a.key.configEpoch = b.key.configEpoch ∧
      s'.inFlight = some ⟨a.key⟩ := by
  cases hAccept with
  | mk idle aHead bHead matching =>
      exact ⟨_, _, _, _, aHead, bHead,
        congrArg OperationKey.configEpoch matching, rfl⟩

/--
No-underflow obligation: pair acceptance is impossible unless both ingress
queues contain a head token. The transition consumes exactly one from each.
-/
theorem pair_acceptance_requires_nonempty_queues
    {s s' : ProtocolState}
    (hAccept : PairAcceptance s s') :
    s.aQueue ≠ [] ∧ s.bQueue ≠ [] := by
  cases hAccept with
  | mk idle aHead bHead matching =>
      constructor
      · rw [aHead]
        simp
      · rw [bHead]
        simp

/--
Every legal transition preserves both finite queue-capacity bounds.
This is the inductive no-overflow invariant for the M1 transition system.
-/
theorem step_preserves_capacity
    {s s' : ProtocolState}
    (hCapacity : WithinCapacity s)
    (hStep : Step s s') :
    WithinCapacity s' := by
  cases hStep with
  | enqueueA a room =>
      rcases hCapacity with ⟨ha, hb⟩
      constructor
      · simpa using Nat.succ_le_of_lt room
      · exact hb
  | enqueueB b room =>
      rcases hCapacity with ⟨ha, hb⟩
      constructor
      · exact ha
      · simpa using Nat.succ_le_of_lt room
  | acceptPair accepted =>
      cases accepted with
      | mk idle aHead bHead matching =>
          rcases hCapacity with ⟨ha, hb⟩
          constructor
          · rw [aHead] at ha
            exact Nat.le_trans (Nat.le_succ _) ha
          · rw [bHead] at hb
            exact Nat.le_trans (Nat.le_succ _) hb

/-- Every state reachable by finitely many legal steps remains within capacity. -/
inductive Reachable (config : ProtocolConfig) : ProtocolState → Prop where
  | initial : Reachable config (initialState config)
  | step {s s' : ProtocolState}
      (hReach : Reachable config s)
      (hStep : Step s s') :
      Reachable config s'

theorem reachable_states_within_capacity
    {config : ProtocolConfig}
    {s : ProtocolState}
    (hReach : Reachable config s) :
    WithinCapacity s := by
  induction hReach with
  | initial =>
      exact initial_state_within_capacity config
  | step hReach hStep ih =>
      exact step_preserves_capacity ih hStep

end EISAsyncVLPIVLSI
