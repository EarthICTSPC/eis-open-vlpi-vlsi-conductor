from __future__ import annotations
from dataclasses import asdict, dataclass
from typing import Any, Optional
import argparse, json
from pathlib import Path

VALID_STATUS={'SOURCE_REPORTED','MEASURED','DERIVED','ASSUMED','UNKNOWN'}
ENERGY_KEYS=('p_electronic_w','p_eo_w','p_optical_w','p_oe_w','p_control_w','p_thermal_hold_w','p_lock_loop_w','p_calibration_w','p_data_movement_w')

@dataclass(frozen=True)
class EvidenceValue:
    value: Optional[float]
    unit: str
    evidence_status: str
    source_pin: str=''
    derivation: str=''

    def validate(self, field: str):
        if self.evidence_status not in VALID_STATUS:
            raise ValueError(field+' has invalid evidence_status')
        if self.evidence_status=='UNKNOWN':
            if self.value is not None: raise ValueError(field+' UNKNOWN value must be null')
        else:
            if self.value is None: raise ValueError(field+' requires a value unless UNKNOWN')
            if self.value < 0: raise ValueError(field+' must be non-negative')
            if not self.source_pin.strip(): raise ValueError(field+' requires source_pin')
        if not self.unit.strip(): raise ValueError(field+' requires unit')

@dataclass(frozen=True)
class AttentionBoundaryGraph:
    name: str
    architecture: str
    boundary_scope: str
    n_eo_input: EvidenceValue
    n_oe_output: EvidenceValue
    n_mid_oe_eo: EvidenceValue
    n_electronic_ops: EvidenceValue
    n_softmax_ops: EvidenceValue
    n_optical_interference_units: EvidenceValue
    data_movement_bytes: EvidenceValue
    accepted_results: EvidenceValue
    quality_gate_status: str
    quality_gate_note: str
    energy_components: dict[str, EvidenceValue]

    def validate(self):
        if not self.name.strip() or not self.architecture.strip() or not self.boundary_scope.strip():
            raise ValueError('graph name, architecture and boundary_scope are required')
        if self.quality_gate_status not in {'PASS','FAIL','NOT_ASSESSED'}:
            raise ValueError('quality_gate_status must be PASS, FAIL or NOT_ASSESSED')
        for key in ('n_eo_input','n_oe_output','n_mid_oe_eo','n_electronic_ops','n_softmax_ops','n_optical_interference_units','data_movement_bytes','accepted_results'):
            v=getattr(self,key); v.validate(self.name+'.'+key)
            if v.value is not None and int(v.value)!=v.value: raise ValueError(key+' must be an integer count')
        if set(self.energy_components)!=set(ENERGY_KEYS):
            raise ValueError('energy_components must contain every required symmetric power category')
        for key in ENERGY_KEYS:
            self.energy_components[key].validate(self.name+'.'+key)
            if self.energy_components[key].unit!='W': raise ValueError(key+' must use W')
        if self.quality_gate_status=='PASS' and (self.accepted_results.value is None or self.accepted_results.value<=0):
            raise ValueError('quality PASS requires a positive accepted_results count')

    def total_power_w(self) -> Optional[float]:
        self.validate()
        if any(v.value is None for v in self.energy_components.values()): return None
        return sum(v.value for v in self.energy_components.values() if v.value is not None)

    def energy_per_accepted_result_j(self, window_s: EvidenceValue) -> Optional[float]:
        window_s.validate(self.name+'.measurement_window_s')
        if self.quality_gate_status!='PASS' or self.accepted_results.value is None or window_s.value is None:
            return None
        power=self.total_power_w()
        if power is None: return None
        return power*window_s.value/self.accepted_results.value

def unknown(unit: str) -> EvidenceValue:
    return EvidenceValue(None,unit,'UNKNOWN','', 'Not reported or not yet pinned for this boundary.')

def source(value: float, unit: str, pin: str, derivation: str='') -> EvidenceValue:
    return EvidenceValue(value,unit,'SOURCE_REPORTED',pin,derivation)

def derived(value: float, unit: str, pin: str, derivation: str) -> EvidenceValue:
    return EvidenceValue(value,unit,'DERIVED',pin,derivation)

