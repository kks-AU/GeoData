/* Shared scientific figure primitives. Coordinates and measurements stay in the callers. */
function figureCanvas(svg){
 svg.setAttribute('font-family','Arial, Helvetica, sans-serif');svg.setAttribute('font-size','16');svg.setAttribute('fill','#222222');
 svg.style.fontFamily='Arial, Helvetica, sans-serif';
 if(!svg.querySelector('[data-figure-paper]')){let [, ,w,h]=svg.getAttribute('viewBox').split(/\s+/).map(Number);svg.insertBefore(el('rect',{x:0,y:0,width:w,height:h,fill:'white','data-figure-paper':''}),svg.firstChild);}
}
function figureAxes(svg,{left=85,right=710,top=65,bottom=610,xTicks=[],yTicks=[],xLabels=true,yLabels=true,fontSize=16,grid=false,zeroY=null}){
 figureCanvas(svg);let g=el('g',{'data-figure-axes':'','font-size':fontSize,fill:'#222222'});
 if(grid)for(let t of yTicks)if(t.position>top+.1&&t.position<bottom-.1)g.append(el('line',{x1:left,x2:right,y1:t.position,y2:t.position,stroke:'#dedede','stroke-width':.65}));
 if(grid)for(let t of xTicks)if(t.position>left+.1&&t.position<right-.1)g.append(el('line',{x1:t.position,x2:t.position,y1:top,y2:bottom,stroke:'#dedede','stroke-width':.65}));
 // Four unlabelled minor ticks between consecutive major ticks, on both sides.
 for(let [ticks,horizontal] of [[xTicks,true],[yTicks,false]])for(let i=1;i<ticks.length;i++)for(let j=1;j<5;j++){
  let position=ticks[i-1].position+(ticks[i].position-ticks[i-1].position)*j/5;
  if(position<(horizontal?left:top)||position>(horizontal?right:bottom))continue;
  g.append(el('path',{d:horizontal?`M${position} ${bottom}v-3 M${position} ${top}v3`:`M${left} ${position}h3 M${right} ${position}h-3`,stroke:'#222222','stroke-width':.7,fill:'none','data-minor-tick':''}));
 }
 if(zeroY!==null&&zeroY>top&&zeroY<bottom)g.append(el('line',{x1:left,x2:right,y1:zeroY,y2:zeroY,stroke:'#777','stroke-width':.8,'stroke-dasharray':'4 3'}));
 g.append(el('rect',{x:left,y:top,width:right-left,height:bottom-top,fill:'none',stroke:'#222222','stroke-width':1}));
 for(let t of xTicks){let x=t.position;if(x<left-.1||x>right+.1)continue;g.append(el('path',{d:`M${x} ${bottom}v-6 M${x} ${top}v6`,stroke:'#222222','stroke-width':1,fill:'none'}));if(xLabels)g.append(el('text',{x,y:bottom+25,'text-anchor':'middle','font-size':fontSize},t.label));}
 for(let t of yTicks){let y=t.position;if(y<top-.1||y>bottom+.1)continue;g.append(el('path',{d:`M${left} ${y}h6 M${right} ${y}h-6`,stroke:'#222222','stroke-width':1,fill:'none'}));if(yLabels)g.append(el('text',{x:left-12,y:y+fontSize*.33,'text-anchor':'end','font-size':fontSize},t.label));}
 svg.append(g);return g;
}
function figurePanel(svg,x,y,index){svg.append(el('text',{x,y,'font-size':16,'font-weight':700,'data-panel-letter':''},'('+String.fromCharCode(97+index)+')'));}
function figureWrap(text,maxChars){let words=String(text).split(/\s+/),lines=[],line='';for(let word of words){if(line&&line.length+word.length+1>maxChars){lines.push(line);line='';}line+=(line?' ':'')+word;}if(line)lines.push(line);return lines;}
function figureLegend(svg,items,width,top){
 let x=40,y=top,rowHeight=26;
 for(let item of items){let lines=figureWrap(item.textContent,Math.max(28,Math.floor((width-120)/7))),text=lines.join(' '),wanted=Math.min(width-80,48+text.length*7);
  if(x>40&&x+wanted>width-35){x=40;y+=rowHeight;rowHeight=26;}
  let icon=item.querySelector('svg'),swatch=item.querySelector('i');if(icon){let c=icon.cloneNode(true);c.setAttribute('x',x);c.setAttribute('y',y-14);c.setAttribute('width',30);c.setAttribute('height',20);svg.append(c);}else if(swatch)svg.append(el('line',{x1:x,y1:y-4,x2:x+28,y2:y-4,stroke:swatch.style.backgroundColor,'stroke-width':1.5}));
  lines.forEach((s,j)=>svg.append(el('text',{x:x+38,y:y+j*18,'font-size':13},s)));rowHeight=Math.max(rowHeight,lines.length*18+10);x+=wanted+22;
 }
 return y+rowHeight;
}
async function exportScientificFigure(){
 let source=$('#unified-plot'),[, ,w,h]=source.getAttribute('viewBox').split(/\s+/).map(Number),out=el('svg',{xmlns:NS,viewBox:`0 0 ${w} ${h+150}`,'font-family':'Arial, Helvetica, sans-serif',fill:'#222222'});
 let paper=el('rect',{x:0,y:0,width:w,height:h+150,fill:'white'});out.append(paper);let plot=source.cloneNode(true);plot.removeAttribute('id');plot.removeAttribute('style');plot.setAttribute('x',0);plot.setAttribute('y',0);plot.setAttribute('width',w);plot.setAttribute('height',h);out.append(plot);
 let y=figureLegend(out,[...$('#unified-legend').children],w,h+28)+12;
 let caption=$('#selection-summary').textContent+' · '+$('#area-select').selectedOptions[0].textContent+' · '+profiles[mode].label;
 for(let line of figureWrap(caption,Math.floor((w-80)/7))){out.append(el('text',{x:40,y,'font-size':13},line));y+=19;}
 out.append(el('desc',{},profiles[mode].note||'Source records and methods are retained in the companion CSV and viewer.'));
 y=strengthFitExport(out,w,y);
 if(profiles[mode].stress&&currentRows.length){
  y+=25;out.append(el('text',{x:40,y,'font-size':14,'font-weight':600},'Test numbers and specimen properties'));y+=28;
  const xs=[40,104,224,370,506,616],heads=['Plot no.','Sample / lab no.','Borehole / depth','State / test','wL (%)','Calcite (%)'];heads.forEach((t,i)=>out.append(el('text',{x:xs[i],y,'font-size':12,'font-weight':600},t)));y+=22;
  for(let r of [...currentRows].sort((a,b)=>a.record.plot_test_no.localeCompare(b.record.plot_test_no))){let v=r.record,vals=[v.plot_test_no,'Sample '+(v.overview_sample_id||v.sample||'—')+' / '+(v.overview_lab_id||v.test_id||'—'),(v.overview_borehole||r.location)+' · '+(v.depth_reported??'—')+' m',StrengthFit.state(v)+(v.consolidation_history?' '+v.consolidation_history:'')+' · '+StrengthFit.type(v),v.wl_reported??'—',v.calcite_percent??'—'],lines=vals.map((v,i)=>figureWrap(v,[8,15,19,17,10,12][i])),height=Math.max(...lines.map(a=>a.length))*16+10;vals.forEach((_,i)=>lines[i].forEach((t,j)=>out.append(el('text',{x:xs[i],y:y+j*16,'font-size':11},t))));out.append(el('line',{x1:40,x2:w-40,y1:y+height-12,y2:y+height-12,stroke:'#dedede','stroke-width':.6}));y+=height;}
 }
 let total=y+25;paper.setAttribute('height',total);out.setAttribute('viewBox',`0 0 ${w} ${total}`);out.setAttribute('width',w);out.setAttribute('height',total);figureTypeset(out);await embedScientificMathFont(out);download('Hinge_'+mode+'_selected.svg',new XMLSerializer().serializeToString(out),'image/svg+xml');
}

