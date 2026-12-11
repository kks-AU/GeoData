"""Read-only, source-traceable oedometer PDF and triaxial curve extraction."""
from pathlib import Path
import collections, hashlib, json, math, re
import openpyxl
from pypdf import PdfReader

COLUMNS=['source_row','stage','time_min','axial_strain_percent','q_kPa','sigma_r_eff_kPa','pore_pressure_kPa','excess_pore_pressure_kPa']
def num(v):
 return float(v) if isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v) else None
def norm(v):return re.sub(r'[^A-Z0-9]','',str(v).upper())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read_rows(p,sheet=None):
 w=openpyxl.load_workbook(p,data_only=True,read_only=True)
 s=w[sheet] if sheet else w.worksheets[0]
 title=s.title;rows=list(s.values);w.close();return title,rows

def extract_oedometer(site,data):
 folder=site/'Lab testing/Oedometer/2016 Thomas Simonsen Phd/TFHinge_Oed_Swell'
 sources=[folder/f for f in ['TFSP6_lab_21C_10mut_kons_bilag_uk.pdf','TFSP6_lab_21D_10mut_kons_bilag_uk.pdf',*[f'TFSP9_IL_25{x}_oedometer_test.pdf' for x in 'ABCD']]]
 sources.append(site/'Lab testing/Oedometer/2023 Geo-COWI/207165.R1.pdf')
 records=[];audit=[]
 for p in sources:
  for page,t in enumerate((page.extract_text() or '' for page in PdfReader(p).pages),1):
   if 'Test parameters' not in t or 'Bor. No.' not in t:continue
   lines=t.split('Test parameters',1)[1].split('Bor. No.',1)[0].splitlines();stages=[]
   for line in lines:
    if re.match(r'^\s*\*{0,2}\s*\d+(?:[.,]\d+)?\s+[-\d]',line) and not re.search('[a-zA-DF-Za-df-z]',line):
     tokens=re.findall(r'[-+]?\d+(?:[.,]\d+)?(?:E[-+]?\d+)?',line)
     if len(tokens)>=3:stages.append((line,tokens))
   valid=next(((i,line,tokens) for i,(line,tokens) in enumerate(stages,1) if len(re.findall(r'\d(?:\.\d+)?E[-+]\d+',line))==2 and not line.lstrip().startswith('*')),None)
   if not valid:continue
   i,line,tokens=valid;cv,k=[float(x) for x in re.findall(r'\d(?:\.\d+)?E[-+]\d+',line)]
   bh=re.search(r'Bor\. No\.\s*(\S+)',t).group(1);depth=float(re.search(r'Dep(?:ht|th):?\s*([\d.,]+)',t).group(1).replace(',','.'));lab=re.search(r'Lab\. No\.\s*(\S+)',t).group(1)
   target=bh;note=''
   if p.name.startswith('TFSP9_IL_25D'):
    target='TFSP9';note='PDF header reports TFSP6; filename and site overview Lab test data row 32 identify TFSP9, specimen 25D at 11.6 m. Source header retained.'
   if bh.startswith('TSH.'):
    target=next(p['name'] for p in data['points'] if any(r.get('sample')==lab and 'GEO' in r.get('laboratory','').upper() and r.get('test_type','').strip().startswith('IL') and norm(p['name']).startswith(norm(bh)) for r in p['rows'].get('lab',[])))
   enclosure=re.search(r'Enc\.\s*(1\.3\.\d)',t);enclosure=enclosure.group(1) if enclosure else None
   rec={'location_id':target,'depth_m':depth,'sample':lab,'test_id':lab+((' · '+enclosure) if enclosure else ''),'test_type':'IL oedometer','sample_state':'Intact','laboratory':'GEO–COWI (2023)' if enclosure else 'Thomas Simonsen / GEO (2016)','cv_m2_s':cv,'k_m_s':k,'cv_1e7':cv*1e7,'k_1e11':k*1e11,'stage_number':i,'sigma_v_stage_kPa':float(tokens[0].replace(',','.')),'sigma_50_kPa':float(tokens[-3]),'source':str(p.relative_to(site)),'source_sheet':f'PDF page {page}','source_page':page,'source_row':i,'source_table':'Test parameters','source_table_row':line.strip(),'source_sha256':digest(p),'source_borehole_reported':bh,'temperature_C':22 if enclosure else 25,'interpretation_method':'Report: cv from sqrt(t); k calculated by laboratory at reported temperature. Values copied from the first stage reporting both coefficients.','notes':note,'enclosure':enclosure,'skipped_stages':[v[0].strip() for v in stages[:i-1]]}
   records.append(rec)
 # 21A/B have no summary PDF; their time-curve reports explicitly give both values.
 for lab in ['21A','21B']:
  p=sorted(folder.rglob(f'TFSP6_{lab}_time_curves.pdf'),key=lambda p:(len(p.parts),str(p)))[0]
  for page,t in enumerate((page.extract_text() or '' for page in PdfReader(p).pages),1):
   a=re.search(r'cv BS 1377 \(ck\)\s*:\s*([\d.E+-]+)',t);b=re.search(r'\nk\s*:\s*([\d.E+-]+)',t)
   if not (a and b):continue
   cv,k=float(a[1]),float(b[1]);stage=int(re.search(r'Level no\s*:\s*(\d+)',t)[1]);stress=float(re.search(r'Load Level\s*:\s*([\d.]+)',t)[1]);overview=next(r for p in data['points'] if p['name']=='TFSP6' for r in p['rows'].get('lab',[]) if r.get('test_id')==lab)
   records.append({'location_id':'TFSP6','depth_m':overview['depth_m'],'sample':lab,'test_id':lab,'test_type':'IL oedometer','sample_state':'Intact','laboratory':'Thomas Simonsen / GEO (2016)','cv_m2_s':cv,'k_m_s':k,'cv_1e7':cv*1e7,'k_1e11':k*1e11,'stage_number':stage,'sigma_v_stage_kPa':stress,'sigma_50_kPa':None,'source':str(p.relative_to(site)),'source_sheet':f'PDF page {page}','source_page':page,'source_row':stage,'source_table':'Time-curve results','source_table_row':a[0]+'; '+b[0].strip(),'source_sha256':digest(p),'source_borehole_reported':'TFSP6','temperature_C':None,'interpretation_method':'Report: cv BS 1377 (ck), sqrt(t) time-curve construction; reported laboratory k. No recalculation or temperature correction.','notes':f'Specimen depth from site overview Lab test data row {overview["source_row"]}; time-curve PDF gives borehole, lab number and load level but no depth.','depth_source':'Test site hinge_overview_v4.xlsx','depth_source_sheet':'Lab test data','depth_source_row':overview['source_row'],'skipped_stages':[]});break
 for p in sorted(folder.glob('*swell_test.pdf')):
  audit.append({'source':str(p.relative_to(site)),'status':'No numerical cv or k reported; swelling pressures alone are not substituted.'})
 return records,audit

