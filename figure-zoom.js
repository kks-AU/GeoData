/* Independent SVG viewports; drawing coordinates and exported figures stay intact. */
function initFigureZoom(svg, label) {
 const original=svg.getAttribute('viewBox').split(/\s+/).map(Number);
 let view=[...original],drag=null;
 const controls=document.createElement('div');controls.className='figure-zoom-controls';
 controls.setAttribute('role','group');controls.setAttribute('aria-label',label+' zoom controls');
 const status=document.createElement('span');status.className='meta';status.setAttribute('aria-live','polite');
 const apply=()=>{svg.setAttribute('viewBox',view.join(' '));status.textContent=Math.round(original[2]/view[2]*100)+'%';};
 const point=e=>new DOMPoint(e.clientX,e.clientY).matrixTransform(svg.getScreenCTM().inverse());
 const zoom=(factor,anchor={x:view[0]+view[2]/2,y:view[1]+view[3]/2})=>{
  const width=Math.max(original[2]/8,Math.min(original[2],view[2]/factor)),ratio=width/view[2];
  view=[anchor.x-(anchor.x-view[0])*ratio,anchor.y-(anchor.y-view[1])*ratio,width,width*original[3]/original[2]];apply();
 };
 for(const [text,title,action] of [['+','Zoom in',()=>zoom(1.25)],['−','Zoom out',()=>zoom(.8)],['Reset','Reset view',()=>{view=[...original];apply();}]]){
  const button=document.createElement('button');button.type='button';button.textContent=text;button.setAttribute('aria-label',title+' · '+label);button.onclick=action;controls.append(button);
 }
 controls.append(status);svg.before(controls);svg.classList.add('zoomable-figure');
 svg.style.aspectRatio=original[2]+' / '+original[3];svg.setAttribute('tabindex','0');
 const hint=document.createElement('p');hint.className='meta';hint.textContent='Scroll to zoom · drag to pan · + / − and arrow keys also work';controls.after(hint);
 svg.addEventListener('wheel',e=>{e.preventDefault();zoom(e.deltaY<0?1.15:1/1.15,point(e));},{passive:false});
 svg.addEventListener('pointerdown',e=>{if(e.button!==0)return;drag={id:e.pointerId,point:point(e),view:[...view]};svg.setPointerCapture(e.pointerId);svg.classList.add('panning');});
 svg.addEventListener('pointermove',e=>{if(!drag||drag.id!==e.pointerId)return;const p=point(e);view[0]+=drag.point.x-p.x;view[1]+=drag.point.y-p.y;apply();});
 const stop=()=>{drag=null;svg.classList.remove('panning');};
 svg.addEventListener('pointerup',stop);svg.addEventListener('pointercancel',stop);svg.addEventListener('lostpointercapture',stop);
 svg.addEventListener('keydown',e=>{
  if(e.key==='+'||e.key==='=')zoom(1.25);else if(e.key==='-')zoom(.8);
  else if(e.key==='Home'){view=[...original];apply();}
  else if(['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.key)){view[e.key==='ArrowLeft'||e.key==='ArrowRight'?0:1]+=(e.key==='ArrowLeft'||e.key==='ArrowUp'?-1:1)*view[2]*.08;apply();}
  else return;e.preventDefault();
 });
 apply();
}
