"""Read-only imports and source metadata for the Hinge topic pages."""
import json, math
from pathlib import Path
import openpyxl

def apply_page_data(data,site):
 source='Plots/Plots of results_Hinge_v2.xlsx'
 w=openpyxl.load_workbook(site/source,data_only=True,read_only=True);s=w['Soil comp'];rows=list(s.values);w.close()
 records=[]
 for row,z in [(75,6),(76,7),(77,12),(78,14)]:
  r=rows[row-1]
  records.append({'location_id':'A1/A2 composite area','sample':r[1],'depth_m':z,'Mg_mg_L':r[3],'Na_mg_L':r[4],'K_mg_L':r[5],'Ca_mg_L':r[6],'sum_mg_L':r[7],'sum_components_mg_L':round(sum(r[3:7]),2),'sum_note':'Source total retained; component rounding can differ by 0.01 mg/L.','source':source,'source_sheet':'Soil comp','source_row':row,'association':'Reported test area A1/A2; no confirmed individual QGIS location or zone assignment.'})
 name='Pore-water samples · A1/A2 (2017)'
 data['unlocated']=[p for p in data.get('unlocated',[]) if p['name']!=name]
 data['unlocated'].append({'name':name,'category':'Pore-water chemistry','x':None,'y':None,'zone':None,'tags':[],'rows':{'chemistry':records},'files':[{'path':source,'label':'Plots of results_Hinge_v2.xlsx','association':'Soil comp, D75:H78'}],'coordinateSource':'Area attribution only; no confirmed sample coordinates'})
 data['datasets']['chemistry']={'label':'Pore-water chemistry','fields':{k+'_mg_L':k+' (mg/L)' for k in ['Mg','Na','K','Ca']},'mode':'points','note':'Mark and Anders (2017), test area A1/A2. Four reported dissolved cations, not a complete ionic analysis or measured salinity.'}
 # Re-read SCPT1 directly, retaining the existing interval-midpoint convention.
 source='Field test/Seismic CPT/2021 Geo/SCPT1_tabulated_results_v1.xlsx'
 w=openpyxl.load_workbook(site/source,data_only=True,read_only=True);s=w.active;rows=list(s.values);title=s.title;w.close();seismic=[]
 for i,r in enumerate(rows):
  if i<2 or not isinstance(r[4],(int,float)) or not isinstance(r[9],(int,float)):continue
  pair=rows[i+1];g=(r[6]+pair[6])/2;vs=r[4]
  seismic.append({'location_id':'SCPT1','depth_m':r[9],'Vs_m_s':vs,'gamma_kN_m3':g,'G0_MPa':g/9.81*vs*vs/1000,'module_top_m':r[0],'module_base_m':pair[0],'source':source,'source_sheet':title,'source_row':i+1,'reduction':'Interval midpoint and average upper/lower source unit weight; G0 = gamma/9.81 * Vs² /1000.'})
 p=next(p for p in data['points'] if p['name']=='SCPT1/DMT1');p['rows']['seismic']=seismic
 # SCPT0 is the distinct 9 July 2018 investigation (overview CPTU SCPT row 23).
 # Coordinates, terrain and cone area ratio are not supplied: never merge it into SCPT1.
 name='SCPT0';data['unlocated']=[p for p in data['unlocated'] if p['name']!=name]
 import csv
 source0='Field test/Seismic CPT/2018 Geo/92151#J14_3.txt'
 raw=list(csv.reader((site/source0).open(),delimiter=';'));cpt0=[]
 for i,r in enumerate(raw[10:],11):
  if len(r)<7 or not r[0].isdigit():continue
  length=float(r[1]);qc=float(r[2]);fs=float(r[4])*1000 if r[4].strip() else None
  cpt0.append({'location_id':name,'depth_m':length,'penetration_length_m':length,'depth_basis':'Raw penetration length used as nominal depth; no vertical/inclination correction applied.','inclination_deg':float(r[6]),'qc_MPa':qc,'qt_MPa':qc+.25*float(r[5]),'qt_assumed_area_ratio':True,'fs_kPa':fs,'fs_uncorrected_kPa':float(r[3])*1000,'u2_MPa':float(r[5]),'area_ratio_a':.75,'qt_note':'qt=qc+(1−a)u2 with a=0.75 assumed by site owner to match SCPT1/2; not a measured SCPT0 calibration.','source':source0,'source_sheet':'Semicolon export','source_row':i})
 sourcev='Field test/Seismic CPT/2018 Geo/92151.14_Udledt Vs og Gmax_Hinge.xlsx'
 w=openpyxl.load_workbook(site/sourcev,data_only=True,read_only=True);s0=w.active;rows0=list(s0.values);title0=s0.title;w.close();left={r[0]:(i,r) for i,r in enumerate(rows0[6:44],7) if isinstance(r[0],(int,float))};seismic0=[]
 for i,r in enumerate(rows0[51:],52):
  if not isinstance(r[0],(int,float)) or r[0] not in left:continue
  li,l=left[r[0]];vs=(l[2]+r[2])/2;gamma=18
  seismic0.append({'location_id':name,'depth_m':r[0],'Vs_m_s':vs,'Vs_left_m_s':l[2],'Vs_right_m_s':r[2],'source_mean_Vs_m_s':r[7],'gamma_kN_m3':gamma,'G0_MPa':gamma/9.81*vs*vs/1000,'G0_left_reported_MPa':l[4],'G0_right_reported_MPa':r[4],'left_source_row':li,'source':sourcev,'source_sheet':title0,'source_row':i,'reduction':'Arithmetic mean left/right Vs at matching source depths; G0=18/9.81*mean(Vs)^2/1000. Source gamma=18 kN/m³; individual reported Gmax values retained.'})
 data['unlocated'].append({'name':name,'category':'SCPT (2018)','x':None,'y':None,'zone':None,'tags':['SCPT'],'coordinateSource':'Overview row 23 has no coordinates; zone is A? and remains unconfirmed.','terrain':{'elevation_m':57.9,'datum':'DVR90','assumed':True,'proxy_location':'SCPT1/DMT1','note':'Site-owner-authorized terrain proxy from SCPT1; nearest-location relationship cannot be established without SCPT0 coordinates.'},'rows':{'cpt':cpt0,'seismic':seismic0},'files':[{'path':source0,'label':'SCPT0 raw cone data (2018)','association':'Project 92151.14 and test date match overview SCPT0'},{'path':sourcev,'label':'SCPT0 Vs and Gmax (2018)','association':'Project 92151.14, Hinge left/right seismic results'},{'path':'Field test/Seismic CPT/2018 Geo/SCPT Hinge.pdf','label':'SCPT Hinge report (2018)','association':'Original source report'}]})
 geo=json.loads((Path(__file__).parent/'assets/denmark.geojson').read_text())
 import xml.etree.ElementTree as ET,base64
 kml=ET.parse(Path(__file__).parent/'exports/Hinge_boundaries_piles_CPT.kml');ns={'k':'http://www.opengis.net/kml/2.2'}
 polygon=kml.find('.//k:Polygon/k:outerBoundaryIs/k:LinearRing/k:coordinates',ns).text.split()
 coords=[list(map(float,x.split(',')[:2])) for x in polygon[:-1]]
 lonlat=[sum(p[i] for p in coords)/len(coords) for i in [0,1]]
 data['page_data']={'denmark':geo,'site_lon_lat':lonlat,'chart_image':{'width':5902,'height':3559,'frame':[445,42.5,2476.5,3075],'source':"Craig’s Soil Mechanics, 9th edition, Figure 6.9 (owner-supplied instructor figure)"},'geomorph_site':{'x':425,'y':226,'basis':'Owner annotation matched to the existing regional map; indicative position, not a surveyed footprint.'},'chart_data_uri':'data:image/png;base64,'+base64.b64encode((Path(__file__).parent/'assets/cpt-sbt-reference.png').read_bytes()).decode(),'chemistry_source':{'source':'Plots/Plots of results_Hinge_v2.xlsx','sheet':'Soil comp','range':'B73:H79','credit':'Mark and Anders (2017)'},'terrain_contours':{'path':'assets/hinge-contours.png','source':'Datafordeleren DHM, QGIS DHM kurve - 0,5 m (WMS)','layer':'dhm_kurve_0_5_m','interval_m':.5,'bounds':[564785,6249480,564945,6249568],'crs':'EPSG:25832','retrieved':'2026-12-04'},'SCPT0_note':'SCPT0 (2018, 92151.14): 2281 raw cone readings and 38 mean left/right seismic depths; no confirmed coordinates or zone. Site owner adopts a=0.75 (as SCPT1/2), qt=qc+0.25u2, and SCPT1 terrain 57.9 m DVR90 as a proxy. These are assumptions, not measured SCPT0 metadata. Raw cone penetration length is used as nominal depth; no inclination correction. Select Full site to include SCPT0.', 'SCPT1_note':'SCPT1 CPTu (1100 records) was already present. Its 10 seismic intervals are now re-read directly from the tabulated source; no duplicate sounding is appended.'}

def apply_page_layers(data):
 """Use adopted section boundaries; never replace missing picks by a fixed depth."""
 from section_analysis import cpt_pick
 picks={p['name']:p['boundary'] for p in data['sections']['locations'] if p.get('boundary')}
 missing=[]
 for p in data['points']+data.get('unlocated',[]):
  rows=p['rows'].get('cpt',[])
  if not rows:continue
  pick=picks.get(p['name']) or cpt_pick(rows)
  if not pick:missing.append(p['name'])
  for r in rows:
   r['geological_layer']=('Eocene / Søvind Marl' if r['depth_m']>=pick['depth_m'] else 'Clay till / Fill') if pick else None
   r['geological_boundary_m']=pick['depth_m'] if pick else None
   r['geological_boundary_basis']=pick.get('basis',pick.get('criterion','Steady CPT interpretation')) if pick else 'No accepted pick'
 data['page_data']['cpt_without_boundary']=missing
