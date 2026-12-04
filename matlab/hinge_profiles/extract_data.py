"""Read-only extraction of site workbooks to portable CSV inputs for MATLAB."""
from pathlib import Path
import csv, math
import openpyxl
P=Path('/Users/au232213/Library/CloudStorage/OneDrive-AarhusUniversitet 2/AU.ENG. Geotechnical Research Group/Forskningsprojekter/2021 DK test sites/Test site Hinge - high plasticity clay')
O=Path(__file__).resolve().parent/'data'; O.mkdir(exist_ok=True)
def rows(f,s=None):
 w=openpyxl.load_workbook(P/f,data_only=True,read_only=True)
 return list((w[s] if s else w.active).values)
def num(v): return float(v) if isinstance(v,(int,float)) and not isinstance(v,bool) else math.nan
def out(name,header,data):
 with (O/(name+'.csv')).open('w') as f:
  w=csv.writer(f); w.writerow(header); w.writerows(data)
f='Test site hinge_overview_v4.xlsx'
lab=[]
for i,r in enumerate(rows(f,'Lab test data'),1):
 if i<7 or r[9]!='Intact' or not math.isfinite(num(r[7])): continue
 typ=str(r[8]); strength=num(r[34]) if 'CIU' in typ else num(r[40]) if typ=='DSS' else math.nan
 if math.isfinite(strength): lab.append([r[0],r[2],r[7],typ,abs(strength),num(r[26]),num(r[18]),num(r[20]),num(r[21]),num(r[23]),str(r[60]),f,i])
out('lab',['borehole','test_id','depth_m','test_type','su_kPa','pc_kPa','w_percent','wp_percent','wl_percent','gamma_kN_m3','laboratory','source','source_row'],lab)
props=[]
for i,r in enumerate(rows(f,'Lab test data'),1):
 if i>=7 and r[9]=='Intact' and math.isfinite(num(r[7])):
  props.append([str(r[0]),num(r[7]),num(r[20]),num(r[21]),num(r[23]),f,i])
out('lab_properties',['borehole','depth_m','wp_percent','wl_percent','gamma_kN_m3','source','source_row'],props)
oed=[]
for i,r in enumerate(rows(f,'Lab test data'),1):
 if i>=7 and r[9]=='Intact' and math.isfinite(num(r[7])) and math.isfinite(num(r[54])):
  oed.append([str(r[0]),num(r[7]),num(r[54]),num(r[14]),num(r[55]),f,i])
out('oedometer',['borehole','depth_m','yield_kPa','source_sigma_eff_kPa','source_OCR','source','source_row'],oed)
chem=[]
for i,r in enumerate(rows(f,'Lab test data'),1):
 if i>=7 and r[9]=='Intact' and math.isfinite(num(r[7])) and math.isfinite(num(r[25])):
  chem.append([str(r[0]),num(r[7]),num(r[25]),f,i])
out('calcite',['borehole','depth_m','calcite_percent','source','source_row'],chem)
f='Site investigation/Geotekniske boringer/2019 Aarsleff_COWI - Jannie Knudsen Phd/GeoGIS dataudtræk/A070212_Vingeforsøg.xlsx'
out('vane',['borehole','depth_m','cfv_kPa','crv_kPa','layer','source','source_row'],[[r[2],num(r[0]),num(r[7]),num(r[10]),r[13],f,i] for i,r in enumerate(rows(f),1) if i>1 and math.isfinite(num(r[7]))])
f='Lab testing/Classification test/2023 Aarsleff-COWI/A070212_Klassifikationsforsøg.xlsx'
classification=[[r[1],r[2],num(r[5]),num(r[10]),num(r[18]),num(r[17]),num(r[11]),f,i] for i,r in enumerate(rows(f),1) if i>1 and math.isfinite(num(r[5]))]
f17='Lab testing/Classification test/2017 TFHinge_IP_TRS/Soil_parameters_test_pile_Area.xlsx'
for i,r in enumerate(rows(f17,'Classification parameters'),1):
 if not (4<=i<=35) or not math.isfinite(num(r[0])): continue
 for bh,j in [('TFSP6',1),('TFSP7',8),('TFSP8',15),('TFSP9',22),('Test pile area',29)]:
  classification.append([bh,'',num(r[0]),num(r[j]),num(r[j+5]),num(r[j+4]),num(r[j+3]),f17,i])
  if math.isfinite(num(r[j+1])): chem.append([bh,num(r[0]),num(r[j+1]),f17,i])
