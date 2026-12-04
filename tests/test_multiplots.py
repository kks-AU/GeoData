import json,unittest,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class MultiParameters(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.d=json.loads((ROOT/'data.json').read_text())
 def test_cpt_qtn_and_fr_match_normalization(self):
  count=0
  for p in self.d['points']:
   for r in p['rows'].get('cpt',[]):
    if r['Qtn_CPT'] is None:continue
    count+=1;q=r['qnet_MPa']*1000;eff=r['sigma_eff_kPa'];fr=100*r['fs_kPa']/q
    self.assertAlmostEqual(r['Fr_CPT'],fr)
    exponent=1
    for _ in range(30):
     qtn=q/100*(100/eff)**exponent;ic=math.hypot(3.47-math.log10(qtn),math.log10(fr)+1.22);exponent=min(1,.381*ic+.05*eff/100-.15)
    self.assertAlmostEqual(r['Qtn_CPT'],qtn)
  self.assertGreater(count,10000)
 def test_dmt_modulus_units_and_qualifications(self):
  records=[r for p in self.d['points']+self.d['unlocated'] for r in p['rows'].get('dmt_interpreted',[])]
  for r in records:
   if r['ED_MPa'] is not None:self.assertAlmostEqual(r['ED_MPa'],34.7*(r['p1_kPa']-r['p0_kPa'])/1000);self.assertFalse(r.get('plot_excluded'))
  self.assertTrue(any(r['ED_MPa'] is not None for r in records))
