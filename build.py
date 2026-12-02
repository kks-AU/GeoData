from pathlib import Path
import csv,json,re,math
ROOT=Path(__file__).resolve().parents[2]
SITE=ROOT.parent/'2021 DK test sites'/'Test site Hinge - high plasticity clay'
OUT=Path(__file__).parent
q=SITE/'Site investigation/QGIS'
points={}
skipped=[]
layers={'BH_Hinge.csv':'Borehole','CPT_Hinge.csv':'CPT','SCPT_DMT_Hinge.csv':'SCPT / DMT','Bored piles_Hinge.csv':'Bored pile','Driven piles_Hinge.csv':'Driven pile'}
for fn,category in layers.items():
 for row in csv.DictReader((q/fn).read_text(encoding='utf-8-sig').splitlines()):
  row={k.strip():v for k,v in row.items()}
  if not row.get('Name','').strip():continue
  if not row.get('Longitude') or not row.get('Latitude'):
   skipped.append({'layer':fn,'name':row.get('Name'),'reason':'Missing coordinate'});continue
  name=row['Name'];points[name]={'name':name,'x':float(row['Longitude']),'y':float(row['Latitude']),'category':category,'coordinateSource':fn,'tags':[],'rows':{},'files':[]}
for fn,tag in [('BH_FVT_Hinge.csv','Field vane'),('BH_SP_Hinge.csv','Sampling'),('BH_pwp_Hinge.csv','Pore pressure'),('BH_inclinometer_Hinge.csv','Inclinometer'),('BH_Intact samples_Hinge.csv','Intact samples')]:
 for row in csv.DictReader((q/fn).read_text(encoding='utf-8-sig').splitlines()):
  if row['Name'] in points: points[row['Name']]['tags'].append(tag)
for row in csv.DictReader((q/'BH_Layers_Hinge.csv').read_text(encoding='utf-8-sig').splitlines()):
 if row['Name'] in points: points[row['Name']]['geology']={k.strip():v for k,v in row.items() if k and k.strip() not in ['Name','Longitude','Latitude']}
def norm(n):return re.sub(r'[^A-Z0-9]','',n.upper()).replace('TSHBH','TSHB')
alias={}
for name in points:
 for n in name.split('/'):alias[norm(n)]=name
# Combined locations are explicit in the source QGIS layer. DMT1a is kept unmapped.
for name in ['SCPT1/DMT1','SCPT2/DMT2']:
 for n in name.split('/'):alias[norm(n)]=name
unmapped=[]
for f in sorted((ROOT/'outputs/hinge_profiles/data').glob('*.csv')):
 for row in csv.DictReader(f.read_text().splitlines()):
  n=row.get('borehole',row.get('sounding','')); match=alias.get(norm(n))
  clean={k:(None if v in ['nan','NaN',''] else v) for k,v in row.items()}
  if match:points[match]['rows'].setdefault(f.stem,[]).append(clean)
  elif n and (f.stem,n) not in unmapped:unmapped.append((f.stem,n))
files=[]
for d in ['Site investigation','Field test','Lab testing']:
 for f in (SITE/d).rglob('*'):
  if f.is_file() and f.suffix.lower() in ['.pdf','.xlsx','.xlsm','.csv','.txt','.ags'] and not f.name.startswith('~$'):
   files.append(f)
for p in points.values():
 terms=[norm(n) for n in p['name'].split('/')]
 for f in files:
  # Match only identifiers in file names; contextual files are not treated as exact borehole records.
  nn=norm(f.stem)
  if any(re.search(re.escape(n)+r'(?!\d)',nn) for n in terms):
   p['files'].append({'path':str(f.relative_to(SITE)),'label':f.name,'association':'Filename match — verify specimen and depth'})
 for dataset,rows in p['rows'].items():
  for source in sorted({r.get('source') for r in rows if r.get('source')}):
   f=SITE/source
   if f.exists() and not any(x['path']==source for x in p['files']):p['files'].append({'path':source,'label':Path(source).name,'association':'Source recorded in '+dataset})
boundary=json.loads((OUT/'boundary_utm32.json').read_text())
data={'skipped':skipped,'crs':'EPSG:25832','points':list(points.values()),'boundary':[f['geometry']['coordinates'] for f in boundary['features'] if f.get('geometry')], 'unmapped':[{'dataset':a,'identifier':b} for a,b in unmapped]}
data['map']=json.loads((OUT/'map-config.json').read_text())
(OUT/'data.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')))
(OUT/'index.html').write_text((OUT/'template.html').read_text().replace('__DATA__',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')))
print('Locations:',len(points),'with records:',sum(bool(p['rows']) for p in points.values()),'matched records:',sum(len(r) for p in points.values() for r in p['rows'].values()),'unmapped groups:',len(unmapped))