def apply_lab_responses(data,site,out):
 """Idempotent; rebuild only these additions, leaving all older records intact."""
 out=Path(out);site=Path(site);asset=out/'assets/lab-response';asset.mkdir(parents=True,exist_ok=True)
 for p in data['points']+data.get('unlocated',[]):
  p['rows'].pop('oedometer_hydraulic',None);p['rows'].pop('triaxial_response',None)
 oeds,audit=extract_oedometer(site,data)
 byname={p['name']:p for p in data['points']+data.get('unlocated',[])}
 def attach(key,rec):
  name=rec['location_id'];p=byname.get(name)
  if p is None:
   p={'name':name,'category':'Unlocated study record','x':None,'y':None,'zone':None,'rows':{},'files':[],'tags':['Triaxial reconstituted specimens'],'coordinateSource':'No confirmed QGIS match for laboratory specimen identifier'};data.setdefault('unlocated',[]).append(p);byname[name]=p
  p['rows'].setdefault(key,[]).append(rec)
  for source in [rec['source'],rec.get('raw_source')]:
   if source and not any(f['path']==source for f in p['files']):p['files'].append({'path':source,'label':Path(source).name,'association':'Recorded source for '+key})
 for rec in oeds:attach('oedometer_hydraulic',rec)
 summaries=[(p['name'],r) for p in data['points']+data.get('unlocated',[]) for r in p['rows'].get('effective_strength',[])]
 curves=[]
 def add_curve(rec,rows):
  if rec.get('sample_state')=='Recon':rec.update(source_sample_state='Recon (site overview)',sample_state='Reconstituted')
  if not rows:raise ValueError('No curve points '+rec['test_id'])
  rec.update(response_id=rec['response_id'],n_points=len(rows),columns=COLUMNS,curve_url='assets/lab-response/'+rec['response_id']+'.json',source_row=rows[0][0],source_row_end=rows[-1][0],strain_min=min(r[3] for r in rows),strain_max=max(r[3] for r in rows),q_min=min(r[4] for r in rows),q_max=max(r[4] for r in rows),p_initial_kPa=rows[0][5]+rows[0][4]/3)
  (out/rec['curve_url']).write_text(json.dumps({'columns':COLUMNS,'rows':rows},separators=(',',':'),allow_nan=False))
  curves.append(rec);attach('triaxial_response',rec)
 root=site/'Lab testing/Triaxial testing'
 # The supplied workbooks mark the exact shearing row range and provide adjusted axial strain.
 for path in sorted((root/'2023 Geo_COWI').glob('*.xlsm')):
  print('GEO',path.name,flush=True);w=openpyxl.load_workbook(path,data_only=True,read_only=True);s=w['calc data'];calc=list(s.values);a,b=int(calc[3][3]),int(calc[4][3]);raw=list(w['Rådata'].values);lab=str(raw[3][1]);bh=str(raw[1][1]);name,summary=next((name,r) for name,r in summaries if r['sample']==lab and 'GEO' in r['laboratory'].upper() and norm(name).startswith(norm(bh)))
  rows=[];t0=raw[a-1][1];u0=raw[a-1][7]
  for i in range(a,b+1):
   r=raw[i-1];c=calc[i-1]
   if all(num(x) is not None for x in [c[2],r[3],r[4],r[7],c[1]]):rows.append([i,'shear',(r[1]-t0)*1440,c[2],r[3],r[4],r[7],c[1]])
  rec={**summary,'location_id':name,'response_id':'geo2023_'+norm(bh)+'_'+lab,'test_id':bh+' · '+lab,'depth_m':summary['depth_m'],'source':str(path.relative_to(site)),'raw_source':str(next((root/'2023 Geo_COWI').rglob(path.stem+'.csv')).relative_to(site)),'source_sheet':'Rådata + calc data','source_cells':'Rådata B,D,E,H; calc data B,C; shear markers calc data D4:D5','source_sha256':digest(path),'selection_rule':f'Source-defined shearing interval, workbook rows {a}–{b}; post-test dismantling excluded.','strain_definition':'Source calc data column C: additional axial strain corrected for end-of-consolidation height; source formula uses the next raw strain row. Values retained as supplied.','stress_definition':'Area-corrected deviator stress from Rådata D; radial effective stress from E.','pore_definition':'Rådata H minus its value at source shearing start (calc data B).','depth_raw_m':raw[2][1],'notes':'Depth/location from matching specimen in overview, not the zero placeholders in some raw headers.','laboratory':'GEO–COWI (2023)'}
  add_curve(rec,rows);w.close()
 # Mark/Anders: use their final processed shear sheets; no errors are repaired silently.
 sheets={'AC1':'Shear (rent)','AC2':'Shear (modif)','AC3':'Shear (modif)','LE1':'Shear (modif)','AE2':'Shear ','AE3':'Shear','AE5':'Shear Samlet og korrigeret'}
 for lab,sheet in sheets.items():
  path=next((root/'2018 Mark og Anders MSc/Triaxial CU excel files/CD - Triax - Excel').glob(lab+' - Databehandling*.xlsx'));print('MA',lab,flush=True);title,rs=read_rows(path,sheet);name,summary=next((name,r) for name,r in summaries if r['test_id']==lab);off=-1 if lab=='LE1' else 0;rows=[];u0=None
  for i,r in enumerate(rs,1):
   if i<5:continue
   eps,q,u,sr=r[3+off],r[7+off],r[8+off],r[9+off]
   if any(num(v) is None for v in [eps,q,u,sr,r[2+off]]):continue
   if u0 is None:u0=u
   rows.append([i,'shear',r[2+off],eps,q,sr-u,u,u-u0])
  add_curve({**summary,'location_id':name,'response_id':'ma_'+lab,'source':str(path.relative_to(site)),'source_sheet':title,'source_cells':('C,G,H,I' if off else 'D,H,I,J')+' (strain, corrected q, pore pressure, total radial stress)','source_sha256':digest(path),'selection_rule':'Finite data rows in the source author’s final processed shear sheet, including recorded pauses/reversals. Source notes about errors remain applicable.','strain_definition':'Source shear-phase axial strain, signed; no absolute-value conversion.','stress_definition':'Source corrected deviator stress; radial effective stress = total radial stress minus measured pore pressure.','pore_definition':'Measured pore pressure minus first valid shear-row pressure.','notes':'Author’s cleaned/modified worksheet used as supplied. No smoothing, synthetic correction or removal of remaining jumps.'},rows)
 # Camilla: raw numerical shear columns embedded in the processed workbooks, including four specimens categorised as reconstituted by the site owner.
 for path in sorted((root/'2019 Camilla Gillibrand MSc').rglob('CU*.xlsx')):
  print('Camilla',path.name,flush=True);title,rs=read_rows(path,'Shear_1');intact='Int' in path.stem;code=path.stem.removeprefix('CU_').removesuffix('_data');summary=next((r for name,r in summaries if r['test_id']=='B3_intact'),{}) if intact else {};name='TSH.B3-B' if intact else 'Camilla 2019 · '+code+' (reconstituted)';rows=[];u0=None
  for i,r in enumerate(rs,1):
   if i<6 or any(num(v) is None for v in r[:10]):continue
   if u0 is None:u0=r[7]
   rows.append([i,'shear',r[1],r[2],r[6],r[8]-r[7],r[7],r[7]-u0])
  add_curve({**summary,'location_id':name,'response_id':'camilla_'+norm(code),'test_id':code,'test_type':'CIUC','sample_state':'Intact' if intact else 'Reconstituted','source_sample_state':None if intact else 'Rmld (source file/folder naming)','specimen_state_note':'' if intact else 'Categorised as reconstituted at the site owner’s direction (11 December 2026); original source file and specimen codes are retained.','depth_m':summary.get('depth_m'),'laboratory':'Camilla Gillibrand (2019)','source':str(path.relative_to(site)),'source_sheet':title,'source_cells':'B,C,G,H,I (time, strain, corrected q, pore pressure, radial total stress)','source_sha256':digest(path),'selection_rule':'Finite numeric rows in Shear_1; labelled incorrect raw shear acquisition is not used.','strain_definition':'Source shear-phase axial strain, signed.','stress_definition':'Source corrected deviator stress; radial effective stress = total radial stress minus measured pore pressure.','pore_definition':'Measured pore pressure minus first valid shear-row pressure.','notes':'' if intact else 'Specimen code is a laboratory identifier. No QGIS coordinate or individual borehole depth is inferred.'},rows)
 # Astrid/Victor: column names determine indices; they differ between workbooks.
 mappings={'data_SM-I-5,0-5,6-CID.xlsx':'T10','data_SM-I_6,4-7,2-CIU.xlsx':'T09','data_SM-R-NC-200-CIU.xlsx':'T11','data_SM-R-OC5-100-CIU.xlsx':'T12','data_SM-R-OC7-100-CIU.xlsx':'T13'}
 for filename,no in mappings.items():
  path=root/'2022 Astrid and Victor MSc'/filename;print('GDS',filename,flush=True);w=openpyxl.load_workbook(path,data_only=True,read_only=True);s=w.worksheets[0];it=iter(s.values);head=next(it);idx={v:i for i,v in enumerate(head)};name,summary=next((name,r) for name,r in summaries if r['plot_test_no']==no);rows=[];pending=[];shearing=False;u0=None;t0=None;stage_start=None
  for i,r in enumerate(it,2):
   if num(r[idx['StageNumber']]) is None:continue
   stage=int(r[idx['StageNumber']]);eps=num(r[idx['AxialStrainShear_pct']]);q=num(r[idx['corrDevStress_kPa']]);u=num(r[idx['PorePressure_kPa']]);sr=num(r[idx['RadialPressure_kPa']]);t=num(r[idx['TimeSinceStartOfTest_s']])
   if stage!=stage_start:pending=[];stage_start=stage
   if not shearing:
    pending.append((i,stage,t,eps,q,sr,u))
    if eps is None or abs(eps)<1e-8:continue
    shearing=True;candidates=pending
   else:candidates=[(i,stage,t,eps,q,sr,u)]
   for row,st,time,e,dev,rad,pressure in candidates:
    if any(v is None for v in [time,e,dev,rad,pressure]):continue
    if u0 is None:u0=pressure;t0=time
    rows.append([row,st,(time-t0)/60,e,dev,rad-pressure,pressure,pressure-u0])
  rec={**summary,'location_id':name,'response_id':'av2022_'+no,'test_id':filename.removeprefix('data_').removesuffix('.xlsx'),'source':str(path.relative_to(site)),'source_sheet':s.title,'source_cells':'Named columns: StageNumber, TimeSinceStartOfTest_s, AxialStrainShear_pct, corrDevStress_kPa, RadialPressure_kPa, PorePressure_kPa','source_sha256':digest(path),'selection_rule':'From the first stage with non-zero source AxialStrainShear_pct, retaining that entire stage and all subsequent recorded stages (rate steps, pauses and load reversals included).','strain_definition':'Source AxialStrainShear_pct; not reset at each rate stage.','stress_definition':'Source corrected deviator stress; radial effective stress = RadialPressure_kPa minus PorePressure_kPa.','pore_definition':'PorePressure_kPa minus first retained shear-stage value. This is measured change Δu; in drained CID it is not assumed to be excess above back pressure.','notes':'All available shear-sequence measurements retained, including later unloading/reloading. Isolated source jumps are not silently filtered.','laboratory':'Astrid & Victor (2022)'}
  add_curve(rec,rows);w.close()
 data['datasets']['oedometer_hydraulic']={'label':'Oedometer first measured stage','fields':{'cv_m2_s':'Coefficient of consolidation cv (m²/s)','k_m_s':'Hydraulic conductivity k (m/s)'},'mode':'points','note':'First valid reported stage per specimen/test; not an in-situ permeability measurement. Stresses, laboratory temperature, source page and skipped stages retained.'}
 data['datasets']['triaxial_response']={'label':'Triaxial shear curves','fields':{},'mode':'line','note':'Full available numerical shear-sequence records. State, specimen identity, source sheet/row and stage selection are retained; intact and reconstituted specimens are separate; source specimen labels are retained in provenance.'}
 data['lab_response_coverage']={'oedometer_count':len(oeds),'curve_count':len(curves),'curve_points':sum(r['n_points'] for r in curves),'oedometer_omissions':audit,'columns':COLUMNS}
 data['unmapped']=[{'identifier':p['name'],'dataset':', '.join(p['rows'])} for p in data.get('unlocated',[])]
 apply_oedometer_compression(data,site,out)
 print(json.dumps(data['lab_response_coverage'],ensure_ascii=False),flush=True)


