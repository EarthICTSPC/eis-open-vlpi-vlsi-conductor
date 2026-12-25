import unittest
from eis_attention_boundary import BoundaryInputs, build_boundary_matrix

def fixture(**kw):
 d=dict(workload_id='SYNTHETIC_FIXTURE',batch_items=1,input_electrical_channels=10,output_electrical_channels=10,intermediate_optical_stages=2,intermediate_detected_channels_per_stage=8,softmax_elements=64,softmax_ops_per_element=5.0,electronic_softmax_energy_j_per_op=None,eo_energy_j_per_channel=None,oe_energy_j_per_channel=None,intermediate_remodulations=4,remodulation_energy_j_per_channel=None,optical_compute_energy_j=None,electronic_control_energy_j=None,calibration_energy_j=None,evidence_label='SYNTHETIC_UNPINNED'); d.update(kw); return BoundaryInputs(**d)
class Tests(unittest.TestCase):
 def test_shared_ingress_egress_remain(self):
  r=build_boundary_matrix(fixture()); self.assertEqual(r['shared_boundaries'],{'input_eo_channel_events':10,'final_oe_channel_events':10})
 def test_softmax_replaced_not_nonlinearity_claimed(self):
  r=build_boundary_matrix(fixture()); self.assertEqual(r['conventional_attention']['electronic_softmax_ops'],320); self.assertEqual(r['tian_kka_attention']['electronic_softmax_ops'],0)
 def test_intermediate_conversions_separate(self):
  r=build_boundary_matrix(fixture()); self.assertEqual(r['conventional_attention']['intermediate_oe_channel_events'],16); self.assertEqual(r['tian_kka_attention']['intermediate_oe_channel_events'],0); self.assertEqual(r['tian_kka_attention']['remodulation_channel_events'],4)
 def test_unknown_energy_not_zero(self):
  r=build_boundary_matrix(fixture()); self.assertIsNone(r['conventional_attention']['total_energy_j']); self.assertIsNone(r['tian_kka_attention']['total_energy_j'])
 def test_complete_synthetic_energy_inputs(self):
  r=build_boundary_matrix(fixture(electronic_softmax_energy_j_per_op=1e-12,eo_energy_j_per_channel=2e-12,oe_energy_j_per_channel=3e-12,remodulation_energy_j_per_channel=4e-12,optical_compute_energy_j=5e-12,electronic_control_energy_j=6e-12,calibration_energy_j=7e-12)); self.assertIsNotNone(r['conventional_attention']['total_energy_j']); self.assertIsNotNone(r['tian_kka_attention']['total_energy_j'])
 def test_negative_cost_rejected(self):
  with self.assertRaisesRegex(ValueError,'non-negative'): build_boundary_matrix(fixture(oe_energy_j_per_channel=-1))
 def test_negative_count_rejected(self):
  with self.assertRaisesRegex(ValueError,'non-negative'): build_boundary_matrix(fixture(input_electrical_channels=-1))
if __name__=='__main__': unittest.main()
