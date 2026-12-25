import argparse,json
from pathlib import Path
from dataclasses import asdict
from eis_vlpi_sweep import Params,run_matrix
from eis_attention_boundary import build_boundary_matrix

def main():
 p=argparse.ArgumentParser(); p.add_argument('--kka-lock-loop-w',type=float,required=True); p.add_argument('--boundary-input-json',default='tian-ptc-source-pinned.json'); p.add_argument('--output',default='combined-sidecar.json'); a=p.parse_args()
 params=Params(p_kka_lock_loop_w=a.kka_lock_loop_w); sweep=run_matrix(params,[])
 boundary=build_boundary_matrix(json.loads(Path(a.boundary_input_json).read_text()),executed_in_ci=True)
 out={'artifact':'EIS-VLPI-SWEEP-BOUNDARY-INTEGRATION-001','version':'0.2.0','evidence_class':'COMBINED_SCENARIO_AND_SOURCE_PINNED_TOPOLOGY_NOT_MEASUREMENT','existing_sweep':{'parameters':asdict(params),'result':sweep},'attention_boundary_matrix':boundary,'integration_guard':'Topology counts are source-pinned/derived; power terms remain unknown. No unpinned boundary costs are injected into legacy KKA/OE ratios.'}
 Path(a.output).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
 print(json.dumps({'output':a.output,'sweep_rows':len(sweep['rows']),'kka_input_channels':boundary['tian_kka_prototype']['n_eo_input']['value'],'kka_output_channels':boundary['tian_kka_prototype']['n_oe_output']['value'],'kka_total_power_w':boundary['tian_kka_prototype']['total_power_w'],'energy_per_accepted_result_j':boundary['tian_kka_prototype']['energy_per_accepted_result_j']},indent=2))
if __name__=='__main__': main()