function expandScientificFigure(){
 let dialog=$('#figure-dialog'),host=$('#figure-dialog-content'),plot=$('#unified-plot').cloneNode(true);host.replaceChildren();$('#figure-dialog-title').innerHTML=equationProse(profiles[mode].label);
 plot.removeAttribute('id');plot.removeAttribute('style');for(let n of plot.querySelectorAll('[id]'))n.id='expanded-'+n.id;
 for(let n of plot.querySelectorAll('[clip-path]'))n.setAttribute('clip-path',n.getAttribute('clip-path').replace('url(#','url(#expanded-'));
 host.append(plot,$('#unified-legend').cloneNode(true));let legend=host.querySelector('#unified-legend');legend.removeAttribute('id');
 if(!$('#effective-key').hidden){let key=$('#effective-key').cloneNode(true);key.removeAttribute('id');for(let n of key.querySelectorAll('[id]'))n.removeAttribute('id');host.append(key);}
 if(!$('#response-landmarks').hidden){let points=$('#response-landmarks').cloneNode(true);for(let n of points.querySelectorAll('[id]'))n.removeAttribute('id');points.removeAttribute('id');for(let n of points.querySelectorAll('button'))n.remove();host.append(points);}
 dialog.showModal();
}

function figureTypeset(svg){
 const notation={'φ′':['φ′',''],"c′":["c′",''],'R²':['R','²'],'σ′v':['σ′','v'],'ε100':['ε','100'],e:['e',''],cv:['c','v'],k:['k',''],'εa':['ε','a'],'Δu':['Δu',''],su:['s','u'],St:['S','t'],cfv:['c','fv'],cfvr:['c','fvr'],wL:['w','L'],wP:['w','P'],IP:['I','P'],Qtn:['Q','tn'],Qt:['Q','t'],Fr:['F','r'],Bq:['B','q'],Ic:['I','c'],SBTn:['SBT','n'],KD:['K','D'],ED:['E','D'],ID:['I','D'],K0:['K','0'],G0:['G','0'],Vs:['V','s'],fs:['f','s'],qt:['q','t'],qc:['q','c'],u2:['u','2'],'σ′n':['σ′','n'],'σv0':['σ','v0'],'σ′v0':['σ′','v0'],'u₀':['u','0'],'p′':['p′',''],'s′':['s′',''],q:['q',''],t:['t',''],τ:['τ',''],γ:['γ',''],ρ:['ρ',''],'2θ':['2θ','']};
 for(let text of svg.querySelectorAll('text')){if(text.childElementCount)continue;let value=text.textContent,pattern=new RegExp('(?<![\\p{L}\\p{N}_])('+Object.keys(notation).sort((a,b)=>b.length-a.length).join('|')+')(?![\\p{L}\\p{N}_])','gu'),matches=[...value.matchAll(pattern)];if(!matches.length)continue;text.replaceChildren();let start=0;
  for(let m of matches){if(m.index>start)text.append(document.createTextNode(value.slice(start,m.index)));let [base,sub]=notation[m[0]];text.append(el('tspan',{'font-family':'STIX Two Math','font-style':'normal'},base==='SBT'?base:mathItalic(base)),el('tspan',{'baseline-shift':'sub','font-size':'75%','font-family':'STIX Two Math','font-style':'normal'},sub));start=m.index+m[0].length;}
  if(start<value.length)text.append(document.createTextNode(value.slice(start)));
 }
}

