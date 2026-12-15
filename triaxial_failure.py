"""Uniform maximum |q/p′| failure on the initial triaxial loading branch.

The branch rule mirrors LabLandmarks.loadingBranch and is cross-checked against
that browser implementation for every numerical specimen.
"""
from pathlib import Path
import copy,csv,hashlib,json,math

CRITERION='max_abs_q_over_p_initial_loading'
BRANCH_RULE='First 0.25 percentage-point strain excursion sets direction; five consecutive records >0.1 percentage points behind the furthest strain identify unloading. Exclude its whole numeric source stage (unless it is the first stage); otherwise stop at its first reversal record.'

def loading_branch(rows):
 if not rows:return rows
 start=rows[0][3];direction=next((1 if v[3]>start else -1 for v in rows if abs(v[3]-start)>=.25),0)
 if not direction:return rows
 furthest=0;reversal_start=-1;run=0
 for i,v in enumerate(rows):
  progress=direction*(v[3]-start)
  if progress<furthest-.1:
   if not run:reversal_start=i
   run+=1
   if run>=5:
    end=reversal_start;stage=rows[end][1]
    if isinstance(stage,(int,float)) and not isinstance(stage,bool) and stage!=rows[0][1]:
     while end>0 and rows[end-1][1]==stage:end-=1
    return rows[:end]
  else:run=0;reversal_start=-1;furthest=max(furthest,progress)
 return rows

def select_failure(rows):
 branch=loading_branch(rows);best=None;score=-1;invalid=0
 for index,v in enumerate(branch):
  q,sr=v[4],v[5];p=sr+q/3
  if not all(isinstance(x,(int,float)) and math.isfinite(x) for x in [q,sr,p,v[3]]) or p<=0:invalid+=1;continue
  ratio=abs(q/p)
  if ratio>score:best=(index,v,p);score=ratio
 if best is None:raise ValueError('No valid record with positive effective mean stress on initial loading branch')
 index,v,p=best;q,sr=v[4],v[5]
 return {'sigma_v_failure_kPa':sr+q,'sigma_h_failure_kPa':sr,'p_failure_kPa':p,'q_failure_kPa':q,'s_failure_kPa':sr+q/2,'t_failure_kPa':q/2,'failure_axial_strain_percent':v[3],'failure_abs_q_over_p':score,'failure_signed_q_over_p':q/p,'failure_numeric_source_row':v[0],'failure_stage':v[1],'failure_time_min':v[2],'failure_pore_pressure_kPa':v[6],'failure_pore_pressure_change_kPa':v[7],'failure_initial_branch_records':len(branch),'failure_source_sequence_records':len(rows),'failure_initial_branch_last_source_row':branch[-1][0],'failure_invalid_ratio_records':invalid,'failure_selected_record_index':index}

