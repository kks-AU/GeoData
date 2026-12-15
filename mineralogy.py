"""Read-only SEM provenance and XRD scans / MATLAB mineralogy exports."""
from pathlib import Path
import csv,math,re,json,statistics,zipfile,xml.etree.ElementTree as ET
import openpyxl
from PIL import Image

SAMPLES=[('B3-4.16','4.16-4.20','TSH B3',4.16,4.20),('BH3-5.17','5.17-5.20','TSH BH3',5.17,5.20),('BH3-6.35','6.35-6.40','TSH BH3',6.35,6.40),('C-8.35','8.35-8.45','TSH B3-C',8.35,8.45)]
TARGETS=[('Smectite',5.15,.30),('Illite',8.90,.25),('Kaolinite',12.40,.25),('Chlorite',18.78,.25)]
def numeric(v):return isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v)
def load_sheet(path):
 w=openpyxl.load_workbook(path,data_only=True,read_only=True);s=w.active;result=s.title,list(s.values);w.close();return result

def area(peaks,center,window):return max([p['area'] for p in peaks if abs(p['two_theta']-center)<=window]+[0])
def calculate_replicate(eg,h550,weighted=True):
 a=[area(eg,c,w) for _,c,w in TARGETS]
 if weighted:
  ill_h=area(h550,8.90,.25);scale=a[1]/ill_h if ill_h>0 else 1
  a=[a[0],4*a[1],2*max(a[2]-scale*area(h550,12.40,.25),0),2*scale*area(h550,18.78,.25)]
 total=sum(a);return {k:100*v/total if total else None for (k,_,_),v in zip(TARGETS,a)}

def bjoerslev(points):
 # Independent check of the signed trapezoidal areas in XRD_analysis.m.
 net=[]
 for lo,hi in [(4.10,6.65),(8.35,9.40),(11.70,13.25),(17.15,18.30),(18.30,19.25)]:
  scan=[(x,y) for x,y,*_ in points if lo<=x<=hi]
  n=max(3,math.floor(len(scan)*.1+.5))
  def anchor(edge):
   return statistics.mean(x for x,y in edge),statistics.median(y for x,y in edge)
  l,a=anchor(scan[:n]);r,b=anchor(scan[-n:])
  residual=[(x,y-a-(x-l)*(b-a)/(r-l)) for x,y in scan]
  net.append(sum((v+w)*(t-s)/2 for (s,v),(t,w) in zip(residual,residual[1:])))
 s,i,k,u,v=[max(0,x) for x in net]
 total=s+2.5*i+.9*k
 out=dict(zip(['Net17','Net10','Net7','Net5','Net47'],net))
 out.update(Smectite=100*s/total,Illite=250*i/total,KplusC=90*k/total)
 if 2*u+v:
  out['RawChlorite']=out['Illite']*v/(2*u+v)
  out['RawKaolinite']=out['KplusC']-out['RawChlorite']
 return out

