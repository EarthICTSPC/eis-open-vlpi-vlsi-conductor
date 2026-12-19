import Std

/-!
EIS PIC 101 — architecture-neutral passive MZI graph contract.
This file specifies abstract graph well-formedness only.
It does not prove PDK compatibility, geometric DRC, optical behavior,
fabricability, or measured performance.
-/

namespace EIS.PIC101

inductive Direction where
  | in
  | out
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

def ConnectionWellTyped (i : Intent) (c : Connection) : Prop :=
  ∃ src dst : Port,
    src ∈ i.ports ∧ dst ∈ i.ports ∧
    src.id = c.sourcePort ∧ dst.id = c.targetPort ∧
    src.direction = Direction.out ∧
    dst.direction = Direction.in ∧
    src.opticalType = dst.opticalType

def AllConnectionsWellTyped (i : Intent) : Prop :=
  ∀ c, c ∈ i.connections → ConnectionWellTyped i c

def AllPortsOwned (i : Intent) : Prop :=
  ∀ p, p ∈ i.ports → PortOwnedByKnownComponent i p

def BoundaryPortsExist (i : Intent) : Prop :=
  HasPort i i.inputPort ∧ HasPort i i.outputPort

def GraphWellFormed (i : Intent) : Prop :=
  UniqueIds (componentIds i) ∧
  UniqueIds (portIds i) ∧
  AllPortsOwned i ∧
  AllConnectionsWellTyped i ∧
  BoundaryPortsExist i

/-- A deliberately abstract path-length requirement; no geometric realization implied. -/
structure PathLengthRequirement where
  armA_um : Nat
  armB_um : Nat
  targetDifference_um : Nat
  deriving Repr

def PathLengthConstraint (r : PathLengthRequirement) : Prop :=
  r.armA_um + r.targetDifference_um = r.armB_um ∨
  r.armB_um + r.targetDifference_um = r.armA_um

theorem pathLengthConstraint_symmetric (r : PathLengthRequirement) :
    PathLengthConstraint r ↔
      (r.armA_um + r.targetDifference_um = r.armB_um ∨
       r.armB_um + r.targetDifference_um = r.armA_um) := by
  rfl

end EIS.PIC101
