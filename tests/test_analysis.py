import unittest,json,csv,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class AnalysisAndZones(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.data=json.loads((ROOT/'data.json').read_text())
 def test_qgis_zone_membership(self):
  def inside(p,ring):
   x,y=p;result=False
   for a,b in zip(ring,ring[1:]):
    if ((a[1]>y)!=(b[1]>y)) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:result=not result
   return result
  self.assertEqual(self.data['analysis']['zone_counts'],{'A':51,'B':10})
  for z in self.data['zones']['areas']:
   for p in self.data['points']:
    if p['zone']==z['id']:self.assertTrue(inside((p['x'],p['y']),z['polygon']),p['name'])
  self.assertTrue(all(p['zone'] is None for p in self.data['unlocated']))
 def test_zone_areas_partition_site(self):
  def area(ring):
   ox,oy=ring[0];ps=[(x-ox,y-oy) for x,y in ring];return abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(ps,ps[1:]+ps[:1])))/2
  self.assertAlmostEqual(sum(area(z['polygon']) for z in self.data['zones']['areas']),area(self.data['boundary'][0]),places=6)
 def test_strength_uses_saved_calibration_and_screen(self):
  with (ROOT/'inputs/calibration_pairs.csv').open() as f:pairs=list(csv.DictReader(f))
  n=sum(float(r['qnet_kPa'])**2 for r in pairs)/sum(float(r['qnet_kPa'])*float(r['cfv_kPa']) for r in pairs);self.assertEqual(len(pairs),39);self.assertAlmostEqual(n,5.878014636719527)
  for p in self.data['points']:
   for r in p['rows'].get('cpt',[]):
    if r['su_CPT_kPa'] is not None:self.assertGreaterEqual(r['depth_m'],3.2);self.assertAlmostEqual(r['su_CPT_kPa'],r['qnet_MPa']*1000/n)
 def test_unit_weight_equations(self):
  for p in self.data['points']:
   for r in p['rows'].get('cpt',[]):
    if r['gamma_CPT_kN_m3'] is not None:
     rf=100*r['fs_kPa']/(1000*r['qt_MPa']);expected=9.81*(.27*math.log10(rf)+.36*math.log10(r['qt_MPa']/.1)+1.236);self.assertAlmostEqual(r['gamma_CPT_kN_m3'],expected)
   for r in p['rows'].get('seismic',[]):
    self.assertAlmostEqual(r['gamma_Vs_kN_m3'],8.32*math.log10(r['Vs_m_s'])-1.61*math.log10(r['depth_m']))
 def test_one_plot_workspace(self):
  s=(ROOT/'template.html').read_text();self.assertEqual(s.count('id="unified-plot"'),1);self.assertNotIn('id="comparison"',s);self.assertNotIn('id="detail"',s);self.assertIn('id="area-select"',s);self.assertIn('id="location-dropdown"',s)
if __name__=='__main__':unittest.main()
