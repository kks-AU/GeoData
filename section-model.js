/* Local, provisional surfaces: inverse-distance weighting inside data coverage. */
const SectionModel=(()=>{
 const cross=(o,a,b)=>(a.x-o.x)*(b.y-o.y)-(a.y-o.y)*(b.x-o.x);
 function hull(points){
  const sorted=[...new Map(points.map(p=>[`${p.x},${p.y}`,p])).values()].sort((a,b)=>a.x-b.x||a.y-b.y);
  if(sorted.length<3)return [];
  const half=ps=>{const out=[];for(const p of ps){while(out.length>1&&cross(out.at(-2),out.at(-1),p)<=0)out.pop();out.push(p);}return out;};
  const a=half(sorted),b=half([...sorted].reverse());return a.slice(0,-1).concat(b.slice(0,-1));
 }
 function inside(p,polygon){
  let hit=false;
  for(let i=0,j=polygon.length-1;i<polygon.length;j=i++){
   const a=polygon[j],b=polygon[i];
   if(Math.abs(cross(a,b,p))<1e-7&&p.x>=Math.min(a.x,b.x)-1e-7&&p.x<=Math.max(a.x,b.x)+1e-7&&p.y>=Math.min(a.y,b.y)-1e-7&&p.y<=Math.max(a.y,b.y)+1e-7)return true;
   if((a.y>p.y)!==(b.y>p.y)&&p.x<(b.x-a.x)*(p.y-a.y)/(b.y-a.y)+a.x)hit=!hit;
  }return hit;
 }
 function interpolate(points,x,y){
  let total=0,terrain=0,depth=0;
  for(const p of points){const d2=(p.x-x)**2+(p.y-y)**2;if(d2<1e-12)return {x,y,terrain:p.ground_level_m,boundary:p.ground_level_m-p.pick};const w=1/d2;total+=w;terrain+=w*p.ground_level_m;depth+=w*p.pick;}
  return {x,y,terrain:terrain/total,boundary:(terrain-depth)/total};
 }
 function build(rows,polygon,extend=false){
  const points=rows.filter(p=>Number.isFinite(p.pick)&&p.pick>=0&&Number.isFinite(p.ground_level_m)),coverage=hull(points),cells=[];
  if(coverage.length<3)return {points,cells,coverage};
  const bounds=extend?(typeof polygon[0][0]==='number'?polygon:polygon.flat()).map(([x,y])=>({x,y})):points;
  const xmin=Math.min(...bounds.map(p=>p.x)),xmax=Math.max(...bounds.map(p=>p.x)),ymin=Math.min(...bounds.map(p=>p.y)),ymax=Math.max(...bounds.map(p=>p.y));
  const terrainPoints=rows.filter(p=>Number.isFinite(p.ground_level_m)).map(p=>({...p,pick:0}));
  const sample=(x,y)=>{const v=interpolate(points,x,y),terrain=interpolate(terrainPoints,x,y).terrain;return {...v,terrain,boundary:terrain-(v.terrain-v.boundary)};};
  const polygons=(typeof polygon[0][0]==='number'?[polygon]:polygon).map(poly=>poly.map(([x,y])=>({x,y}))),n=extend?64:28,grid=Array.from({length:n+1},(_,i)=>Array.from({length:n+1},(_,j)=>{const x=xmin+(xmax-xmin)*i/n,y=ymin+(ymax-ymin)*j/n;return extend||inside({x,y},coverage)&&polygons.some(poly=>inside({x,y},poly))?{...sample(x,y),extrapolated:!inside({x,y},coverage)}:null;}));
  for(let i=0;i<n;i++)for(let j=0;j<n;j++){const corners=[grid[i][j],grid[i+1][j],grid[i+1][j+1],grid[i][j+1]];if(corners.every(Boolean))cells.push(corners);}
  return {points,cells,coverage};
 }
 function color(value,min,max){const stops=[[68,1,84],[59,82,139],[33,145,140],[94,201,98],[253,231,37]],t=Math.max(0,Math.min(1,(value-min)/(max-min||1)))*4,i=Math.min(3,Math.floor(t)),f=t-i;return `rgb(${stops[i].map((v,j)=>Math.round(v+(stops[i+1][j]-v)*f)).join(',')})`;}
 return {hull,inside,interpolate,build,color};
})();
if(typeof module!=='undefined')module.exports=SectionModel;

