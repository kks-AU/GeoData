"""Build auditable provisional section picks without changing measured records."""
import math,statistics

def median(values):return statistics.median(values) if values else None

def cpt_pick(rows):
 """Two-regime change point in 0.25 m bins; a candidate, not lithology identification."""
 bins={}
 for r in rows:
  z=r.get('depth_m');qt=r.get('qt_MPa');fs=r.get('fs_kPa');u=r.get('u2_MPa')
  if z is None or not .5<=z<=8 or qt is None or qt<=0 or fs is None or fs<=0 or u is None:continue
  bins.setdefault(math.floor(z/.25),[]).append([math.log10(qt),math.log10(100*fs/(1000*qt)),u])
 observations=[]
 for b,vs in sorted(bins.items()):
  if len(vs)>=3:observations.append(((b+.5)*.25,[median([v[j] for v in vs]) for j in range(3)]))
 if len(observations)<12:return None
 scales=[]
 for j in range(3):
  vals=[v[j] for _,v in observations];m=median(vals);scales.append(max(median([abs(v-m) for v in vals]),.05))
 obs=[(z,[v[j]/scales[j] for j in range(3)]) for z,v in observations]
 def error(vs):
  return sum(sum((v[j]-sum(x[j] for x in vs)/len(vs))**2 for v in vs) for j in range(3))
 total=error([v for _,v in obs]);candidates=[]
 for i in range(4,len(obs)-6):
  depth=(obs[i-1][0]+obs[i][0])/2
  if not 1<=depth<=6:continue
  score=error([v for _,v in obs[:i]])+error([v for _,v in obs[i:]])
  candidates.append((score,depth))
 if not candidates or total<=0:return None
 score,depth=min(candidates)
 return {'depth_m':round(depth,2),'improvement':round(1-score/total,3),'basis':'Provisional CPT change point: log qt, log Rf and u2; 0.25 m bins, 0.5–8 m window, candidate 1–6 m. Not a formation identification.'}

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
  locations.append(record)
 data['sections']={'locations':locations,'vertical_datum':'DVR90; elevation = overview ground level minus investigation depth.','geology_note':'Søvind Marl is the requested simplified basal grouping. Recorded basal Eocene intervals are grouped as Eocene / Søvind Marl as requested. CPT changes are provisional signal changes, not formation identification.','projection':'Separate W–E projections of all eligible investigations within each QGIS zone; northing offset is reported. Dashed connectors are schematic interpolation in elevation, not a mapped geological surface.'}
