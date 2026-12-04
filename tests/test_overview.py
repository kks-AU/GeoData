import json,unittest,statistics
from pathlib import Path
R=Path(__file__).resolve().parents[1]
class MarlOverview(unittest.TestCase):
 def test_measured_water_range_is_screened_below_boundaries(self):
  d=json.loads((R/'data.json').read_text());bounds={p['name']:p['boundary']['depth_m'] for p in d['sections']['locations'] if p.get('boundary')};vals=[];seen=set()
  for p in d['points']:
   if p['name'] not in bounds:continue
   for r in p['rows'].get('classification',[]):
    z=r.get('depth_m');v=r.get('w_percent')
    if z is None or v is None or z<bounds[p['name']]:continue
    key=(p['name'],z,v,r.get('test_type'),r.get('sample_state'))
    if key not in seen:vals.append(v);seen.add(key)
  row=next(r for r in d['parameter_overview']['rows'] if r['parameter']=='Natural water content')
  self.assertEqual(row['n'],len(vals));self.assertEqual(row['min'],min(vals));self.assertEqual(row['median'],statistics.median(vals));self.assertEqual(row['max'],max(vals))
 def test_interpretations_are_distinct_and_student_refs_unlinked(self):
  d=json.loads((R/'data.json').read_text());self.assertEqual(len(d['literature']['students']),6);self.assertTrue(all('links' not in r for r in d['literature']['students']))
  cats={r['category'] for r in d['parameter_overview']['rows']};self.assertTrue({'CPT correlation','DMT correlation','Clay interpretation','Supporting site chemistry'}.issubset(cats))
