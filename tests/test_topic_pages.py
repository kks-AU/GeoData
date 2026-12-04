import json,unittest,math
from pathlib import Path
import openpyxl
from workspace_paths import resolve_site
ROOT=Path(__file__).resolve().parents[1]
class TopicPages(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.d=json.loads((ROOT/'data.json').read_text());cls.site=resolve_site()
 def test_chemistry_units_depths_and_source_cells(self):
  p=next(p for p in self.d['unlocated'] if 'chemistry' in p['rows']);self.assertIsNone(p['x']);self.assertIsNone(p['y']);self.assertIsNone(p['zone'])
  rs=p['rows']['chemistry'];self.assertEqual([r['depth_m'] for r in rs],[6,7,12,14])
  w=openpyxl.load_workbook(self.site/rs[0]['source'],data_only=True,read_only=True);s=w['Soil comp']
  for r in rs:
   for key,col in [('Mg',4),('Na',5),('K',6),('Ca',7)]:self.assertEqual(r[key+'_mg_L'],s.cell(r['source_row'],col).value)
   self.assertAlmostEqual(sum(r[k+'_mg_L'] for k in ['Mg','Na','K','Ca']),r['sum_mg_L'],delta=.025) # Four components rounded to 0.01 mg/L; source sum retained.
  w.close()
 def test_scpt1_interval_midpoint_and_elastic_modulus(self):
  p=next(p for p in self.d['points'] if p['name']=='SCPT1/DMT1');self.assertEqual(len(p['rows']['cpt']),1100);self.assertEqual(len(p['rows']['seismic']),10)
  for r in p['rows']['seismic']:
   self.assertAlmostEqual(r['depth_m'],(r['module_top_m']+r['module_base_m'])/2)
   self.assertAlmostEqual(r['G0_MPa'],r['gamma_kN_m3']/9.81*r['Vs_m_s']**2/1000)
   self.assertEqual(r['source_sheet'],'Tabulated Results1')
 def test_geological_layer_split_uses_reviewed_picks(self):
  picks={p['name']:p['boundary'] for p in self.d['sections']['locations'] if p['boundary']}
  for p in self.d['points']:
   for r in p['rows'].get('cpt',[]):
    z=r['geological_boundary_m']
    if z is None:self.assertIsNone(r['geological_layer']);continue
    if p['name'] in picks:self.assertEqual(z,picks[p['name']]['depth_m'])
    self.assertEqual(r['geological_layer'],'Eocene / Søvind Marl' if r['depth_m']>=z else 'Clay till / Fill')
  self.assertEqual(picks['TFCPT8']['depth_m'],3)
  self.assertEqual(self.d['page_data']['cpt_without_boundary'],['TFCPT9'])
 def test_denmark_site_marker_and_assets(self):
  lon,lat=self.d['page_data']['site_lon_lat'];self.assertTrue(10<lon<10.1 and 56.3<lat<56.5)
  from PIL import Image
  image=Image.open(ROOT/self.d['page_data']['terrain_contours']['path']);self.assertEqual(image.size,(2400,1320));self.assertIsNotNone(image.getchannel('A').getbbox())
  for name in ['eocene-succession.png','geomorphology-geus.png','cpt-sbt-reference.png']:self.assertTrue((ROOT/'assets'/name).is_file())

class SCPT0Data(unittest.TestCase):
 def test_adopted_area_ratio_and_missing_location(self):
  d=json.loads((ROOT/'data.json').read_text());p=next(p for p in d['unlocated'] if p['name']=='SCPT0')
  self.assertIsNone(p['x']);self.assertIsNone(p['y']);self.assertIsNone(p['zone']);self.assertTrue(p['terrain']['assumed']);self.assertEqual(p['terrain']['elevation_m'],57.9)
  self.assertEqual(len(p['rows']['cpt']),2281);self.assertEqual(len(p['rows']['seismic']),38)
  for r in p['rows']['cpt']:
   self.assertEqual(r['area_ratio_a'],.75);self.assertTrue(r['qt_assumed_area_ratio']);self.assertAlmostEqual(r['qt_MPa'],r['qc_MPa']+.25*r['u2_MPa']);self.assertEqual(r['depth_m'],r['penetration_length_m'])
  for r in p['rows']['seismic']:
   self.assertAlmostEqual(r['Vs_m_s'],(r['Vs_left_m_s']+r['Vs_right_m_s'])/2);self.assertAlmostEqual(r['Vs_m_s'],r['source_mean_Vs_m_s']);self.assertEqual(r['gamma_kN_m3'],18);self.assertAlmostEqual(r['G0_MPa'],18/9.81*r['Vs_m_s']**2/1000)
  self.assertTrue(any(r['Qt_CPT'] is not None and r['geological_layer']=='Eocene / Søvind Marl' for r in p['rows']['cpt']))

if __name__=='__main__':unittest.main()
