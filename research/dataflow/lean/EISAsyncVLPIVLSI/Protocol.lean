import Std

/-!
# EIS-ASYNC-VLPI-VLSI-INTERFACE-001

M0 abstract protocol model.

This module defines typed A/B operand tokens, explicit operation identity,
finite queue state with configured capacities, a single outstanding-operation
slot, and the first legal transition: accepting a matching A/B head pair.

No optical payload semantics, physical timing, CDC, or hardware refinement
is modeled here. Queue capacity is represented in the state; enqueue and
capacity-preservation transitions are deliberately deferred to the next
proof increment.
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

/--
The first protocol transition: consume exactly the two queue heads, provided
their full operation keys agree and the single outstanding slot is idle.
No arrival-order pairing is permitted when keys differ.
-/
inductive Step : ProtocolState → ProtocolState → Prop where
  | acceptPair
      {s : ProtocolState}
      {a : AToken}
      {aTail : List AToken}
      {b : BToken}
      {bTail : List BToken}
      (idle : s.inFlight = none)
      (aHead : s.aQueue = a :: aTail)
      (bHead : s.bQueue = b :: bTail)
      (matching : a.key = b.key) :
      Step s
        { s with
          aQueue := aTail
          bQueue := bTail
          inFlight := some ⟨a.key⟩ }

/--
Pair-identity theorem: every legal transition in this M0 model is an accepted
pair; the exact A and B heads have equal keys, and the resulting in-flight
operation carries that same key.
-/
theorem accepted_pair_identity
    {s s' : ProtocolState}
    (hStep : Step s s') :
    ∃ (a : AToken) (aTail : List AToken)
      (b : BToken) (bTail : List BToken),
      s.aQueue = a :: aTail ∧
      s.bQueue = b :: bTail ∧
      a.key = b.key ∧
      s'.inFlight = some ⟨a.key⟩ := by
  cases hStep with
  | acceptPair idle aHead bHead matching =>
      exact ⟨_, _, _, _, aHead, bHead, matching, rfl⟩

/-- A useful corollary exposing the accepted key without payload assumptions. -/
theorem accepted_pair_epoch_matches
    {s s' : ProtocolState}
    (hStep : Step s s') :
    ∃ (a : AToken) (aTail : List AToken)
      (b : BToken) (bTail : List BToken),
      s.aQueue = a :: aTail ∧
      s.bQueue = b :: bTail ∧
      a.key.configEpoch = b.key.configEpoch ∧
      s'.inFlight = some ⟨a.key⟩ := by
  obtain ⟨a, aTail, b, bTail, ha, hb, hkeys, hout⟩ :=
    accepted_pair_identity hStep
  exact ⟨a, aTail, b, bTail, ha, hb,
    congrArg OperationKey.configEpoch hkeys, hout⟩

end EISAsyncVLPIVLSI
