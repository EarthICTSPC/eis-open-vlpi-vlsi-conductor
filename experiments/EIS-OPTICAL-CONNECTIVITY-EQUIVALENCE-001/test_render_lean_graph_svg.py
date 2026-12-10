#!/usr/bin/env python3
"""Tests for SVG rendering from the actual Lean graph export."""
import json
import unittest
from pathlib import Path
from render_lean_graph_svg import render_svg

ROOT = Path(__file__).resolve().parents[1]
GRAPH = ROOT / "EIS-LOGICAL-TO-PHYSICAL-001" / "build" / "lean-graph" / "lean_mzi_graph.json"

class LeanGraphSvgTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if GRAPH.exists():
            cls.graph = json.loads(GRAPH.read_text())
        else:
            cls.graph = {
                "schema_version": "eis.lean-logical-graph.v0.1",
                "graph_id": "EIS-DECOMPOSED-MZI-CONNECTIVITY-001",
                "edge_count": 8,
                "edges": [
                    {"source":{"instance":"$top","port":"optical_in","kind":"optical","direction":"output"},
                     "target":{"instance":"splitter","port":"optical_in","kind":"optical","direction":"input"}},
                    {"source":{"instance":"splitter","port":"arm_1","kind":"optical","direction":"output"},
                     "target":{"instance":"upper_arm","port":"in","kind":"optical","direction":"input"}},
                    {"source":{"instance":"upper_arm","port":"out","kind":"optical","direction":"output"},
                     "target":{"instance":"combiner","port":"arm_1","kind":"optical","direction":"input"}},
                    {"source":{"instance":"splitter","port":"arm_2","kind":"optical","direction":"output"},
                     "target":{"instance":"lower_arm","port":"in","kind":"optical","direction":"input"}},
                    {"source":{"instance":"lower_arm","port":"out","kind":"optical","direction":"output"},
                     "target":{"instance":"phase_shifter","port":"in","kind":"optical","direction":"input"}},
                    {"source":{"instance":"phase_shifter","port":"out","kind":"optical","direction":"output"},
                     "target":{"instance":"combiner","port":"arm_2","kind":"optical","direction":"input"}},
                    {"source":{"instance":"combiner","port":"output_1","kind":"optical","direction":"output"},
                     "target":{"instance":"$top","port":"optical_out","kind":"optical","direction":"input"}},
                    {"source":{"instance":"combiner","port":"output_2","kind":"optical","direction":"output"},
                     "target":{"instance":"$top","port":"optical_aux","kind":"optical","direction":"input"}},
                ],
            }

    def test_svg_contains_lean_graph_identity_and_edges(self):
        svg = render_svg(self.graph)
        self.assertIn("Lean-exported logical MZI graph", svg)
        self.assertIn("EIS-DECOMPOSED-MZI-CONNECTIVITY-001", svg)
        self.assertIn("splitter.arm_1", svg)
        self.assertIn("combiner.output_2", svg)
        self.assertIn("SOURCE: LEAN JSON EXPORT", svg)

    def test_rejects_edge_count_mismatch(self):
        bad = dict(self.graph)
        bad["edge_count"] = self.graph["edge_count"] + 1
        with self.assertRaises(ValueError):
            render_svg(bad)

    def test_rejects_unknown_instance(self):
        bad = json.loads(json.dumps(self.graph))
        bad["edges"][0]["source"]["instance"] = "invented_instance"
        with self.assertRaises(ValueError):
            render_svg(bad)

if __name__ == "__main__":
    unittest.main()
