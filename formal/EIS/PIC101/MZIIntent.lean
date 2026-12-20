import Std

/-!
EIS PIC 101 — architecture-neutral passive MZI graph contract.

The connectivity relation is component-level: declared connections join
ports owned by components, and the component model supplies the internal
port-to-port behavior. This is an abstract graph contract only. It does not
prove PDK compatibility, geometric DRC, optical behavior, manufacturability,
or measured performance.
-/

namespace EIS.PIC101

inductive Direction where
  | input
  | output
  deriving DecidableEq, Repr

inductive OpticalType where
  | te
  | tm
  deriving DecidableEq, Repr

structure Component where
  id : String
  kind : String
  deriving DecidableEq, Repr

structure Port where
  id : String
  owner : String
  direction : Direction
  opticalType : OpticalType
  deriving DecidableEq, Repr

structure Connection where
  sourcePort : String
  targetPort : String
  deriving DecidableEq, Repr

structure Intent where
  components : List Component
  ports : List Port
  connections : List Connection
  inputPort : String
  outputPort : String
  inputComponent : String
  outputComponent : String
  deriving Repr

def UniqueIds (xs : List String) : Prop :=
  xs.Nodup

def componentIds (i : Intent) : List String :=
  i.components.map Component.id

def portIds (i : Intent) : List String :=
  i.ports.map Port.id

def HasComponent (i : Intent) (cid : String) : Prop :=
  cid ∈ componentIds i

def HasPort (i : Intent) (pid : String) : Prop :=
  pid ∈ portIds i

def PortOwnedByKnownComponent (i : Intent) (p : Port) : Prop :=
  HasComponent i p.owner

/-- A connection induces a directed edge between its endpoint components. -/
def ComponentEdge (i : Intent) (srcOwner dstOwner : String) : Prop :=
  ∃ c, c ∈ i.connections ∧
    ∃ src dst, src ∈ i.ports ∧ dst ∈ i.ports ∧
      c.sourcePort = src.id ∧ c.targetPort = dst.id ∧
      src.owner = srcOwner ∧ dst.owner = dstOwner

inductive ComponentReachable (i : Intent) : String → String → Prop where
  | refl (c : String) : ComponentReachable i c c
  | edge {a b : String} : ComponentEdge i a b → ComponentReachable i a b
  | trans {a b c : String} :
      ComponentReachable i a b → ComponentReachable i b c →
      ComponentReachable i a c

def BoundaryConnected (i : Intent) : Prop :=
  ComponentReachable i i.inputComponent i.outputComponent

def ConnectionWellTyped (i : Intent) (c : Connection) : Prop :=
  ∃ src dst : Port,
    src ∈ i.ports ∧ dst ∈ i.ports ∧
    src.id = c.sourcePort ∧ dst.id = c.targetPort ∧
    src.direction = Direction.output ∧
    dst.direction = Direction.input ∧
    src.opticalType = dst.opticalType ∧
    src.owner ≠ dst.owner

def AllConnectionsWellTyped (i : Intent) : Prop :=
  ∀ c, c ∈ i.connections → ConnectionWellTyped i c

def AllPortsOwned (i : Intent) : Prop :=
  ∀ p, p ∈ i.ports → PortOwnedByKnownComponent i p

def BoundaryPortsExist (i : Intent) : Prop :=
  HasPort i i.inputPort ∧ HasPort i i.outputPort

def BoundaryDirectionsValid (i : Intent) : Prop :=
  (∃ p ∈ i.ports, p.id = i.inputPort ∧ p.direction = Direction.output) ∧
  (∃ p ∈ i.ports, p.id = i.outputPort ∧ p.direction = Direction.input)

def GraphWellFormed (i : Intent) : Prop :=
  UniqueIds (componentIds i) ∧
  UniqueIds (portIds i) ∧
  AllPortsOwned i ∧
  AllConnectionsWellTyped i ∧
  BoundaryPortsExist i ∧
  BoundaryDirectionsValid i ∧
  HasComponent i i.inputComponent ∧
  HasComponent i i.outputComponent ∧
  BoundaryConnected i

/-- Abstract parameter constraint only; it does not realize physical geometry. -/
structure PathLengthRequirement where
  armA_um : Nat
  armB_um : Nat
  targetDifference_um : Nat
  deriving Repr

def PathLengthConstraint (r : PathLengthRequirement) : Prop :=
  r.armA_um + r.targetDifference_um = r.armB_um ∨
  r.armB_um + r.targetDifference_um = r.armA_um

