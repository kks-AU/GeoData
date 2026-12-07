/* Project investigations onto parallel SW–NE lines through zone area centroids. */
function sectionGeometry(zones, zoneId) {
 const outline=zones.areas.find(z=>z.id==='A').polygon;
 const edges=outline.slice(1).map((b,i)=>[b[0]-outline[i][0],b[1]-outline[i][1]]);
 let [dx,dy]=edges.reduce((a,b)=>Math.hypot(...a)>Math.hypot(...b)?a:b);
 if(dx<0){dx=-dx;dy=-dy;}
 const length=Math.hypot(dx,dy),u=[dx/length,dy/length],normal=[-u[1],u[0]];
 const polygon=zones.areas.find(z=>z.id===zoneId).polygon,origin=polygon[0];
 let area=0,cx=0,cy=0;
 for(let i=0;i<polygon.length-1;i++){
  const a=polygon[i].map((v,j)=>v-origin[j]),b=polygon[i+1].map((v,j)=>v-origin[j]),cross=a[0]*b[1]-b[0]*a[1];
  area+=cross;cx+=(a[0]+b[0])*cross;cy+=(a[1]+b[1])*cross;
 }
 const center=[origin[0]+cx/(3*area),origin[1]+cy/(3*area)];
 const project=p=>({along:(p.x-center[0])*u[0]+(p.y-center[1])*u[1],offset:(p.x-center[0])*normal[0]+(p.y-center[1])*normal[1]});
 const at=t=>[center[0]+t*u[0],center[1]+t*u[1]],cuts=[];
 for(let i=0;i<polygon.length-1;i++){
  const a=project({x:polygon[i][0],y:polygon[i][1]}),b=project({x:polygon[i+1][0],y:polygon[i+1][1]});
  if(a.offset*b.offset<=0&&a.offset!==b.offset)cuts.push(a.along+(b.along-a.along)*(-a.offset)/(b.offset-a.offset));
 }
 const start=Math.min(...cuts),end=Math.max(...cuts);
 return {center,u,normal,start,end,at,project};
}
if(typeof module!=='undefined')module.exports={sectionGeometry};
