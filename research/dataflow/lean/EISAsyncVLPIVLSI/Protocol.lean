import Std

/-!
# EIS-ASYNC-VLPI-VLSI-INTERFACE-001

M0/M1 abstract protocol model, extended with exact token identity accounting.

The model defines typed A/B operand tokens with independent ID namespaces,
explicit operation identity, finite ingress queues, a single outstanding-
operation slot, matching-pair acceptance, completion, count conservation,
exact ordered identity-ledger conservation, and per-stream admitted-ID
uniqueness. This is a scheduler/protocol model, not an attention-arithmetic
model: it has no SoftMax state, transition, token, or post-operation. The
scheduler must not require an electronic SoftMax stage. The selected optical
operator's mathematical semantics are specified separately by its workload
and operator contract. This file does not prove analog timing, optical
behavior, CDC, payload semantics, or hardware refinement.
-/

namespace EISAsyncVLPIVLSI

/-- Appending a fresh identity preserves list uniqueness. -/
theorem nodup_append_singleton {α : Type} [DecidableEq α]
    {xs : List α} {x : α}
    (hxs : xs.Nodup) (hfresh : x ∉ xs) :
    (xs ++ [x]).Nodup := by
  induction xs with
  | nil =>
      simp
  | cons y ys ih =>
      simp only [List.nodup_cons] at hxs ⊢
      rcases hxs with ⟨hy, hys⟩
      constructor
      · intro hmem
        rcases List.mem_append.mp hmem with hmem | hmem
        · exact hy hmem
        · have hyx : y = x := List.mem_singleton.mp hmem
          subst x
          exact hfresh (by simp)
      · apply ih hys
        intro hx
        exact hfresh (by simp [hx])

/-- Stable identity for one logical operation at the VLPI/VLSI boundary. -/
structure OperationKey where
  workloadId : Nat
  activationId : Nat
  operationId : Nat
  configEpoch : Nat
  deriving DecidableEq, Repr

/-- A-side token. The payload is abstract and intentionally uninterpreted. -/
structure AToken where
  tokenId : Nat
  key : OperationKey
  payload : Nat
  deriving DecidableEq, Repr

/-- B-side token. A separate type prevents accidental role interchange. -/
structure BToken where
  tokenId : Nat
  key : OperationKey
  payload : Nat
  deriving DecidableEq, Repr

/-- Configured finite capacities for the two ingress queues. -/
structure ProtocolConfig where
  aCapacity : Nat
  bCapacity : Nat
  deriving DecidableEq, Repr

/-- One accepted operation retains both exact operand-token records. -/
structure InFlight where
  key : OperationKey
  aToken : AToken
  bToken : BToken
  deriving DecidableEq, Repr

/-- Abstract interface state. Lists model queue order, head first. -/
structure ProtocolState where
  config : ProtocolConfig
  aQueue : List AToken
  bQueue : List BToken
  inFlight : Option InFlight
  completed : List InFlight
  aAdmitted : Nat
  bAdmitted : Nat
  /-- Append-only history of admitted A-token identities. -/
  admittedAIds : List Nat
  /-- Append-only history of admitted B-token identities. -/
  admittedBIds : List Nat
  deriving Repr

/-- The number of accepted operations currently occupying the in-flight slot. -/
def inFlightCount (s : ProtocolState) : Nat :=
  if s.inFlight.isSome then 1 else 0

/--
A-token identities in lifecycle order: completed operations, the active
operation (if any), then queued tokens. This ordering makes every legal
transfer an exact list-preserving move rather than merely a count update.
-/
def AInventory (s : ProtocolState) : List Nat :=
  s.completed.map (fun op => op.aToken.tokenId) ++
    s.inFlight.toList.map (fun op => op.aToken.tokenId) ++
    s.aQueue.map (fun token => token.tokenId)

/-- B-token identities in the same lifecycle order as AInventory. -/
def BInventory (s : ProtocolState) : List Nat :=
  s.completed.map (fun op => op.bToken.tokenId) ++
    s.inFlight.toList.map (fun op => op.bToken.tokenId) ++
    s.bQueue.map (fun token => token.tokenId)

/-- Exact identity conservation, independently for the two operand streams. -/
def TokenIdAccounting (s : ProtocolState) : Prop :=
  AInventory s = s.admittedAIds ∧
  BInventory s = s.admittedBIds

/-- Each operand stream has its own numeric token-ID namespace. -/
def AdmittedIdsUnique (s : ProtocolState) : Prop :=
  s.admittedAIds.Nodup ∧ s.admittedBIds.Nodup

/-- Count conservation for A and B independently across the lifecycle. -/
def TokenAccounting (s : ProtocolState) : Prop :=
  s.aQueue.length + s.completed.length + inFlightCount s = s.aAdmitted ∧
  s.bQueue.length + s.completed.length + inFlightCount s = s.bAdmitted

/-- The state satisfies the configured finite queue bounds. -/
def WithinCapacity (s : ProtocolState) : Prop :=
  s.aQueue.length ≤ s.config.aCapacity ∧
  s.bQueue.length ≤ s.config.bCapacity