def apply_oedometer_compression(data,site,out):
 """Reported stage points in acquisition order; void ratio is explicitly derived."""
 site=Path(site);out=Path(out);count=0
 for p in data['points']+data.get('unlocated',[]):p['rows'].pop('oedometer_compression',None)
 cache={}
 for p in data['points']:
  for rec in p['rows'].get('oedometer_hydraulic',[]):
   path=site/rec['source'];rows=[];e0=None;depth=rec['depth_m'];source=rec['source'];sheet=rec['source_sheet'];extra=''
   if rec['sample'] in ['21A','21B']:
    lab=rec['sample'];folder=site/'Lab testing/Oedometer/2016 Thomas Simonsen Phd/TFHinge_Oed_Swell';path=sorted(folder.rglob(f'TFSP6_lab_{lab}_10mut_kons_bilag_uk.xlsx'),key=lambda p:(len(p.parts),str(p)))[0]
    w=openpyxl.load_workbook(path,data_only=True,read_only=True);s=w['Data til plot'];values=list(s.values);initial=w['Bilag'];e0=num(initial['L36'].value);depth=num(values[31][1]);source=str(path.relative_to(site));sheet='Data til plot';extra='Initial void ratio from Bilag!L36. This workbook’s reported ε100 overrides the first stage to εfinal; time-curve PDF coefficients are retained separately in the cv/k profiles.'
    for i,r in enumerate(values,1):
     if i<4 or i>=30 or any(num(v) is None for v in r[:3]) or r[0]<=0:continue
     ev=r[2];rows.append([i,len(rows)+1,r[0],ev,e0-(1+e0)*ev/100 if e0 is not None else None,r[1],'ε100 set to εfinal' if str(r[3]).lower()=='x' else ''])
    w.close()
   else:
    if path not in cache:cache[path]=PdfReader(path)
    t=cache[path].pages[rec['source_page']-1].extract_text();m=re.search(r'e0\s+([-+]?\d+(?:[.,]\d+)?)\s',t);e0=float(m[1].replace(',','.')) if m else None
    block=t.split('Test parameters',1)[1].split('Bor. No.',1)[0]
    for line in block.splitlines():
     if not re.match(r'^\s*\*{0,2}\s*\d+(?:[.,]\d+)?\s+[-\d]',line) or re.search('[a-zA-DF-Za-df-z]',line):continue
     tokens=re.findall(r'[-+]?\d+(?:[.,]\d+)?(?:E[-+]?\d+)?',line)
     if len(tokens)<3:continue
     stress,final,ev=[float(v.replace(',','.')) for v in tokens[:3]];stage=len(rows)+1;rows.append([stage,stage,stress,ev,e0-(1+e0)*ev/100 if e0 is not None else None,final,'**' if line.lstrip().startswith('**') else '*' if line.lstrip().startswith('*') else ''])
    extra='Reported ε100 retained, including marked stages where the report sets ε100 = εfinal. Initial e0 is read from the same PDF page.'
   if not rows:raise ValueError('Missing oedometer stage points '+rec['test_id'])
   rid='oed_'+norm(p['name'])+'_'+norm(rec['test_id']);url='assets/lab-response/'+rid+'.json';cols=['source_row','stage','sigma_v_eff_kPa','vertical_strain_100_percent','void_ratio_from_strain_100','vertical_strain_final_percent','source_stage_qualifier']
   (out/url).write_text(json.dumps({'columns':cols,'rows':rows},separators=(',',':'),allow_nan=False))
   meta={'location_id':p['name'],'response_id':rid,'response_family':'oedometer','test_id':p['name']+' · '+rec['test_id'],'sample':rec['sample'],'sample_state':'Intact','test_type':'IL oedometer','laboratory':rec['laboratory'],'depth_m':depth,'source':source,'source_sheet':sheet,'source_page':rec.get('source_page') if source.endswith('.pdf') else None,'source_row':rows[0][0],'source_row_end':rows[-1][0],'source_cells':'Reported stage columns σ′v, εfinal, ε100; initial void ratio e0','source_sha256':digest(path),'n_points':len(rows),'columns':cols,'curve_url':url,'initial_void_ratio':e0,'void_ratio_status':'Derived from e0 and reported ε100, assuming constant solid volume.' if e0 is not None else 'Not available: source e0 is missing / formula error; strain curve remains available.','selection_rule':'Every reported compression stage in original loading/unloading/reloading order. No sorting by stress and no interpolation of missing stages.','strain_definition':'Reported ε100 in percent; final strain is retained alongside it in CSV.','stress_definition':'Reported applied effective vertical stress σ′v (kPa), not σ′50.','pore_definition':'Not applicable to oedometer stage curves.','notes':' '.join([rec.get('notes',''),extra]),'e0_source':source+' · '+('Bilag!L36' if source.endswith('.xlsx') else sheet)}
   p['rows'].setdefault('oedometer_compression',[]).append(meta);count+=1
   if not any(f['path']==source for f in p['files']):p['files'].append({'path':source,'label':Path(source).name,'association':'Recorded oedometer compression curve source'})
 data['datasets']['oedometer_compression']={'label':'Oedometer compression stage curves','fields':{},'mode':'line','note':'Stage-point curves; stress order retained. ε100 reported; void ratio derived from the same specimen’s e0 and ε100. Missing e0 is not filled from another specimen.'}
 data['lab_response_coverage']['compression_count']=count

if __name__=='__main__':
 import argparse
 from workspace_paths import resolve_site
 ap=argparse.ArgumentParser();ap.add_argument('--site',type=Path);args=ap.parse_args();out=Path(__file__).resolve().parent;d=json.loads((out/'data.json').read_text());apply_lab_responses(d,resolve_site(args.site),out)
 from strength_interpretation import apply_strength_interpretation
 apply_strength_interpretation(d,resolve_site(args.site))
 from sample_metadata import apply_sample_metadata
 apply_sample_metadata(d,resolve_site(args.site))
 from triaxial_failure import apply_triaxial_failure
 apply_triaxial_failure(d,out)
 from overview_catalogue import apply_parameter_overview
 apply_parameter_overview(d)
 (out/'data.json').write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'),allow_nan=False))
 from import_hinge import render
 render(d)
