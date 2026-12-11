"""Read-only Hinge AGS/GeoGIS/workbook import. Original research files are never modified."""
from pathlib import Path
import argparse,csv,io,json,math,re,collections,datetime
import openpyxl
from workspace_paths import resolve_site
from site_analysis import apply_analysis
OUT=Path(__file__).resolve().parent

def number(v):
 if v is None or isinstance(v,bool):return None
 try:
  x=float(str(v).replace(',','.'));return x if math.isfinite(x) else None
 except (ValueError,TypeError):return None

def norm(n):return re.sub(r'[^A-Z0-9]','',str(n).upper()).replace('TSHBH','TSHB')

def workbook(path,sheet=None):
 w=openpyxl.load_workbook(path,data_only=True,read_only=True)
 s=w[sheet] if sheet else w.active
 result=(s.title,list(s.values));w.close();return result

def parse_ags(path):
 raw=path.read_bytes()
 try:text=raw.decode('utf-8-sig')
 except UnicodeDecodeError:text=raw.decode('cp1252')
 groups={};group=None
 reader=csv.reader(io.StringIO(text))
 for row in reader:
  if not row:continue
  kind=row[0]
  if kind=='GROUP':group=row[1];groups[group]={'rows':[],'headings':[],'units':{}}
  elif kind=='HEADING':groups[group]['headings']=row[1:]
  elif kind=='UNIT':groups[group]['units']=dict(zip(groups[group]['headings'],row[1:]))
  elif kind=='DATA':groups[group]['rows'].append({**dict(zip(groups[group]['headings'],row[1:])),'source_row':reader.line_num})
 return groups

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--site',type=Path);args=ap.parse_args();site=resolve_site(args.site)
 base=json.loads((OUT/'data.json').read_text());points={p['name']:p for p in base['points']};aliases={}
 for p in points.values():
  p['rows']={};p.pop('borehole',None);p.pop('stratigraphy_note',None)
  for n in p['name'].split('/'):aliases[norm(n)]=p['name']
 issues=[];unlocated={};imports=[];datasets={}
 def meta(key,label,fields,mode='points',note=''):
  datasets[key]={'label':label,'fields':fields,'mode':mode,'note':note}
 def target(identifier):
  match=aliases.get(norm(identifier))
  if match:return points[match]
  n=str(identifier or 'Unspecified');return unlocated.setdefault(n,{'name':n,'category':'Unlocated study record','x':None,'y':None,'tags':[],'rows':{},'files':[],'coordinateSource':'No confirmed QGIS match'})
 def add(key,identifier,record,source,sheet='',row=None):
  record={'location_id':str(identifier),**record,'source':str(source),'source_sheet':sheet,'source_row':row}
  target(identifier)['rows'].setdefault(key,[]).append(record)
 def rel(f):return str(f.relative_to(site))
 def read(f,sheet=None):
  print('Reading',rel(f),sheet or '',flush=True);title,rows=workbook(f,sheet);imports.append({'source':rel(f),'sheet':title,'source_rows':len(rows)});return title,rows
 fields_cpt={'qt_MPa':'Corrected cone resistance qt (MPa)','qc_MPa':'Cone resistance qc (MPa)','fs_kPa':'Sleeve friction fs (kPa)','u2_MPa':'Pore pressure u2 (MPa)','Rf_percent':'Friction ratio Rf (%)'}
 meta('cpt','CPT / CPTu',fields_cpt,'line','Measured / workbook-supplied values. Sleeve friction converted from MPa to kPa. Negative readings are retained; cached formula errors remain missing.')
 meta('seismic','SCPT seismic',{'Vs_m_s':'Shear-wave velocity Vs (m/s)','G0_MPa':'Small-strain shear modulus G0 (MPa)','gamma_kN_m3':'Unit weight used for G0 (kN/m³)'},'line','G0 is an existing derived value from the seismic extraction; see extraction notes.')
 meta('dmt_raw','DMT raw readings',{'A_bar':'A reading (bar)','B_bar':'B reading (bar)'},'points','Readings with B >20 or rupture marks are retained in tables and excluded from numeric profiles. DMT1a has no confirmed coordinate and appears in unlocated records.')
 meta('dmt_interpreted','DMT interpreted (existing analysis)',{'p0_kPa':'Corrected p0 (kPa)','p1_kPa':'Corrected p1 (kPa)','Kd':'Horizontal stress index KD (–)','Id':'Material index ID (–)','su_kPa':'Correlated undrained strength (kPa)','OCR':'Correlated OCR (–)','K0':'Correlated K0 (–)'},'points','Existing MATLAB reduction: gamma 19/16.6 kN/m³, interface 3.2 m, GWT 0.8 m, recorded membrane corrections; strength/OCR/K0 screened to ID <1.2. These are correlations, not direct measurements. B >20 and rupture rows excluded from numeric plots.')
 meta('vane','Field vane',{'cfv_kPa':'Intact vane strength cfv (kPa)','crv_kPa':'Remoulded vane strength crv (kPa)','sensitivity':'Sensitivity (–)'},'points','Reported field vane results; no reduction or correction applied. Qualifiers are preserved.')
 meta('classification','Water content & classification',{'w_percent':'Natural water content w (%)','wl_percent':'Liquid limit wL (%)','wp_percent':'Plastic limit wP (%)','PI_percent':'Plasticity index, calculated wL − wP (%)','PI_reported_percent':'Reported plasticity index (%)','gamma_kN_m3':'Bulk unit weight (kN/m³)','bulk_density_Mg_m3':'Bulk density (Mg/m³)','dry_density_Mg_m3':'Dry density (Mg/m³)'},'points','AGS and GeoGIS units retained; PI is calculated only from paired numeric limits in the same source record. Reported PI is retained separately. Different source records are not treated as independent tests.')
 meta('stratigraphy','Stratigraphy',{},'strata','2019 GeoGIS interpretations are kept separately: T = GEUS and X = Rambøll. 2017 AGS has no GEOL records; sample descriptions are displayed at their recorded depths without inferred boundaries.')
 meta('strata_boundaries','Strata boundary observations',{'elevation_m':'Boundary elevation (m)'},'points','GeoGIS interpretation M: boundary observations, not intervals.')
 meta('samples','Borehole samples & descriptions',{},'samples','Recorded sample depths and descriptions. A sample description does not define a continuous stratum interval.')
 meta('lab','Laboratory test summaries',{'K0_swell_1d':'K0 from 1D swell interpretation (–)','K0_swell_triax':'K0 from triaxial swell interpretation (–)','su_kPa':'Reported undrained strength (kPa)','pc_kPa':'Imposed triaxial consolidation pressure (kPa)','w_percent':'Specimen initial water content (%)','wp_percent':'Plastic limit wP (%)','wl_percent':'Liquid limit wL (%)','gamma_kN_m3':'Specimen unit weight (kN/m³)','void_ratio':'Initial void ratio (–)','yield_kPa':'Oedometer yield stress (kPa)','Eoed_MPa':'Oedometer modulus (MPa)','phi_res_deg':'Residual friction angle (°)','axial_strain_failure_percent':'Axial strain at failure (%)','strain_rate_percent_hr':'Axial strain rate (%/h)','dss_strength_kPa':'DSS shear strength (kPa)','Cc_normalized':'Reported normalized compression index (–)','Cs_reported':'Reported swelling index (–)'},'points','Summary values from the site compilation. Test type, sample state, laboratory and imposed pressure are retained. Imposed pc is not natural yield stress. Ring-shear and reconstituted tests must be distinguished from intact undrained tests.')
 meta('lab_inventory','Laboratory study inventory',{},'samples','X flags identify test availability, not numeric results.')
 meta('calcite','Calcite / CaCO3',{'calcite_percent':'Reported calcite / CaCO3 (%)'},'points')
 meta('lab_properties','Additional laboratory index properties',{'wp_percent':'Plastic limit wP (%)','wl_percent':'Liquid limit wL (%)','gamma_kN_m3':'Unit weight (kN/m³)'},'points','Existing extracted compilation; may overlap laboratory summaries.')
 meta('oedometer','Existing oedometer extraction',{'yield_kPa':'Oedometer yield stress (kPa)','source_sigma_eff_kPa':'Existing modelled effective overburden stress (kPa)','source_OCR':'Existing modelled OCR (–)'},'points','Existing extraction; the stress/OCR fields depend on the earlier analysis assumptions.')
 # Existing extraction used for datasets not re-read below, including 2017 supplementary lab compilation.
 for f in sorted((OUT/'inputs/extracted').glob('*.csv')):
  key=f.stem
  if key in ['cpt','lab','vane']:continue
  for row in csv.DictReader(f.open()):
   ident=row.get('borehole',row.get('sounding',''));source=row.get('source','');clean={}
   for k,v in row.items():
    if k in ['borehole','sounding','source','source_row']:continue
    clean[k]=number(v) if k not in ['sample','test_id','test_type','laboratory','B_recorded','layer'] else (v or None)
   if key=='classification' and not source.startswith('Lab testing/Classification test/2017'):continue
   if key=='classification':
    clean['record_kind']='Supplementary classification compilation'
    clean['PI_percent']=clean['wl_percent']-clean['wp_percent'] if clean.get('wl_percent') is not None and clean.get('wp_percent') is not None else None
   if key=='dmt_raw' and (number(row.get('B_gt20'))==1 or '*' in row.get('B_recorded','')):clean['plot_excluded']='B >20 / rupture'
   add(key,ident,clean,source,'Existing extraction',number(row.get('source_row')))
 # 2017 AGS: select later export, do not append duplicate earlier export.
 agsdir=site/'Site investigation/Geotekniske boringer/2017 Geo - Thomas Rye Phd'
 agsfile=agsdir/'91011_gg2020_export_v12.ags';groups=parse_ags(agsfile)
 imports.append({'source':rel(agsfile),'format':'AGS4 (Windows-1252 fallback)','groups':{g:len(v['rows']) for g,v in groups.items()},'selected_version':'Later gg2020 v12; earlier AGS export not appended'})
 for r in groups['LOCA']['rows']:
  p=target(r['LOCA_ID']);p['borehole']={'ground_level_m':number(r['LOCA_GL']),'final_depth_m':number(r['LOCA_FDEP']),'date':r['LOCA_ENDD'],'source':rel(agsfile)}
 if not groups.get('GEOL',{}).get('rows'):
  issues.append({'source':rel(agsfile),'issue':'No GEOL group in either 2017 AGS export. No continuous 2017 stratigraphy inferred; use the sample descriptions or original borehole PDFs.'})
 for g,key in [('SAMP','samples'),('LNMC','classification'),('LLPL','classification'),('LDEN','classification'),('IVAN','vane')]:
  for r in groups.get(g,{}).get('rows',[]):
   depth=number(r.get('SPEC_DPTH') or r.get('IVAN_DPTH') or r.get('SAMP_TOP'))
   rec={'depth_m':depth,'sample':r.get('SAMP_REF'),'sample_type':r.get('SAMP_TYPE'),'record_kind':'AGS '+g}
   if g=='SAMP':rec.update(top_m=number(r.get('SAMP_TOP')),base_m=number(r.get('SAMP_BASE')),description=r.get('SAMP_DESC'),sample_id=r.get('SAMP_ID'))
   if g=='LNMC':rec['w_percent']=number(r.get('LNMC_MC'))
   if g=='LLPL':
    wl=number(r.get('LLPL_LL'));wp=number(r.get('LLPL_PL'));rec.update(wl_percent=wl,wp_percent=wp,PI_percent=wl-wp if wl is not None and wp is not None else None,PI_reported_percent=number(r.get('LLPL_PI')),w_percent=number(r.get('LLPL_MC')))
   if g=='LDEN':rec.update(w_percent=number(r.get('LDEN_MC')),bulk_density_Mg_m3=number(r.get('LDEN_BDEN')),dry_density_Mg_m3=number(r.get('LDEN_DDEN')))
   if g=='IVAN':rec.update(cfv_kPa=number(r.get('IVAN_IVAN')),crv_kPa=number(r.get('IVAN_IVAR')),qualifier_intact=r.get('IVAN_IVAN'),qualifier_remoulded=r.get('IVAN_IVAR'))
   add(key,r['LOCA_ID'],rec,rel(agsfile),g,r['source_row'])
 for r in groups.get('GCHM',{}).get('rows',[]):
  if r.get('GCHM_NAME')=='Carbonate' and r.get('GCHM_UNIT')=='%':
   add('calcite',r['LOCA_ID'],{'depth_m':number(r.get('SPEC_DPTH') or r.get('SAMP_TOP')),'sample':r.get('SAMP_REF'),'calcite_percent':number(r.get('GCHM_RESL')),'parameter':r.get('GCHM_NAME'),'unit':r.get('GCHM_UNIT'),'record_kind':'AGS GCHM'},rel(agsfile),'GCHM',r['source_row'])
 for r in groups.get('LOCA',{}).get('rows',[]):
  p=target(r['LOCA_ID'])
  for report in ['Geo-91011-samlede_boreprofiler.pdf','Testfeltet Boreprofiles.pdf']:
   f=agsdir/report
   if f.is_file() and not any(x['path']==rel(f) for x in p['files']):p['files'].append({'path':rel(f),'label':report,'association':'Shared original borehole report; select the named borehole within the PDF'})
 # Preserve source AGS tables/units for scientific traceability, excluding project/admin/code dictionaries.
 base['ags']={g:v for g,v in groups.items() if g in ['LOCA','SAMP','LNMC','LLPL','LDEN','IVAN','GCHM','GEOL','FISS','INDU']}
 geodir=next(site.glob('Site investigation/Geotekniske boringer/2019*/GeoGIS*'))
 f=geodir/'A070212Strata.xlsx';title,rows=read(f)
 for i,r in enumerate(rows[1:],2):
  interp=r[0];top=number(r[3]);bottom=number(r[4])
  if top is None:continue
  key='strata_boundaries' if bottom is None else 'stratigraphy'
  rec={'depth_m':top,'top_m':top,'base_m':bottom,'interpretation':interp,'system':'GEUS (T)' if interp=='T' else 'Rambøll (X)' if interp=='X' else 'Boundary (M)','elevation_m':number(r[5]),'base_elevation_m':number(r[6]),'description':r[8] or r[9],'soil_code':r[10]}
  add(key,r[2],rec,rel(f),title,i)
 f=geodir/'A070212_Klassifikationsforsøg.xlsx';title,rows=read(f)
 for i,r in enumerate(rows[1:],2):
  if number(r[5]) is None:continue
  wl=number(r[17]);wp=number(r[18]);add('classification',r[1],{'depth_m':number(r[5]),'sample':str(r[2]),'sample_type':r[3],'w_percent':number(r[10]),'wl_percent':wl,'wp_percent':wp,'PI_percent':wl-wp if wl is not None and wp is not None else None,'PI_reported_percent':number(r[20]),'gamma_kN_m3':number(r[11]),'description':r[28],'soil_code':r[29],'record_kind':'GeoGIS classification'},rel(f),title,i)
 f=geodir/'A070212_Vingeforsøg.xlsx';title,rows=read(f)
 for i,r in enumerate(rows[1:],2):
  if number(r[0]) is None:continue
  add('vane',r[2],{'depth_m':number(r[0]),'cfv_kPa':number(r[7]),'crv_kPa':number(r[10]),'sensitivity':number(r[11]),'vane':r[4],'qualifier_intact':r[5],'qualifier_remoulded':r[8],'soil_code':r[13]},rel(f),title,i)
 # Earlier ten CPTs: header and explicit unit rows identify 12-column blocks.
 f=site/'Field test/CPTu/2017 Geo-Thomas Rye Phd/CPT forsøg 1 - 10.xlsx';title,rows=read(f,'Ark1')
 for j,ident in enumerate(rows[0]):
  if not isinstance(ident,str) or not re.fullmatch(r'TFCPT\d+',ident):continue
  assert rows[2][j+2].lower()=='mpa' and rows[2][j+3].lower()=='mpa'
  for i,r in enumerate(rows[3:],4):
   if number(r[j]) is None:continue
   add('cpt',ident,{'depth_m':number(r[j]),'qc_MPa':number(r[j+2]),'qt_MPa':number(r[j+7]),'fs_kPa':number(r[j+3])*1000 if number(r[j+3]) is not None else None,'u2_MPa':number(r[j+5]),'Rf_percent':number(r[j+4])},rel(f),title,i)
 # Later CPT data: retain existing verified qt/u2/fs extraction and add measured qc from workbooks.
 for n in range(1,5):
  f=site/f'Field test/CPTu/2019 Aarsleff_COWI-Jannie Knudsen Phd/TSH.CPT{n}_CPT Data.xlsx';title,rows=read(f,'CPT Data')
  for i,r in enumerate(rows[1:],2):
   if number(r[1]) is None:continue
   add('cpt',f'TSH.CPT{n}',{'depth_m':number(r[1]),'qc_MPa':number(r[3]),'qt_MPa':number(r[8]),'u2_MPa':number(r[6]),'fs_kPa':number(r[4])*1000 if number(r[4]) is not None else None},rel(f),title,i)
 f=site/'Field test/CPTu/2022 Geo test site characterisation/205931_CPT_Rådata_mod.xlsx'
 for n in [1,2]:
  title,rows=read(f,f'SCPT{n}')
  for i,r in enumerate(rows[12:],13):
   if number(r[2]) is None:continue
   add('cpt',f'SCPT{n}',{'depth_m':number(r[2]),'qc_MPa':number(r[3]),'qt_MPa':number(r[8]),'u2_MPa':number(r[6]),'fs_kPa':number(r[5])*1000 if number(r[5]) is not None else None},rel(f),title,i)
 # Existing interpreted DMT export: preserve derived values and reading exclusions.
 f=OUT/'inputs/processed_dmt.csv'
 if f.exists():
  for r in csv.DictReader(f.open()):
   rec={k:number(v) for k,v in r.items() if k not in ['sounding','source','source_row','B_recorded']};rec['B_recorded']=r.get('B_recorded');rec['analysis']='Existing MATLAB reduction'
   if rec.get('B_gt20')==1 or '*' in r.get('B_recorded',''):
    for k in datasets['dmt_interpreted']['fields']:rec[k]=None
    rec['plot_excluded']='B >20 / rupture'
   add('dmt_interpreted',r['sounding'],rec,r['source'],'Existing MATLAB reduction',number(r['source_row']))
 # Borehole metadata from the overview, with AGS retained as authority where supplied.
 f=site/'Test site hinge_overview_v4.xlsx';title,rows=read(f,'Boreholes')
 for i,r in enumerate(rows[5:],6):
  if not r[0] or norm(r[0]) not in aliases:continue
  p=target(r[0])
  if 'borehole' not in p:p['borehole']={'ground_level_m':number(r[8]),'final_depth_m':number(r[7]),'date':r[18].isoformat() if hasattr(r[18],'isoformat') else str(r[18] or ''),'source':rel(f),'source_sheet':title,'source_row':i}
 # Full lab summary, including reconstituted and ring shear entries (explicit state/type filters in UI).
 f=site/'Test site hinge_overview_v4.xlsx';title,rows=read(f,'Lab test data')
 summary_fields={'K0_swell_1d':57,'swell_pressure_1d_kPa':56,'K0_swell_triax':39,'swell_pressure_triax_kPa':38,'swell_sigma_eff_kPa':14,'void_ratio':17,'w_percent':18,'wp_percent':20,'wl_percent':21,'gamma_kN_m3':23,'pc_kPa':26,'axial_strain_failure_percent':35,'strain_rate_percent_hr':36,'dss_strength_kPa':40,'phi_res_deg':50,'Cc_normalized':52,'Cs_reported':53,'yield_kPa':54,'Eoed_MPa':58}
 for i,r in enumerate(rows[6:],7):
  if not r[0] or not r[8] or number(r[7]) is None:continue
  rec={k:number(r[j]) for k,j in summary_fields.items()};rec.update(depth_m=number(r[7]),sample=str(r[1] or ''),test_id=str(r[2] or ''),test_type=str(r[8]),sample_state=str(r[9] or ''),laboratory=str(r[60] or ''),notes=str(r[63] or ''),description=str(r[4] or ''))
  rec['K0_swell_1d_reported']=r[57];rec['K0_swell_triax_reported']=r[39]
  typ=str(r[8]);strength=number(r[34]) if 'CIU' in typ else number(r[40]) if typ=='DSS' else None;rec['su_kPa']=abs(strength) if strength is not None else None
  add('lab',r[0],rec,rel(f),title,i)
 title,rows=read(f,'Lab test overview')
 for i,r in enumerate(rows[1:],2):
  if not r[1] or number(r[3]) is None:continue
  tests=[str(rows[0][j]) for j in range(4,19) if r[j] and str(r[j]).strip().lower() not in ['-','no','none']]
  add('lab_inventory',r[1],{'depth_m':number(r[3]),'sample':str(r[2] or ''),'available_tests':', '.join(tests),'laboratory':r[19],'project':r[20],'sample_state':r[21]},rel(f),title,i)
 # Source file links: include exact recorded source references, and shared borehole reports explicitly labelled.
 for p in list(points.values())+list(unlocated.values()):
  for key,rs in p['rows'].items():
   rs.sort(key=lambda r:(r.get('depth_m') is None,r.get('depth_m') or 0,r.get('source_row') or 0))
   for source in sorted({r['source'] for r in rs}):
    if (site/source).is_file() and not any(x['path']==source for x in p['files']):p['files'].append({'path':source,'label':Path(source).name,'association':'Recorded source for '+datasets.get(key,{}).get('label',key)})
  page_lookup={'TFSP1/TFSP1A':1,'TFSP2':2,'TFSP3':3,'TFSP4':4,'TFSP5':5,'TFSP6':7,'TFSP7':9,'TFSP8':11,'TFSP9':13,'TFVWP1DP':15,'TFVWP2FG':17}
  for file in p['files']:
   if file['label']=='Geo-91011-samlede_boreprofiler.pdf' and p['name'] in page_lookup:file['page']=page_lookup[p['name']]
  if 'stratigraphy' not in p['rows'] and p['category']=='Borehole':p['stratigraphy_note']='No interval stratigraphy imported for this location. Sample descriptions are discrete observations.'
 pi_differences=[r for p in list(points.values())+list(unlocated.values()) for r in p['rows'].get('classification',[]) if r.get('PI_percent') is not None and r.get('PI_reported_percent') is not None and abs(r['PI_percent']-r['PI_reported_percent'])>0.01]
 if pi_differences:issues.append({'issue':f'{len(pi_differences)} classification records have a reported PI different from wL minus wP. Both reported and calculated values are retained.'})
 # Coordinates remain the QGIS authority. Do not locate DMT1a or test pile-area records by proximity.
 base.update(points=list(points.values()),unlocated=list(unlocated.values()),datasets=datasets,imports=imports,issues=issues,unmapped=[{'identifier':p['name'],'dataset':', '.join(p['rows'])} for p in unlocated.values()],generated='2026-12-02')
 from section_analysis import apply_overview_metadata
 apply_overview_metadata(base,site/'Test site hinge_overview_v4.xlsx')
 from effective_strength import apply_effective_strength
 apply_effective_strength(base,site/'Test site hinge_overview_v4.xlsx')
 from site_pages import apply_page_data
 apply_page_data(base,site)
 apply_analysis(base,OUT)
 from site_pages import apply_page_layers
 apply_page_layers(base)
 from mineralogy import apply_mineralogy
 apply_mineralogy(base,site,OUT)
 from lab_response import apply_lab_responses
 apply_lab_responses(base,site,OUT)
 from strength_interpretation import apply_strength_interpretation
 apply_strength_interpretation(base,site)
 from sample_metadata import apply_sample_metadata
 apply_sample_metadata(base,site)
 from triaxial_failure import apply_triaxial_failure
 apply_triaxial_failure(base,OUT)
 from overview_catalogue import apply_parameter_overview
 apply_parameter_overview(base)
 base["literature"]=json.loads((OUT/"literature.json").read_text())
 out=json.dumps(base,ensure_ascii=False,separators=(',',':'),allow_nan=False);(OUT/'data.json').write_text(out);render(base)
 counts=collections.Counter()
 for p in base['points']+base['unlocated']:
  for key,rs in p['rows'].items():counts[key]+=len(rs)
 print(json.dumps({'locations':len(points),'with_data':sum(bool(p['rows']) for p in points.values()),'rows':counts,'unlocated':[p['name'] for p in unlocated.values()],'issues':issues},ensure_ascii=False,indent=2))

def render(data=None):
 data=data or json.loads((OUT/'data.json').read_text());text=json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False)
 (OUT/'index.html').write_text((OUT/'template.html').read_text().replace('__DATA__',text.replace('</','<\\/')))

if __name__=='__main__':main()
