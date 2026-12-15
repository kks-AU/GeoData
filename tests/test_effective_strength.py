import json,csv,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class EffectiveStrength(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.d=json.loads((ROOT/'data.json').read_text());cls.rows=[r for p in cls.d['points']+cls.d['unlocated'] for r in p['rows'].get('effective_strength',[])]
 def test_counts_and_signed_stress_definitions(self):
  self.assertEqual(len(self.rows),25);self.assertEqual(sum(r['sample_state']=='Intact' for r in self.rows),18);self.assertEqual(sum(r['sample_state']=='Recon' for r in self.rows),3)
  for r in self.rows:
   v=r['sigma_v_failure_kPa'];h=r['sigma_h_failure_kPa'];self.assertAlmostEqual(r['p_failure_kPa'],(v+2*h)/3);self.assertAlmostEqual(r['q_failure_kPa'],v-h);self.assertAlmostEqual(r['s_failure_kPa'],(v+h)/2);self.assertAlmostEqual(r['t_failure_kPa'],(v-h)/2)
  self.assertEqual(sum(r['q_failure_kPa']<0 for r in self.rows),3)
 def test_composite_recon_stays_unlocated_and_qualified(self):
  p=next(p for p in self.d['unlocated'] if p['rows'].get('effective_strength'));self.assertIsNone(p['x']);self.assertIsNone(p['zone'])
  for r in p['rows']['effective_strength']:
   self.assertIsNone(r['depth_m']);self.assertIsNone(r['wl_percent']);self.assertIn('159.5',r['wl_reported']);self.assertEqual(r['calcite_percent'],12.1)
 def test_specimen_label_provenance(self):
  r=next(r for r in self.rows if r['overview_row']==14);self.assertEqual(r['wl_percent'],174);self.assertEqual(r['calcite_percent'],8.8);self.assertEqual(r['index_source_cells'],'V14;Z14')
  with (ROOT/'matlab/hinge_profiles/data/effective_failure.csv').open() as f:rs=list(csv.DictReader(f))
  self.assertEqual(len(rs),21)

 def test_plot_numbers_are_unique_and_original_numbers_retained(self):
  self.assertEqual({r['plot_test_no'] for r in self.rows},{f'T{i:02d}' for i in range(1,26)})
  r=next(r for r in self.rows if r['plot_test_no']=='T01');self.assertEqual(r['test_id'],'AC1')

 def test_owner_exclusion_and_curated_reconstituted_summaries(self):
  excluded=[r for r in self.rows if r.get('plot_excluded')]
  self.assertEqual([r['plot_test_no'] for r in excluded],['T14'])
  self.assertEqual(excluded[0]['depth_m'],3.5)
  added=[r for r in self.rows if r.get('failure_summary_origin')]
  self.assertEqual(len(added),4)
  for r in added:
   self.assertEqual(r['sample_state'],'Reconstituted');self.assertEqual(r['reported_failure_state']['source_sheet'],'Shear_2');self.assertEqual(r['depth_m'],8.35);self.assertEqual(r['test_type_normalized'],'CIU');self.assertTrue(r['stress_source_cells'])
  curves=[r for p in self.d['points']+self.d['unlocated'] for r in p['rows'].get('triaxial_response',[]) if r.get('plot_excluded')]
  self.assertEqual(len(curves),1);self.assertEqual(curves[0]['depth_m'],3.5)

 def test_reconstituted_nc_oc_histories(self):
  recon=[r for r in self.rows if 'recon' in r['sample_state'].lower()]
  self.assertEqual([r['plot_test_no'] for r in recon if r['consolidation_history']=='NC'],['T11'])
  self.assertEqual(sum(r['consolidation_history']=='OC' for r in recon),6)
  for r in recon:
   if r.get('failure_summary_origin'):
    self.assertGreater(r['laboratory_OCR_from_stage_ends'],1.9);self.assertTrue(r['consolidation_history_source'])
