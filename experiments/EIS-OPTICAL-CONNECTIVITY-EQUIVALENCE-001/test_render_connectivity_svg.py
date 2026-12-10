#!/usr/bin/env python3
"""Structural tests for headless SVG declaration visualizations."""
import json, tempfile, unittest
from pathlib import Path
from render_connectivity_svg import topology_svg, layout_svg

ROOT=Path(__file__).resolve().parent
class RenderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mapping=json.loads((ROOT/"physical_endpoint_mapping.json").read_text())
        cls.ports=json.loads((ROOT/"component_port_manifest.json").read_text())
    def test_topology_svg_contains_declared_components_and_edges(self):
        svg=topology_svg(self.mapping,self.ports)
        self.assertIn("<svg",svg)
        for name in ("splitter","upper_arm","lower_arm","phase_shifter","combiner"):
            self.assertIn(name,svg)
        self.assertIn("splitter.arm_1",svg)
        self.assertIn("combiner.output_2",svg)
        self.assertIn("DECLARATION VIEW ONLY",svg)
    def test_layout_svg_contains_declared_ports_and_scope_warning(self):
        svg=layout_svg(self.mapping,self.ports)
        self.assertIn("<svg",svg)
        self.assertIn("phase_shifter",svg)
        self.assertIn("optical_in",svg)
        self.assertIn("not rendered from GDS polygons",svg)
    def test_outputs_are_deterministic(self):
        self.assertEqual(topology_svg(self.mapping,self.ports),topology_svg(self.mapping,self.ports))
        self.assertEqual(layout_svg(self.mapping,self.ports),layout_svg(self.mapping,self.ports))
if __name__=="__main__":
    unittest.main()
