const assert=require('node:assert/strict'),fs=require('node:fs'),L=require(process.cwd()+'/lab-landmarks.js');
// A known softening branch followed by unloading and a later reload: the latter must not supply checkpoints.
const rows=[[10,1,0,0,0,100,0,0],[11,1,1,.5,50,100,0,0],[12,1,2,1,100,100,0,0],[13,1,3,2,90,100,0,0],[14,2,4,3,80,100,0,0],[15,2,5,6,60,100,0,0],[16,3,6,5.7,30,100,0,0],[17,4,7,7,20,100,0,0]],original=JSON.stringify(rows),c=L.softening(rows);
assert.equal(c.peak[0],12);assert.deepEqual(c.points.map(p=>p.row),[13,14,15]);assert.deepEqual(c.points.map(p=>p.target),[1,2,5]);assert.equal(c.branchCount,6);assert.equal(JSON.stringify(rows),original);
for(let p of c.points){assert.equal(p.p,100+p.q/3);assert.equal(p.s,100+p.q/2);assert.equal(p.t,p.q/2);assert(p.peakRow===12&&p.q<100);}
// Signed extension uses the loading direction, never unsigned stress coordinates.
const ext=rows.map(v=>v.map((x,j)=>[3,4].includes(j)?-x:x)),e=L.softening(ext);assert.equal(e.direction,-1);assert.deepEqual(e.points.map(p=>p.row),[13,14,15]);assert.equal(e.points[0].strain,-2);assert.equal(e.points[0].q,-90);assert.equal(e.points[0].t,-45);
assert.equal(L.softening(rows.slice(0,3)).points.length,0);assert.equal(L.softening([]).peak,null);
const gap=L.softening([rows[0],rows[2],rows[4]], [1,2]);assert.deepEqual(gap.points.map(p=>p.target),[2],'Missing target strain must not be interpolated across a gap');
const failure={p_failure_kPa:200,q_failure_kPa:150,s_failure_kPa:225,t_failure_kPa:75,failure_summary_source:'overview.xlsx',failure_summary_sheet:'Lab test data',failure_summary_row:7};let f=L.failure(failure);assert.deepEqual(L.coordinates(f,'triaxial_pq'),[200,150]);assert.deepEqual(L.coordinates(f,'triaxial_st'),[225,75]);assert.equal(f.row,7);assert.equal(f.strain,null);assert.equal(L.failure({}),null);
// Real-data checkpoints must be exact retained numerical rows, below the measured peak and before reversal.
const data=JSON.parse(fs.readFileSync('data.json'));let selected=0,points=0;
for(let p of data.points.concat(data.unlocated))for(let r of p.rows.triaxial_response||[]){if(r.plot_excluded)continue;let curve=JSON.parse(fs.readFileSync(r.curve_url)).rows,result=L.softening(curve);assert(L.failure(r));selected++;for(let m of result.points){let v=curve.find(v=>v[0]===m.row);assert(v);assert.equal(m.strain,v[3]);assert.equal(m.q,v[4]);assert(Math.abs(m.q)<Math.abs(result.peak[4]));assert(m.actual>=m.target&&m.actual<=m.target+.1000001);points++;}}
assert.equal(selected,24);assert(points>20);console.log(`Failure summaries and ${points} exact post-peak checkpoints verified across ${selected} specimens; extension signs, source identity, gaps and unloading exclusions pass.`);
