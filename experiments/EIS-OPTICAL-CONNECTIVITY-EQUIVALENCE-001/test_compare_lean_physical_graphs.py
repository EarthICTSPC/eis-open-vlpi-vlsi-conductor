#!/usr/bin/env python3
"""Adversarial tests for Lean-to-physical graph identity comparison."""
import copy, json, unittest
from pathlib import Path
from compare_lean_physical_graphs import compare

ROOT=Path(__file__).resolve().parent
class GraphComparisonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mapping=json.loads((ROOT/"physical_endpoint_mapping.json").read_text())
        cls.ports=json.loads((ROOT/"component_port_manifest.json").read_text())
        cls.lean={"schema_version":"eis.lean-logical-graph.v0.1","edge_count":8,"edges":[]}
        for edge in cls.mapping["expected_edges"]:
            def endpoint(value,direction):
                inst,port=value.rsplit(".",1)
                return {"instance":inst,"port":port,"kind":"optical","direction":direction}
            cls.lean["edges"].append({"source":endpoint(edge["from"],"output"),"target":endpoint(edge["to"],"input")})
    def test_exact_graph_matches(self):
        r=compare(self.lean,self.mapping,self.ports)
        self.assertEqual(r["status"],"LEAN_PHYSICAL_GRAPH_EDGE_IDENTITY_PASS")
        self.assertEqual(r["matched_directed_edge_count"],8)
    def test_missing_edge_rejected(self):
        bad=copy.deepcopy(self.lean); bad["edges"].pop(); bad["edge_count"]=7
        self.assertTrue(compare(bad,self.mapping,self.ports)["errors"])
    def test_wrong_port_rejected(self):
        bad=copy.deepcopy(self.lean); bad["edges"][0]["source"]["port"]="not_a_port"
        self.assertTrue(compare(bad,self.mapping,self.ports)["errors"])
    def test_wrong_direction_rejected(self):
        bad=copy.deepcopy(self.lean); bad["edges"][0]["target"]["direction"]="output"
        self.assertTrue(compare(bad,self.mapping,self.ports)["errors"])
    def test_wrong_signal_kind_rejected(self):
        bad=copy.deepcopy(self.lean); bad["edges"][0]["source"]["kind"]="electrical"
        self.assertTrue(compare(bad,self.mapping,self.ports)["errors"])
    def test_duplicate_edge_rejected(self):
        bad=copy.deepcopy(self.lean); bad["edges"][-1]=copy.deepcopy(bad["edges"][0])
        self.assertTrue(compare(bad,self.mapping,self.ports)["errors"])
if __name__=="__main__":
    unittest.main()
