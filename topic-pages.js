/* Hinge topic routes share the existing plot selection and source-record viewer. */
let topicReady=false,activeTopic='site';
const topicNames={site:'Site overview',geology:'Engineering Geology',composition:'Soil composition',state:'State and Index properties',engineering:'Engineering properties'};
const topicLastMode={composition:'calcite',state:'water',engineering:'strength'};
function addTopicProfiles(){
 Object.assign(methodDefs,{chem_Mg:['Magnesium Mg','circle','#9a4f19'],chem_Na:['Sodium Na','square','#255d9d'],chem_K:['Potassium K','triangle','#8b3285'],chem_Ca:['Calcium Ca','diamond','#13785b'],plasticity:['Paired Atterberg limits','circle','#165b86'],model_u:['Hydrostatic pore pressure u₀','line','#2775aa'],model_total:['Total vertical stress σv0','line','#744a30'],model_eff:['Effective vertical stress σ′v0','line','#111111']});
 Object.assign(profiles,{
 cpt_raw_measured:{label:'CPT raw · u, fs, qc (includes SCPT0)',axis:'Raw CPT parameters',methods:['cpt'],dataset:'cpt',panels:[{key:'u2_MPa',title:'u₂',unit:'MPa'},{key:'fs_kPa',title:'fs',unit:'kPa'},{key:'qc_MPa',title:'qc',unit:'MPa'}],note:'Raw cone resistance qc, depth-corrected sleeve friction fs and measured u₂. SCPT0 (2018) is included in Full site as an unlocated sounding: its nominal depth is the raw penetration length, not an inclination-corrected vertical depth. SCPT0 qt uses the owner-adopted a=0.75, recorded separately from its raw qc. Source uncorrected fs is retained in the records.'},
 casagrande:{label:'Casagrande plasticity chart',axis:'Liquid limit wL (%)',yAxis:'Plasticity index IP (%)',methods:['plasticity'],scatter:true,note:'Paired wL and wP from the same classification/property record; IP = wL−wP. No pairing across depths, files or rows. A-line: IP=0.73(wL−20); U-line: IP=0.9(wL−8). Reference: Casagrande (1948), Classification and Identification of Soils, doi:10.1061/TACEAT.0006109. Original reported PI is retained in the source records.'},
 stress_model:{label:'Pore-water pressure and vertical stresses',axis:'Pressure / stress (kPa)',methods:['model_u','model_total','model_eff'],note:'Adopted site model, not measured pore pressure: water table 0.8 m below local terrain; u₀=9.81 max(z−0.8,0). Total stress σv0=19 min(z,3.2)+16.6 max(z−3.2,0), and σ′v0=σv0−u₀. Depth is below local terrain. The same assumptions apply across zones; these curves do not vary with location selection.'},
 cpt_chart:{label:'CPT soil behaviour chart · by geological layer',axis:'Normalized friction ratio Fr (%)',yAxis:'Normalized resistance Qt (–)',methods:['cpt'],scatter:true,note:'Qt=(qt−σv0)/σ′v0 (stress exponent n=1), Fr=100 fs/(qt−σv0). The supplied Qt–Fr chart is retained with its original logarithmic axes; normalized depth panels remain linear. Points are split at the adopted per-location Eocene boundary used in the cross sections (including reviewed TFCPT8). Where no reviewed boundary exists, the same steady-Ic / qc interpretation is applied. Locations without an accepted pick are omitted from this two-layer comparison; no generic 3.2 m boundary is substituted. A geological grouping is not an SBT zone. Background: owner-supplied Craig’s Soil Mechanics, 9th edition, Figure 6.9, converted losslessly from the 5902 × 3559 TIFF. Normalized SBT chart after Robertson (1990).'}
 });
}
function topicModes(topic){const excluded=['calcite','chemistry','water','unit_weight','casagrande','stress_model'];return topic==='composition'?['calcite']:topic==='state'?['water','unit_weight','casagrande','stress_model']:Object.keys(profiles).filter(k=>!excluded.includes(k));}
function switchTopicMode(next){mode=next;enabledMethods=new Set(profiles[mode].methods);tablePage=0;$('#profile-mode').value=mode;$('#unified-plot').style.minWidth='';$('#unified-plot').setAttribute('viewBox','0 0 760 690');renderMethods();refreshFilters();}
function initTopicPages(){
 const host=$('#hinge'),nav=document.createElement('nav');nav.className='topic-nav';nav.setAttribute('aria-label','Hinge topic pages');nav.innerHTML=Object.entries(topicNames).map(([k,v])=>`<a href="#hinge/${k}" data-topic="${k}">${v}</a>`).join('');host.querySelector('.viewer-head').after(nav);
 const content=document.createElement('div');content.innerHTML=`
 <section id="topic-site" class="topic-page"><div class="topic-opening"><p class="tag">Hinge research site</p><h2>Site overview</h2><p>Explore the investigation locations and QGIS zones, then follow the topic pages for geology, composition, index properties and engineering behaviour.</p></div><section class="panel denmark-panel"><div><h3>Hinge in Denmark</h3><p>Central Jutland, Denmark.</p><p id="site-coordinates" class="meta"></p><p class="meta">Coastline: Natural Earth, public domain. Site position transformed from the centre of the QGIS site outline.</p></div><svg id="denmark-map" viewBox="0 0 500 430" role="img" aria-label="Map of Denmark with Hinge test site marked"></svg></section><div id="overview-map-slot"></div><div id="film-slot"></div></section>
 <section id="topic-geology" class="topic-page" hidden><div class="topic-opening"><p class="tag">Regional setting and site interpretation</p><h2>Engineering Geology</h2><p>The basal Eocene unit is grouped as <strong>Eocene / Søvind Marl</strong>, overlain by Clay till / Fill in the simplified site interpretation.</p></div><div class="geology-figures"><figure class="panel succession"><h3>Eocene succession</h3><img src="assets/eocene-succession.png" alt="Eocene succession in the Danish Basin, with Søvind Marl Formation shaded grey"><figcaption>Simonsen (2018). Eocene succession in the Danish Basin, redrawn after King et al. (2016). Søvind Marl Formation is marked grey. Figure supplied by the site owner.</figcaption></figure><figure class="panel"><h3>Geomorphology</h3><svg class="geomorph-map" viewBox="0 0 625 411" role="img" aria-label="GEUS Geoatlas geomorphology map with Hinge test site marked"><image href="assets/geomorphology-geus.png" width="625" height="411"/><circle cx="425" cy="226" r="11" fill="none" stroke="#c51e2d" stroke-width="2" data-site-marker="Hinge"/><path d="M433 218L457 190H512" fill="none" stroke="#c51e2d" stroke-width="1.5"/><text x="459" y="184" fill="#8c1420" stroke="white" stroke-width="3" paint-order="stroke" font-family="Arial,sans-serif" font-size="14" font-weight="700">Hinge test site</text></svg><figcaption>Geomorphology. Geoatlas © GEUS. Figure supplied by the site owner.</figcaption><p>The site is located on a <strong>transgressed marginal moraine</strong>. Clay pits lie south and west of the test site.</p><p class="meta">The site marker follows the owner’s circled position. It is an indicative regional location; the QGIS footprint is shown on Site overview.</p></figure></div><div id="geology-section-slot"></div></section>
 <section id="topic-composition" class="topic-page" hidden><div class="topic-opening"><p class="tag">Mineralogy and pore fluid</p><h2>Soil composition</h2><p>Calcite / carbonate measurements and pore-water chemistry from the site studies.</p><p class="meta">SEM, XRD and chemical composition will be added when supplied.</p></div><section class="panel" id="chemistry-panel"><h3>Pore-water chemistry</h3><p>Mark and Anders (2017), test area A1/A2. Concentrations in mg/L; no confirmed individual QGIS location or zone assignment.</p><div id="chemistry-table" class="tablewrap"></div><p class="meta">The 7 m source total is 382.58 mg/L; the displayed rounded components sum to 382.57 mg/L. Source totals are retained. The four cations do not represent a complete ionic analysis or measured salinity.</p><p class="meta">Source: Plots of results_Hinge_v2.xlsx · Soil comp · B73:H79.</p><button id="chemistry-csv" type="button">Download chemistry CSV</button></section><div id="composition-plots"></div></section>
 <section id="topic-state" class="topic-page" hidden><div class="topic-opening"><p class="tag">Natural state and classification</p><h2>State and Index properties</h2><p>Water content, Atterberg limits, unit weight and the plasticity chart, alongside the adopted pore-pressure and vertical-stress profiles.</p></div><div id="state-plots"></div></section>
 <section id="topic-engineering" class="topic-page" hidden><div class="topic-opening"><p class="tag">Field and laboratory response</p><h2>Engineering properties</h2><p>Strength, stiffness, stress history and CPT/DMT results. SCPT0 (2018) adds 2,281 raw cone readings and 38 seismic depths. Select Full site to include this unlocated sounding. Its assumed cone area ratio is 0.75, matching SCPT1/2; its coordinates remain unconfirmed.</p></div><div id="engineering-plots"></div></section>`;
 nav.after(content);$('#overview-map-slot').append(host.querySelector('.site-overview'));$('#film-slot').append(host.querySelector('.site-film'));$('#geology-section-slot').append($('#section-workspace'));
 const terrain=document.createElement('label');terrain.className='button';terrain.innerHTML='<input id="terrain-contours" type="checkbox" checked> Terrain contours · 0.5 m';host.querySelector('.map-tools').append(terrain);$('#terrain-contours').onchange=renderMap;
 host.querySelector('.site-overview > h2').textContent='Zones and investigation locations';host.querySelector('.site-overview > .meta').textContent='Zone A is west of the QGIS divider; Zone B is east. Clicking a location changes the shared selection used on all plotting pages.';
 const note=document.createElement('p');note.className='meta';note.textContent='Terrain contours: Datafordeleren DHM, 0.5 m interval, from the QGIS WMS layer. Saved snapshot retrieved 4 December 2026; the elevation datum is not established by this WMS image. Cross sections use the overview’s DVR90 levels.';host.querySelector('.map-panel').after(note);
 renderChemistryTable();initMineralogy();topicReady=true;drawDenmark();
}
function showTopicPage(){
 if(!topicReady)return;
 let key=location.hash.split('/')[1]||'site';if(!topicNames[key])key='site';
 if(['composition','state','engineering'].includes(activeTopic))topicLastMode[activeTopic]=mode;
 activeTopic=key;for(let[k]of Object.entries(topicNames))$('#topic-'+k).hidden=k!==key;
 for(let a of document.querySelectorAll('[data-topic]')){a.setAttribute('aria-current',a.dataset.topic===key?'page':'false');}
 if(['composition','state','engineering'].includes(key)){
  $('#'+key+'-plots').append($('#plot-workspace'));let allowed=topicModes(key),select=$('#profile-mode');select.replaceChildren(...allowed.map(k=>new Option(profiles[k].label,k)));switchTopicMode(allowed.includes(topicLastMode[key])?topicLastMode[key]:allowed[0]);
 }
 document.title='Hinge · '+topicNames[key]+' | GeoData';
 const sub=location.hash.split('/')[2];if(key==='composition'&&['chemistry-panel','sem-panel','xrd-panel','mineral-interpretation','composition-plots'].includes(sub))requestAnimationFrame(()=>$('#'+sub).scrollIntoView({block:'start'}));
}
function drawDenmark(){
 let svg=$('#denmark-map');svg.append(el('rect',{width:500,height:430,fill:'#e5f1f5'}));
 const X=lon=>30+(lon-7.9)/7.8*440,Y=lat=>400-(lat-54.4)/3.6*370;
 for(let f of D.page_data.denmark.features){let polygons=f.geometry.type==='MultiPolygon'?f.geometry.coordinates:[f.geometry.coordinates];for(let poly of polygons){let d=poly.map(ring=>ring.map(([lon,lat],i)=>(i?'L':'M')+X(lon).toFixed(2)+','+Y(lat).toFixed(2)).join('')+'Z').join('');svg.append(el('path',{d,fill:'#c8d4c3',stroke:'#607b71','stroke-width':.8}));}}
 // Coordinates are generated from the site polygon, not an approximate hand-placed marker.
 let [lon,lat]=D.page_data.site_lon_lat,x=X(lon),y=Y(lat);svg.append(el('circle',{cx:x,cy:y,r:7,fill:'#b32b37',stroke:'white','stroke-width':2}),el('line',{x1:x+8,y1:y,x2:x+45,y2:y-20,stroke:'#b32b37','stroke-width':1.5}),el('text',{x:x+50,y:y-21,'font-size':18,'font-weight':700},'Hinge'));
 $('#site-coordinates').textContent=`${lat.toFixed(5)}° N, ${lon.toFixed(5)}° E (WGS84)`;
}
function topicCollectRows(){
 let result=[],emit=(p,m,r,v,k,d=false,extra={})=>result.push({...rawRecord(p,m,r,v,k,d),...extra});
 if(mode==='stress_model'){
  const end=finite($('#plot-depth-max').value)?+$('#plot-depth-max').value:16;
  if(!chosen().length)return result;let p={name:'Adopted site stress model',zone:null};
  for(let i=0;i<=Math.ceil(end*10);i++){let z=i/10,sv=19*Math.min(z,3.2)+16.6*Math.max(z-3.2,0),u=9.81*Math.max(z-.8,0),r={depth_m:z,sigma_v_kPa:sv,u0_kPa:u,sigma_eff_kPa:sv-u,source:'Adopted site stress model',source_sheet:'Assumptions',source_row:i+1};for(let[m,k]of [['model_u','u0_kPa'],['model_total','sigma_v_kPa'],['model_eff','sigma_eff_kPa']])emit(p,m,r,r[k],k,true);}
 }else for(let p of chosen()){
  if(mode==='chemistry')for(let r of p.rows.chemistry||[])for(let ion of ['Mg','Na','K','Ca'])emit(p,'chem_'+ion,r,r[ion+'_mg_L'],ion+'_mg_L');
  if(mode==='casagrande')for(let r of [...(p.rows.classification||[]),...(p.rows.lab_properties||[])])if(finite(r.wl_percent)&&finite(r.wp_percent)){let pi=r.wl_percent-r.wp_percent;if(pi>=0)emit(p,'plasticity',r,r.wl_percent,'wl_percent',true,{ordinate:pi});}
  if(mode==='cpt_chart')for(let r of p.rows.cpt||[])if(finite(r.Qt_CPT)&&r.Qt_CPT>0&&finite(r.Fr_CPT)&&r.Fr_CPT>0&&r.geological_layer)emit(p,'cpt',r,r.Fr_CPT,'Fr_CPT',true,{ordinate:r.Qt_CPT,layer:r.geological_layer});
 }
 return result;
}
function drawTopicScatter(svg,rows){
 if(mode==='cpt_chart')return drawCPTChart(svg,rows);
 svg.setAttribute('viewBox','0 0 760 690');svg.style.minWidth='';
 let xmax=Math.ceil(Math.max(100,...rows.map(r=>r.value))/50)*50,ymax=Math.ceil(Math.max(80,...rows.map(r=>r.ordinate),.9*(xmax-8))/20)*20;
 const X=x=>85+x/xmax*625,Y=y=>610-y/ymax*545;
 for(let t of axisTicks(0,xmax,true))svg.append(el('line',{x1:X(t.value),x2:X(t.value),y1:65,y2:610,stroke:'#e2e8ec'}),el('text',{x:X(t.value),y:637,'text-anchor':'middle','font-size':16},t.label));
 for(let t of axisTicks(0,ymax,true))svg.append(el('line',{x1:85,x2:710,y1:Y(t.value),y2:Y(t.value),stroke:'#e2e8ec'}),el('text',{x:72,y:Y(t.value)+5,'text-anchor':'end','font-size':16},t.label));
 for(let[ratio,start,label,dash]of [[.73,20,'A-line',''],[.9,8,'U-line','6 4']]){svg.append(el('line',{x1:X(start),x2:X(xmax),y1:Y(0),y2:Y(ratio*(xmax-start)),stroke:'#667e88','stroke-width':1.4,'stroke-dasharray':dash}));let at=xmax*.75;svg.append(el('text',{x:X(at),y:Y(ratio*(at-start))-8,'font-size':14},label));}
 svg.append(el('line',{x1:X(50),x2:X(50),y1:65,y2:610,stroke:'#9baab3','stroke-dasharray':'4 4'}),el('text',{x:395,y:673,'text-anchor':'middle','font-size':17},'Liquid limit wL (%)'),el('text',{x:23,y:335,transform:'rotate(-90 23 335)','text-anchor':'middle','font-size':17},'Plasticity index IP (%)'));
 for(let r of rows){let n=markerSymbol('circle',X(r.value),Y(r.ordinate),5.5,'white',locationColor(r.location));n.setAttribute('data-location',r.location);n.append(el('title',{},`${r.location} · ${r.depth_m} m · wL=${r.value}%, IP=${r.ordinate}%\n${r.record.source}:${r.record.source_row}`));svg.append(n);}return rows.length;
}
function drawCPTChart(svg,rows){
 svg.setAttribute('viewBox','0 0 1040 790');svg.style.minWidth='900px';
 const layers=['Clay till / Fill','Eocene / Søvind Marl'];let displayed=0;
 layers.forEach((layer,i)=>{
  let x=75+i*500,y=85,w=360,h=450;svg.append(el('text',{x:x+w/2,y:35,'text-anchor':'middle','font-size':21,'font-weight':600},layer));
  // Crop only the source chart frame, retaining the original nine-zone boundaries.
  let image=el('svg',{x,y,width:w,height:h,viewBox:D.page_data.chart_image.frame.join(' '),preserveAspectRatio:'none'});image.append(el('image',{href:D.page_data.chart_data_uri,width:D.page_data.chart_image.width,height:D.page_data.chart_image.height}));svg.append(image);
  const X=f=>x+(Math.log10(f)+1)/2*w,Y=q=>y+h-Math.log10(q)/3*h;
  for(let f of [.1,1,10])svg.append(el('text',{x:X(f),y:y+h+28,'text-anchor':'middle','font-size':16},String(f)));
  for(let q of [1,10,100,1000])svg.append(el('text',{x:x-10,y:Y(q)+5,'text-anchor':'end','font-size':16},String(q)));
  let relevant=rows.filter(r=>r.layer===layer),visible=relevant.filter(r=>r.value>=.1&&r.value<=10&&r.ordinate>=1&&r.ordinate<=1000);displayed+=visible.length;
  let group=el('g',{'data-geological-layer':layer});for(let r of visible){let n=el('circle',{cx:X(r.value),cy:Y(r.ordinate),r:1.9,fill:locationColor(r.location),'fill-opacity':.38,'data-location':r.location});n.append(el('title',{},`${r.location} · ${r.depth_m} m · Fr=${r.value.toPrecision(4)}%, Qt=${r.ordinate.toPrecision(4)}\n${r.record.geological_boundary_basis}`));group.append(n);}svg.append(group);
  svg.append(el('text',{x:x+w/2,y:y+h+60,'text-anchor':'middle','font-size':17},'Fr (%)'),el('text',{x:x-45,y:y+h/2,transform:`rotate(-90 ${x-45} ${y+h/2})`,'text-anchor':'middle','font-size':17},'Qt (–)'),el('text',{x:x+w/2,y:635,'text-anchor':'middle','font-size':14},`${visible.length} plotted / ${relevant.length} valid readings`));
 });
 const zones=['1 Sensitive, fine grained','2 Organic soils–peats','3 Clays–silty clay to clay','4 Silt mixtures','5 Sand mixtures','6 Sands','7 Gravelly sand to sand','8 Very stiff sand to clayey sand','9 Very stiff fine grained'];zones.forEach((s,i)=>svg.append(el('text',{x:55+(i%3)*335,y:690+Math.floor(i/3)*26,'font-size':13},s)));
 svg.append(el('text',{x:55,y:780,'font-size':13},'Craig’s Soil Mechanics, 9th ed., Fig. 6.9 (after Robertson, 1990). Qt uses n=1; depth profiles remain linear.'));return displayed;
}

function renderChemistryTable(){
 const rows=allLocations.flatMap(p=>p.rows.chemistry||[]),keys=['sample','depth_m','Mg_mg_L','Na_mg_L','K_mg_L','Ca_mg_L','sum_mg_L'],headings=['Sample','Depth (m)','Mg (mg/L)','Na (mg/L)','K (mg/L)','Ca (mg/L)','Reported sum (mg/L)'];
 $('#chemistry-table').innerHTML='<table><thead><tr>'+headings.map(t=>'<th>'+esc(t)+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+keys.map(k=>'<td>'+esc(k.endsWith('_mg_L')?Number(r[k]).toFixed(2):r[k])+'</td>').join('')+'</tr>').join('')+'</tbody></table>';
 $('#chemistry-csv').onclick=()=>{const fields=[...keys,'source','source_sheet','source_row','sum_components_mg_L','sum_note'];const csv=[fields.join(','),...rows.map(r=>fields.map(k=>'"'+String(r[k]??'').replaceAll('"','""')+'"').join(','))].join('\r\n');download('Hinge_pore_water_chemistry.csv',csv,'text/csv');};
}