def _graph_from_dict(raw: dict[str,Any]) -> AttentionBoundaryGraph:
    fields=('n_eo_input','n_oe_output','n_mid_oe_eo','n_electronic_ops','n_softmax_ops','n_optical_interference_units','data_movement_bytes','accepted_results')
    data=dict(raw)
    for k in fields: data[k]=EvidenceValue(**data[k])
    data['energy_components']={k:EvidenceValue(**v) for k,v in data['energy_components'].items()}
    return AttentionBoundaryGraph(**data)

def build_boundary_matrix(raw: dict[str,Any], executed_in_ci: bool=False) -> dict:
    conventional=_graph_from_dict(raw['conventional_reference'])
    kka=_graph_from_dict(raw['tian_kka_prototype'])
    window=EvidenceValue(**raw['measurement_window_s'])
    conventional.validate(); kka.validate(); window.validate('measurement_window_s')
    if conventional.boundary_scope!=kka.boundary_scope:
        raise ValueError('graphs must share an identical system boundary_scope')
    # Symmetry means both alternatives expose and account for the same named
    # ingress/egress/control categories. Unknown values are retained as unknown.
    io_symmetry_checked=all(k in conventional.energy_components and k in kka.energy_components for k in ('p_eo_w','p_oe_w'))
    provenance=raw['provenance']
    if provenance['refinement_evidence_package'] and provenance['params_source']=='mixed_mock':
        raise ValueError('mixed_mock inputs cannot be labeled RefinementEvidencePackage')
    return {
      'artifact':'EIS-VLPI-ATTENTION-BOUNDARY-MATRIX-001','version':'0.2.0',
      'evidence_class':'SOURCE_PINNED_TOPOLOGY_WITH_UNKNOWN_ENERGY',
      'provenance':{**provenance,'executed_in_ci':executed_in_ci,'io_symmetry_checked':io_symmetry_checked},
      'measurement_window_s':asdict(window),
      'conventional_reference':{**asdict(conventional),'total_power_w':conventional.total_power_w(),
        'energy_per_accepted_result_j':conventional.energy_per_accepted_result_j(window)},
      'tian_kka_prototype':{**asdict(kka),'total_power_w':kka.total_power_w(),
        'energy_per_accepted_result_j':kka.energy_per_accepted_result_j(window)},
      'comparison_status':'NOT_COMPARABLE_ENERGY_UNKNOWN_OR_QUALITY_GATE_OPEN',
      'interpretation':[
        'The source-pinned KKA topology count is a prototype-level graph, not a mapped EIS deployment workload.',
        'Ten A_i modulated streams plus one shared B stream yield eleven E/O modulation inputs; B is broadcast to ten interference ports.',
        'Ten output channels are derived from the reported 10x1 interference array and output detection path.',
        'The single-block prototype graph has no described intermediate O/E-to-E/O hop; this derived zero is scoped only to the described block, not a multi-block system.',
        'Final balanced detection is retained as O/E output; its electrical energy is unknown.',
        'The paper reports omission of explicit SoftMax in KKA; this does not imply absence of nonlinearity or zero total KKA energy.',
        'No energy-per-accepted-result value is issued until energy inputs and a workload-specific quality gate are pinned.'
      ],
      'inactive_legacy_parameters':{
        'softmax_share_range':{'status':'NOT_WIRED_IN_V0_3_1_SWEEP','treatment':'metadata_only_until_defined_and_tested'},
        'mdm_PP_XT_or_mode_xt_db':{'status':'NOT_PRESENT_AS_ACTIVE_CONSTRAINT_IN_V0_3_1_SWEEP','treatment':'metadata_only_until_SNR_or_BER_predicate_is_defined'}
      }
    }

def main():
    p=argparse.ArgumentParser(); p.add_argument('--input-json',required=True); p.add_argument('--output',default='attention-boundary-sidecar.json'); p.add_argument('--executed-in-ci',action='store_true'); a=p.parse_args()
    raw=json.loads(Path(a.input_json).read_text()); result=build_boundary_matrix(raw,a.executed_in_ci)
    Path(a.output).write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'output':a.output,'executed_in_ci':result['provenance']['executed_in_ci'],'io_symmetry_checked':result['provenance']['io_symmetry_checked'],'KKA_total_power_w':result['tian_kka_prototype']['total_power_w'],'KKA_energy_per_accepted_result_j':result['tian_kka_prototype']['energy_per_accepted_result_j'],'comparison_status':result['comparison_status']},indent=2))
if __name__=='__main__': main()
