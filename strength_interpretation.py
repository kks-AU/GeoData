"""Owner-directed strength screening and curated additional failure summaries."""
from pathlib import Path
import math,re
import openpyxl

def normal_test_type(value):
 return re.sub(r'^CIUc\b','CIU',str(value or '').strip(),flags=re.I)

def apply_strength_interpretation(data,site):
 site=Path(site)
 for p in data['points']+data.get('unlocated',[]):
  # Idempotently replace only the four added workbook failure summaries.
  p['rows']['effective_strength']=[r for r in p['rows'].get('effective_strength',[]) if r.get('failure_summary_origin')!='Camilla Shear_2 selected failure']
  if not p['rows']['effective_strength']:p['rows'].pop('effective_strength')
  for dataset in ['lab','effective_strength','triaxial_response']:
   for r in p['rows'].get(dataset,[]):
    if r.get('test_type'):r['test_type_normalized']=normal_test_type(r['test_type'])
    if p['name']=='TSH.B1-C' and r.get('depth_m')==3.5 and normal_test_type(r.get('test_type','')).startswith('CIU'):
     r['strength_excluded']='Excluded by site owner: 3.5 m specimen likely clay till, not Søvind Marl (11 December 2026).'
     if dataset!='lab':r['plot_excluded']=r['strength_excluded']
  for r in list(p['rows'].get('triaxial_response',[])):
   if not r['response_id'].startswith('camilla_') or r['sample_state']!='Reconstituted':continue
   path=site/r['source'];w=openpyxl.load_workbook(path,data_only=True,read_only=True);s=w['Shear_2'];rs=list(s.iter_rows(max_row=8,values_only=True));w.close()
   col=next(j for j,v in enumerate(rs[4]) if str(v)=="σ'1,f")+1
   av,rv=rs[4][col],rs[5][col]
   assert all(isinstance(v,(int,float)) and math.isfinite(v) for v in [av,rv])
   selected_row=rs[1][col];code=r['response_id'];no={'camilla_B1RMLD':22,'camilla_B21':23,'camilla_B22RMLD':24,'camilla_B3RMLD':25}[code]
   p_reported=next((line[j+1] for line in rs for j,v in enumerate(line[:-1]) if v=="p'f"),None)
   rec={'plot_test_no':f'T{no:02d}','location_id':p['name'],'depth_m':None,'depth_reported':'Unlocated laboratory specimen','sample':r['test_id'],'test_id':r['test_id'],'test_type':'CIUC','test_type_normalized':'CIU','sample_state':'Reconstituted','source_sample_state':r.get('source_sample_state'),'specimen_state_note':r.get('specimen_state_note'),'laboratory':r['laboratory'],'sigma_v_failure_kPa':av,'sigma_h_failure_kPa':rv,'p_failure_kPa':(av+2*rv)/3,'q_failure_kPa':av-rv,'s_failure_kPa':(av+rv)/2,'t_failure_kPa':(av-rv)/2,'p_failure_reported_kPa':p_reported,'wl_percent':None,'wl_reported':None,'calcite_percent':None,'source':r['source'],'source_sheet':'Shear_2','source_row':5,'stress_source_cells':f'{openpyxl.utils.get_column_letter(col+1)}5;{openpyxl.utils.get_column_letter(col+1)}6','selected_failure_row_reported':selected_row,'failure_summary_origin':'Camilla Shear_2 selected failure','notes':'Curated effective axial/radial stresses at the source-selected failure point, not the maximum over later loading cycles. Stress invariants recomputed with exact 1/3 and 1/2; reported p′ is retained separately.'}
   p['rows'].setdefault('effective_strength',[]).append(rec)
 data['strength_interpretation']={'excluded_specimen':'T14 · TSH.B1-C · 7AA · 3.5 m','exclusion_reason':'Owner interpretation: likely clay till. Original records and numerical curve asset retained.','test_type_equivalence':'CIUc / CIUC = CIU. Source wording retained; normalized type used for filters.','additional_failure_summaries':'Four reconstituted Camilla 2019 specimens from Shear_2 selected-failure summary cells, T22–T25. No new location or depth inferred.','fitting':'Ordinary least squares with free intercept, separately by state and loading direction. Triaxial fit uses |t| against s′. Direct DSS / ring shear fits use τ against σ′n; ring-shear specimens fitted separately.'}