function sectionBoundaryRange(){
 const values=sectionLocations.map(p=>{const pick=sectionPick(p);return Number.isFinite(pick)?p.ground_level_m-pick:null;}).filter(Number.isFinite);
 return values.length?[Math.floor(Math.min(...values)),Math.ceil(Math.max(...values))]:[0,1];
}
function drawEoceneContours(host,cells,xy,min,max){
 for(let level=Math.ceil(min*2)/2;level<=max;level+=.5){
  let d='',label=null;
  for(const cell of cells)for(const triangle of [[cell[0],cell[1],cell[2]],[cell[0],cell[2],cell[3]]]){
   const hits=[];
   for(let i=0;i<3;i++){const a=triangle[i],b=triangle[(i+1)%3];if((a.boundary<level)!==(b.boundary<level)){const f=(level-a.boundary)/(b.boundary-a.boundary);hits.push(xy(a.x+(b.x-a.x)*f,a.y+(b.y-a.y)*f));}}
   if(hits.length===2){d+=`M${hits[0].join(',')}L${hits[1].join(',')}`;if(!label&&hits[0][0]>100&&hits[0][0]<420&&hits[0][1]>100&&hits[0][1]<370)label=hits[0];}
  }
  if(d){host.append(el('path',{d,fill:'none',stroke:'#183547','stroke-width':.8,'data-contour':level}));if(label)host.append(el('text',{x:label[0],y:label[1],'font-size':10,fill:'#163b50',stroke:'white','stroke-width':3,'paint-order':'stroke'},level.toFixed(1)));}
 }
}
function sectionBoundaryLegend(svg,min,max){
 for(let i=0;i<50;i++)svg.append(el('rect',{x:270+i*4,y:452,width:4.2,height:12,fill:SectionModel.color(min+(max-min)*i/49,min,max)}));
 for(let i=1;i<4;i++){const x=270+i*50;svg.append(el('line',{x1:x,y1:464,x2:x,y2:468,stroke:'#163b50'}),el('text',{x,y:481,'font-size':11,'text-anchor':'middle'},(min+(max-min)*i/4).toFixed(1)));}
 svg.append(el('text',{x:270,y:442,'font-size':12},'Top of Eocene clay · m DVR90'),el('text',{x:270,y:481,'font-size':12},min.toFixed(1)),el('text',{x:470,y:481,'font-size':12,'text-anchor':'end'},max.toFixed(1)));
}
function drawSectionModel(){
 const svg=$('#section-model');svg.replaceChildren();const rows=sectionLocations.map(p=>({...p,pick:sectionPick(p),basis:sectionEdits.has(p.name)?'User-edited':p.boundary?.basis||'No candidate'})),polygon=D.zones.areas.map(z=>z.polygon),model=SectionModel.build(rows,polygon),terrainModel=SectionModel.build(rows.map(p=>({...p,pick:0})),polygon),[min,max]=sectionBoundaryRange();
 const yaw=Number($('#model-rotation').value)*Math.PI/180,tilt=Number($('#model-tilt').value)*Math.PI/180,ve=Number($('#model-exaggeration').value),terrainVisible=$('#model-terrain').checked,boundaryVisible=$('#model-boundary').checked;
 $('#model-orientation').textContent=`Rotation ${$('#model-rotation').value}° · tilt ${$('#model-tilt').value}° · vertical scale ×${ve}`;
 svg.append(el('rect',{width:540,height:500,fill:'#f7fafb'}));
 if(!model.cells.length){svg.append(el('text',{x:30,y:180,'font-size':15},'Not enough spatial coverage for a surface.'),el('text',{x:30,y:207,'font-size':13},'At least three non-collinear boundary picks are needed.'));return;}
 const cx=model.points.reduce((s,p)=>s+p.x,0)/model.points.length,cy=model.points.reduce((s,p)=>s+p.y,0)/model.points.length,z0=Math.min(...model.points.map(p=>p.ground_level_m-p.pick));
 const rotate=(x,y,z)=>{const dx=x-cx,dy=y-cy,u=dx*Math.cos(yaw)-dy*Math.sin(yaw),v=dx*Math.sin(yaw)+dy*Math.cos(yaw);return {x:u,y:v*Math.sin(tilt)-(z-z0)*ve*Math.cos(tilt),depth:v*Math.cos(tilt)+(z-z0)*ve*Math.sin(tilt)};};
 const all=rows.flatMap(p=>[rotate(p.x,p.y,p.ground_level_m),rotate(p.x,p.y,p.ground_level_m-(p.pick??0))]),xmin=Math.min(...all.map(p=>p.x)),xmax=Math.max(...all.map(p=>p.x)),ymin=Math.min(...all.map(p=>p.y)),ymax=Math.max(...all.map(p=>p.y)),scale=Math.min(430/(xmax-xmin||1),300/(ymax-ymin||1)),project=(x,y,z)=>{const p=rotate(x,y,z);return {...p,x:55+(p.x-xmin)*scale,y:85+(p.y-ymin)*scale};};
 const faces=[];
 for(const layer of ['boundary','terrain'])for(const cell of (layer==='terrain'?terrainModel.cells:model.cells)){
  if(layer==='terrain'&&!terrainVisible||layer==='boundary'&&!boundaryVisible)continue;
  const pts=cell.map(p=>project(p.x,p.y,p[layer])),elevation=cell.reduce((s,p)=>s+p[layer],0)/4;
  faces.push({pts,layer,elevation,depth:pts.reduce((s,p)=>s+p.depth,0)/4});
 }
 faces.sort((a,b)=>a.depth-b.depth);
 for(const f of faces){const shape=el('polygon',{points:f.pts.map(p=>`${p.x},${p.y}`).join(' '),fill:f.layer==='terrain'?'#ad9369':SectionModel.color(f.elevation,min,max),'fill-opacity':f.layer==='terrain'?.38:.94,stroke:f.layer==='terrain'?'#806c4c':'#416878','stroke-opacity':.25,'stroke-width':.4,'data-surface':f.layer});shape.append(el('title',{},`${f.layer==='terrain'?'Terrain':'Eocene boundary'}: ${f.elevation.toFixed(2)} m DVR90 · interpolated`));svg.append(shape);}
 for(const p of model.points){const a=project(p.x,p.y,p.ground_level_m),b=project(p.x,p.y,p.ground_level_m-p.pick);svg.append(el('line',{x1:a.x,y1:a.y,x2:b.x,y2:b.y,stroke:'#24475a','stroke-width':1,'stroke-opacity':.6}));for(const [q,fill] of [[a,'#806c4c'],[b,SectionModel.color(p.ground_level_m-p.pick,min,max)]]){const marker=markerSymbol(p.kind==='BH'?'circle':'triangle',q.x,q.y,3.8,fill,'#183b4e');marker.append(el('title',{},`${p.name} · ${p.kind}\nTerrain ${p.ground_level_m.toFixed(2)} m DVR90\nEocene ${(p.ground_level_m-p.pick).toFixed(2)} m DVR90\nDepth ${p.pick.toFixed(2)} m · ${p.basis}`));svg.append(marker);}}
 // Projected compass makes the freely rotated model orientation explicit.
 for(const p of rows.filter(p=>!Number.isFinite(p.pick))){const q=project(p.x,p.y,p.ground_level_m),m=markerSymbol(p.kind==='BH'?'circle':'triangle',q.x,q.y,4,'#aaa','#183b4e');m.append(el('title',{},p.name+' · terrain '+p.ground_level_m.toFixed(2)+' m DVR90 · no boundary pick'));svg.append(m);}
 const o=rotate(cx,cy,z0);for(const [label,dx,dy] of [['E',1,0],['N',0,1]]){const p=rotate(cx+dx,cy+dy,z0),x=65+(p.x-o.x)*26,y=420+(p.y-o.y)*26;svg.append(el('line',{x1:65,y1:420,x2:x,y2:y,stroke:'#123e53','stroke-width':2}),el('text',{x:x+4,y:y-3,'font-size':13},label));}
 svg.append(el('text',{x:25,y:28,'font-size':17},'Full site · terrain and Eocene boundary'),el('text',{x:25,y:50,'font-size':12},`Provisional interpolated surfaces · vertical scale ×${ve}`));sectionBoundaryLegend(svg,min,max);
}
function initSectionModel(){
 const update=()=>{const show=$('#section-spatial-view').value==='model';$('#section-map-view').hidden=show;$('#section-model-view').hidden=!show;drawSectionMap();};
 $('#section-spatial-view').onchange=update;
 for(const id of ['model-rotation','model-tilt','model-exaggeration','model-terrain','model-boundary'])$('#'+id).oninput=drawSectionModel;
 $('#model-reset').onclick=()=>{$('#model-rotation').value=-25;$('#model-tilt').value=35;$('#model-exaggeration').value=3;$('#model-terrain').checked=true;$('#model-boundary').checked=true;drawSectionModel();};
 initFigureZoom($('#section-model'),'3D model');update();
}
