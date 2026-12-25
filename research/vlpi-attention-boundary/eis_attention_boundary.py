from __future__ import annotations
from dataclasses import asdict, dataclass
import argparse, hashlib, json
from pathlib import Path
from typing import Optional

@dataclass(frozen=True)
class BoundaryInputs:
    workload_id: str
    batch_items: int
    input_electrical_channels: int
    output_electrical_channels: int
    intermediate_optical_stages: int
    intermediate_detected_channels_per_stage: int
    softmax_elements: int
    softmax_ops_per_element: float
    electronic_softmax_energy_j_per_op: Optional[float]
    eo_energy_j_per_channel: Optional[float]
    oe_energy_j_per_channel: Optional[float]
    intermediate_remodulations: int
    remodulation_energy_j_per_channel: Optional[float]
    optical_compute_energy_j: Optional[float]
    electronic_control_energy_j: Optional[float]
    calibration_energy_j: Optional[float]
    evidence_label: str

    def validate(self):
        counts=('batch_items','input_electrical_channels','output_electrical_channels','intermediate_optical_stages','intermediate_detected_channels_per_stage','softmax_elements','intermediate_remodulations')
        for n in counts:
            if getattr(self,n)<0: raise ValueError(f'{n} must be non-negative')
        if self.batch_items<=0: raise ValueError('batch_items must be positive')
        if self.softmax_ops_per_element<0: raise ValueError('softmax_ops_per_element must be non-negative')
        costs=('electronic_softmax_energy_j_per_op','eo_energy_j_per_channel','oe_energy_j_per_channel','remodulation_energy_j_per_channel','optical_compute_energy_j','electronic_control_energy_j','calibration_energy_j')
        for n in costs:
            v=getattr(self,n)
            if v is not None and v<0: raise ValueError(f'{n} must be non-negative')
        if not self.evidence_label.strip(): raise ValueError('evidence_label is required')

def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()

def _total(parts):
    missing=[k for k,v in parts.items() if v is None]
    return (None if missing else sum(parts.values()),missing)

def build_boundary_matrix(x: BoundaryInputs):
    x.validate()
    ingress=x.batch_items*x.input_electrical_channels
    egress=x.batch_items*x.output_electrical_channels
    intermediate=x.batch_items*x.intermediate_optical_stages*x.intermediate_detected_channels_per_stage
    conventional_remod=intermediate
    kka_remod=x.batch_items*x.intermediate_remodulations
    softmax_ops=x.batch_items*x.softmax_elements*x.softmax_ops_per_element
    common={'input_eo_energy_j':None if x.eo_energy_j_per_channel is None else ingress*x.eo_energy_j_per_channel,
            'final_oe_energy_j':None if x.oe_energy_j_per_channel is None else egress*x.oe_energy_j_per_channel,
            'electronic_control_energy_j':x.electronic_control_energy_j,'calibration_energy_j':x.calibration_energy_j}
    conv={**common,'intermediate_oe_energy_j':None if x.oe_energy_j_per_channel is None else intermediate*x.oe_energy_j_per_channel,
          'remodulation_energy_j':None if x.remodulation_energy_j_per_channel is None else conventional_remod*x.remodulation_energy_j_per_channel,
          'softmax_energy_j':None if x.electronic_softmax_energy_j_per_op is None else softmax_ops*x.electronic_softmax_energy_j_per_op,
          'optical_compute_energy_j':x.optical_compute_energy_j}
    kka={**common,'intermediate_oe_energy_j':0.0,
         'remodulation_energy_j':None if x.remodulation_energy_j_per_channel is None else kka_remod*x.remodulation_energy_j_per_channel,
         'softmax_energy_j':0.0,'optical_compute_energy_j':x.optical_compute_energy_j}
    ct,cm=_total(conv); kt,km=_total(kka)
    required=('electronic_softmax_energy_j_per_op','eo_energy_j_per_channel','oe_energy_j_per_channel','remodulation_energy_j_per_channel','optical_compute_energy_j','electronic_control_energy_j','calibration_energy_j')
    return {'artifact':'EIS-VLPI-ATTENTION-BOUNDARY-MATRIX-001','version':'0.1.0','evidence_class':'SCENARIO_ACCOUNTING_NOT_MEASUREMENT',
      'workload':x.workload_id,'inputs':asdict(x),'inputs_sha256':digest(asdict(x)),
      'unknown_cost_inputs':[n for n in required if getattr(x,n) is None],
      'shared_boundaries':{'input_eo_channel_events':ingress,'final_oe_channel_events':egress},
      'conventional_attention':{'graph':['electrical_input','E/O_modulation','attention_stages','intermediate_O/E_detection','electronic_remodulation','electronic_SoftMax','final_O/E_detection','electronic_consumer'],
        'eo_channel_events':ingress+x.batch_items*conventional_remod,'oe_channel_events':egress+intermediate,'intermediate_oe_channel_events':intermediate,
        'remodulation_channel_events':conventional_remod,'electronic_softmax_ops':softmax_ops,'energy_terms_j':conv,'total_energy_j':ct,'missing_energy_terms':cm},
      'tian_kka_attention':{'graph':['electrical_input','E/O_modulation','Tian_style_all_interference_KKA','optical_domain_retention_where_supported','final_O/E_detection','electronic_consumer'],
        'eo_channel_events':ingress+x.batch_items*kka_remod,'oe_channel_events':egress,'intermediate_oe_channel_events':0,
        'remodulation_channel_events':kka_remod,'electronic_softmax_ops':0,'energy_terms_j':kka,'total_energy_j':kt,'missing_energy_terms':km},
      'interpretation':['KKA replaces the conventional electronic SoftMax node in this graph; it does not mean nonlinearity disappears.',
        'Input E/O and final O/E remain when inputs originate electronically and outputs feed an electronic consumer.',
        'Intermediate O/E and remodulation reductions are conditional on optical-domain retention and the implemented graph.',
        'Totals and savings are withheld while required energy inputs are unknown.',
        'Graph-absent KKA intermediate O/E and SoftMax operations are not a claim of zero total KKA circuit energy.']}

def main():
    p=argparse.ArgumentParser(); p.add_argument('--input-json',required=True); p.add_argument('--output',default='attention-boundary-sidecar.json'); a=p.parse_args()
    x=BoundaryInputs(**json.loads(Path(a.input_json).read_text())); r=build_boundary_matrix(x)
    Path(a.output).write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'output':a.output,'conventional_total_j':r['conventional_attention']['total_energy_j'],'kka_total_j':r['tian_kka_attention']['total_energy_j'],'conventional_missing':r['conventional_attention']['missing_energy_terms'],'kka_missing':r['tian_kka_attention']['missing_energy_terms']},indent=2))
if __name__=='__main__': main()