/-- Neutral abstract two-arm MZI graph used as a connectivity regression. -/
def mziIntent : Intent where
  components := [
    ⟨"C_IN", "OPTICAL_INPUT_BOUNDARY"⟩,
    ⟨"C_SPLIT", "ABSTRACT_2X2_COUPLER"⟩,
    ⟨"C_ARM_A", "WAVEGUIDE"⟩,
    ⟨"C_ARM_B", "WAVEGUIDE"⟩,
    ⟨"C_COMBINE", "ABSTRACT_2X2_COUPLER"⟩,
    ⟨"C_OUT", "OPTICAL_OUTPUT_BOUNDARY"⟩
  ]
  ports := [
    ⟨"P_IN", "C_IN", .output, .te⟩,
    ⟨"P_S_IN", "C_SPLIT", .input, .te⟩,
    ⟨"P_S_A", "C_SPLIT", .output, .te⟩,
    ⟨"P_S_B", "C_SPLIT", .output, .te⟩,
    ⟨"P_A_IN", "C_ARM_A", .input, .te⟩,
    ⟨"P_A_OUT", "C_ARM_A", .output, .te⟩,
    ⟨"P_B_IN", "C_ARM_B", .input, .te⟩,
    ⟨"P_B_OUT", "C_ARM_B", .output, .te⟩,
    ⟨"P_C_A", "C_COMBINE", .input, .te⟩,
    ⟨"P_C_B", "C_COMBINE", .input, .te⟩,
    ⟨"P_C_OUT", "C_COMBINE", .output, .te⟩,
    ⟨"P_OUT", "C_OUT", .input, .te⟩
  ]
  connections := [
    ⟨"P_IN", "P_S_IN"⟩,
    ⟨"P_S_A", "P_A_IN"⟩,
    ⟨"P_S_B", "P_B_IN"⟩,
    ⟨"P_A_OUT", "P_C_A"⟩,
    ⟨"P_B_OUT", "P_C_B"⟩,
    ⟨"P_C_OUT", "P_OUT"⟩
  ]
  inputPort := "P_IN"
  outputPort := "P_OUT"
  inputComponent := "C_IN"
  outputComponent := "C_OUT"

theorem mzi_boundary_connected : BoundaryConnected mziIntent := by
  have e1 : ComponentEdge mziIntent "C_IN" "C_SPLIT" := by
    refine ⟨⟨"P_IN", "P_S_IN"⟩, ?_, ⟨"P_IN", "C_IN", .output, .te⟩,
      ⟨"P_S_IN", "C_SPLIT", .input, .te⟩, ?_, ?_, rfl, rfl, rfl, rfl⟩
    · simp [mziIntent]
    · simp [mziIntent]
    · simp [mziIntent]
  have e2 : ComponentEdge mziIntent "C_SPLIT" "C_ARM_A" := by
    refine ⟨⟨"P_S_A", "P_A_IN"⟩, ?_, ⟨"P_S_A", "C_SPLIT", .output, .te⟩,
      ⟨"P_A_IN", "C_ARM_A", .input, .te⟩, ?_, ?_, rfl, rfl, rfl, rfl⟩
    · simp [mziIntent]
    · simp [mziIntent]
    · simp [mziIntent]
  have e3 : ComponentEdge mziIntent "C_ARM_A" "C_COMBINE" := by
    refine ⟨⟨"P_A_OUT", "P_C_A"⟩, ?_, ⟨"P_A_OUT", "C_ARM_A", .output, .te⟩,
      ⟨"P_C_A", "C_COMBINE", .input, .te⟩, ?_, ?_, rfl, rfl, rfl, rfl⟩
    · simp [mziIntent]
    · simp [mziIntent]
    · simp [mziIntent]
  have e4 : ComponentEdge mziIntent "C_COMBINE" "C_OUT" := by
    refine ⟨⟨"P_C_OUT", "P_OUT"⟩, ?_, ⟨"P_C_OUT", "C_COMBINE", .output, .te⟩,
      ⟨"P_OUT", "C_OUT", .input, .te⟩, ?_, ?_, rfl, rfl, rfl, rfl⟩
    · simp [mziIntent]
    · simp [mziIntent]
    · simp [mziIntent]
  exact ComponentReachable.trans
    (ComponentReachable.trans
      (ComponentReachable.trans (ComponentReachable.edge e1)
        (ComponentReachable.edge e2))
      (ComponentReachable.edge e3))
    (ComponentReachable.edge e4)


