import Lean
import EISLogicalToPhysical

open Lean
open EIS.LogicalToPhysical

private def kindName : PortKind → String
  | .optical => "optical"
  | .electrical => "electrical"

private def directionName : Direction → String
  | .input => "input"
  | .output => "output"

private def endpointJson (e : Endpoint) : Json :=
  Json.mkObj
    [ ("instance", Json.str e.instanceName)
    , ("port", Json.str e.portName)
    , ("kind", Json.str (kindName e.port.kind))
    , ("direction", Json.str (directionName e.port.direction))
    ]

private def connectionJson (c : Connection) : Json :=
  Json.mkObj
    [ ("source", endpointJson c.source)
    , ("target", endpointJson c.target)
    ]

def mziGraphJson : Json :=
  Json.mkObj
    [ ("schema_version", Json.str "eis.lean-logical-graph.v0.1")
    , ("graph_id", Json.str "EIS-DECOMPOSED-MZI-CONNECTIVITY-001")
    , ("edge_count", toJson mziConnections.length)
    , ("edges", Json.arr (mziConnections.toArray.map connectionJson))
    , ("evidence_class", Json.str "FORMALLY_PROVED_AND_MACHINE_EXPORTED")
    , ("claim_boundary", Json.str "Exports the eight typed Lean-declared connections. This is not a proof of optical device function or foundry qualification.")
    ]

def main : IO Unit := do
  IO.println mziGraphJson.compress
