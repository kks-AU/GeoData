"""Match specimen metadata to explicit rows in Test site hinge_overview_v4.

Failure states retain their numerical or reported source independently of specimen
metadata. Parent sample numbers, laboratory specimen codes and metadata cell
references are separate.
"""
from pathlib import Path
import math,re
import openpyxl

def norm(value):
 return re.sub(r'[^A-Z0-9]','',str(value or '').upper()).replace('TSHBH','TSHB')

def numeric(value):
 return float(value) if isinstance(value,(int,float)) and math.isfinite(value) else None

def apply_sample_metadata(data,site):
 path=Path(site)/'Test site hinge_overview_v4.xlsx'
 w=openpyxl.load_workbook(path,data_only=True,read_only=True)
 rows={i:list(r) for i,r in enumerate(w['Lab test data'].values,1) if i>=7 and r[0] is not None};w.close()
 points={norm(p['name']):p for p in data['points']}
 # Source file B2.1 omits the Rmld suffix present in the overview specimen code.
 camilla={norm(r[2]).removesuffix('RMLD'):(i,r) for i,r in rows.items() if 'Camilla' in str(r[60]) and 'CIU' in str(r[8])}
 summaries={r['plot_test_no']:r for p in data['points']+data.get('unlocated',[]) for r in p['rows'].get('effective_strength',[])}
 failure_by_overview={}
 for summary in summaries.values():
  row=summary.get('overview_row')
  if row is None and summary.get('source')==path.name and summary.get('source_sheet')=='Lab test data':row=summary['source_row']
  if row is None and summary.get('failure_summary_origin'):
   m=camilla.get(norm(summary.get('test_id')).removesuffix('RMLD'));row=m[0] if m else None
  if row is not None:failure_by_overview[row]=summary
 moved=[];matches=0
 for p in list(data['points']+data.get('unlocated',[])):
  for dataset in ['effective_strength','shear_strength','triaxial_response']:
   for rec in list(p['rows'].get(dataset,[])):
    match=None;is_camilla=rec.get('response_id','').startswith('camilla_') or rec.get('failure_summary_origin')=='Camilla Shear_2 selected failure'
    if is_camilla:
     code=norm(rec.get('test_id')).removesuffix('RMLD');match=camilla.get({'B3INT':'B3INTACT'}.get(code,code))
    elif rec.get('overview_source')==path.name and rec.get('overview_row') in rows:
     row=rec['overview_row'];match=(row,rows[row])
    elif rec.get('source')==path.name and rec.get('source_sheet')=='Lab test data':
     row=rec.get('source_row');match=(row,rows[row]) if row in rows else None
    elif dataset=='triaxial_response' and rec.get('plot_test_no') in summaries:
     summary=summaries[rec['plot_test_no']];row=summary.get('overview_row',summary.get('source_row'))
     match=(row,rows[row]) if row in rows else None
    if match is None:continue
    i,r=match;matches+=1
    if dataset=='triaxial_response' and i in failure_by_overview:
     failure=failure_by_overview[i];rec['plot_test_no']=failure['plot_test_no']
     for field in ['p_failure_kPa','q_failure_kPa','s_failure_kPa','t_failure_kPa']:rec[field]=failure[field]
     rec.update(failure_summary_source=failure['source'],failure_summary_sheet=failure['source_sheet'],failure_summary_row=failure['source_row'],failure_selection_rule=failure.get('failure_selection_rule') or ('Source-selected Camilla Shear_2 failure-summary cells, referencing the author-selected numerical row; no new maximum chosen.' if failure.get('failure_summary_origin') else 'Reported overview v4 failure stresses (AC/AD); no common maximum-q or stress-ratio criterion imposed by viewer.'))
    rec.update(overview_source=path.name,overview_sheet='Lab test data',overview_row=i,
      overview_borehole=str(r[0]),overview_sample_id=str(r[1]) if r[1] is not None else '',overview_lab_id=str(r[2]) if r[2] is not None else '',
      overview_test_zone=r[3],soil_description=r[4],sample_description=r[5],sample_colour=r[6],specimen_dimensions=r[10],apparatus=r[11],cell_type=r[12],water_type=r[13],
      w0_percent=numeric(r[18]),wp_percent=numeric(r[20]),PI_percent=numeric(r[22]),gamma_kN_m3=numeric(r[23]),initial_void_ratio=numeric(r[17]),specific_gravity_reported=r[24],
      metadata_source_cells=f'A{i}:H{i};K{i}:Z{i};AJ{i};BI{i}')
    failure=failure_by_overview.get(i,rec)
    if rec.get('failure_criterion'):
     pass # Computed failure strain/source are separate from overview specimen metadata.
    elif is_camilla and failure.get('failure_axial_strain_source'):
     for field in ['failure_axial_strain_percent','failure_axial_strain_source','failure_axial_strain_sheet','failure_axial_strain_cell']:rec[field]=failure.get(field)
    else:
     rec.update(failure_axial_strain_percent=numeric(r[35]),failure_axial_strain_source=path.name,failure_axial_strain_sheet='Lab test data',failure_axial_strain_cell=f'AJ{i}')
    # The table displays the parent sample and lab specimen as separate identifiers.
    rec['sample']=rec['overview_sample_id']
    rec['wl_percent']=numeric(r[21]);rec['wl_reported']=str(r[21]) if r[21] is not None else None
    rec['calcite_percent']=numeric(r[25]);rec['index_source']=path.name;rec['index_source_cells']=f'V{i};Z{i}'
    if is_camilla:
     rec['depth_m']=numeric(r[7]);rec['depth_reported']=str(r[7])
     target=points.get(norm(r[0]))
     if target is None:raise ValueError('No QGIS borehole matches overview '+str(r[0]))
     rec['location_id']=target['name'];rec['metadata_location_match']=f'Overview A{i} ({r[0]}) matched to existing QGIS borehole {target["name"]}; depth from H{i}. No coordinate inferred.'
     if rec.get('notes')=='Specimen code is a laboratory identifier. No QGIS coordinate or individual borehole depth is inferred.':rec['notes']=rec['metadata_location_match']
     if p is not target:
      p['rows'][dataset].remove(rec);target['rows'].setdefault(dataset,[]).append(rec);moved.append((rec.get('plot_test_no',rec.get('response_id')),target['name']))
      for f in p.get('files',[]):
       if not any(x['path']==f['path'] for x in target['files']):target['files'].append(dict(f))
  p['rows']={k:v for k,v in p['rows'].items() if v}
 data['unlocated']=[p for p in data.get('unlocated',[]) if p['rows']]
 data['unmapped']=[{'identifier':p['name'],'dataset':', '.join(p['rows'])} for p in data.get('unlocated',[])]
 data['sample_metadata']={'source':path.name,'sheet':'Lab test data','matched_records':matches,'matched_camilla':'B1_rmld → TSH.B1-B; B2.1_rmld → TSH.B2-B; B2.2_rmld → TSH.B2-A; B3_rmld → TSH.B3-B. Parent sample 17A, depth 8.35 m, overview rows 15–18.','missing_values':'Blank cells remain unreported; values are not copied from another specimen or depth. AC1–AC3 liquid limits and depths were already present; their overview calcite cells Z7:Z9 are blank.','parent_sample_identifiers':'Column B is the parent sample number; column C is the laboratory specimen/test identifier. Both are displayed.'}
 if 'strength_interpretation' in data and 'triaxial_failure_criterion' not in data:data['strength_interpretation']['additional_failure_summaries']='Four reconstituted Camilla 2019 Shear_2 failure summaries T22–T25. Borehole, depth and index properties matched by specimen code to overview Lab test data rows 15–18; original stress sources retained.'
