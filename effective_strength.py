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

 apply_shear_strength(data,path)

def apply_shear_strength(data,path):
 import openpyxl
 def number(v):return float(v) if isinstance(v,(int,float)) and math.isfinite(v) else None
 def norm(v):return re.sub(r'[^A-Z0-9]','',str(v).upper()).replace('TSHBH','TSHB')
 aliases={norm(a):p for p in data['points'] for a in [p['name'],*p['name'].split('/')]}
 for p in data['points']+data.get('unlocated',[]):p['rows'].pop('shear_strength',None)
 w=openpyxl.load_workbook(path,data_only=True,read_only=True);counts={'DSS':0,'RS':0}
 for i,r in enumerate(w['Lab test data'].values,1):
  if i<7 or str(r[8]) not in ['DSS','RS']:continue
  kind=str(r[8]);counts[kind]+=1;name=str(r[0]);p=aliases.get(norm(name)) or next((p for p in data['unlocated'] if p['name']==name),None)
  if p is None:continue
  common={'location_id':name,'depth_m':number(r[7]),'depth_reported':str(r[7]),'test_id':str(r[2] or ''),'sample':str(r[1] or ''),'test_type':kind,'sample_state':str(r[9]),'test_family':kind,'wl_percent':number(r[21]),'wl_reported':str(r[21]) if r[21] is not None else None,'calcite_percent':number(r[25]),'source':path.name,'source_sheet':'Lab test data','source_row':i,'notes':str(r[63] or ''),'shear_strain_percent':number(r[42])}
  stages=[(41,40,'')] if kind=='DSS' else [(44,45,'a'),(46,47,'b'),(48,49,'c')]
  for normal,shear,suffix in stages:
   x=number(r[normal]);y=number(r[shear])
   if x is None or y is None:continue
   rec={**common,'plot_test_no':('D' if kind=='DSS' else 'R')+f'{counts[kind]:02d}'+suffix,'sigma_normal_failure_kPa':x,'tau_failure_kPa':y,'result_type':'Reported DSS (15% strain)' if kind=='DSS' else 'Residual ring shear','stress_source_cells':f'{openpyxl.utils.get_column_letter(normal+1)}{i};{openpyxl.utils.get_column_letter(shear+1)}{i}'}
   p['rows'].setdefault('shear_strength',[]).append(rec)
 w.close()
 data['datasets']['shear_strength']={'label':'DSS and residual ring shear stress pairs','mode':'points','fields':{'sigma_normal_failure_kPa':'Effective normal stress σ′n (kPa)','tau_failure_kPa':'Shear stress τ (kPa)'},'note':'DSS uses reported stresses at 15% shear strain; ring shear uses the three reported residual stress pairs. Sample-state qualifications and DSS source notes are retained.'}
