#!/usr/bin/env python3
"""Pinned public PDK inventory and candidate extractor. Never assigns values to Tian."""
import argparse, hashlib, json, re, subprocess, sys
from pathlib import Path
try:
 import yaml
except ImportError:
 yaml = None
KEYS = ('thick','width','height','depth','etch','radius','bend','wavelength','loss','atten','refractive','index','neff','n_eff','group','dispersion','rough','pitch','spacing','gap','clad','box','oxide','sheet','heater','metal','implant','junction','voltage','power','current','thermal','phase','mmi','split','coupl','bandwidth','temperature','polar')
def git(args, cwd):
 p = subprocess.run(['git'] + args, cwd=cwd, check=True, text=True, capture_output=True)
 return p.stdout.strip()
def digest(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for block in iter(lambda:f.read(65536), b''): h.update(block)
 return h.hexdigest()
def flatten(x, prefix=''):
 if isinstance(x,dict):
  for k,v in x.items():
   p=(prefix+'.' if prefix else '')+str(k)
   if any(t in str(k).lower() for t in KEYS) and not isinstance(v,(dict,list)): yield p,v
   yield from flatten(v,p)
 elif isinstance(x,list):
  for i,v in enumerate(x): yield from flatten(v,prefix+'['+str(i)+']')
def compare_to_tian(key, value, reference):
 if isinstance(value,bool) or not isinstance(value,(int,float)): return {'status':'NOT_COMPARABLE_NON_NUMERIC'}
 k=key.lower()
 if 'width' in k: target='waveguide_width_nm'
 elif 'thick' in k or 'height' in k: target='silicon_device_height_nm'
 else: return {'status':'NO_TIAN_REFERENCE_FIELD'}
 if re.search(r'(^|[_./])nm($|[_./])',k): factor=1.0
 elif re.search(r'(^|[_./])(um|micron|microns)($|[_./])',k): factor=1000.0
 else: return {'status':'NOT_COMPARABLE_UNIT_NOT_EXPLICIT','target_field':target}
 expected=next((x for x in reference['values'] if x['field']==target),None)
 if expected is None: return {'status':'NO_TIAN_REFERENCE_FIELD','target_field':target}
 candidate_nm=float(value)*factor; expected_nm=float(expected['value'])
 status='MATCHES_TIAN_REPORTED_DEVICE_GEOMETRY' if abs(candidate_nm-expected_nm)<=1e-3 else 'DIFFERS_FROM_TIAN_REPORTED_DEVICE_GEOMETRY'
 return {'status':status,'target_field':target,'candidate_value_nm':candidate_nm,'tian_reported_value_nm':expected_nm,'difference_nm':candidate_nm-expected_nm,'reference_source_id':expected['source_id'],'reference_locator':expected['locator']}
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument('--catalog',required=True,type=Path); ap.add_argument('--source-dir',required=True,type=Path); ap.add_argument('--output-dir',required=True,type=Path)
 ap.add_argument('--tian-reference',required=True,type=Path)
 a=ap.parse_args(); cat=json.loads(a.catalog.read_text()); reference=json.loads(a.tian_reference.read_text()); a.source_dir.mkdir(parents=True,exist_ok=True); a.output_dir.mkdir(parents=True,exist_ok=True)
 reports=[]
 for src in cat['sources']:
  dest=a.source_dir/src['id']
  if not dest.exists():
   dest.mkdir(); git(['init'],dest); git(['remote','add','origin',src['repository']],dest)
  git(['fetch','--depth','1','origin',src['commit']],dest); git(['checkout','--detach','FETCH_HEAD'],dest)
  actual=git(['rev-parse','HEAD'],dest)
  if actual != src['commit']: raise RuntimeError(src['id']+' commit mismatch')
  tracked=git(['ls-files'],dest).splitlines(); licenses=[]; structured=[]; candidates=[]
  for rel in tracked:
   p=dest/rel
   if Path(rel).name.lower() in ('license','license.md','license.txt','copying'): licenses.append(rel)
   if p.suffix.lower() not in ('.yaml','.yml','.json') or not p.is_file() or p.stat().st_size>2000000: continue
   try:
    raw=p.read_text(encoding='utf-8'); data=json.loads(raw) if p.suffix.lower()=='.json' else yaml.safe_load(raw)
    sh=digest(p); structured.append({'path':rel,'sha256':sh,'status':'PARSED'})
    for key,val in flatten(data): candidates.append({'source_id':src['id'],'repository':src['repository'],'commit':actual,'file':rel,'file_sha256':sh,'key_path':key,'raw_value':val,'evidence_class':'SOURCE_REPORTED_CANDIDATE','applicability':'COMPARATOR_ONLY_PENDING_REVIEW','target_process_assignment':None,'tian_geometry_comparison':compare_to_tian(key,val,reference)})
   except Exception as e: structured.append({'path':rel,'status':'PARSE_ERROR','error':str(e)})
  reports.append({'id':src['id'],'repository':src['repository'],'commit':actual,'license_files':licenses,'structured_files':structured,'candidates':candidates})
 all_candidates=[c for r in reports for c in r['candidates']]
 comparison_counts={}
 for c in all_candidates:
  status=c['tian_geometry_comparison']['status']
  comparison_counts[status]=comparison_counts.get(status,0)+1
 out={'agent':'EIS-PDK-DISCOVERY-AGENT-001','status':'DISCOVERY_INVENTORY_COMPLETE_NOT_PDK_QUALIFICATION','target_process':cat['target_process'],'tian_reference':reference,'comparator_values_promoted_to_tian':False,'nda_inputs_accessed':False,'sources':reports,'candidate_count':len(all_candidates),'tian_geometry_comparison_counts':comparison_counts,'parse_error_count':sum(1 for r in reports for f in r['structured_files'] if f['status']=='PARSE_ERROR')}
 (a.output_dir/'pdk_discovery_report.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
 lines=['# PDK Discovery Run','', '**Status:** '+out['status'],'','| Source | Commit | Structured files | Candidate fields | License files |','|---|---|---:|---:|---|']
 for r in reports: lines.append('| '+r['id']+' | `'+r['commit'][:12]+'` | '+str(len(r['structured_files']))+' | '+str(len(r['candidates']))+' | '+(', '.join(r['license_files']) or 'not found')+' |')
 lines += ['', 'All extracted values remain comparator candidates. No NDA input was accessed. No candidate is assigned to Tian. See JSON report for source file hashes and key paths.']
 (a.output_dir/'README.md').write_text('\n'.join(lines)+'\n')
 print('PDK_DISCOVERY_INVENTORY_COMPLETE candidates='+str(out['candidate_count']))
 print('TIAN_PARAMETER_PROMOTION: DISABLED')
if __name__=='__main__':
 try: main()
 except Exception as e: print('PDK_DISCOVERY_ERROR: '+str(e),file=sys.stderr); raise SystemExit(2)