import argparse,json
from pathlib import Path
from dataclasses import asdict
from eis_vlpi_sweep import Params,run_matrix
from eis_attention_boundary import BoundaryInputs,build_boundary_matrix

def main():
 p=argparse.ArgumentParser(); p.add_argument('--kka-lock-loop-w',type=float,required=True); p.add_argument('--boundary-input-json',default='synthetic-input.json'); p.add_argument('--output',default='combined-sidecar.json'); a=p.parse_args()
 params=Params(p_kka_lock_loop_w=a.kka_lock_loop_w); sweep=run_matrix(params,[])
 boundary=build_boundary_matrix(BoundaryInputs(**json.loads(Path(a.boundary_input_json).read_text())))
 out={'artifact':'EIS-VLPI-SWEEP-BOUNDARY-INTEGRATION-001','version':'0.1.0','evidence_class':'COMBINED_SCENARIO_OUTPUT_NOT_MEASUREMENT','existing_sweep':{'parameters':asdict(params),'result':sweep},'attention_boundary_matrix':boundary,'integration_guard':'Boundary costs remain a separate sidecar; legacy KKA/OE ratios are not updated until measured or source-pinned residual boundary/control costs are supplied.'}
 Path(a.output).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
 print(json.dumps({'output':a.output,'sweep_rows':len(sweep['rows']),'boundary_energy_totals':'WITHHELD' if boundary['conventional_attention']['total_energy_j'] is None or boundary['tian_kka_attention']['total_energy_j'] is None else 'SCENARIO_ONLY'},indent=2))
if __name__=='__main__': main()
