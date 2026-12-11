const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),fit=require(process.cwd()+'/strength-fitting.js');
const near=(a,b,tol=1e-9)=>assert(Math.abs(a-b)<tol,`${a} != ${b}`),angle=30*Math.PI/180,c=10;
let records=[50,100,200,300].map(s=>({s_failure_kPa:s,t_failure_kPa:s*Math.sin(angle)+c*Math.cos(angle)})),f=fit.triaxial(records);
near(f.phi,30);near(f.c,10);near(f.r2,1);assert.equal(f.n,4);
for(let r of records){let p=fit.resolve(r,f.phi);near(p.tau,p.sigma*Math.tan(angle)+c);near((p.sigma-r.s_failure_kPa)**2+p.tau**2,r.t_failure_kPa**2);}
// Signed meridians must map back onto the same s′–R envelope for compression and extension.
for(let sign of [1,-1])for(let p of [100,200]){let q=fit.pq(f,p,sign),s=p+q/6;near(Math.abs(q)/2,f.slope*s+f.intercept);}
let d=fit.direct([20,40,80].map(x=>[x,5+x*Math.tan(angle)]));near(d.phi,30);near(d.c,5);
assert.equal(fit.ols([[1,2]]),null);assert.equal(fit.ols([[1,2],[1,3]]),null);assert.equal(fit.resolve(records[0],null),null);assert.equal(fit.triaxial([{s_failure_kPa:1,t_failure_kPa:3},{s_failure_kPa:2,t_failure_kPa:6}]).phi,null);
assert.equal(fit.type({test_type:'CIUc'}),'CIU');assert.equal(fit.type({test_type:'CIUC'}),'CIU');assert.equal(fit.type({test_type:'CIUE - lateral ext'}),'CIUE - lateral ext');
assert.equal(fit.group({test_type:'CIUE - lateral ext',sample_state:'Intact'}),'Intact extension');assert.equal(fit.group({test_type:'CIUC',sample_state:'Recon',test_id:'NC-200'}),'Reconstituted NC compression');
const data=JSON.parse(fs.readFileSync('data.json')),rows=data.points.concat(data.unlocated).flatMap(p=>p.rows.effective_strength||[]).filter(r=>!r.plot_excluded),groups=Object.groupBy(rows,fit.group);
assert.equal(groups['Intact compression'].length,13);assert.equal(groups['Intact extension'].length,4);assert.equal(groups['Reconstituted NC compression'].length,1);assert.equal(groups['Reconstituted OC compression'].length,6);
near(fit.triaxial(groups['Intact compression']).phi,26.23448296179542);const nc=fit.triaxial(groups['Reconstituted NC compression'],true);near(nc.c,0);near(nc.phi,32.14221299569627);assert.equal(nc.r2,null);assert.equal(nc.n,1);near(fit.pq(nc,0),0);assert(!fit.origin('Reconstituted OC compression'));assert(fit.origin('Reconstituted NC compression'));
const rs=data.points.concat(data.unlocated).flatMap(p=>p.rows.shear_strength||[]).filter(r=>r.test_family==='RS'),pooled=fit.direct(rs.map(r=>[r.sigma_normal_failure_kPa,r.tau_failure_kPa]),true);assert.equal(new Set(rs.map(fit.group)).size,1);assert.equal(pooled.n,9);near(pooled.c,0);near(pooled.slope,rs.reduce((s,r)=>s+r.sigma_normal_failure_kPa*r.tau_failure_kPa,0)/rs.reduce((s,r)=>s+r.sigma_normal_failure_kPa**2,0));
near(fit.ols([[1,2],[2,4]],true).intercept,0);near(fit.ols([[1,2],[2,4]],true).slope,2);assert.equal(fit.ols([[0,1]],true),null);
// Exercise actual integrated filters: the excluded 3.5 m test must disappear in both failure and numerical response views.
const html=fs.readFileSync('index.html','utf8'),main=html.split('<script>').at(-1).split('</script>')[0];
let start=main.indexOf('function filteredRows(){'),end=main.indexOf('function isLabMarker(',start),elements={'#plot-source':{value:''},'#lab-type':{value:'CIU'},'#lab-state':{value:''},'#plot-depth-min':{value:''},'#plot-depth-max':{value:''}};
let source=[{value:1,ordinate:1,depth_m:3.5,method:'m',record:{test_type:'CIUc',plot_excluded:'clay till'}},{value:2,ordinate:2,depth_m:8,method:'m',record:{test_type:'CIUC'}},{value:3,ordinate:3,depth_m:8,method:'m',record:{test_type:'CIUE'}}];
const ctx=vm.createContext({mode:'pq',profiles:{pq:{stress:true},triaxial_pq:{response:true}},collectRows:()=>({rows:source,excluded:{qualifier:0}}),enabledMethods:new Set(['m']),StrengthFit:fit,$:s=>elements[s],finite:v=>v!==''&&v!=null&&Number.isFinite(+v),isLine:()=>false});
vm.runInContext(main.slice(start,end),ctx);assert.equal(ctx.filteredRows().numeric.length,1);ctx.mode='triaxial_pq';assert.equal(ctx.filteredRows().numeric.length,1);
assert(html.includes('initStrengthFits();'));assert(html.includes('renderStrengthSummary();'));assert(html.includes('strengthFitLegend();'));
console.log('Mohr–Coulomb regression, signed meridians, failure-plane resolution, source groups, exclusion and CIU filters verified.');

// Plot-specific exclusion follows the loading type, including lateral extension with positive q.
for(let r of groups['Intact extension']){assert(!fit.include(r,'tau_sigma'));assert(fit.include(r,'pq'));assert(fit.include(r,'st'));}
assert(fit.include(groups['Intact compression'][0],'tau_sigma'));
const collectContext=vm.createContext({mode:'tau_sigma',profiles:{tau_sigma:{stress:true},pq:{stress:true}},chosen:()=>data.points.concat(data.unlocated),StrengthFit:fit,finite:v=>v!=null&&Number.isFinite(+v),rawRecord:(p,m,r,v)=>({record:r,method:m,value:v,location:p.name})});
vm.runInContext(main.slice(main.indexOf('function collectRows(){'),main.indexOf('function refreshFilters(){')),collectContext);
let tauRows=collectContext.collectRows().rows;assert.equal(tauRows.length,34);assert(!tauRows.some(x=>/CIUE/i.test(x.record.test_type)));assert.equal(tauRows.filter(x=>!x.record.plot_excluded).length,33);
collectContext.mode='pq';assert.equal(collectContext.collectRows().rows.filter(x=>/CIUE/i.test(x.record.test_type)).length,4);
console.log('Undrained axial/lateral extension excluded only from tau–sigma data, fits and exports.');
