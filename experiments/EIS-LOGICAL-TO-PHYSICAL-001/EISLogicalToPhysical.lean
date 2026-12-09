import Lean

namespace EIS.LogicalToPhysical

inductive PortKind where
  | optical
  | electrical
  deriving DecidableEq, Repr

inductive Direction where
  | input
  | output
  deriving DecidableEq, Repr

structure Port where
  kind : PortKind
  direction : Direction
  deriving DecidableEq, Repr

/-- A directed connection must preserve signal kind and run output-to-input. -/
def Compatible (source target : Port) : Prop :=
  source.kind = target.kind ∧
  source.direction = .output ∧
  target.direction = .input

structure Endpoint where
  instanceName : String
  portName : String
  port : Port
  deriving Repr

structure Connection where
  source : Endpoint
  target : Endpoint
  typed : Compatible source.port target.port

def endpoint (instanceName portName : String) (kind : PortKind)
    (direction : Direction) : Endpoint :=
  { instanceName := instanceName
    portName := portName
    port := { kind := kind, direction := direction } }

def connect (source target : Endpoint)
    (h : Compatible source.port target.port) : Connection :=
  { source := source, target := target, typed := h }

def opticalOut (instanceName portName : String) : Endpoint :=
  endpoint instanceName portName .optical .output

def opticalIn (instanceName portName : String) : Endpoint :=
  endpoint instanceName portName .optical .input

/--
Eight directed optical edges for the minimal MZI topology:
external input → splitter → two arms (one through a phase shifter)
→ combiner → two declared external outputs.
This is an EIS experiment fixture, not a Tian physical port map.
-/
def mziConnections : List Connection :=
  [ connect (opticalOut "$top" "optical_in") (opticalIn "splitter" "optical_in") (by decide)
  , connect (opticalOut "splitter" "arm_1") (opticalIn "upper_arm" "in") (by decide)
  , connect (opticalOut "upper_arm" "out") (opticalIn "combiner" "arm_1") (by decide)
  , connect (opticalOut "splitter" "arm_2") (opticalIn "lower_arm" "in") (by decide)
  , connect (opticalOut "lower_arm" "out") (opticalIn "phase_shifter" "in") (by decide)
  , connect (opticalOut "phase_shifter" "out") (opticalIn "combiner" "arm_2") (by decide)
  , connect (opticalOut "combiner" "output_1") (opticalIn "$top" "optical_out") (by decide)
  , connect (opticalOut "combiner" "output_2") (opticalIn "$top" "optical_aux") (by decide)
  ]

theorem every_mzi_edge_is_typed (connection : Connection)
    (membership : connection ∈ mziConnections) :
    Compatible connection.source.port connection.target.port := by
  exact connection.typed

theorem mzi_has_eight_connections : mziConnections.length = 8 := by
  rfl

theorem mzi_edges_are_optical :
    ∀ connection ∈ mziConnections,
      connection.source.port.kind = .optical ∧
      connection.target.port.kind = .optical := by
  intro connection membership
  have h := connection.typed
  exact ⟨by
    cases h with
    | intro kinds _ =>
      simp [kinds]
  , by
    cases h with
    | intro kinds _ =>
      simp [kinds]
  ⟩

end EIS.LogicalToPhysical
