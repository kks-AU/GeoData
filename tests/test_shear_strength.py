import json,csv,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class DirectShear(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.d=json.loads((ROOT/'data.json').read_text());cls.rows=[r for p in cls.d['points']+cls.d['unlocated'] for r in p['rows'].get('shear_strength',[])]
 def test_counts_and_direct_stress_pairs(self):
  self.assertEqual(len(self.rows),13);dss=[r for r in self.rows if r['test_family']=='DSS'];self.assertEqual(len(dss),4)
  r=next(r for r in dss if r['source_row']==58);self.assertEqual(r['sigma_normal_failure_kPa'],41.6);self.assertEqual(r['tau_failure_kPa'],23.4);self.assertEqual(r['shear_strain_percent'],15);self.assertIn('strange',r['notes'])
 def test_ring_shear_states_and_stages(self):
  rs=[r for r in self.rows if r['test_family']=='RS'];self.assertEqual(len(rs),9);self.assertEqual(sum(r['sample_state']=='Remoulded' for r in rs),6);self.assertEqual(sum(r['sample_state']=='Recon' for r in rs),3)
  for source in [39,40,41]:self.assertEqual({r['sigma_normal_failure_kPa'] for r in rs if r['source_row']==source},{25,50,100})
  self.assertTrue(all(r['result_type']=='Residual ring shear' for r in rs))
 def test_portable_data_and_unique_numbers(self):
  self.assertEqual(len({r['plot_test_no'] for r in self.rows}),13)
  with (ROOT/'matlab/hinge_profiles/data/shear_failure.csv').open() as f:rs=list(csv.DictReader(f))
  self.assertEqual(len(rs),13)
