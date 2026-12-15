const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const data=JSON.parse(fs.readFileSync('data.json','utf8'));
const locations=[...data.points,...data.unlocated];
const element=(tag,attrs={},text='')=>({tag,attrs,text,children:[],style:{},setAttribute(k,v){this.attrs[k]=v},append(...nodes){this.children.push(...nodes)}});
const ctx={mode:'cpt_chart',D:data,finite:v=>typeof v==='number'&&Number.isFinite(v),chosen:()=>locations,rawRecord:(p,m,r,v,k)=>({location:p.name,depth_m:r.depth_m,record:r,value:v}),el:element,figureCanvas:()=>{},figurePanel:()=>{},locationColor:()=>'#123456'};
vm.createContext(ctx);vm.runInContext(fs.readFileSync('topic-pages.js','utf8'),ctx);
vm.runInContext("cptChartVersion='updated'",ctx);
const rows=vm.runInContext('topicCollectRows()',ctx);
assert(rows.length>10000);
for(const r of rows){assert.equal(r.ordinate,r.record.Qtn_CPT);assert.equal(r.value,r.record.Fr_CPT);assert(r.layer);}
assert(rows.some(r=>Math.abs(r.ordinate-r.record.Qt_CPT)>1));
const svg=element('svg'),count=ctx.drawCPTChart(svg,rows);
const groups=svg.children.filter(n=>n.attrs['data-geological-layer']);
assert.equal(groups.length,2);assert.equal(groups.reduce((sum,g)=>sum+g.children.length,0),count);
assert.equal(count,rows.filter(r=>r.value>=.1&&r.value<=10&&r.ordinate>=1&&r.ordinate<=1000).length);
for(const g of groups)for(const n of g.children){assert(Number.isFinite(n.attrs.cx));assert(Number.isFinite(n.attrs.cy));}
const images=svg.children.filter(n=>n.tag==='svg');assert.equal(images.length,2);for(const n of images){assert.equal(n.attrs.viewBox,'94 10 444 470');assert.equal(n.children[0].attrs.href,'assets/robertson-2016-sbtn-figure4.png');}
assert(svg.children.some(n=>n.text==='Qtn (–)'));
console.log(`Updated SBTn: ${count} plotted of ${rows.length} valid readings; Qtn values and both geological panels verified.`);

vm.runInContext("cptChartVersion='original'",ctx);for(const r of vm.runInContext('topicCollectRows()',ctx))assert.equal(r.ordinate,r.record.Qt_CPT);