out('calcite',['borehole','depth_m','calcite_percent','source','source_row'],chem)
out('classification',['borehole','sample','depth_m','w_percent','wp_percent','wl_percent','gamma_kN_m3','source','source_row'],classification)
cpt=[]
# Include the ten earlier Geo CPTs, preserving corrected qt and fs units.
f='Field test/CPTu/2017 Geo-Thomas Rye Phd/CPT forsøg 1 - 10.xlsx'
a=rows(f,'Ark1')
for j,ident in enumerate(a[0]):
 if not isinstance(ident,str) or not __import__('re').fullmatch(r'TFCPT\d+',ident):continue
 assert str(a[2][j+2]).lower()=='mpa' and str(a[2][j+3]).lower()=='mpa'
 for i,r in enumerate(a[3:],4):
  if math.isfinite(num(r[j])):cpt.append([ident,num(r[j]),num(r[j+7]),num(r[j+5]),num(r[j+3])*1000,f,i,num(r[j+2])])
for n in range(1,5):
 f=f'Field test/CPTu/2019 Aarsleff_COWI-Jannie Knudsen Phd/TSH.CPT{n}_CPT Data.xlsx'
 for i,r in enumerate(rows(f,'CPT Data'),1):
  if i>1 and math.isfinite(num(r[1])): cpt.append([f'TSH.CPT{n}',num(r[1]),num(r[8]),num(r[6]),num(r[4])*1000,f,i,num(r[3])])
f='Field test/CPTu/2022 Geo test site characterisation/205931_CPT_Rådata_mod.xlsx'
for n in [1,2]:
 for i,r in enumerate(rows(f,f'SCPT{n}'),1):
  if i>=13 and math.isfinite(num(r[2])): cpt.append([f'SCPT{n}',num(r[2]),num(r[8]),num(r[6]),num(r[5])*1000,f,i,num(r[3])])
out('cpt',['sounding','depth_m','qt_MPa','u2_MPa','fs_kPa','source','source_row','qc_MPa'],cpt)
seismic=[]
for n in [1,2]:
 f=f'Field test/Seismic CPT/2021 Geo/SCPT{n}_tabulated_results_v1.xlsx'
 rr=rows(f)
 for j,r in enumerate(rr):
  if len(r)>10 and math.isfinite(num(r[9])) and math.isfinite(num(r[10])):
   g=(num(r[6])+num(rr[j+1][6]))/2
   seismic.append([f'SCPT{n}',r[9],r[10],g,g/9.81*r[10]**2/1000,f,j+1])
out('seismic',['sounding','depth_m','Vs_m_s','gamma_kN_m3','G0_MPa','source','source_row'],seismic)
print('Extracted:',len(lab),'lab,',len(classification),'classification,',len(cpt),'CPT,',len(seismic),'seismic rows')
f='Field test/DMT/Geo 2021/205931_DMT_forsøgsdata.xlsx'
dmt=[]
for sounding,da,db in [('DMT1',-.17,.45),('DMT1a',-.17,.46),('DMT2',.10,.805)]:
 for i,r in enumerate(rows(f,sounding),1):
  if not 15<=i<=40: continue
  for j in [1,5,9]:
   z,a,b=map(num,r[j:j+3]); raw_b=str(r[j+2] or '')
   if math.isfinite(z) and math.isfinite(a) and z>0:
    censored=raw_b.strip()=='>20'
    # Preserve the recorded qualifier; never substitute 20 for a >20 value.
    dmt.append([sounding,z,a,b,int(censored),raw_b,da,db,f,i])