const EOCENE_REFERENCE_DEPTH_M=3.2;
function figureDepthBoundary(svg,{min,max,left=85,right=710,top=65,bottom=610}){
 const depth=EOCENE_REFERENCE_DEPTH_M;if(!Number.isFinite(min)||!Number.isFinite(max)||max<=min||depth<min||depth>max)return false;
 let y=top+(depth-min)/(max-min)*(bottom-top),line=el('line',{x1:left,x2:right,y1:y,y2:y,stroke:'#303030','stroke-width':1.35,'stroke-dasharray':'7 4','data-depth-reference':'eocene-clay','data-depth-m':depth,'pointer-events':'none'});
 line.append(el('title',{},'Top of Eocene clay · 3.2 m below ground'));svg.append(line);return true;
}
function appendDepthBoundaryLegend(svg){
 if(!svg.querySelector('[data-depth-reference="eocene-clay"]'))return;
 let item=document.createElement('span'),icon=el('svg',{viewBox:'0 0 30 20','aria-hidden':'true'});icon.append(el('line',{x1:1,x2:29,y1:10,y2:10,stroke:'#303030','stroke-width':1.35,'stroke-dasharray':'7 4'}));item.append(icon,document.createTextNode('Top of Eocene clay · 3.2 m'));item.setAttribute('data-depth-reference-legend','eocene-clay');$('#unified-legend').append(item);
}