def apply_mineralogy(data,site,repo):
 root=site/'Lab testing/XRD';folder=root/'2022 DTU';files=set();samples=[]
 for key,depth,borehole,lo,hi in SAMPLES:
  scans=[]
  for path in sorted(folder.glob('*scan data.xlsx')):
   if depth not in path.name or path.name.startswith('~$'):continue
   match=re.search(r' ([AB])(?:_| -)',path.name)
   if not match:raise ValueError('Replicate missing: '+path.name)
   treatment=next((k for k,token in [('bulk','bulk'),('water','water saturated'),('eg','ethylenglycol'),('h350','350 degrees'),('h550','550 degrees')] if token in path.name),None)
   if not treatment:raise ValueError('Unknown treatment: '+path.name)
   sheet,rows=load_sheet(path);assert 'Pos.' in str(rows[0][1]) and 'Intensity' in str(rows[0][2])
   points=[]
   for rn,row in enumerate(rows[1:],2):
    if numeric(row[1]) and numeric(row[2]):points.append([row[1],row[2],row[4] if numeric(row[4]) else None,row[3] if numeric(row[3]) else None,rn])
   peak_path=path.with_name(path.name.replace('scan data','peak list'));peaks=[]
   if peak_path.exists():
    ps,pr=load_sheet(peak_path);assert 'Pos.' in str(pr[0][1]) and 'Area' in str(pr[0][11])
    for i,row in enumerate(pr[1:],2):
     if numeric(row[1]) and numeric(row[11]):peaks.append({'two_theta':row[1],'area':row[11],'d_A':row[14] if numeric(row[14]) else None,'height_counts':row[15] if numeric(row[15]) else None,'source_row':i})
    files.add(peak_path.relative_to(site).as_posix())
   source=path.relative_to(site).as_posix();files.add(source)
   scans.append({'replicate':match[1],'treatment':treatment,'source':source,'source_sheet':sheet,'source_first_row':2,'columns':['two_theta_deg','intensity_counts','background_counts','fitted_counts','source_row'],'points':points,'peaks':peaks,'peak_source':peak_path.relative_to(site).as_posix() if peak_path.exists() else None})
  assert len(scans)==10,(key,len(scans))
  samples.append({'id':key,'depth_from_m':lo,'depth_to_m':hi,'reported_borehole':borehole,'location_note':'Suffix C is explicit in the source filename.' if key=='C-8.35' else 'Borehole suffix is not specified in these filenames; no A/B/C QGIS location inferred.','scans':scans})
 interpretations=[];bundled=[]
 bundle_dir=repo/'matlab/mineralogy';bundle_dir.mkdir(parents=True,exist_ok=True)
 files.add((root/'Bjørslev regneark/XRD eksempel.xls').relative_to(site).as_posix())
 for suffix,key,title,script in [('', 'bjoerslev','Bjørslev · EG peak areas','XRD_analysis.m'),('_Biscaye','weighted','EG + 550°C · weighted','XRD_analysis_Biscaye.m'),('_EGonly','eg_only','EG only · unweighted','XRD_analysis_no_scaling.m')]:
  tables={}
  for kind in ['means','std','replicates']:
   path=root/f'clay_results_{kind}{suffix}.csv';files.add(path.relative_to(site).as_posix())
   (bundle_dir/path.name).write_bytes(path.read_bytes());bundled.append((bundle_dir/path.name).relative_to(repo).as_posix())
   with path.open() as stream:tables[kind]=[{k:(None if v=="NaN" else float(v) if k not in ['Row','Sample'] else v) for k,v in r.items()} for r in csv.DictReader(stream)]
  # Verify the exported interpretation against the exact supplied script equations.
  for sample in samples:
   for replicate in ['A','B']:
    eg=next(s for s in sample['scans'] if s['treatment']=='eg' and s['replicate']==replicate)['peaks'];h550=next(s for s in sample['scans'] if s['treatment']=='h550' and s['replicate']==replicate)['peaks']
    if key=='bjoerslev':
     expected=bjoerslev(next(s['points'] for s in sample['scans'] if s['treatment']=='eg' and s['replicate']==replicate))
    else:expected=calculate_replicate(eg,h550,key=='weighted')
    record=next(r for r in tables['replicates'] if r['Sample']==sample['id'] and r['Rep']==('A','B').index(replicate)+1)
    for mineral,value in expected.items():assert abs(record[mineral]-value)<1e-8,(sample['id'],key,replicate,mineral)
  (bundle_dir/script).write_bytes((root/script).read_bytes());bundled.append((bundle_dir/script).relative_to(repo).as_posix())
  files.add((root/script).relative_to(site).as_posix());interpretations.append({'id':key,'label':title,'script':(root/script).relative_to(site).as_posix(),'script_link':(bundle_dir/script).relative_to(repo).as_posix(),**tables})
 semroot=site/'Lab testing/SEM/2022 DTU';overview=semroot/'SEM overview DTU 2023.docx';files.add(overview.relative_to(site).as_posix())
 with zipfile.ZipFile(overview) as z:doc=ET.fromstring(z.read('word/document.xml'))
 ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
 table=doc.find('.//w:tbl',ns);overview_rows=[[ ''.join(t.text or '' for t in cell.findall('.//w:t',ns)) for cell in row.findall('w:tc',ns)] for row in table.findall('w:tr',ns)]
 entries=[('Cryo/sovind2_021.tif','Cryo SEM',3.7,7,50,2000),('Cryo/sovind1_008.tif','Cryo SEM',3.7,7,10,10000),('Cryo/sovind1_003.tif','Cryo SEM',3.7,7,20,6000),('Dry/sample1-1_013.tif','Dry SEM',6.3,5,40,3000),('Dry/so-03_035.tif','Dry SEM',3.8,6,5,20000)]
 sem=[];out=repo/'assets/sem';out.mkdir(parents=True,exist_ok=True)
 for rel,technique,depth,row,scale,mag in entries:
  overview_record=overview_rows[row-1];assert 'TSH B3C' in overview_record[0]
  depth=float(re.search(r'(\d+(?:\.\d+)?)m',overview_record[0]).group(1))
  source=semroot/rel;image=Image.open(source);name=source.stem;asset=out/(name+'.png');image.save(asset,optimize=True)
  files.add(source.relative_to(site).as_posix())
  sem.append({'id':name,'technique':technique,'borehole':'TSH B3-C','map_location':'TSH.B3-C','depth_m':depth,'material':'Søvind Marl','scale_bar_um':scale,'magnification':mag,'path':asset.relative_to(repo).as_posix(),'width':image.width,'height':image.height,'source':source.relative_to(site).as_posix(),'location_source':overview.relative_to(site).as_posix(),'location_source_table':1,'location_source_row':row,'overview_borehole_text':overview_record[0],'overview_image_ids':overview_record[3],'location_note':'Cryo group labelled “all” in the overview.' if technique=='Cryo SEM' else 'Image ID is within the overview’s listed dry SEM range.'})
 data['mineralogy']={'sem':sem,'xrd_samples':samples,'interpretations':interpretations,'peak_targets':[{'mineral':m,'two_theta':c,'half_window_deg':w} for m,c,w in TARGETS],'files':sorted(files),'bundled_files':bundled,'notes':{'intensity':'Default relative intensity is 100 I / Imax for each scan within the displayed 2θ range. No smoothing. Optional background correction uses max(I−source fitted background,0), then renormalizes in that range. Vertical offsets are display-only; raw counts are retained in CSV.','peaks':'Labels mark dominant EG peak-list entries within the exact MATLAB target windows. They are candidate assignments, not automatic phase confirmation. K+C=kaolinite plus chlorite, I=illite. Labels show peak-list picks only. Bjørslev uses scan integrations independently of these picks. smectite labels refer to the EG-expanded reflection. Missing picked peaks are not invented.','quantification':'Script outputs normalize selected clay-reflection areas to 100%; these are semiquantitative clay-assemblage estimates, not bulk-soil mass percentages. Zero selected-window contribution does not prove mineral absence.','sem':'Lossless full-resolution PNG conversions retain the complete source images, instrument strips and scale bars. Sample locations come from SEM overview DTU 2023, table 1.'}}
