import json,unittest
from pathlib import Path
from section_analysis import cpt_pick,apply_sections
ROOT=Path(__file__).resolve().parents[1]
class SectionInterpretation(unittest.TestCase):
 def test_counts_and_recorded_boundaries(self):
  d=json.loads((ROOT/'data.json').read_text());ps=d['sections']['locations']
  self.assertEqual(len([p for p in ps if p['zone']=='A']),18)
  self.assertEqual(len([p for p in ps if p['zone']=='B']),8)
  self.assertEqual({p['name']:p['boundary']['depth_m'] for p in ps if p['name'].startswith('TSH.B')},{'TSH.B1-A':2.8,'TSH.B2-A':3.4,'TSH.B3-A':3.25})
  for p in ps:self.assertLessEqual(p['boundary']['depth_m'],p['final_depth_m'])
 def test_signal_change_and_insufficient_data(self):
  rows=[{'depth_m':i/100,'qt_MPa':5 if i<300 else 1,'fs_kPa':50 if i<300 else 30,'u2_MPa':.01 if i<300 else .3} for i in range(50,801)]
  self.assertAlmostEqual(cpt_pick(rows)['depth_m'],3,delta=.25)
  self.assertIsNone(cpt_pick(rows[:8]))
 def test_rebuild_is_reproducible_and_preserves_measurements(self):
  d=json.loads((ROOT/'data.json').read_text());before=json.dumps(d['points'],sort_keys=True);sections=d['sections'];apply_sections(d)
  self.assertEqual(d['sections'],sections);self.assertEqual(json.dumps(d['points'],sort_keys=True),before)
 def test_all_sources_allowlisted(self):
  d=json.loads((ROOT/'data.json').read_text());allowed={f['path'] for p in d['points']+d.get('unlocated',[]) for f in p['files']}
  for p in d['sections']['locations']:self.assertIn(p['boundary']['source'],allowed)

 def test_terrain_dvr90_and_overview_boundaries(self):
  d=json.loads((ROOT/'data.json').read_text());ps={p['name']:p for p in d['sections']['locations']}
  self.assertEqual(ps['TFCPT1']['ground_level_m'],59)
  self.assertEqual(ps['TFCPT1']['terrain_source']['source_cell'],'I10')
  self.assertEqual(ps['SCPT2/DMT2']['ground_level_m'],57.8)
  self.assertEqual(ps['TFSP8']['boundary']['depth_m'],1.3)
  self.assertAlmostEqual(ps['TFSP8']['ground_level_m']-ps['TFSP8']['boundary']['depth_m'],56.8)
  self.assertTrue(all(p['terrain_source']['datum']=='DVR90' for p in ps.values()))
