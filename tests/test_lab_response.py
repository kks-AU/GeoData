import json,unittest,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class LaboratoryResponses(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.d=json.loads((ROOT/'data.json').read_text());cls.locations=cls.d['points']+cls.d['unlocated'];cls.oed=[r for p in cls.locations for r in p['rows'].get('oedometer_hydraulic',[])];cls.curves=[r for p in cls.locations for r in p['rows'].get('triaxial_response',[])]
 def test_pdf_first_measured_stages_and_units(self):
  expected={'25A':(1,100,3.8e-7,3.5e-11),'25B':(2,200,1.6e-6,1.7e-10),'25C':(2,200,2.5e-7,5e-11),'25D':(2,200,1.8e-7,2.3e-11),'21C':(1,85,1.1e-7,4e-11),'21D':(1,85,5.7e-7,8.5e-11),'21A':(1,85,2.955e-7,6.392e-11),'21B':(1,85,2.916e-7,3.843e-11),'14AA · 1.3.1':(3,135,7.5e-8,1.6e-11),'14AA · 1.3.2':(2,250,7.1e-8,2.5e-11),'17AA · 1.3.3':(2,250,3.2e-8,1.4e-11)}
  self.assertEqual(len(self.oed),11)
  for r in self.oed:
   stage,stress,cv,k=expected[r['test_id']];self.assertEqual(r['stage_number'],stage);self.assertEqual(r['sigma_v_stage_kPa'],stress);self.assertAlmostEqual(r['cv_m2_s']/cv,1);self.assertAlmostEqual(r['k_m_s']/k,1);self.assertAlmostEqual(r['cv_1e7'],cv*1e7);self.assertAlmostEqual(r['k_1e11'],k*1e11);self.assertTrue(r['source'].endswith('.pdf'));self.assertGreater(r['source_page'],0)
  r=next(r for r in self.oed if r['test_id']=='25D');self.assertEqual(r['location_id'],'TFSP9');self.assertEqual(r['source_borehole_reported'],'TFSP6');self.assertIn('row 32',r['notes'])
 def test_every_curve_is_numerical_and_retains_source_rows(self):
  self.assertEqual(len(self.curves),25);self.assertEqual(len({r['response_id'] for r in self.curves}),25)
  total=0
  for r in self.curves:
   self.assertTrue(r['source'].endswith(('.xlsx','.xlsm')));c=json.loads((ROOT/r['curve_url']).read_text());self.assertEqual(c['columns'],self.d['lab_response_coverage']['columns']);rows=c['rows'];self.assertEqual(len(rows),r['n_points']);self.assertEqual(rows[0][0],r['source_row']);self.assertEqual(rows[-1][0],r['source_row_end']);total+=len(rows)
   self.assertTrue(all(len(v)==8 and all(math.isfinite(x) for x in v[2:]) for v in rows))
   self.assertEqual(len(set(v[0] for v in rows)),len(rows));self.assertTrue(all(a[0]<b[0] for a,b in zip(rows,rows[1:])))
   for v in [rows[0],rows[len(rows)//2],rows[-1]]:self.assertAlmostEqual(v[7],v[6]-rows[0][6],delta=1e-6)
  self.assertEqual(total,self.d['lab_response_coverage']['curve_points'])
 def test_signed_extension_and_specimen_states(self):
  states={r['sample_state'] for r in self.curves};self.assertEqual(states,{'Intact','Reconstituted'})
  for code in ['ma_AE2','ma_AE3','ma_AE5']:
   r=next(r for r in self.curves if r['response_id']==code);self.assertLess(r['q_min'],-100);self.assertLess(r['strain_min'],-2);self.assertGreater(r['n_points'],1000)
  for p in self.locations:
   for r in p['rows'].get('triaxial_response',[]):
    if r['sample_state']=='Reconstituted':
     if r['response_id'].startswith('camilla_'):self.assertIsNotNone(p['x']);self.assertEqual(r['depth_m'],8.35);self.assertEqual(r['sample'],'17A')
     else:self.assertIsNone(p['x']);self.assertIsNone(r['depth_m'])
 def test_small_hydraulic_values_in_site_overview(self):
  rs=[r for r in self.d['parameter_overview']['rows'] if r.get('dataset')=='oedometer_hydraulic'];self.assertEqual(len(rs),2)
  for r in rs:
   self.assertEqual(r['n'],8) # Three GEO locations lack a per-location Eocene boundary in this summary.
   self.assertGreater(r['min'],0);self.assertLess(r['max'],1e-5)
 def test_compression_curves_preserve_load_order_and_missing_e0(self):
  records=[r for p in self.locations for r in p['rows'].get('oedometer_compression',[])];self.assertEqual(len(records),11)
  for r in records:
   rows=json.loads((ROOT/r['curve_url']).read_text())['rows'];self.assertEqual(len(rows),r['n_points']);e0=r['initial_void_ratio']
   for v in rows:
    self.assertGreater(v[2],0)
    if e0 is None:self.assertIsNone(v[4])
    else:self.assertAlmostEqual(v[4],e0-(1+e0)*v[3]/100)
  reload=next(r for r in records if '1.3.2' in r['test_id']);rs=json.loads((ROOT/reload['curve_url']).read_text())['rows'];self.assertTrue(any(a[2]>b[2] for a,b in zip(rs,rs[1:])))
  self.assertIsNone(next(r for r in records if r['sample']=='25B')['initial_void_ratio'])
if __name__=='__main__':unittest.main()
