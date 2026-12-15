import json,csv,math,statistics,unittest
from pathlib import Path
from PIL import Image,ImageChops
from mineralogy import load_sheet,calculate_replicate,bjoerslev
from workspace_paths import resolve_site
ROOT=Path(__file__).resolve().parents[1]
class MineralogyData(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.data=json.loads((ROOT/'data.json').read_text())['mineralogy'];cls.site=resolve_site()
 def test_sem_location_and_lossless_pixels(self):
  sem=self.data['sem'];self.assertEqual(len(sem),5)
  self.assertEqual({s['id']:s['depth_m'] for s in sem},{'sovind2_021':3.7,'sovind1_008':3.7,'sovind1_003':3.7,'sample1-1_013':6.3,'so-03_035':3.8})
  for s in sem:
   self.assertEqual(s['map_location'],'TSH.B3-C');self.assertIn('TSH B3C',s['overview_borehole_text'])
   source=Image.open(self.site/s['source']);saved=Image.open(ROOT/s['path']);self.assertEqual(source.size,saved.size);self.assertEqual(source.mode,saved.mode);self.assertTrue(source.tobytes()==saved.tobytes(),s['id']+' pixels changed')
 def test_all_treatments_and_replicates_with_exact_scan_columns(self):
  samples=self.data['xrd_samples'];self.assertEqual(len(samples),4);count=0
  for sample in samples:
   self.assertEqual({(s['replicate'],s['treatment']) for s in sample['scans']},{(r,t) for r in ['A','B'] for t in ['bulk','water','eg','h350','h550']})
   for s in sample['scans']:
    title,rows=load_sheet(self.site/s['source']);self.assertEqual(len(s['points']),len(rows)-1)
    for p in s['points']:
     source=rows[p[4]-1];self.assertEqual(p[:4],[source[1],source[2],source[4],source[3]])
    count+=len(s['points'])
  self.assertEqual(count,18824)
 def test_matlab_methods_match_scans_and_csv(self):
  for method in self.data['interpretations']:
   for sample in self.data['xrd_samples']:
    for i,rep in enumerate(['A','B'],1):
     eg=next(s for s in sample['scans'] if s['replicate']==rep and s['treatment']=='eg')['peaks'];heated=next(s for s in sample['scans'] if s['replicate']==rep and s['treatment']=='h550')['peaks']
     calc=bjoerslev(next(s['points'] for s in sample['scans'] if s['replicate']==rep and s['treatment']=='eg')) if method['id']=='bjoerslev' else calculate_replicate(eg,heated,method['id']=='weighted');reported=next(r for r in method['replicates'] if r['Sample']==sample['id'] and r['Rep']==i)
     for m,value in calc.items():self.assertAlmostEqual(value,reported[m],places=8)
    mean=next(r for r in method['means'] if r['Row']==sample['id']);sd=next(r for r in method['std'] if r['Row']==sample['id'])
    for m in set(mean)-{'Row'}:
     values=[r[m] for r in method['replicates'] if r['Sample']==sample['id']];self.assertAlmostEqual(mean[m],statistics.mean(values),places=8);self.assertAlmostEqual(sd[m],statistics.stdev(values),places=8)
    self.assertAlmostEqual(sum(mean[m] for m in set(mean)-{'Row'}),100,places=8)
 def test_peak_assignments_do_not_invent_missing_illite(self):
  sample=next(s for s in self.data['xrd_samples'] if s['id']=='BH3-5.17')
  for s in sample['scans']:
   if s['treatment']=='eg':self.assertFalse(any(abs(p['two_theta']-8.9)<=.25 for p in s['peaks']))
 def test_source_links_remain_within_original_site(self):
  for path in self.data['files']:
   source=(self.site/path).resolve();self.assertTrue(source.is_relative_to(self.site.resolve()));self.assertTrue(source.is_file())
if __name__=='__main__':unittest.main()
