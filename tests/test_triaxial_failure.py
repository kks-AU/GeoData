import copy,csv,hashlib,json,math,tempfile,unittest
from pathlib import Path
from triaxial_failure import CRITERION,apply_triaxial_failure,select_failure,loading_branch
from sample_metadata import apply_sample_metadata
from workspace_paths import resolve_site
ROOT=Path(__file__).resolve().parents[1]
class UniformTriaxialFailure(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.d=json.loads((ROOT/'data.json').read_text());cls.locations=cls.d['points']+cls.d['unlocated'];cls.failures={r['plot_test_no']:r for p in cls.locations for r in p['rows'].get('effective_strength',[])};cls.curves=[r for p in cls.locations for r in p['rows'].get('triaxial_response',[])]
 def test_ratio_not_q_maximum_and_loops_excluded(self):
  rows=[[1,1,0,0,0,100,0,0],[2,1,1,.5,90,50,0,0],[3,1,2,1,120,100,0,0]]
  rows += [[i+4,2,i+3,.7-i*.01,500,1,0,0] for i in range(6)]
  selected=select_failure(rows);self.assertEqual(selected['failure_numeric_source_row'],2);self.assertEqual(selected['failure_initial_branch_records'],3);self.assertEqual(selected['q_failure_kPa'],90);self.assertEqual(selected['failure_abs_q_over_p'],1.125)
  tie=select_failure(rows[:2]+[[3,1,2,1,90,50,0,0]]);self.assertEqual(tie['failure_numeric_source_row'],2)
 def test_signed_extension_and_invalid_mean_stress(self):
  rows=[[1,1,0,0,30,-10,0,0],[2,1,1,-.5,-90,150,0,0],[3,1,2,-1,-120,250,0,0],[4,1,3,-2,30,-11,0,0]]
  f=select_failure(rows);self.assertEqual(f['failure_numeric_source_row'],2);self.assertEqual(f['q_failure_kPa'],-90);self.assertEqual(f['t_failure_kPa'],-45);self.assertEqual(f['failure_axial_strain_percent'],-.5);self.assertEqual(f['failure_invalid_ratio_records'],2)
  with self.assertRaises(ValueError):select_failure([rows[0]])
 def test_all_25_points_are_exact_global_ratio_maxima_on_the_branch(self):
  self.assertEqual(len(self.curves),25)
  for curve in self.curves:
   f=self.failures[curve['plot_test_no']];asset=(ROOT/curve['curve_url']).read_bytes();rows=json.loads(asset)['rows'];branch=loading_branch(rows);eligible=[v for v in branch if v[5]+v[4]/3>0];best=max(eligible,key=lambda v:abs(v[4]/(v[5]+v[4]/3)))
   self.assertEqual(f['source_row'],best[0]);self.assertEqual(f['failure_criterion'],CRITERION);self.assertEqual(f['failure_axial_strain_percent'],best[3]);self.assertEqual(f['q_failure_kPa'],best[4]);self.assertEqual(f['sigma_h_failure_kPa'],best[5]);self.assertAlmostEqual(f['failure_abs_q_over_p'],abs(best[4]/(best[5]+best[4]/3)),places=12);self.assertEqual(f['failure_curve_asset_sha256'],hashlib.sha256(asset).hexdigest());self.assertEqual(curve['failure_summary_row'],best[0]);self.assertEqual(curve['failure_abs_q_over_p'],f['failure_abs_q_over_p']);self.assertEqual(f['failure_initial_branch_last_source_row'],branch[-1][0])
 def test_prior_reported_states_and_existing_exclusions_retained(self):
  self.assertEqual(self.failures['T01']['reported_failure_state']['q_failure_kPa'],264);self.assertEqual(self.failures['T22']['reported_failure_state']['failure_axial_strain_percent'],10.03);self.assertEqual(self.failures['T22']['reported_failure_state']['source_sheet'],'Shear_2');self.assertTrue(self.failures['T14']['plot_excluded']);self.assertEqual(sum(bool(r.get('plot_excluded')) for r in self.failures.values()),1)
 def test_current_criterion_is_idempotent_and_metadata_cannot_reset_it(self):
  d=copy.deepcopy(self.d);apply_sample_metadata(d,resolve_site());self.assertEqual(d,self.d)
  with tempfile.TemporaryDirectory() as directory:
   out=Path(directory)
   for point in d['points']+d['unlocated']:
    for curve in point['rows'].get('triaxial_response',[]):
     path=out/curve['curve_url']
     path.parent.mkdir(parents=True,exist_ok=True)
     path.write_bytes((ROOT/curve['curve_url']).read_bytes())
   apply_triaxial_failure(d,out);self.assertEqual(d,self.d)
 def test_static_audit_matches_all_current_and_prior_states(self):
  with (ROOT/self.d['triaxial_failure_criterion']['audit_url']).open(encoding='utf-8-sig') as file:rows=list(csv.DictReader(file))
  self.assertEqual(len(rows),25)
  for r in rows:
   f=self.failures[r['plot_test_no']];self.assertEqual(int(r['source_row']),f['source_row']);self.assertEqual(float(r['failure_abs_q_over_p']),f['failure_abs_q_over_p']);self.assertEqual(float(r['reported_q_failure_kPa']),f['reported_failure_state']['q_failure_kPa'])
