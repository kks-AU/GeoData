"""QGIS zone geometry and the equations used in plot_hinge_profiles.m."""
import math,csv

def cross(p,a,b):return (b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])

def clip_ring(ring,a,b,sign):
 vertices=ring[:-1] if ring[0]==ring[-1] else ring[:]
 result=[]
 for p,q in zip(vertices,vertices[1:]+vertices[:1]):
  dp=sign*cross(p,a,b);dq=sign*cross(q,a,b)
  if dp>=-1e-8:result.append(p)
  if (dp>=0)!=(dq>=0):
   t=dp/(dp-dq);result.append([p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1])])
 return result+[result[0]] if result else []

def apply_analysis(data,root):
 outline=data['boundary'][0];divider=data['boundary'][1];a,b=divider[:2]
 west=clip_ring(outline,a,b,-1);east=clip_ring(outline,a,b,1)
 data['zones']={'source':'Site investigation/QGIS/Site boundary.shp','crs':'EPSG:25832','divider':[a,b],'areas':[{'id':'A','label':'Zone A · west','polygon':west,'color':'#1975bb'},{'id':'B','label':'Zone B · east','polygon':east,'color':'#cf6c22'}],'note':'QGIS internal divider extended to intersect the site outline; null geometries ignored.'}
 for p in data['points']:p['zone']='A' if cross([p['x'],p['y']],a,b)<=0 else 'B'
 for p in data.get('unlocated',[]):p['zone']=None
 with (root/'inputs/calibration_pairs.csv').open() as f:pairs=list(csv.DictReader(f))
 nkt=sum(float(r['qnet_kPa'])**2 for r in pairs)/sum(float(r['qnet_kPa'])*float(r['cfv_kPa']) for r in pairs)
 def numeric(v):return isinstance(v,(float,int)) and math.isfinite(v)
 for p in data['points']+data.get('unlocated',[]):
  for r in p['rows'].get('cpt',[]):
   z=r['depth_m'];sv=19*min(z,3.2)+16.6*max(z-3.2,0);u0=9.81*max(z-.8,0);eff=sv-u0;qt=r.get('qt_MPa');fs=r.get('fs_kPa');u=r.get('u2_MPa');q=1000*qt-sv if numeric(qt) else None
   r.update(sigma_v_kPa=sv,u0_kPa=u0,sigma_eff_kPa=eff,SBTn_CPT=None,qnet_MPa=q/1000 if numeric(q) else None,su_CPT_kPa=q/nkt if numeric(q) and q>0 and z>=3.2 else None,gamma_CPT_kN_m3=None,OCR_CPT=None,K0_CPT=None,Ic_CPT=None,Qtn_CPT=None,Fr_CPT=None,Qt_CPT=None,Bq_CPT=None)
   if numeric(q) and q>0 and z>=.2 and numeric(u):r['Bq_CPT']=(1000*u-u0)/q
   valid=numeric(q) and q>0 and eff>0 and numeric(fs) and fs>0 and z>=.2 and numeric(qt) and qt>0
   if valid:
    rf=100*fs/(1000*qt);fr=100*fs/q;r['gamma_CPT_kN_m3']=9.81*(.27*math.log10(rf)+.36*math.log10(qt/.1)+1.236)
    exponent=1
    for _ in range(30):
     qtn=(q/100)*(100/eff)**exponent;ic=math.sqrt((3.47-math.log10(qtn))**2+(math.log10(fr)+1.22)**2);exponent=min(1,.381*ic+.05*eff/100-.15)
    r['Qtn_CPT']=qtn;r['Fr_CPT']=fr;r['SBTn_CPT']=7-sum(ic>=edge for edge in [1.31,2.05,2.6,2.95,3.6]);r['Ic_CPT']=ic;r['Qt_CPT']=q/eff
    if z>=3.2 and ic>=2.6:
     ocr=.25*(q/eff)**1.25;r['OCR_CPT']=ocr;r['K0_CPT']=(1-math.sin(math.radians(25)))*ocr**math.sin(math.radians(25))
  for r in p['rows'].get('dmt_interpreted',[]):
   a=r.get('p0_kPa');b=r.get('p1_kPa');r['ED_MPa']=34.7*(b-a)/1000 if numeric(a) and numeric(b) and b>a and not r.get('plot_excluded') else None
  for r in p['rows'].get('seismic',[]):
   z=r.get('depth_m');vs=r.get('Vs_m_s');r['gamma_Vs_kN_m3']=8.32*math.log10(vs)-1.61*math.log10(z) if numeric(z) and z>0 and numeric(vs) and vs>0 else None
 data['analysis']={'method':'Equations and exclusions from plot_hinge_profiles.m','Nkt':nkt,'calibration_pairs':len(pairs),'gamma_upper_kN_m3':19,'gamma_clay_kN_m3':16.6,'interface_m':3.2,'water_table_m':.8,'phi_eff_deg':25,'CPT_note':'Nkt fitted to 39 vane pairs at TSH.CPT1–3 / TSH.B1–3-A; applying this factor to TFCPT1–10 is an extension of the earlier six-sounding MATLAB analysis. Strength curves start at 3.2 m with positive net resistance.','density_note':'CPT unit weight uses Robertson/Cabal correlation; seismic unit weight uses 8.32 log10(Vs) − 1.61 log10(z). Neither replaces the assumed geostatic unit weights.','lab_note':'Only intact undrained triaxial/DSS strength is shown. Anders/Mark imposed-pressure tests are excluded by default, as in MATLAB; an explicit option includes them.','DMT_note':'Existing Marchetti reduction and ID<1.2 screening; >20 / rupture readings excluded.','zone_counts':{z:sum(p['zone']==z for p in data['points']) for z in ['A','B']}}

 from section_analysis import apply_sections
 apply_sections(data)