/-- Complete abstract graph well-formedness of the declared MZI fixture. -/
theorem mzi_graph_well_formed : GraphWellFormed mziIntent := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, mzi_boundary_connected⟩
  · change (["C_IN", "C_SPLIT", "C_ARM_A", "C_ARM_B", "C_COMBINE", "C_OUT"] : List String).Nodup
    decide
  · change (["P_IN", "P_S_IN", "P_S_A", "P_S_B", "P_A_IN", "P_A_OUT",
      "P_B_IN", "P_B_OUT", "P_C_A", "P_C_B", "P_C_OUT", "P_OUT"] : List String).Nodup
    decide
  · intro p hp
    simp only [mziIntent, List.mem_cons, List.not_mem_nil, or_false] at hp
    rcases hp with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl
    all_goals simp [PortOwnedByKnownComponent, HasComponent, componentIds, mziIntent]
  · intro c hc
    simp only [mziIntent, List.mem_cons, List.not_mem_nil, or_false] at hc
    rcases hc with rfl | rfl | rfl | rfl | rfl | rfl
    all_goals simp [ConnectionWellTyped, mziIntent]
  · simp [BoundaryPortsExist, HasPort, portIds, mziIntent]
  · simp [BoundaryDirectionsValid, mziIntent]
  · simp [HasComponent, componentIds, mziIntent]
  · simp [HasComponent, componentIds, mziIntent]

/-- Two distinct directed splitter-to-recombiner routes through distinct arm components. -/
def TwoDistinctArmRoutes
    (i : Intent) (splitter armA armB recombiner : String) : Prop :=
  armA ≠ armB ∧
  ComponentReachable i splitter armA ∧
  ComponentReachable i armA recombiner ∧
  ComponentReachable i splitter armB ∧
  ComponentReachable i armB recombiner

/-- The declared fixture has a splitter-to-recombiner route through arm A. -/
theorem mzi_arm_a_routes : 
    ComponentReachable mziIntent "C_SPLIT" "C_ARM_A" ∧
    ComponentReachable mziIntent "C_ARM_A" "C_COMBINE" := by
  have eA1 : ComponentEdge mziIntent "C_SPLIT" "C_ARM_A" := by
    refine ⟨⟨"P_S_A", "P_A_IN"⟩, ?_, ⟨"P_S_A", "C_SPLIT", .output, .te⟩,
      ⟨"P_A_IN", "C_ARM_A", .input, .te⟩, ?_, ?_, rfl, rfl, rfl, rfl⟩
    · simp [mziIntent]
    · simp [mziIntent]
    · simp [mziIntent]
  have eA2 : ComponentEdge mziIntent "C_ARM_A" "C_COMBINE" := by
    refine ⟨⟨"P_A_OUT", "P_C_A"⟩, ?_, ⟨"P_A_OUT", "C_ARM_A", .output, .te⟩,
      ⟨"P_C_A", "C_COMBINE", .input, .te⟩, ?_, ?_, rfl, rfl, rfl, rfl⟩
    · simp [mziIntent]
    · simp [mziIntent]
    · simp [mziIntent]
  exact ⟨ComponentReachable.edge eA1, ComponentReachable.edge eA2⟩

/-- The declared fixture has a splitter-to-recombiner route through arm B. -/
theorem mzi_arm_b_routes :
    ComponentReachable mziIntent "C_SPLIT" "C_ARM_B" ∧
    ComponentReachable mziIntent "C_ARM_B" "C_COMBINE" := by
  have eB1 : ComponentEdge mziIntent "C_SPLIT" "C_ARM_B" := by
    refine ⟨⟨"P_S_B", "P_B_IN"⟩, ?_, ⟨"P_S_B", "C_SPLIT", .output, .te⟩,
      ⟨"P_B_IN", "C_ARM_B", .input, .te⟩, ?_, ?_, rfl, rfl, rfl, rfl⟩
    · simp [mziIntent]
    · simp [mziIntent]
    · simp [mziIntent]
  have eB2 : ComponentEdge mziIntent "C_ARM_B" "C_COMBINE" := by
    refine ⟨⟨"P_B_OUT", "P_C_B"⟩, ?_, ⟨"P_B_OUT", "C_ARM_B", .output, .te⟩,
      ⟨"P_C_B", "C_COMBINE", .input, .te⟩, ?_, ?_, rfl, rfl, rfl, rfl⟩
    · simp [mziIntent]
    · simp [mziIntent]
    · simp [mziIntent]
  exact ⟨ComponentReachable.edge eB1, ComponentReachable.edge eB2⟩

/-- Both arm routes are present and pass through distinct components. -/
theorem mzi_two_distinct_arm_routes :
    TwoDistinctArmRoutes mziIntent "C_SPLIT" "C_ARM_A" "C_ARM_B" "C_COMBINE" := by
  have hA := mzi_arm_a_routes
  have hB := mzi_arm_b_routes
  refine ⟨by decide, hA.1, hA.2, hB.1, hB.2⟩

/-- P2 structural acceptance predicate: graph validity plus both distinct arms. -/
def PIC101StructuralContract (i : Intent) : Prop :=
  GraphWellFormed i ∧
  TwoDistinctArmRoutes i "C_SPLIT" "C_ARM_A" "C_ARM_B" "C_COMBINE"

theorem mzi_pic101_structural_contract : PIC101StructuralContract mziIntent :=
  ⟨mzi_graph_well_formed, mzi_two_distinct_arm_routes⟩

end EIS.PIC101
