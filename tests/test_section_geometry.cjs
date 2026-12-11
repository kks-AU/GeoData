const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const {sectionGeometry}=require('../section-geometry.js');
const data=JSON.parse(fs.readFileSync('data.json','utf8'));
const axes=['A','B'].map(zone=>sectionGeometry(data.zones,zone));
assert.deepEqual(axes[0].u,axes[1].u);
for(const [i,zone] of ['A','B'].entries()){
 const axis=axes[i];
 assert(axis.u[0]>0&&axis.u[1]>0);
 assert(axis.start<0&&axis.end>0);
 assert.equal(axis.project({x:axis.center[0],y:axis.center[1]}).offset,0);
 for(const p of data.sections.locations.filter(p=>p.zone===zone)){
  const {along,offset}=axis.project(p),foot=axis.at(along);
  assert(Math.abs(foot[0]+offset*axis.normal[0]-p.x)<1e-8);
  assert(Math.abs(foot[1]+offset*axis.normal[1]-p.y)<1e-8);
 }
}
// Analytic rectangular zone: centroid and boundary intersections are independent
// of the investigation distribution and can be verified exactly.
const fixture={areas:[{id:'A',polygon:[[0,0],[8,4],[6,8],[-2,4],[0,0]]}]};
const axis=sectionGeometry(fixture,'A');
assert.deepEqual(axis.center,[3,4]);
assert(Math.abs(axis.end-axis.start-Math.sqrt(80))<1e-10);
const template=fs.readFileSync('template.html','utf8');
for(const m of template.matchAll(/<script>([\s\S]*?)<\/script>/g))new vm.Script(m[1]);
const overview=template.slice(template.indexOf('function makeMap('),template.indexOf('// Cross-section state'));
assert(!overview.includes("'data-section':'projection'"));
assert(!overview.includes("stroke:'#eea900'"));
const generated=fs.readFileSync('index.html','utf8'),match=generated.match(/<script id="site-data" type="application\/json">([\s\S]*?)<\/script>/);
assert.deepEqual(JSON.parse(match[1]),data);assert.equal(generated.replace(match[1],'__DATA__'),template);
console.log('Section geometry, page syntax, overview cleanup and generated-page checks passed.');
