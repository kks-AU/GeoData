const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const model=require('../section-model.js'),{sectionGeometry}=require('../section-geometry.js');
const polygon=[[0,0],[10,0],[10,10],[0,10],[0,0]],points=polygon.slice(0,4).map(([x,y])=>({x,y,ground_level_m:60,pick:3}));
const flat=model.build(points,polygon);assert(flat.cells.length>0);
for(const cell of flat.cells)for(const p of cell){assert(Math.abs(p.terrain-60)<1e-10);assert(Math.abs(p.boundary-57)<1e-10);}
const varying=points.map((p,i)=>({...p,ground_level_m:58+i,pick:i+1}));
for(const p of varying){const v=model.interpolate(varying,p.x,p.y);assert.equal(v.terrain,p.ground_level_m);assert.equal(v.boundary,p.ground_level_m-p.pick);}
for(const cell of model.build(varying,polygon).cells)for(const p of cell)assert(p.boundary<=p.terrain);
assert.equal(model.build(points.slice(0,2),polygon).cells.length,0);
assert.equal(model.build(points.map(p=>({...p,pick:null})),polygon).cells.length,0);
assert(!model.inside({x:12,y:5},model.hull(points)));
const extended=model.build(points,[[-5,-5],[15,-5],[15,15],[-5,15],[-5,-5]],true);
assert(extended.cells.some(cell=>cell.some(p=>p.extrapolated)));
assert.equal(Math.min(...extended.cells.flat().map(p=>p.x)),-5);
assert.equal(Math.max(...extended.cells.flat().map(p=>p.x)),15);
assert(model.build(points,[polygon,polygon.map(([x,y])=>[x+20,y])]).cells.length>0);

// Render both views with real site data, and exercise filter/zone/selection state.
class Node{
 constructor(tag,attrs={},text=''){this.tag=tag;this.attrs=attrs;this.text=text;this.children=[];}
 append(...nodes){this.children.push(...nodes);}replaceChildren(){this.children=[];}
 setAttribute(k,v){this.attrs[k]=v;}
}
const nodes=new Map(),get=id=>{if(!nodes.has(id))nodes.set(id,new Node('control'));return nodes.get(id);};
for(const [id,value] of Object.entries({'section-zone':'A','section-offset-max':'10','model-rotation':'-25','model-tilt':'35','model-exaggeration':'3'}))get('#'+id).value=value;
get('#model-terrain').checked=get('#model-boundary').checked=true;
get('#section-offset-enabled').checked=false;
const data=JSON.parse(fs.readFileSync('data.json','utf8')),context=vm.createContext({D:data,$:get,sectionGeometry,el:(...a)=>new Node(...a),markerSymbol:(shape,x,y,r,fill,stroke)=>new Node(shape,{x,y,r,fill,stroke}),console});
vm.runInContext('const sectionLocations=D.sections.locations,sectionEnabled=new Set(sectionLocations.map(p=>p.name)),sectionEdits=new Map();',context);
vm.runInContext(fs.readFileSync('section-model.js','utf8'),context);
const template=fs.readFileSync('template.html','utf8');
vm.runInContext(template.slice(template.indexOf('function sectionMembers()'),template.indexOf('function renderSectionTable()')),context);
vm.runInContext(template.slice(template.indexOf('function drawSectionMap()'),template.indexOf('function drawSection(){')),context);
const run=s=>vm.runInContext(s,context),snapshot=()=>JSON.stringify(get('#section-model'));
run('drawSectionMap()');const original=snapshot(),count=run('sectionRows().length');assert.equal(count,18);
const surfaceSnapshot=()=>JSON.stringify(get('#section-map').children.find(n=>n.attrs['clip-path']==='url(#eocene-site-clip)'));
const fullSiteSurface=surfaceSnapshot();assert(fullSiteSurface.includes('data-contour'));
get('#section-offset-enabled').checked=true;get('#section-offset-max').value='2';run('drawSectionMap()');assert(run('sectionRows().length')<count);assert.equal(snapshot(),original);
get('#section-zone').value='B';run('drawSectionMap()');assert.equal(snapshot(),original);
assert.equal(surfaceSnapshot(),fullSiteSurface,'Full-site contours must not change with zone or offset filter');
run('sectionEnabled.clear();drawSectionMap()');assert.equal(run('sectionRows().length'),0);assert.equal(snapshot(),original);
run("sectionEdits.set('TFCPT8',2);drawSectionModel()");assert.notEqual(snapshot(),original);
get('#model-rotation').value='80';run('drawSectionModel()');assert.notEqual(snapshot(),original);
get('#model-terrain').checked=false;run('drawSectionModel()');assert(!get('#section-model').children.some(n=>n.attrs['data-surface']==='terrain'));
assert(!snapshot().includes('NaN'));assert(!JSON.stringify(get('#section-map')).includes('NaN'));
console.log('Surface interpolation, coverage, rendering, edits, rotation and independent full-site model checks passed.');
