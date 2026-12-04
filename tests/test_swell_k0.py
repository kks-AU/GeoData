import json,csv,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class SwellK0(unittest.TestCase):
 def test_counts_values_and_formula(self):
  d=json.loads((ROOT/'data.json').read_text());one=[];triax=[]
  for p in d['points']:
   for r in p['rows'].get('lab',[]):
    for key,pressure,dest in [('K0_swell_1d','swell_pressure_1d_kPa',one),('K0_swell_triax','swell_pressure_triax_kPa',triax)]:
     if r.get(key) is not None:
      dest.append(r);self.assertAlmostEqual(r[key],(3*r[pressure]/r['swell_sigma_eff_kPa']-1)/2)
  self.assertEqual(len(one),4);self.assertEqual(len(triax),8)
  self.assertAlmostEqual(next(r for r in one if r['depth_m']==5.5)['K0_swell_1d'],2.336986741815293)
 def test_qualifications_are_not_exact_values(self):
  d=json.loads((ROOT/'data.json').read_text());rs=[r for p in d['points'] for r in p['rows'].get('lab',[]) if r.get('source_row') in [47,48,49] and r['source']=='Test site hinge_overview_v4.xlsx']
  self.assertEqual(len(rs),3)
  for r in rs:self.assertIsNone(r['K0_swell_1d']);self.assertIsInstance(r['K0_swell_1d_reported'],str)
 def test_matlab_portable_inputs(self):
  with (ROOT/'matlab/hinge_profiles/data/swell_k0.csv').open() as f:rs=list(csv.DictReader(f))
  self.assertEqual(len(rs),12);self.assertEqual({r['source_cell'] for r in rs if r['method']=='1D swell'},{'BF33','BF34','BF35','BF36'})
