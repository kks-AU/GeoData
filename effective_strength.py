"""Import effective failure summaries, including composite reconstituted samples."""
import math,re

def apply_effective_strength(data,path):
 import openpyxl
 def number(v):return float(v) if isinstance(v,(int,float)) and math.isfinite(v) else None
 def norm(v):return re.sub(r'[^A-Z0-9]','',str(v).upper()).replace('TSHBH','TSHB')
 aliases={norm(a):p for p in data['points'] for a in [p['name'],*p['name'].split('/')]}
 for p in data['points']+data.get('unlocated',[]):p['rows'].pop('effective_strength',None)
 test_number=0
 w=openpyxl.load_workbook(path,data_only=True,read_only=True)
 for i,r in enumerate(w['Lab test data'].values,1):
  if i<7 or number(r[28]) is None or number(r[29]) is None:continue
  test_number+=1
  name=str(r[0]);p=aliases.get(norm(name))
  if p is None:
   p=next((x for x in data.get('unlocated',[]) if x['name']==name),None)
   if p is None:
    p={'name':name,'category':'Unlocated study record','x':None,'y':None,'zone':None,'rows':{},'files':[{'path':path.name,'label':'Site overview v4','kind':'source'}],'tags':['Composite reconstituted samples'],'coordinateSource':'Composite source; no single QGIS coordinate'};data.setdefault('unlocated',[]).append(p)
  sv=number(r[29]);sh=number(r[28]);q=sv-sh;t=q/2;s=(sv+sh)/2;mean=(sv+2*sh)/3
  rec={'plot_test_no':f'T{test_number:02d}','location_id':name,'depth_m':number(r[7]),'depth_reported':str(r[7]),'sample':str(r[1] or ''),'test_id':str(r[2] or ''),'test_type':str(r[8]),'sample_state':str(r[9]),'laboratory':str(r[60] or ''),'sigma_v_failure_kPa':sv,'sigma_h_failure_kPa':sh,'p_failure_kPa':mean,'q_failure_kPa':q,'s_failure_kPa':s,'t_failure_kPa':t,'wl_percent':number(r[21]),'wl_reported':str(r[21]) if r[21] is not None else None,'calcite_percent':number(r[25]),'source':path.name,'source_sheet':'Lab test data','source_row':i,'stress_source_cells':f'AC{i}:AH{i}','index_source_cells':f'V{i};Z{i}'}
  p['rows'].setdefault('effective_strength',[]).append(rec)
 w.close()
 data['datasets']['effective_strength']={'label':'Effective stress at laboratory failure','mode':'points','fields':{'p_failure_kPa':'Mean effective stress p′ (kPa)','q_failure_kPa':'Signed deviator stress q (kPa)','s_failure_kPa':'Effective stress s′ (kPa)','t_failure_kPa':'Signed shear stress t (kPa)','wl_percent':'Liquid limit (%)','calcite_percent':'Calcite (%)'},'note':'Failure summaries, not complete stress paths. Reconstituted composite samples retain their source description and have no inferred point coordinate or single depth.'}