/-- Empty initial state for a selected queue-capacity configuration. -/
def initialState (config : ProtocolConfig) : ProtocolState :=
  { config := config, aQueue := [], bQueue := [], inFlight := none,
    completed := [], aAdmitted := 0, bAdmitted := 0,
    admittedAIds := [], admittedBIds := [] }

/-- The initial state respects every natural-number queue capacity. -/
theorem initial_state_within_capacity (config : ProtocolConfig) :
    WithinCapacity (initialState config) := by
  simp [WithinCapacity, initialState]

/-- The empty initial state satisfies both operand accounting equations. -/
theorem initial_state_token_accounting (config : ProtocolConfig) :
    TokenAccounting (initialState config) := by
  simp [TokenAccounting, inFlightCount, initialState]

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
          inFlight := some ⟨a.key, a, b⟩ }

/--
Completion is isolated as its own transition relation so completion-specific
identity claims cannot accidentally quantify over enqueue or acceptance.
-/
inductive Completion : ProtocolState → ProtocolState → Prop where
  | mk
      {s : ProtocolState}
      (op : InFlight)
      (active : s.inFlight = some op) :
      Completion s
        { s with inFlight := none, completed := s.completed ++ [op] }

/--
Legal protocol transitions. Enqueue is permitted only when the corresponding
finite queue has room. Pair acceptance consumes exactly the matching heads.
Completion retires the retained pair into the completed-operation ledger.
-/
inductive Step : ProtocolState → ProtocolState → Prop where
  | enqueueA
      {s : ProtocolState}
      (a : AToken)
      (room : s.aQueue.length < s.config.aCapacity)
      (fresh : a.tokenId ∉ s.admittedAIds) :
      Step s { s with aQueue := s.aQueue ++ [a], aAdmitted := s.aAdmitted + 1, admittedAIds := s.admittedAIds ++ [a.tokenId] }
  | enqueueB
      {s : ProtocolState}
      (b : BToken)
      (room : s.bQueue.length < s.config.bCapacity)
      (fresh : b.tokenId ∉ s.admittedBIds) :
      Step s { s with bQueue := s.bQueue ++ [b], bAdmitted := s.bAdmitted + 1, admittedBIds := s.admittedBIds ++ [b.tokenId] }
  | acceptPair
      {s s' : ProtocolState}
      (accepted : PairAcceptance s s') :
      Step s s'
  | complete
      {s s' : ProtocolState}
      (completed : Completion s s') :
      Step s s'

/--
Pair-identity theorem: every pair-acceptance transition consumes matching
A/B heads, retains those exact records, and assigns their common key in-flight.
-/
theorem accepted_pair_identity
    {s s' : ProtocolState}
    (hAccept : PairAcceptance s s') :
    ∃ (a : AToken) (aTail : List AToken)
      (b : BToken) (bTail : List BToken),
      s.aQueue = a :: aTail ∧
      s.bQueue = b :: bTail ∧
      a.key = b.key ∧
      s'.inFlight = some ⟨a.key, a, b⟩ := by
  cases hAccept with
  | mk idle aHead bHead matching =>
      exact ⟨_, _, _, _, aHead, bHead, matching, rfl⟩

/-- The in-flight record preserves both operands and their full operation key. -/
theorem accepted_pair_retains_exact_tokens
    {s s' : ProtocolState}
    (hAccept : PairAcceptance s s') :
    ∃ (a : AToken) (aTail : List AToken)
      (b : BToken) (bTail : List BToken),
      s.aQueue = a :: aTail ∧
      s.bQueue = b :: bTail ∧
      s'.inFlight = some ⟨a.key, a, b⟩ ∧
      a.key = b.key := by
  cases hAccept with
  | mk idle aHead bHead matching =>
      exact ⟨_, _, _, _, aHead, bHead, rfl, matching⟩

/-- Accepted A/B operands necessarily belong to the same configuration epoch. -/
theorem accepted_pair_epoch_matches
    {s s' : ProtocolState}
    (hAccept : PairAcceptance s s') :
    ∃ (a : AToken) (aTail : List AToken)
      (b : BToken) (bTail : List BToken),
      s.aQueue = a :: aTail ∧
      s.bQueue = b :: bTail ∧
      a.key.configEpoch = b.key.configEpoch ∧
      s'.inFlight = some ⟨a.key, a, b⟩ := by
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

/-- Every legal transition preserves both finite queue-capacity bounds. -/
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
  | complete completed =>
      cases completed with
      | mk op active =>
          exact hCapacity

/--
Each transition preserves count-level token accounting:
queued A + completed pairs + in-flight pair = admitted A, and likewise B.
-/
theorem step_preserves_token_accounting
    {s s' : ProtocolState}
    (hAccounting : TokenAccounting s)
    (hStep : Step s s') :
    TokenAccounting s' := by
  cases hStep with
  | enqueueA a room =>
      rcases hAccounting with ⟨ha, hb⟩
      constructor <;> simp [TokenAccounting, inFlightCount] at *
      · omega
      · omega
  | enqueueB b room =>
      rcases hAccounting with ⟨ha, hb⟩
      constructor <;> simp [TokenAccounting, inFlightCount] at *
      · omega
      · omega
  | acceptPair accepted =>
      cases accepted with
      | mk idle aHead bHead matching =>
          rcases hAccounting with ⟨ha, hb⟩
          constructor
          · simp [TokenAccounting, inFlightCount, idle, aHead] at *
            omega
          · simp [TokenAccounting, inFlightCount, idle, bHead] at *
            omega
  | complete completed =>
      cases completed with
      | mk op active =>
          rcases hAccounting with ⟨ha, hb⟩
          constructor
          · simp [TokenAccounting, inFlightCount, active] at *
            omega
          · simp [TokenAccounting, inFlightCount, active] at *
            omega


/--
Completion is a lossless record transfer at the abstract state level:
the exact in-flight operation, including both operand-token IDs and payloads,
is appended to the completed ledger, and the active slot is cleared.
-/
theorem completion_preserves_exact_token_records
    {s s' : ProtocolState}
    (hComplete : Completion s s') :
    ∃ op : InFlight,
      s.inFlight = some op ∧
      s'.inFlight = none ∧
      s'.completed = s.completed ++ [op] := by
  cases hComplete with
  | mk op active =>
      exact ⟨op, active, rfl, rfl⟩


/--
Every transition preserves the complete ordered identity ledger. Enqueue
extends both the live inventory and admission history; acceptance moves the
same head identity into the in-flight slot; completion moves that identity
into the completed ledger. No transition creates or discards an identity.
-/
theorem step_preserves_token_id_accounting
    {s s' : ProtocolState}
    (hIds : TokenIdAccounting s)
    (hStep : Step s s') :
    TokenIdAccounting s' := by
  cases hStep with
  | enqueueA a room fresh =>
      rcases hIds with ⟨ha, hb⟩
      constructor
      · simpa [AInventory, List.append_assoc] using
          congrArg (fun xs : List Nat => xs ++ [a.tokenId]) ha
      · simpa [BInventory] using hb
  | enqueueB b room fresh =>
      rcases hIds with ⟨ha, hb⟩
      constructor
      · simpa [AInventory] using ha
      · simpa [BInventory, List.append_assoc] using
          congrArg (fun xs : List Nat => xs ++ [b.tokenId]) hb
  | acceptPair accepted =>
      cases accepted with
      | mk idle aHead bHead matching =>
          rcases hIds with ⟨ha, hb⟩
          constructor
          · simpa [AInventory, idle, aHead] using ha
          · simpa [BInventory, idle, bHead] using hb
  | complete completed =>
      cases completed with
      | mk op active =>
          rcases hIds with ⟨ha, hb⟩
          constructor
          · simpa [AInventory, active] using ha
          · simpa [BInventory, active] using hb

/-- Every finitely reachable state satisfies both capacity and accounting. -/
inductive Reachable (config : ProtocolConfig) : ProtocolState → Prop where
  | initial : Reachable config (initialState config)
  | step {s s' : ProtocolState}
      (hReach : Reachable config s)
      (hStep : Step s s') :
      Reachable config s'

/-- Admission freshness preserves uniqueness of both ID ledgers. -/
theorem step_preserves_admitted_id_uniqueness
    {s s' : ProtocolState}
    (hUnique : AdmittedIdsUnique s)
    (hStep : Step s s') :
    AdmittedIdsUnique s' := by
  cases hStep with
  | enqueueA a room fresh =>
      rcases hUnique with ⟨ha, hb⟩
      exact ⟨nodup_append_singleton ha fresh, hb⟩
  | enqueueB b room fresh =>
      rcases hUnique with ⟨ha, hb⟩
      exact ⟨ha, nodup_append_singleton hb fresh⟩
  | acceptPair accepted =>
      cases accepted with
      | mk idle aHead bHead matching =>
          exact hUnique
  | complete completed =>
      cases completed with
      | mk op active =>
          exact hUnique

/-- Every reachable state has unique admitted IDs within each stream. -/
theorem reachable_states_preserve_admitted_id_uniqueness
    {config : ProtocolConfig}
    {s : ProtocolState}
    (hReach : Reachable config s) :
    AdmittedIdsUnique s := by
  induction hReach with
  | initial =>
      simp [AdmittedIdsUnique, initialState]
  | step hReach hStep ih =>
      exact step_preserves_admitted_id_uniqueness ih hStep

/-- Every finitely reachable state preserves every admitted A/B token ID. -/
theorem reachable_states_preserve_token_id_accounting
    {config : ProtocolConfig}
    {s : ProtocolState}
    (hReach : Reachable config s) :
    TokenIdAccounting s := by
  induction hReach with
  | initial =>
      simp [TokenIdAccounting, AInventory, BInventory, initialState]
  | step hReach hStep ih =>
      exact step_preserves_token_id_accounting ih hStep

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

theorem reachable_states_preserve_token_accounting
    {config : ProtocolConfig}
    {s : ProtocolState}
    (hReach : Reachable config s) :
    TokenAccounting s := by
  induction hReach with
  | initial =>
      exact initial_state_token_accounting config
  | step hReach hStep ih =>
      exact step_preserves_token_accounting ih hStep

end EISAsyncVLPIVLSI
