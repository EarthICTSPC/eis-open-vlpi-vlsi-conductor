import unittest
from eis_attention_boundary import build_boundary_matrix
from fixture_loader import fixture

class EvidenceMatrixTests(unittest.TestCase):
 def test_source_pinned_kka_channel_counts(self):
  r=build_boundary_matrix(fixture())['tian_kka_prototype']
  self.assertEqual(r['n_eo_input']['value'],11); self.assertEqual(r['n_oe_output']['value'],10); self.assertEqual(r['n_mid_oe_eo']['value'],0)
  self.assertEqual(r['n_mid_oe_eo']['evidence_status'],'DERIVED')
 def test_unknown_energy_stays_unknown(self):
  r=build_boundary_matrix(fixture())['tian_kka_prototype']; self.assertIsNone(r['total_power_w']); self.assertIsNone(r['energy_per_accepted_result_j'])
 def test_softmax_absence_is_separate_from_nonlinearity(self):
  r=build_boundary_matrix(fixture())['tian_kka_prototype']; self.assertEqual(r['n_softmax_ops']['value'],0); self.assertIn('does not imply absence of nonlinearity', ' '.join(build_boundary_matrix(fixture())['interpretation']))
 def test_matched_scope_required(self):
  x=fixture(); x['conventional_reference']['boundary_scope']='different';
  with self.assertRaisesRegex(ValueError,'identical system boundary_scope'): build_boundary_matrix(x)
 def test_unknown_must_be_null(self):
  x=fixture(); x['tian_kka_prototype']['n_eo_input']['value']=11; x['tian_kka_prototype']['n_eo_input']['evidence_status']='UNKNOWN'
  with self.assertRaisesRegex(ValueError,'UNKNOWN value must be null'): build_boundary_matrix(x)
 def test_source_claim_requires_pin(self):
  x=fixture(); x['tian_kka_prototype']['n_eo_input']['source_pin']=''
  with self.assertRaisesRegex(ValueError,'requires source_pin'): build_boundary_matrix(x)
 def test_quality_gate_blocks_accepted_result_energy(self):
  x=fixture(); g=x['tian_kka_prototype']; g['accepted_results']={'value':5,'unit':'results','evidence_status':'DERIVED','source_pin':'TEST','derivation':'test'}; g['quality_gate_status']='NOT_ASSESSED'
  r=build_boundary_matrix(x); self.assertIsNone(r['tian_kka_prototype']['energy_per_accepted_result_j'])
 def test_mixed_mock_cannot_be_refinement_package(self):
  x=fixture(); x['provenance']['params_source']='mixed_mock'; x['provenance']['refinement_evidence_package']=True
  with self.assertRaisesRegex(ValueError,'mixed_mock'): build_boundary_matrix(x)
 def test_all_power_categories_required(self):
  x=fixture(); del x['tian_kka_prototype']['energy_components']['p_lock_loop_w']
  with self.assertRaisesRegex(ValueError,'every required symmetric power category'): build_boundary_matrix(x)
if __name__=='__main__': unittest.main()