def apply_triaxial_failure(data,out):
 out=Path(out);locations=data['points']+data.get('unlocated',[])
 summaries={r['plot_test_no']:r for p in locations for r in p['rows'].get('effective_strength',[])}
 count=0;audit=[]
 for point in locations:
  for curve in point['rows'].get('triaxial_response',[]):
   no=curve['plot_test_no'];summary=summaries[no]
   if 'reported_failure_state' not in summary:
    fields=['sigma_v_failure_kPa','sigma_h_failure_kPa','p_failure_kPa','q_failure_kPa','s_failure_kPa','t_failure_kPa','failure_axial_strain_percent','failure_axial_strain_source','failure_axial_strain_sheet','failure_axial_strain_cell','source','source_sheet','source_row','stress_source_cells','selected_failure_row_reported','p_failure_reported_kPa','notes']
    summary['reported_failure_state']={k:copy.deepcopy(summary[k]) for k in fields if k in summary}
   # Keep a flat source/strain reference as well as the complete prior state.
   reported=summary['reported_failure_state']
   asset=(out/curve['curve_url']).read_bytes();rows=json.loads(asset)['rows'];chosen=select_failure(rows)
   rule='Maximum absolute q/p′ on the initial loading branch of the numerical data; finite p′ > 0; signed q retained; first retained record wins exact ties. No smoothing or interpolation.'
   chosen.update(failure_criterion=CRITERION,failure_selection_rule=rule,source=curve['source'],source_sheet=curve['source_sheet'],source_row=chosen['failure_numeric_source_row'],stress_source_cells=curve['source_cells'],failure_curve_url=curve['curve_url'],failure_source_sha256=curve['source_sha256'],failure_curve_asset_sha256=hashlib.sha256(asset).hexdigest(),failure_axial_strain_source=curve['source'],failure_axial_strain_sheet=curve['source_sheet'],failure_axial_strain_cell='',failure_strain_numeric_source_row=chosen['failure_numeric_source_row'])
   summary.update(chosen)
   summary['notes']='Uniform maximum |q/p′| failure selected from the numerical initial loading branch. Original reported failure state is retained in reported_failure_state; index properties retain their overview provenance.'
   curve.update({k:v for k,v in chosen.items() if k not in ['source','source_sheet','source_row','stress_source_cells']})
   curve['failure_summary_source']=curve['source'];curve['failure_summary_sheet']=curve['source_sheet'];curve['failure_summary_row']=chosen['failure_numeric_source_row'];curve['reported_failure_state']=copy.deepcopy(reported)
   if summary.get('consolidation_history'):curve['consolidation_history']=summary['consolidation_history']
   count+=1;audit.append({'plot_test_no':no,'response_id':curve['response_id'],'source_row':chosen['failure_numeric_source_row'],'abs_q_over_p':chosen['failure_abs_q_over_p'],'axial_strain_percent':chosen['failure_axial_strain_percent'],'excluded_from_strength_plots':bool(summary.get('plot_excluded'))})
 if count!=len(summaries):raise ValueError(f'Failure summaries/curves mismatch: {count} vs {len(summaries)}')
 data['triaxial_failure_criterion']={'id':CRITERION,'description':'Maximum |q/p′| on the initial loading branch, selected from the numerical curve assets for all triaxial specimens.','effective_mean_stress':'p′ = σ′r + q/3; only finite p′ > 0 is eligible.','tie_rule':'First retained record for an exactly equal maximum.','branch_rule':BRANCH_RULE,'computed_specimens':count,'active_specimens':sum(not x['excluded_from_strength_plots'] for x in audit),'original_reports':'Original source-selected failure states are retained per specimen in reported_failure_state. Original numerical assets and source workbooks are unchanged.','audit':audit}
 data['datasets']['effective_strength']['note']='Triaxial failure states at maximum |q/p′| on the numerical initial loading branch. Original reported states are preserved separately; sample metadata retain their overview provenance.'
 if 'strength_interpretation' in data:
  data['strength_interpretation']['failure_criterion']=data['triaxial_failure_criterion']['description']
  data['strength_interpretation']['additional_failure_summaries']='All 25 triaxial failure states are recalculated from numerical initial loading branches; prior overview and Camilla Shear_2 states are retained in reported_failure_state. Camilla specimen metadata remain matched to overview rows 15–18.'
 write_failure_audit(data,out)
 return data


def write_failure_audit(data,out):
 path=Path(out)/'exports/Hinge_triaxial_failure_max_abs_q_over_p.csv';path.parent.mkdir(exist_ok=True)
 fields=['plot_test_no','location_id','sample','test_id','sample_state','consolidation_history','depth_m','failure_criterion','failure_abs_q_over_p','failure_signed_q_over_p','failure_axial_strain_percent','sigma_v_failure_kPa','sigma_h_failure_kPa','p_failure_kPa','q_failure_kPa','s_failure_kPa','t_failure_kPa','failure_stage','source','source_sheet','source_row','failure_initial_branch_records','failure_initial_branch_last_source_row','plot_excluded','reported_p_failure_kPa','reported_q_failure_kPa','reported_failure_strain_percent','reported_source','reported_source_sheet','reported_source_row']
 records=[r for p in data['points']+data.get('unlocated',[]) for r in p['rows'].get('effective_strength',[])]
 with path.open('w',newline='',encoding='utf-8-sig') as f:
  writer=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');writer.writeheader()
  for r in sorted(records,key=lambda r:r['plot_test_no']):
   old=r['reported_failure_state'];writer.writerow({**r,'reported_p_failure_kPa':old.get('p_failure_kPa'),'reported_q_failure_kPa':old.get('q_failure_kPa'),'reported_failure_strain_percent':old.get('failure_axial_strain_percent'),'reported_source':old.get('source'),'reported_source_sheet':old.get('source_sheet'),'reported_source_row':old.get('source_row')})
 data['triaxial_failure_criterion']['audit_url']='exports/Hinge_triaxial_failure_max_abs_q_over_p.csv'
