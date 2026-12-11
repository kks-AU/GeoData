"""Data integrity checks against original AGS and workbook records."""
import unittest,json,csv,re,math
from pathlib import Path
from collections import Counter
from import_hinge import parse_ags,workbook,number
from workspace_paths import resolve_site
ROOT=Path(__file__).resolve().parents[1]
class HingeData(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.data=json.loads((ROOT/'data.json').read_text());cls.locations={p['name']:p for p in cls.data['points']+cls.data['unlocated']};cls.site=resolve_site()
 def all_rows(self,key):return [r for p in self.locations.values() for r in p['rows'].get(key,[])]
 def test_no_fabricated_coordinates(self):
  self.assertEqual(len(self.data['points']),61);self.assertEqual({p['name'] for p in self.data['unlocated']},{'DMT1a','Test pile area','TFRP1 + TFVWP1FG','Pore-water samples · A1/A2 (2017)','SCPT0','Camilla 2019 · B1_Rmld (reconstituted)','Camilla 2019 · B2.1 (reconstituted)','Camilla 2019 · B2.2_Rmld (reconstituted)','Camilla 2019 · B3_Rmld (reconstituted)'})
  self.assertTrue(all(p['x'] is None and p['y'] is None for p in self.data['unlocated']))
 def test_ags_record_counts_and_values(self):
  path=self.site/'Site investigation/Geotekniske boringer/2017 Geo - Thomas Rye Phd/91011_gg2020_export_v12.ags';g=parse_ags(path)
  for group,key in [('SAMP','samples'),('LNMC','classification'),('LLPL','classification'),('LDEN','classification'),('IVAN','vane')]:
   rows=[r for r in self.all_rows(key) if r.get('record_kind')=='AGS '+group];self.assertEqual(len(rows),len(g[group]['rows']))
  lnmc=[r for r in self.all_rows('classification') if r.get('record_kind')=='AGS LNMC'];self.assertEqual(len(lnmc),185)
  source={r['source_row']:r for r in g['LNMC']['rows']}
  for r in lnmc:self.assertEqual(r['w_percent'],number(source[r['source_row']]['LNMC_MC']))
  self.assertFalse(any('AGS-udtræk.ags' in r['source'] for r in self.all_rows('classification')))
 def test_geogis_strata_keeps_interpretations(self):
  rows=self.all_rows('stratigraphy');self.assertEqual(Counter(r['interpretation'] for r in rows),{'T':11,'X':12});self.assertEqual(len(self.all_rows('strata_boundaries')),9)
  r=[r for r in self.locations['TSH.B1-A']['rows']['stratigraphy'] if r['interpretation']=='T'];self.assertEqual([(x['top_m'],x['base_m']) for x in r],[(0,0.8),(0.8,1.3),(1.3,2.8),(2.8,10)])
  self.assertFalse(any(p['rows'].get('stratigraphy') for p in self.data['points'] if p['name'].startswith('TF')))
 def test_cpt_conversion_matches_source(self):
  f=self.site/'Field test/CPTu/2017 Geo-Thomas Rye Phd/CPT forsøg 1 - 10.xlsx';_,rows=workbook(f,'Ark1')
  for n in range(1,11):
   data=self.locations[f'TFCPT{n}']['rows']['cpt'];j=1+(n-1)*12;expected=[(i,r) for i,r in enumerate(rows[3:],4) if number(r[j]) is not None];self.assertEqual(len(data),len(expected))
   byrow={r['source_row']:r for r in data}
   for i,r in expected:
    x=byrow[i];self.assertEqual(x['depth_m'],number(r[j]));self.assertEqual(x['qt_MPa'],number(r[j+7]));self.assertEqual(x['qc_MPa'],number(r[j+2]));self.assertEqual(x['fs_kPa'],number(r[j+3])*1000 if number(r[j+3]) is not None else None)
  self.assertEqual(len(self.all_rows('cpt')),21813)
 def test_vane_and_classification_no_duplicate_export(self):
  self.assertEqual(len(self.all_rows('vane')),63)
  self.assertEqual(sum(r.get('record_kind')=='GeoGIS classification' for r in self.all_rows('classification')),80)
  f=self.site/'Site investigation/Geotekniske boringer/2019 Aarsleff_COWI - Jannie Knudsen Phd/GeoGIS dataudtræk/A070212_Vingeforsøg.xlsx';_,rows=workbook(f)
  exported={r['source_row']:r for r in self.all_rows('vane') if r['source'].endswith('A070212_Vingeforsøg.xlsx')}
  for i,r in enumerate(rows[1:],2):self.assertEqual(exported[i]['cfv_kPa'],number(r[7]));self.assertEqual(exported[i]['crv_kPa'],number(r[10]))
 def test_dmt_censoring_and_raw_readings(self):
  raw=self.all_rows('dmt_raw');self.assertEqual(len(raw),74);censored=[r for r in raw if r.get('B_gt20')==1];self.assertTrue(censored)
  self.assertTrue(all(r.get('plot_excluded') and r.get('A_bar') is not None and r['B_recorded'].strip()=='>20' for r in censored))
  interpreted=[r for r in self.all_rows('dmt_interpreted') if r.get('B_gt20')==1];self.assertTrue(all(r.get('p0_kPa') is None and r.get('su_kPa') is None for r in interpreted))
 def test_laboratory_states_and_yield_stress(self):
  rows=self.all_rows('lab');self.assertEqual(len(rows),50);self.assertGreater(len({r['test_type'] for r in rows}),3);self.assertGreater(len({r['sample_state'] for r in rows}),1)
  self.assertTrue(any(r.get('yield_kPa') is not None for r in rows));self.assertTrue(all('pc_kPa' in r and 'yield_kPa' in r for r in rows))
 def test_reported_PI_preserved(self):
  rows=[r for r in self.all_rows('classification') if r.get('PI_percent') is not None and r.get('PI_reported_percent') is not None]
  self.assertTrue(any(abs(r['PI_percent']-r['PI_reported_percent'])>0.01 for r in rows))
  for r in rows:self.assertAlmostEqual(r['PI_percent'],r['wl_percent']-r['wp_percent'])
 def test_embedded_snapshot_matches_json(self):
  s=(ROOT/'index.html').read_text();embedded=json.loads(re.search(r'<script id="site-data" type="application/json">(.*?)</script>',s,re.S).group(1));self.assertEqual(embedded,self.data)
  for key in ['apikey=','token=']:self.assertNotIn(key,s.lower())
if __name__=='__main__':unittest.main()
