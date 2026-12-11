/* Effective-strength interpretation. Pure helpers are exported for numerical checks. */
const StrengthFit=(()=>{
 const state=r=>/^recon/i.test(r.sample_state)?'Reconstituted':r.sample_state;
 const type=r=>r.test_type_normalized||String(r.test_type||'').replace(/^CIUc\b/i,'CIU');
 const include=(r,plot)=>plot!=='tau_sigma'||!/CIUE/i.test(type(r));
 const history=r=>r.consolidation_history||(/^NC/.test(r.test_id||'')?'NC':/^OC/.test(r.test_id||'')?'OC':'unspecified history');
 const group=r=>r.test_family==='DSS'?'DSS':r.test_family?'Ring shear · pooled residual':(/recon|remould/i.test(r.sample_state)?'Reconstituted '+history(r):'Intact')+(/CIUE/i.test(type(r))?' extension':' compression');
 const origin=name=>name.includes('Reconstituted NC')||name.startsWith('Ring shear');
 function ols(points,throughOrigin=false){
  points=points.filter(p=>p.every(Number.isFinite));let n=points.length;if(n<(throughOrigin?1:2))return null;
  let xm=points.reduce((s,p)=>s+p[0],0)/n,ym=points.reduce((s,p)=>s+p[1],0)/n,xx=points.reduce((s,p)=>s+(p[0]-xm)**2,0);if(throughOrigin)xx=points.reduce((s,p)=>s+p[0]**2,0);if(xx<1e-12)return null;
  let slope=points.reduce((s,p)=>s+(throughOrigin?p[0]*p[1]:(p[0]-xm)*(p[1]-ym)),0)/xx,intercept=throughOrigin?0:ym-slope*xm,sse=points.reduce((s,p)=>s+(p[1]-slope*p[0]-intercept)**2,0),sst=points.reduce((s,p)=>s+(throughOrigin?p[1]**2:(p[1]-ym)**2),0);
  return {slope,intercept,n,throughOrigin,r2:n>1&&sst>1e-12?1-sse/sst:null,xmin:Math.min(...points.map(p=>p[0])),xmax:Math.max(...points.map(p=>p[0]))};
 }
 function triaxial(records,throughOrigin=false){let f=ols(records.map(r=>[r.s_failure_kPa,Math.abs(r.t_failure_kPa)]),throughOrigin);if(!f)return null;let valid=f.slope>=0&&f.slope<1;return {...f,phi:valid?Math.asin(f.slope)*180/Math.PI:null,c:valid?f.intercept/Math.sqrt(1-f.slope**2):null};}
 function direct(points,throughOrigin=false){let f=ols(points,throughOrigin);return f?{...f,phi:Math.atan(f.slope)*180/Math.PI,c:f.intercept}:null;}
 function resolve(r,phi){if(!Number.isFinite(phi))return null;let a=phi*Math.PI/180,R=Math.abs(r.t_failure_kPa);return {sigma:r.s_failure_kPa-R*Math.sin(a),tau:R*Math.cos(a),phi};}
 function pq(f,p,sign=1){let s=Math.sin(f.phi*Math.PI/180),c=f.c*Math.cos(f.phi*Math.PI/180);return sign>0?(6*s*p+6*c)/(3-s):-(6*s*p+6*c)/(3+s);}
 return {type,state,include,history,origin,group,ols,triaxial,direct,resolve,pq};
})();
if(typeof module!=='undefined')module.exports=StrengthFit;
let strengthFitResults=[];
function initStrengthFits(){
 Object.assign(methodDefs,{lab_eff_rc_nc:['Reconstituted · NC compression','square','#a22680'],lab_eff_rc_oc:['Reconstituted · OC compression','square','#6a51a3']});
 for(let key of ['pq','st','tau_sigma'])profiles[key].methods=profiles[key].methods.flatMap(m=>m==='lab_eff_rc'?['lab_eff_rc_nc','lab_eff_rc_oc']:m);
 let box=document.createElement('fieldset');box.id='strength-controls';box.hidden=true;box.innerHTML='<legend>Strength interpretation</legend><label><input id="strength-fits" type="checkbox" checked> Show fitted trendlines</label><label><input id="strength-points" type="checkbox" checked> Show failure points</label><label id="strength-circles-control"><input id="strength-circles" type="checkbox"> Show Mohr circles</label>';
 $('#effective-labels-control').after(box);for(let n of box.querySelectorAll('input'))n.onchange=drawProfile;
 let summary=document.createElement('div');summary.id='strength-fit-summary';$('#effective-key').prepend(summary);
}
function strengthControls(){if(!$('#strength-controls'))return;$('#strength-controls').hidden=!profiles[mode].stress;$('#strength-circles-control').hidden=mode!=='tau_sigma';}
function strengthAnalyse(rows){
 let groups=new Map();for(let x of rows){let key=StrengthFit.group(x.record);if(!groups.has(key))groups.set(key,[]);groups.get(key).push(x);}
 strengthFitResults=[];
 const priority=name=>name==='Intact compression'?0:name==='Intact extension'?1:name.startsWith('Reconstituted NC')?2:name.startsWith('Reconstituted OC')?3:name==='DSS'?4:5;
 for(let [name,rs] of [...groups].sort(([a],[b])=>priority(a)-priority(b)||a.localeCompare(b))){rs.sort((a,b)=>a.record.plot_test_no.localeCompare(b.record.plot_test_no));let direct=!!rs[0].record.test_family,throughOrigin=StrengthFit.origin(name),canonical=direct?null:StrengthFit.triaxial(rs.map(x=>x.record),throughOrigin);
  if(mode==='tau_sigma'&&!direct)for(let x of rs){let resolved=StrengthFit.resolve(x.record,canonical?.phi);x.value=resolved?.sigma??null;x.ordinate=resolved?.tau??null;x.record={...x.record,resolved_sigma_normal_kPa:x.value,resolved_tau_kPa:x.ordinate,resolution_phi_deg:canonical?.phi??null,fit_group:name};}
  let fit=direct||mode==='tau_sigma'?StrengthFit.direct(rs.map(x=>[x.value,x.ordinate]),throughOrigin):canonical;
  strengthFitResults.push({name,rows:rs,fit,canonical,direct,method:rs[0].method,colour:methodDefs[rs[0].method][2],ids:rs.map(x=>x.record.plot_test_no).join(', ')});
 }
}
function drawStrengthFits(svg,rows){
 strengthAnalyse(rows);let tau=mode==='tau_sigma',circles=tau&&$('#strength-circles').checked,valid=rows.filter(r=>Number.isFinite(r.value)&&Number.isFinite(r.ordinate)),def=profiles[mode];
 let xs=valid.flatMap(r=>circles&&!r.record.test_family?[r.record.s_failure_kPa-Math.abs(r.record.t_failure_kPa),r.record.s_failure_kPa+Math.abs(r.record.t_failure_kPa),r.value]:[r.value]),ys=valid.flatMap(r=>circles&&!r.record.test_family?[r.ordinate,Math.abs(r.record.t_failure_kPa)]:[r.ordinate]);
 let lo=finite($('#plot-x-min').value)?+$('#plot-x-min').value:Math.min(0,...xs),hi=finite($('#plot-x-max').value)?+$('#plot-x-max').value:Math.max(1,...xs)*1.12,ylo=Math.min(0,...ys),yhi=Math.max(1,...ys),pad=(yhi-ylo)*.12;ylo-=ylo<0?pad:0;yhi+=pad;
 if(hi<=lo){svg.append(el('text',{x:40,y:60},'Value-to must exceed value-from.'));return 0;}
 let bottom=tau?460:610;if(circles){if(!finite($('#plot-x-max').value))hi=lo+Math.max(hi-lo,(yhi-ylo)*625/(bottom-65));yhi=ylo+(hi-lo)*(bottom-65)/625;}
 svg.setAttribute('viewBox',`0 0 760 ${bottom+85}`);svg.style.minHeight='';
 const X=x=>85+(x-lo)/(hi-lo)*625,Y=y=>bottom-(y-ylo)/(yhi-ylo)*(bottom-65);
 figureAxes(svg,{bottom,xTicks:axisTicks(lo,hi,true).map(t=>({...t,position:X(t.value)})),yTicks:axisTicks(ylo,yhi,true).map(t=>({...t,position:Y(t.value)})),grid:$('#figure-grid').checked,zeroY:Y(0)});
 svg.append(el('text',{x:395,y:bottom+63,'text-anchor':'middle','font-size':17},def.axis),el('text',{x:22,y:(65+bottom)/2,transform:`rotate(-90 22 ${(65+bottom)/2})`,'text-anchor':'middle','font-size':17},def.yAxis));
 let defs=el('defs'),clip=el('clipPath',{id:'strength-clip'});clip.append(el('rect',{x:85,y:65,width:625,height:bottom-65}));defs.append(clip);svg.append(defs);let geometry=el('g',{'clip-path':'url(#strength-clip)'});svg.append(geometry);
 if(circles)for(let r of valid.filter(x=>!x.record.test_family)){let path='',s=r.record.s_failure_kPa,R=Math.abs(r.record.t_failure_kPa);for(let j=0;j<=120;j++){let a=Math.PI*j/120;path+=(j?'L':'M')+X(s+R*Math.cos(a))+','+Y(R*Math.sin(a));}let n=el('path',{d:path,fill:'none',stroke:methodDefs[r.method][2],'stroke-width':1,'stroke-opacity':.45,'data-mohr-circle':r.record.plot_test_no});n.append(el('title',{},r.record.plot_test_no+' · Mohr circle at failure'));geometry.append(n);}
 if($('#strength-fits').checked)for(let g of strengthFitResults){let f=g.fit;if(!f)continue;let branches=mode==='tau_sigma'?[1]:[...new Set(g.rows.map(x=>Math.sign(x.record.q_failure_kPa)||1))];
  for(let sign of branches){let path='';for(let j=0;j<=100;j++){let x=lo+(hi-lo)*j/100,y=mode==='pq'?(g.canonical?.phi===null?NaN:StrengthFit.pq(g.canonical,x,sign)):sign*(f.slope*x+f.intercept);if(Number.isFinite(y))path+=(path?'L':'M')+X(x)+','+Y(y);}
   let n=el('path',{d:path,fill:'none',stroke:g.colour,'stroke-width':1.7,'stroke-dasharray':g.direct?'3 3':g.name.includes('extension')?'8 3 2 3':'8 4','data-strength-fit':g.name});n.append(el('title',{},g.name+' · ordinary least squares'));geometry.append(n);
  }
 }
 if($('#strength-points').checked)for(let r of valid){let x=X(r.value),y=Y(r.ordinate),m=methodDefs[r.method],n=markerSymbol(m[1],x,y,5,'white',m[2]);n.setAttribute('stroke-width',1.25);n.setAttribute('data-failure-point',r.record.plot_test_no);n.append(el('title',{},`${r.record.plot_test_no} · ${r.location} · ${StrengthFit.type(r.record)} · ${r.record.sample_state}\nx=${r.value.toFixed(2)} kPa, y=${r.ordinate.toFixed(2)} kPa${r.record.resolution_phi_deg!=null?'\nResolved using φ′ = '+r.record.resolution_phi_deg.toFixed(2)+'°':''}`));geometry.append(n);if($('#effective-labels').checked)geometry.append(el('text',{x:x+7,y:y-8,'font-size':11,fill:m[2],stroke:'white','stroke-width':3,'paint-order':'stroke'},r.record.plot_test_no));}
 return valid.length;
}
function renderStrengthSummary(){
 let host=$('#strength-fit-summary');if(!host||!profiles[mode].stress)return;let fmt=v=>v==null?'—':v.toFixed(2);
 host.innerHTML='<h4>Fitted strength parameters</h4><p class="meta">Triaxial failure = maximum |q/p′| on the numerical initial loading branch. Least squares for the selected specimens: reconstituted NC and pooled residual ring shear are constrained through the origin; other fits have a free intercept. '+(mode==='tau_sigma'?'Undrained extension tests are excluded from this plot, its fits and exports. Compression points are resolved using the friction angle from their separate s′–|t| fit. The trendline below is then fitted to these resolved points; its angle is distinct from the resolution angle.':'A single fit in s′–|t| is transformed into the signed s′–t or p′–q envelope. Compression and extension remain separate.')+' T14 at 3.5 m is excluded as likely clay till. CIUc and CIU are treated as the same type.</p><div class="tablewrap"><table><thead><tr>'+['Specimens / method','n','φ′ (°)','c′ (kPa)','R²','Intercept',...(mode==='tau_sigma'?['Resolution φ′ (°)']:[]),'Test numbers'].map(s=>'<th>'+equationProse(s)+'</th>').join('')+'</tr></thead><tbody>'+strengthFitResults.map(g=>'<tr>'+[g.name,g.rows.length,fmt(g.fit?.phi),fmt(g.fit?.c),g.fit?.r2==null?'—':g.fit.r2.toFixed(3),StrengthFit.origin(g.name)?'Fixed zero':'Free',...(mode==='tau_sigma'?[g.direct?'—':fmt(g.canonical?.phi)]:[]),g.ids].map(v=>'<td>'+esc(v)+'</td>').join('')+'</tr>').join('')+'</tbody></table></div><p class="meta">Intact compression pools enabled CIU and CID results; disable the drained method to fit CIU only. Extension results remain available in the p′–q and s′–t plots, with their signed q retained. Remoulded and reconstituted residual ring-shear measurements share one origin-constrained fit. R² is uncentered for origin-constrained fits and centered otherwise. Only one NC failure summary is available (T11 / NC-200): its origin-constrained line uses that point; R² is not reported. Two-point free-intercept fits have no residual degrees of freedom. Negative fitted cohesion is retained, not clamped; φ′ is undefined if the triaxial slope lies outside 0 ≤ sin φ′ &lt; 1. Source depths, conditioning and DSS qualifications remain in the source records.</p>';
}
function strengthFitLegend(){if(!profiles[mode].stress||!$('#strength-fits').checked)return;let l=document.createElement('span'),icon=el('svg',{viewBox:'0 0 30 20'});icon.append(el('line',{x1:2,x2:28,y1:10,y2:10,stroke:'#333','stroke-width':1.5,'stroke-dasharray':'7 3'}));l.append(icon,document.createTextNode('Least-squares fits · parameters below'));$('#unified-legend').append(l);}
function strengthFitExport(out,w,y){if(!profiles[mode].stress)return y;y+=20;out.append(el('text',{x:40,y,'font-size':14,'font-weight':600},'Fitted strength parameters · least squares'));y+=24;for(let g of strengthFitResults){let f=g.fit,text=g.name+' · '+(StrengthFit.origin(g.name)?'fixed zero':'free intercept')+' · n='+g.rows.length+(f?' · φ′='+f.phi?.toFixed(2)+'° · c′='+f.c?.toFixed(2)+' kPa · R²='+(f.r2==null?'—':f.r2.toFixed(3)):' · insufficient data')+(mode==='tau_sigma'&&g.canonical?' · resolution φ′='+g.canonical.phi?.toFixed(2)+'°':'');for(let s of figureWrap(text,Math.floor((w-80)/7))){out.append(el('text',{x:40,y,'font-size':12},s));y+=18;}}return y;}
function strengthExportRows(input){return input.map(x=>{let r=x.record,g=strengthFitResults.find(g=>g.rows.some(p=>p.record.plot_test_no===r.plot_test_no));return {...r,reported_failure_state:r.reported_failure_state?JSON.stringify(r.reported_failure_state):'',consolidation_history_source:r.consolidation_history_source?JSON.stringify(r.consolidation_history_source):'',plot_location:x.location,plot_method:methodDefs[x.method][0],test_type_normalized:StrengthFit.type(r),fit_group:g?.name,fit_intercept_constraint:g&&StrengthFit.origin(g.name)?'zero':'free',fit_r2_basis:g&&StrengthFit.origin(g.name)?'uncentered':'centered',fit_space:mode==='tau_sigma'?'tau vs sigma_normal':'abs(t) vs s_prime',plot_x_kPa:x.value,plot_y_kPa:x.ordinate,plot_parameter:mode,plot_geometry:mode==='tau_sigma'?(r.test_family?'Direct shear failure point':'Resolved triaxial failure-plane point'):'Triaxial failure',mohr_center_kPa:r.s_failure_kPa??'',mohr_radius_kPa:r.t_failure_kPa!=null?Math.abs(r.t_failure_kPa):'',fit_phi_deg:g?.fit?.phi??'',fit_c_kPa:g?.fit?.c??'',fit_r2:g?.fit?.r2??'',fit_n:g?.rows.length??'',fit_x_min_kPa:g?.fit?.xmin??'',fit_x_max_kPa:g?.fit?.xmax??''};});}
