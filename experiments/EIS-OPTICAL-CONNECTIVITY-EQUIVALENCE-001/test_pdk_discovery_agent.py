#!/usr/bin/env python3
import json, unittest
from pathlib import Path
import pdk_discovery_agent as agent
class TestDiscovery(unittest.TestCase):
 def test_extracts_waveguide_candidates(self):
  got=list(agent.flatten({'waveguide':{'width_nm':450,'neff':2.4},'author':'x'}))
  self.assertIn(('waveguide.width_nm',450),got); self.assertIn(('waveguide.neff',2.4),got)
 def test_explicit_unit_geometry_comparison(self):
  ref={'values':[{'field':'waveguide_width_nm','value':450,'source_id':'T1-SI','locator':'SI-3'}]}
  self.assertEqual(agent.compare_to_tian('waveguide_width_nm',450,ref)['status'],'MATCHES_TIAN_REPORTED_DEVICE_GEOMETRY')
  self.assertEqual(agent.compare_to_tian('waveguide_width_um',0.45,ref)['status'],'MATCHES_TIAN_REPORTED_DEVICE_GEOMETRY')
  self.assertEqual(agent.compare_to_tian('waveguide_width',0.45,ref)['status'],'NOT_COMPARABLE_UNIT_NOT_EXPLICIT')
 def test_source_commits_are_pinned(self):
  cat=json.loads(Path(__file__).with_name('pdk_discovery_sources.json').read_text())
  self.assertTrue(all(len(s['commit'])==40 for s in cat['sources']))
 def test_tian_register_is_still_blocked(self):
  p=json.loads(Path(__file__).with_name('soi_waveguide_parameters.json').read_text())
  self.assertFalse(p['model_enablement']['source_backed_waveguide_transfer_enabled'])
  self.assertEqual(p['target']['foundry'],'Chongqing United Microelectronics Center (CUMEC)')
  self.assertEqual(p['target']['pdk_revision'],'UNKNOWN')
  self.assertEqual(p['status'],'PARTIALLY_SOURCE_REPORTED_STILL_BLOCKED_FOR_PROPAGATION_MODEL')
if __name__=='__main__': unittest.main()