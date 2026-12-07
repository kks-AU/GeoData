"""Build auditable provisional section picks without changing measured records."""
import math,statistics

def median(values):return statistics.median(values) if values else None

# Explicit operational interpretation of “steadily around 3 / steadily rising qc”.
STEADY={'Ic_target':3.0,'Ic_band':0.2,'window_m':2.0,'Ic_fraction':0.8,'Ic_max_slope_per_m':0.05,'qc_min_slope_MPa_per_m':0.1,'qc_min_R2':0.7,'qc_rising_fraction':0.8}

def cpt_pick(rows):
 """Start of sustained Ic~3; measured qc trend is the alternative if Ic fails."""
 bins={}
 for r in rows:
  z=r.get('depth_m')
  if z is None or z<.5:continue
  b=bins.setdefault(math.floor(z/.25),{'ic':[],'qc':[]})
  for key,field in [('ic','Ic_CPT'),('qc','qc_MPa')]:
   v=r.get(field)
   if v is not None and math.isfinite(v) and (key=='ic' or v>0):b[key].append(v)
 obs={b:{k:median(v) if len(v)>=3 else None for k,v in values.items()} for b,values in bins.items()}
 def fit(v):
  x=[j*.25 for j in range(len(v))];xm=sum(x)/len(x);ym=sum(v)/len(v);sxx=sum((a-xm)**2 for a in x);slope=sum((a-xm)*(b-ym) for a,b in zip(x,v))/sxx;ss=sum((b-ym)**2 for b in v);error=sum((b-(ym+slope*(a-xm)))**2 for a,b in zip(x,v));return slope,1-error/ss if ss>1e-12 else 0
 picks={}
 for key in ['ic','qc']:
  for b in sorted(obs):
   depth=b*.25
   if not 1<=depth<=8:continue
   values=[obs.get(j,{}).get(key) for j in range(b,b+8)]
   following=[obs.get(j,{}).get(key) for j in range(b+8,b+16)]
   if any(v is None for v in values+following):continue
   slope,r2=fit(values)
   if key=='ic':
    fraction=sum(abs(v-3)<=.2 for v in values)/8
    tail=sum(abs(v-3)<=.2 for v in following)/8
    ok=fraction>=.8 and tail>=.75 and abs(slope)<=.05
   else:
    fraction=sum(values[j+1]>=values[j]-.05 for j in range(7))/7
    tail_slope,_=fit(following)
    whole_slope,whole_r2=fit(values+following)
    ok=slope>=.1 and r2>=.7 and fraction>=.8 and tail_slope>=.1 and whole_r2>=.7
   if ok:
    picks[key]={'depth_m':depth,'median_value':median(values),'slope_per_m':slope,'fraction':fraction,'R2':r2};break
 key='ic' if 'ic' in picks else 'qc' if 'qc' in picks else None
 if key is None:return None
 pick=picks[key]
 return {'depth_m':pick['depth_m'],'criterion':'Steady Ic around 3' if key=='ic' else 'Steadily rising measured qc','Ic_candidate_m':picks.get('ic',{}).get('depth_m'),'qc_candidate_m':picks.get('qc',{}).get('depth_m'),'window_m':2,'median_value':pick['median_value'],'slope_per_m':pick['slope_per_m'],'fraction':pick['fraction'],'R2':pick['R2'],'basis':'Steady Ic: ≥80% of 2 m bins within 3±0.2, |slope|≤0.05/m, next 2 m ≥75% in band. Alternative measured qc: 2 m slope≥0.1 MPa/m, R²≥0.7, ≥80% non-decreasing steps (0.05 MPa tolerance), next 2 m slope≥0.1, full 4 m R²≥0.7. Ic preferred when both qualify. Inferred geological boundary.'}

def apply_overview_metadata(data,path):
 import openpyxl,re
 def norm(n):return re.sub(r'[^A-Z0-9]','',str(n).upper()).replace('TSHBH','TSHB')
 aliases={norm(alias):p for p in data['points'] for alias in [p['name'],*p['name'].split('/')]}
 # Combined SCPT/DMT names retain SCPT1 or SCPT2 as an alias.
 w=openpyxl.load_workbook(path,data_only=True,read_only=True)
 for title in ['Boreholes','CPTU SCPT']:
  for i,r in enumerate(w[title].values,1):
   if i<6 or norm(r[0]) not in aliases:continue
   p=aliases[norm(r[0])];g=r[8]
   if isinstance(g,(int,float)) and math.isfinite(g):p['terrain']={'elevation_m':g,'datum':'DVR90','source':path.name,'source_sheet':title,'source_row':i,'source_cell':f'I{i}'}
   if title=='Boreholes' and isinstance(r[9],(int,float)):
    p['overview_boundary']={'depth_m':r[9],'basis':'Recorded overview depth to Eocene clay','source':path.name,'source_sheet':title,'source_row':i,'source_cell':f'J{i}'}
 w.close()

def apply_sections(data):
 import csv
 from pathlib import Path
 with (Path(__file__).resolve().parent/'matlab/hinge_profiles/data/section_reviews.csv').open() as f:reviews={r['sounding']:r for r in csv.DictReader(f)}
 locations=[]
 for p in data['points']:
  cpt=p['rows'].get('cpt',[]);strata=[r for r in p['rows'].get('stratigraphy',[]) if r.get('interpretation')=='T']
  overview=p.get('overview_boundary');terrain=p.get('terrain')
  if (not cpt and not strata and not overview) or not terrain:continue
  record={'name':p['name'],'zone':p['zone'],'x':p['x'],'y':p['y'],'kind':'CPT' if cpt else 'BH','ground_level_m':terrain['elevation_m'],'terrain_source':terrain,'final_depth_m':max([r['depth_m'] for r in cpt]+[r['base_m'] for r in strata]+[p.get('borehole',{}).get('final_depth_m') or 0]),'boundary':None}
  if strata:
   basal=[r for r in strata if r.get('soil_code')=='LL']
   if basal:
    r=min(basal,key=lambda r:r['top_m']);record['boundary']={'depth_m':r['top_m'],'basis':'Recorded GEUS (T) interval top','source_description':r['description'],'source':r['source'],'source_row':r['source_row']}
  elif overview:
   record['boundary']=overview.copy()
  else:
   pick=cpt_pick(cpt)
   if pick:
    pick.update(source=cpt[0]['source'],source_sheet=cpt[0].get('source_sheet'));record['boundary']=pick
  if p['name'] in reviews:
   review=reviews[p['name']];automatic=record['boundary'];record['boundary']={**(automatic or {}),'depth_m':float(review['boundary_depth_m']),'automatic_depth_m':automatic['depth_m'] if automatic else None,'criterion':'Reviewed qc interpretation','basis':review['reason'],'reviewed':True}
  locations.append(record)
 data['sections']={'locations':locations,'vertical_datum':'DVR90; elevation = overview ground level minus investigation depth.','geology_note':'Søvind Marl is the requested simplified basal grouping. Recorded basal Eocene intervals are grouped as Eocene / Søvind Marl as requested. CPT changes are provisional signal changes, not formation identification.','projection':'Separate SW–NE projections through each zone area centroid, parallel to the longest Zone A boundary; perpendicular offsets are reported (positive northwest). Dashed connectors are schematic interpolation in elevation, not a mapped geological surface.'}
