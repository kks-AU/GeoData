const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const ctx=vm.createContext({mode:'triaxial_pq'});vm.runInContext(fs.readFileSync('lab-response.js','utf8'),ctx);
// Known triaxial state: sigma_a'=300, sigma_r'=150, q=150 kPa.
const v=[42,'shear',3,-2,150,150,600,-25];
for(const [mode,expected]of [['triaxial_pq',[200,150]],['triaxial_st',[225,75]],['triaxial_strain',[-2,150]],['triaxial_pore',[-2,-25]]]){ctx.mode=mode;assert.deepEqual(Array.from(ctx.responseCoordinates(v)),expected);}
const c={location:'Specimen A',record:{test_id:'A',sample_state:'Intact',depth_m:8,source:'data.xlsx',source_sheet:'Shear',source_cells:'D,H,I,J',selection_rule:'source shear phase'}};
const r=ctx.responseExportRecord(c,v);assert.equal(r.q_kPa,150);assert.equal(r.sigma_a_eff_kPa,300);assert.equal(r.p_eff_kPa,200);assert.equal(r.s_eff_kPa,225);assert.equal(r.t_kPa,75);assert.equal(r.axial_strain_percent,-2);assert.equal(r.pore_pressure_change_kPa,-25);assert.equal(r.source_row,42);
const o=[7,4,680,9.14,1.08,9.84];ctx.mode='oedometer_strain';assert.deepEqual(Array.from(ctx.responseCoordinates(o)),[680,9.14]);ctx.mode='oedometer_void';assert.deepEqual(Array.from(ctx.responseCoordinates(o)),[680,1.08]);
const out=ctx.responseExportRecord({location:'BH',record:{response_family:'oedometer',test_id:'21C',initial_void_ratio:1.29}},o);assert.equal(out.sigma_v_eff_kPa,680);assert.equal(out.vertical_strain_final_percent,9.84);assert.equal(out.void_ratio_derived,1.08);
assert.notEqual(ctx.strainColour(-5,-5,10),ctx.strainColour(10,-5,10));assert.equal(ctx.strainColour(-10,-5,10),ctx.strainColour(-5,-5,10));
console.log('Triaxial invariants, signed strain/pressure, compression coordinates and CSV provenance verified.');

for(const state of ['Remoulded','Recon','Reconstituted']){assert.equal(ctx.responseStateLabel({sample_state:state}),'Reconstituted');assert.equal(ctx.responseMethod({sample_state:state}),'lab_response_recon');}

assert.equal(ctx.responseSpecimenLabel({plot_test_no:'T22',test_id:'B1_Rmld'}),'T22 · B1_Rmld');const linked=ctx.responseExportRecord({location:'BH',record:{plot_test_no:'T22',test_id:'B1_Rmld',sample:'17A',sample_state:'Reconstituted',failure_summary_source:'failure.xlsx',failure_summary_row:5,p_failure_kPa:60,q_failure_kPa:90}},v);assert.equal(linked.plot_test_no,'T22');assert.equal(linked.parent_sample,'17A');assert.equal(linked.failure_q_kPa,90);assert.equal(linked.failure_summary_row,5);
const branchExport=ctx.responseExportRecord({...c,display_selection:'initial loading branch',original_curve_rows:100,omitted_loop_records:40},v);assert.equal(branchExport.curve_selection,'initial loading branch');assert.equal(branchExport.original_curve_rows,100);assert.equal(branchExport.omitted_loop_records,40);
