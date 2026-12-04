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
  for p in ps:
   if p['boundary']:self.assertLessEqual(p['boundary']['depth_m'],p['final_depth_m'])
 def test_signal_change_and_insufficient_data(self):
  rows=[{'depth_m':i/100,'Ic_CPT':2.3 if i<300 else 3.0} for i in range(50,801)]
  self.assertAlmostEqual(cpt_pick(rows)['depth_m'],3,delta=.25)
  self.assertIsNone(cpt_pick(rows[:8]))
 def test_rebuild_is_reproducible_and_preserves_measurements(self):
  d=json.loads((ROOT/'data.json').read_text());before=json.dumps(d['points'],sort_keys=True);sections=d['sections'];apply_sections(d)
  self.assertEqual(d['sections'],sections);self.assertEqual(json.dumps(d['points'],sort_keys=True),before)
 def test_all_sources_allowlisted(self):
  d=json.loads((ROOT/'data.json').read_text());allowed={f['path'] for p in d['points']+d.get('unlocated',[]) for f in p['files']}
  for p in d['sections']['locations']:
   if p['boundary']:self.assertIn(p['boundary']['source'],allowed)

 def test_terrain_dvr90_and_overview_boundaries(self):
  d=json.loads((ROOT/'data.json').read_text());ps={p['name']:p for p in d['sections']['locations']}
  self.assertEqual(ps['TFCPT1']['ground_level_m'],59)
  self.assertEqual(ps['TFCPT1']['terrain_source']['source_cell'],'I10')
  self.assertEqual(ps['SCPT2/DMT2']['ground_level_m'],57.8)
  self.assertEqual(ps['TFSP8']['boundary']['depth_m'],1.3)
  self.assertAlmostEqual(ps['TFSP8']['ground_level_m']-ps['TFSP8']['boundary']['depth_m'],56.8)
  self.assertTrue(all(p['terrain_source']['datum']=='DVR90' for p in ps.values()))

 def test_no_forced_boundary_without_sustained_sbt_change(self):
  self.assertIsNone(cpt_pick([{'depth_m':i/100,'Ic_CPT':2.3} for i in range(50,800)]))
  self.assertEqual(cpt_pick([{'depth_m':i/100,'Ic_CPT':3.0} for i in range(50,1000)])['depth_m'],1)

 def test_matches_executed_matlab_boundary_export(self):
  import csv,math
  d=json.loads((ROOT/'data.json').read_text());ps={p['name'].split('/')[0]:p for p in d['sections']['locations'] if p['kind']=='CPT'}
  with (ROOT/'matlab/hinge_profiles/cpt_sbt_boundaries.csv').open() as f:rows=list(csv.DictReader(f))
  self.assertEqual(len(rows),16)
  for r in rows:
   v=float(r['boundary_depth_m']);b=ps[r['sounding']]['boundary']
   if math.isnan(v):self.assertIsNone(b)
   else:self.assertEqual(v,b.get('automatic_depth_m',b['depth_m']))

 def test_settled_ic_after_overshoot(self):
  rows=[{'depth_m':i/100,'Ic_CPT':2.4 if i<250 else 3.4 if i<350 else 3.0} for i in range(50,1100)]
  pick=cpt_pick(rows);self.assertEqual(pick['depth_m'],3.5);self.assertEqual(pick['criterion'],'Steady Ic around 3')
 def test_measured_qc_alternative_rejects_short_peak(self):
  rows=[{'depth_m':i/100,'Ic_CPT':2.5,'qc_MPa':1 if i<325 else 1+(i/100-3.25)*.3} for i in range(50,1200)]
  p=cpt_pick(rows);self.assertIsNotNone(p);self.assertEqual(p['criterion'],'Steadily rising measured qc')
  self.assertIsNone(cpt_pick([{'depth_m':i/100,'Ic_CPT':2.5,'qc_MPa':1 if i<300 or i>350 else 3} for i in range(50,1200)]))

 def test_reviewed_cpt8_boundary(self):
  d=json.loads((ROOT/'data.json').read_text());p=next(p for p in d['sections']['locations'] if p['name']=='TFCPT8')
  self.assertEqual(p['boundary']['depth_m'],3.0)
  self.assertAlmostEqual(p['ground_level_m']-p['boundary']['depth_m'],54.9)
  self.assertTrue(p['boundary']['reviewed'])
  self.assertEqual(p['boundary']['automatic_depth_m'],6.75)