out('dmt_raw',['sounding','depth_m','A_bar','B_bar','B_gt20','B_recorded','deltaA_bar','deltaB_bar','source','source_row'],sorted(dmt))

# Swell-test K0 interpretations: retain workbook numeric formula results only.
swell=[]
for i,r in enumerate(rows('Test site hinge_overview_v4.xlsx','Lab test data'),1):
 if i<7 or not r[0] or not math.isfinite(num(r[7])):continue
 for j,pressure,method,col in [(57,56,'1D swell','BF'),(39,38,'Triaxial swell','AN')]:
  if math.isfinite(num(r[j])):swell.append([r[0],num(r[7]),num(r[j]),method,num(r[14]),num(r[pressure]),'Test site hinge_overview_v4.xlsx',i,col+str(i)])
out('swell_k0',['borehole','depth_m','K0','method','sigma_eff_kPa','swell_pressure_kPa','source','source_row','source_cell'],swell)

# Effective stress at failure, including composite reconstituted samples.
effective=[]
for i,r in enumerate(rows('Test site hinge_overview_v4.xlsx','Lab test data'),1):
 if i<7 or not math.isfinite(num(r[28])) or not math.isfinite(num(r[29])):continue
 sv=num(r[29]);sh=num(r[28])
 effective.append([r[0],num(r[7]),str(r[7]),str(r[1] or ''),str(r[2] or ''),str(r[8]),str(r[9]),str(r[60] or ''),sv,sh,(sv+2*sh)/3,sv-sh,(sv+sh)/2,(sv-sh)/2,num(r[21]),str(r[21] or ''),num(r[25]),'Test site hinge_overview_v4.xlsx','Lab test data',i,f'AC{i}:AH{i}',f'V{i};Z{i}',f'T{len(effective)+1:02d}'])
out('effective_failure',['location_id','depth_m','depth_reported','sample','test_id','test_type','sample_state','laboratory','sigma_v_failure_kPa','sigma_h_failure_kPa','p_failure_kPa','q_failure_kPa','s_failure_kPa','t_failure_kPa','wl_percent','wl_reported','calcite_percent','source','source_sheet','source_row','stress_source_cells','index_source_cells','plot_test_no'],effective)

# Direct DSS and residual ring-shear pairs; retain original sample states.
shear=[];counts={'DSS':0,'RS':0}
for i,r in enumerate(rows('Test site hinge_overview_v4.xlsx','Lab test data'),1):
 if i<7 or str(r[8]) not in counts:continue
 kind=str(r[8]);counts[kind]+=1
 stages=[(41,40,'')] if kind=='DSS' else [(44,45,'a'),(46,47,'b'),(48,49,'c')]
 for normal,tau,suffix in stages:
  if not math.isfinite(num(r[normal])) or not math.isfinite(num(r[tau])):continue
  shear.append([r[0],num(r[7]),str(r[7]),str(r[2] or ''),str(r[1] or ''),kind,str(r[9]),kind,num(r[21]),str(r[21] or ''),num(r[25]),'Test site hinge_overview_v4.xlsx','Lab test data',i,str(r[63] or ''),num(r[42]),('D' if kind=='DSS' else 'R')+f'{counts[kind]:02d}'+suffix,num(r[normal]),num(r[tau]),'Reported DSS (15% strain)' if kind=='DSS' else 'Residual ring shear','overview stress pair'])
out('shear_failure',['location_id','depth_m','depth_reported','test_id','sample','test_type','sample_state','test_family','wl_percent','wl_reported','calcite_percent','source','source_sheet','source_row','notes','shear_strain_percent','plot_test_no','sigma_normal_failure_kPa','tau_failure_kPa','result_type','stress_source_cells'],shear)
