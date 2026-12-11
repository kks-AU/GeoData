import json,unittest
from pathlib import Path
import openpyxl
from workspace_paths import resolve_site
ROOT=Path(__file__).resolve().parents[1]
class SpecimenMetadata(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.d=json.loads((ROOT/'data.json').read_text());cls.locations=cls.d['points']+cls.d['unlocated'];cls.rows=[r for p in cls.locations for key in ['effective_strength','shear_strength','triaxial_response'] for r in p['rows'].get(key,[])];w=openpyxl.load_workbook(resolve_site()/'Test site hinge_overview_v4.xlsx',read_only=True,data_only=True);cls.source={i:list(r) for i,r in enumerate(w['Lab test data'].values,1)};w.close()
 def test_metadata_matches_the_same_overview_specimen(self):
  self.assertEqual(len(self.rows),63)
  for r in self.rows:
   i=r['overview_row'];s=self.source[i];self.assertEqual(r['overview_borehole'],str(s[0]));self.assertEqual(r['overview_sample_id'],str(s[1]) if s[1] is not None else '');self.assertEqual(r['overview_lab_id'],str(s[2]) if s[2] is not None else '');self.assertEqual(r['wl_reported'],str(s[21]) if s[21] is not None else None);self.assertEqual(r['calcite_percent'],s[25] if isinstance(s[25],(int,float)) else None);self.assertEqual(r['sample_description'],s[5]);self.assertEqual(r['index_source_cells'],f'V{i};Z{i}')
 def test_camilla_borehole_and_sample_matches_are_explicit(self):
  expected={'T22':('TSH.B1-B',15,174,9.5),'T23':('TSH.B2-B',16,146,12),'T24':('TSH.B2-A',17,205,9.8),'T25':('TSH.B3-B',18,215,8.8)}
  for p in self.locations:
   for r in p['rows'].get('effective_strength',[]):
    if r['plot_test_no'] in expected:
     location,row,wl,calcite=expected[r['plot_test_no']];self.assertEqual(p['name'],location);self.assertIsNotNone(p['x']);self.assertEqual(r['depth_m'],8.35);self.assertEqual(r['sample'],'17A');self.assertEqual(r['overview_row'],row);self.assertEqual(r['wl_percent'],wl);self.assertEqual(r['calcite_percent'],calcite);self.assertEqual(r['reported_failure_state']['source_sheet'],'Shear_2');self.assertEqual(r['reported_failure_state']['source_row'],5);self.assertIn('No coordinate inferred',r['metadata_location_match'])
 def test_ac_existing_values_retained_and_blank_calcite_not_filled(self):
  rows={r['plot_test_no']:r for p in self.locations for r in p['rows'].get('effective_strength',[])}
  for no,sample,wl,depth in [('T01','4',163,8.35),('T02','7',207,10.35),('T03','4',139,8.35)]:
   r=rows[no];self.assertEqual(r['sample'],sample);self.assertEqual(r['wl_percent'],wl);self.assertEqual(r['depth_m'],depth);self.assertIsNone(r['calcite_percent'])
 def test_empty_specimen_properties_not_borrowed_from_another_depth(self):
  r=next(r for r in self.rows if r.get('plot_test_no')=='T15');self.assertEqual(r['sample'],'14AA');self.assertIsNone(r['wl_percent']);self.assertIsNone(r['calcite_percent']);self.assertEqual(r['index_source_cells'],'V51;Z51')

 def test_every_numerical_curve_links_to_its_failure_summary(self):
  failures={r['plot_test_no']:r for p in self.locations for r in p['rows'].get('effective_strength',[])}
  curves=[r for p in self.locations for r in p['rows'].get('triaxial_response',[])]
  self.assertEqual(len(curves),25)
  for r in curves:
   f=failures[r['plot_test_no']];self.assertEqual(r['overview_row'],f['overview_row']);self.assertEqual(r['sample'],f['sample']);self.assertEqual(r['failure_summary_source'],f['source']);self.assertEqual(r['failure_summary_row'],f['source_row'])
   for field in ['p_failure_kPa','q_failure_kPa','s_failure_kPa','t_failure_kPa']:self.assertEqual(r[field],f[field])

 def test_camilla_failure_strain_uses_the_selected_source_point(self):
  expected={'T22':(10.03,'Y4'),'T23':(6.43,'Y2'),'T24':(9.8,'B9616'),'T25':(7.09,'W2')}
  for p in self.locations:
   for r in p['rows'].get('effective_strength',[]):
    if r['plot_test_no'] in expected:
     strain,cell=expected[r['plot_test_no']];old=r['reported_failure_state'];self.assertEqual(old['failure_axial_strain_percent'],strain);self.assertEqual(old['failure_axial_strain_cell'],cell);self.assertEqual(old['failure_axial_strain_sheet'],'Shear_2');self.assertEqual(old['failure_axial_strain_source'],old['source'])
