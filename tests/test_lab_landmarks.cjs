const assert=require('node:assert/strict'),fs=require('node:fs'),L=require(process.cwd()+'/lab-landmarks.js');
const failure={p_failure_kPa:200,q_failure_kPa:150,s_failure_kPa:225,t_failure_kPa:75,failure_summary_source:'overview.xlsx',failure_summary_sheet:'Lab test data',failure_summary_row:7};let f=L.failure(failure);assert.deepEqual(L.coordinates(f,'triaxial_pq'),[200,150]);assert.deepEqual(L.coordinates(f,'triaxial_st'),[225,75]);assert.equal(f.row,7);assert.equal(f.strain,null);assert.equal(L.failure({}),null);
let extension=L.failure({...failure,q_failure_kPa:-150,t_failure_kPa:-75});assert.deepEqual(L.coordinates(extension,'triaxial_st'),[225,-75]);
const data=JSON.parse(fs.readFileSync('data.json'));let selected=0;for(let p of data.points.concat(data.unlocated))for(let r of p.rows.triaxial_response||[]){if(r.plot_excluded)continue;let point=L.failure(r);assert(point);assert.equal(point.p,r.p_failure_kPa);assert.equal(point.q,r.q_failure_kPa);assert.equal(point.row,r.failure_summary_row);assert.equal(point.strainCell,'');assert.equal(point.strainSheet,r.source_sheet);selected++;}assert.equal(selected,24);
const source=fs.readFileSync('lab-landmarks.js','utf8');assert(!source.includes('response-softening'));assert(!source.includes('data-postpeak'));assert(source.includes('How failure points are determined'));
console.log('All 24 ratio-criterion failure points retain exact stresses and provenance; extension signs and removal of post-peak controls verified.');
// Continuing strain with falling q is post-peak loading, not an unloading loop.
const raw=[0,.5,1,2,1.95,2.1,1.95,1.94,1.92,1.90,1.89,2.5].map((e,i)=>[i+1,1,i,e,100-i,50,0,0]),snapshot=JSON.stringify(raw),branch=L.loadingBranch(raw);
assert.equal(branch.rows.length,6);assert.equal(branch.omitted,6);assert.deepEqual(branch.rows,raw.slice(0,6));assert.equal(JSON.stringify(raw),snapshot);
const extensionRows=raw.map(v=>v.map((x,j)=>[3,4].includes(j)?-x:x));assert.equal(L.loadingBranch(extensionRows).rows.length,6);assert.equal(L.loadingBranch(extensionRows).direction,-1);
const softening=[0,.5,1,2,3].map((e,i)=>[i+1,1,i,e,100-10*i,50,0,0]);assert.equal(L.loadingBranch(softening).omitted,0);
let full=0,display=0;for(let p of data.points.concat(data.unlocated))for(let r of p.rows.triaxial_response||[]){if(r.plot_excluded)continue;const rows=JSON.parse(fs.readFileSync(r.curve_url)).rows,b=L.loadingBranch(rows);assert.deepEqual(b.rows,rows.slice(0,b.rows.length));assert.equal(b.rows.length+b.omitted,rows.length);full+=rows.length;display+=b.rows.length;}
assert(display<full);console.log(`Initial-branch display retains ${display}/${full} numerical records; reversal tolerance, extension signs, preserved softening and unchanged source arrays verified.`);

// A recorded unloading stage is excluded from its beginning, including its initial transient.
const staged=raw.map((v,i)=>v.map((x,j)=>j===1?(i<5?1:2):x)),stageBranch=L.loadingBranch(staged);assert.equal(stageBranch.rows.length,5);assert.equal(stageBranch.rows.at(-1)[1],1);
for(let p of data.points.concat(data.unlocated))for(let r of p.rows.triaxial_response||[]){if(!['av2022_T09','av2022_T10','av2022_T11','av2022_T12','av2022_T13'].includes(r.response_id))continue;let rows=JSON.parse(fs.readFileSync(r.curve_url)).rows,b=L.loadingBranch(rows);assert(b.omitted>0);assert.notEqual(b.rows.at(-1)[1],rows[b.rows.length][1]);}
