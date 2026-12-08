const assert=require('node:assert/strict'),fs=require('node:fs');
const {fieldVaneSensitivity,VANE_SENSITIVITY_WORKBOOK}=require('../vane-sensitivity.js');
const data=JSON.parse(fs.readFileSync('data.json','utf8'));
const source=[...data.points,...data.unlocated].flatMap(p=>(p.rows.vane||[]).filter(r=>r.source.endsWith(VANE_SENSITIVITY_WORKBOOK)).map(r=>({location:p.name,zone:p.zone,...r})));
const before=JSON.stringify(source),records=source.map(fieldVaneSensitivity),valid=records.filter(r=>!r.plot_excluded);
assert.equal(records.length,61);assert.equal(valid.length,60);assert.equal(new Set(valid.map(r=>r.location)).size,3);assert(valid.every(r=>r.zone==='A'));
assert.equal(Math.min(...valid.map(r=>r.depth_m)),.3);assert.equal(Math.max(...valid.map(r=>r.depth_m)),10.7);
const first=valid.find(r=>r.location==='TSH.B1-A'&&r.depth_m===.3);
assert(Math.abs(first.sensitivity_calculated-2.25)<1e-12);assert.equal(first.sensitivity_reported,2.249922);assert.equal(first.peak_source_cell,'H2');assert.equal(first.residual_source_cell,'K2');assert.equal(first.reported_sensitivity_source_cell,'L2');
const omitted=records.filter(r=>r.plot_excluded);assert.equal(omitted.length,1);assert.equal(omitted[0].location,'TSH.B2-A');assert.equal(omitted[0].depth_m,.7);assert.equal(omitted[0].sensitivity_calculated,null);assert.match(omitted[0].sensitivity_exclusion,/Stone/);assert.match(omitted[0].sensitivity_exclusion,/Residual/);
for(const patch of [{crv_kPa:0},{crv_kPa:-1},{crv_kPa:null},{crv_kPa:Infinity},{cfv_kPa:NaN},{cfv_kPa:-1},{qualifier_intact:'> maximum'},{qualifier_remoulded:'limit'}]){let result=fieldVaneSensitivity({...source[0],...patch});assert.equal(result.sensitivity_calculated,null);assert(result.plot_excluded);assert(result.sensitivity_exclusion);}
assert.equal(fieldVaneSensitivity({...source[0],source:'other.xlsx'}),null);assert.equal(JSON.stringify(source),before,'Source values must stay unchanged');
console.log('Sensitivity: 60 paired results, three Zone A boreholes, source provenance and invalid/qualified-reading exclusions passed.');
