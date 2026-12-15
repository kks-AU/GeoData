/* Native MathML presentation only; data reduction remains in the existing importer. */
const EQ=(()=>{
 const x=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const r=(...a)=>'<mrow>'+a.join('')+'</mrow>',n=s=>'<mn>'+x(s)+'</mn>',o=s=>'<mo>'+x(s)+'</mo>',t=s=>'<mtext>'+x(s)+'</mtext>',id=s=>'<mi>'+x(s)+'</mi>',roman=s=>'<mi mathvariant="normal">'+x(s)+'</mi>';
 const v=(s,sub='',prime=false)=>sub?(prime?'<msubsup>'+id(s)+(sub==='j'||sub==='k'?id(sub):t(sub))+o('′')+'</msubsup>':'<msub>'+id(s)+(sub==='j'||sub==='k'?id(sub):t(sub))+'</msub>'):(prime?'<msup>'+id(s)+o('′')+'</msup>':id(s));
 const f=(a,b)=>'<mfrac>'+r(a)+r(b)+'</mfrac>',p=(a,b)=>'<msup>'+r(a)+r(b)+'</msup>',br=a=>r(o('('),a,o(')')),sq=a=>r(o('['),a,o(']')),fn=(name,...a)=>r('<mspace width="0.12em"/>',roman(name),o('⁡'),br(a.join(o(',')))),log=a=>r('<mspace width="0.12em"/>','<msub>'+roman('log')+n(10)+'</msub>',o('⁡'),br(a)),eq=(a,b)=>r(a,o('='),b),sqrt=a=>'<msqrt>'+r(a)+'</msqrt>';
 return {x,r,n,o,t,id,roman,v,f,p,br,sq,fn,log,eq,sqrt};
})();
function equationCatalogue(){
 const {r,n,o,t,id,roman:R,v,f,p,br,sq,fn,log,eq,sqrt}=EQ,sv=v('σ','v0'),se=v('σ','v0',true),qt=v('q','t'),qc=v('q','c'),fs=v('f','s'),u0=v('u','0'),u2=v('u','2'),pa=v('p','a'),kd=v('K','D'),oc=R('OCR'),k0=v('K','0'),phi=v('φ','',true),gam=v('γ'),rho=v('ρ'),vs=v('V','s'),z=v('z'),plus=o('+'),minus=o('−'),times=o('×'),net=r(qt,minus,sv),qtn=v('Q','tn'),fr=v('F','r'),ic=v('I','c'),rf=v('R','f'),sprime=v('s','',true),svf=v('σ','v',true),shf=v('σ','h',true),pp=v('p','',true),J=a=>r(id('J'),br(a)),I=a=>r(id('I'),br(a)),x=id('x');
 const C={
  triaxial_ratio_failure:eq(v('j','f'),r('<munder>'+R('argmax')+r(v('j'),o('∈'),id('B'),o(','),v('p','j',true),o('>'),n(0))+'</munder>',o('|'),f(v('q','j'),v('p','j',true)),o('|'))),
  strength_line:eq(v('R'),r(id('m'),sprime,plus,id('b'))),
  strength_phi:eq(phi,fn('arcsin',id('m'))),
  strength_cohesion:eq(v('c','',true),f(id('b'),fn('cos',phi))),
  strength_direct:eq(v('τ'),r(v('c','',true),plus,v('σ','n',true),fn('tan',phi))),
  strength_sigma:eq(v('σ','n',true),r(sprime,minus,v('R'),fn('sin',v('φ','ref',true)))),
  strength_tau:eq(v('τ'),r(v('R'),fn('cos',v('φ','ref',true)))),
  strength_pq_c:eq(v('q'),f(r(n(6),pp,fn('sin',phi),plus,n(6),v('c','',true),fn('cos',phi)),r(n(3),minus,fn('sin',phi)))),
  strength_pq_e:eq(v('q'),r(minus,f(r(n(6),pp,fn('sin',phi),plus,n(6),v('c','',true),fn('cos',phi)),r(n(3),plus,fn('sin',phi))))),
  oedometer_void_ratio:eq(v('e'),r(v('e','0'),minus,br(r(n(1),plus,v('e','0'))),f(v('ε','100'),n(100)))),
  response_pressure:eq(r(o('Δ'),v('u')),r(v('u'),minus,v('u','start'))),
  response_strain:eq(v('ε','a'),r(n(100),f(r(v('H','start'),minus,v('H')),v('H','start')))),
  stress_total:eq(sv,r(n(19),fn('min',z,n('3.2')),plus,n('16.6'),fn('max',r(z,minus,n('3.2')),n(0)))),
  stress_water:eq(u0,r(n('9.81'),fn('max',r(z,minus,n('0.8')),n(0)))),
  stress_effective:eq(se,r(sv,minus,u0)),
  corrected_cone:eq(qt,r(qc,plus,br(r(n(1),minus,v('a'))),u2)),
  normalized_qt:eq(v('Q','t'),f(net,se)),
  normalized_qtn:eq(qtn,r(f(net,pa),p(br(f(pa,se)),id('n')))),
  normalized_fr:eq(fr,r(n(100),f(fs,net))),
  pore_ratio:eq(v('B','q'),f(r(u2,minus,u0),net)),
  soil_index:eq(ic,sqrt(r(p(br(r(n('3.47'),minus,log(qtn))),n(2)),plus,p(br(r(log(fr),plus,n('1.22'))),n(2))))),
  stress_exponent:eq(id('n'),fn('min',n(1),r(n('0.381'),ic,plus,n('0.05'),f(se,pa),minus,n('0.15')))),
  atmospheric_pressure:eq(pa,r(n(100),'<mspace width="0.2em"/>',t('kPa'))),
  cpt_ocr:eq(oc,r(n('0.25'),p(v('Q','t'),n('1.25')))),
  cpt_k0:eq(k0,r(br(r(n(1),minus,R('sin'),'<mspace width="0.12em"/>',phi)),p(oc,r(R('sin'),'<mspace width="0.12em"/>',phi)))),
  dmt_p0:eq(v('p','0'),r(n(100),sq(r(n('1.05'),br(r(v('A'),plus,r(o('Δ'),v('A')))),minus,n('0.05'),br(r(v('B'),minus,r(o('Δ'),v('B')))))))),
  dmt_p1:eq(v('p','1'),r(n(100),br(r(v('B'),minus,r(o('Δ'),v('B')))))),
  dmt_kd:eq(kd,f(r(v('p','0'),minus,u0),se)),
  dmt_id:eq(v('I','D'),f(r(v('p','1'),minus,v('p','0')),r(v('p','0'),minus,u0))),
  dmt_ed:eq(v('E','D'),f(r(n('34.7'),br(r(v('p','1'),minus,v('p','0')))),n(1000))),
  dmt_ocr:eq(oc,p(br(r(n('0.5'),kd)),n('1.56'))),
  dmt_k0:eq(k0,r(p(br(f(kd,n('1.5'))),n('0.47')),minus,n('0.6'))),
  dmt_strength:eq(v('s','u'),r(n('0.22'),se,p(br(r(n('0.5'),kd)),n('1.25')))),
  vane_sensitivity:eq(v('S','t'),f(v('c','fv'),v('c','fvr'))),
  cpt_strength:eq(v('s','u'),f(net,v('N','kt'))),
  nkt:eq(v('N','kt'),n(D.analysis.Nkt.toFixed(6))),
  swell_k0:eq(k0,r(f(n(1),n(2)),br(r(f(r(n(3),v('p','sw',true)),se),minus,n(1))))),
  oedometer_ocr:eq(oc,f(v('σ','y',true),se)),
  cpt_weight:eq(gam,r(n('9.81'),sq(r(n('0.27'),log(rf),plus,n('0.36'),log(f(qt,pa)),plus,n('1.236'))))),
  unnormalized_rf:eq(rf,r(n(100),f(fs,r(n(1000),qt)))),
  seismic_weight:eq(gam,r(n('8.32'),log(vs),minus,n('1.61'),log(z))),
  density:eq(rho,f(r(n(1000),gam),n('9.81'))),
  ags_weight:eq(gam,r(n('9.81'),rho)),
  small_strain:eq(v('G','0'),f(r(gam,p(vs,n(2))),r(n('9.81'),times,n(1000)))),
  mean_stress:eq(pp,f(r(svf,plus,n(2),shf),n(3))),
  deviator_stress:eq(v('q'),r(svf,minus,shf)),
  mean_plane_stress:eq(sprime,f(r(svf,plus,shf),n(2))),
  shear_stress:eq(v('t'),f(r(svf,minus,shf),n(2))),
  mohr_radius:eq(v('R'),f(r(o('|'),svf,minus,shf,o('|')),n(2))),
  mohr_circle:eq(r(p(br(r(v('σ','n',true),minus,sprime)),n(2)),plus,p(v('τ'),n(2))),p(v('R'),n(2))),
  plasticity:eq(v('I','P'),r(v('w','L'),minus,v('w','P'))),
  a_line:eq(v('I','P'),r(n('0.73'),br(r(v('w','L'),minus,n(20))))),
  u_line:eq(v('I','P'),r(n('0.90'),br(r(v('w','L'),minus,n(8))))),
  xrd_raw:eq(J(x),I(x)),
  xrd_background:eq(J(x),fn('max',r(I(x),minus,v('I','bg'),br(x)),n(0))),
  xrd_relative:eq(r(v('I','rel'),br(x)),r(n(100),f(J(x),r('<munder>'+R('max')+r(v('t'),o('∈'),o('['),v('x','min'),o(','),v('x','max'),o(']'))+'</munder>',J(id('t')))))),
  xrd_angle:eq(x,r(n(2),v('θ'))),
  mineral_scale:eq(v('s'),f(v('A','Ill, EG'),v('A','Ill, 550'))),
  mineral_kaolinite:eq(v('A','Kao'),fn('max',r(v('A','7 Å, EG'),minus,v('s'),v('A','7 Å, 550')),n(0))),
  mineral_chlorite:eq(v('A','Chl'),r(v('s'),v('A','4.75 Å, 550'))),
  mineral_fraction:eq(v('f','j'),r(n(100),f(r(v('w','j'),v('A','j')),r('<munderover>'+o('∑')+r(v('k'),o('='),n(1))+n(4)+'</munderover>',v('w','k'),v('A','k'))))),
  mineral_weights:eq(br(r(v('w','Sme'),o(','),v('w','Ill'),o(','),v('w','Kao'),o(','),v('w','Chl'))),br(r(n(1),o(','),n(4),o(','),n(2),o(','),n(2)))),
  bj_total:eq(v('T'),r(v('A','17'),plus,n(2.5),v('A','10'),plus,n(0.9),v('A','7'))),
  bj_split:eq(v('C'),r(v('I'),f(v('A','4.7'),r(n(2),v('A','5'),plus,v('A','4.7'))))),
  mineral_unweighted:eq(v('w','j'),n(1))
 };
 return C;
}
function equationMath(body,display=false){return '<math xmlns="http://www.w3.org/1998/Math/MathML"'+(display?' display="block"':'')+'>'+body+'</math>';}
function equationRows(keys){const C=equationCatalogue();return keys.map(key=>{if(!C[key])throw new Error('Unknown presentation equation: '+key);return '<div class="equation-row" data-equation="'+key+'"><div class="equation-body">'+equationMath(C[key],true)+'</div><span class="equation-number" aria-hidden="true"></span></div>';}).join('');}
function numberEquations(host){host.querySelectorAll('.equation-number').forEach((n,i)=>n.textContent='('+(i+1)+')');}
function equationProse(value,extra={}){
 const {v,roman}=EQ,vars={"c′":v('c','',true),R:v('R'),'R²':EQ.p(v('R'),EQ.n(2)),'ε100':v('ε','100'),e0:v('e','0'),e:v('e'),cv:v('c','v'),k:v('k'),'εa':v('ε','a'),'Δu':EQ.r(EQ.o('Δ'),v('u')),'σv0':v('σ','v0'),'σ′v0':v('σ','v0',true),'σ′v':v('σ','v',true),'σ′h':v('σ','h',true),'p′swelling':v('p','sw',true),'φ′':v('φ','',true),'u₀':v('u','0'),u0:v('u','0'),u2:v('u','2'),qt:v('q','t'),qc:v('q','c'),fs:v('f','s'),p0:v('p','0'),p1:v('p','1'),'ΔA':EQ.r(EQ.o('Δ'),v('A')),'ΔB':EQ.r(EQ.o('Δ'),v('B')),Qtn:v('Q','tn'),Qt:v('Q','t'),Fr:v('F','r'),Rf:v('R','f'),Bq:v('B','q'),Ic:v('I','c'),SBTn:v('SBT','n'),KD:v('K','D'),ED:v('E','D'),ID:v('I','D'),K0:v('K','0'),G0:v('G','0'),Vs:v('V','s'),su:v('s','u'),cfv:v('c','fv'),cfvr:v('c','fvr'),crv:v('c','fvr'),St:v('S','t'),wL:v('w','L'),wP:v('w','P'),IP:v('I','P'),Nkt:v('N','kt'),pa:v('p','a'),Zm:v('Z','m'),OCR:roman('OCR'),'σ′y':v('σ','y',true),'σ′n':v('σ','n',true),'p′':v('p','',true),'s′':v('s','',true),τ:v('τ'),γ:v('γ'),ρ:v('ρ'),z:v('z'),n:v('n'),q:v('q'),t:v('t'),s:v('s'),f:v('f'),x:v('x'),...extra};
 let pattern=new RegExp('(?<![\\p{L}\\p{N}_])('+Object.keys(vars).sort((a,b)=>b.length-a.length).join('|')+')(?![\\p{L}\\p{N}_])','gu');
 return EQ.x(value??'').replace(pattern,s=>equationMath(vars[s]));
}
function methodsIntro(which){let notes={
 unit_weight:'Measured classification/specimen unit weights and independent CPT/Vs correlations. AGS bulk density in Mg/m³ is converted to unit weight using the equation below.',
 density:'Measured and correlated values converted from unit weight. Correlations do not replace the adopted geostatic assumptions.',
 K0:'CPT K0 assumes provisional φ′ = 25°, with clay screening. DMT uses the earlier MATLAB interpretation; neither is a direct K0 measurement. Swell-test values use the overview’s interpretation, shown below. Four 1D and eight triaxial swell values are plotted; three range/upper-limit entries remain qualified in the original records.',
 stress_model:'Adopted site model, not measured pore pressure: groundwater is 0.8 m below local terrain. Depth is below local terrain. The same assumptions apply across zones; these curves do not vary with location selection.',
 casagrande:'Paired wL and wP from the same classification/property record; no pairing across depths, files or rows. The A-line and U-line are shown using the equations below. Original reported plasticity indices are retained in the source records.',
 cpt_chart:profiles.cpt_chart.note.replace(/^Qt=.*?\. The supplied/,'The supplied')
 };return notes[which]??profiles[which].note??'Source values retain their original units and source-row references.';}
function stressEquationsHTML(){return '<p>'+equationProse('Adopted stress model: unit weights 19 kN/m³ above 3.2 m and 16.6 kN/m³ below; groundwater at 0.8 m. Depth z is in metres; stresses are in kPa. These are assumptions, not measured terrain or pore-pressure profiles. qt and u2 are converted from MPa to kPa for stress calculations.')+'</p>'+equationRows(['stress_total','stress_water','stress_effective']);}
function methodEquationsHTML(which,methods){
 const para=s=>'<p>'+equationProse(s)+'</p>';let content=para(methodsIntro(which)),used=new Set();
 const block=(name,description,keys=[])=>{content+='<h4>'+EQ.x(name)+'</h4>'+para(description)+equationRows(keys.filter(k=>{if(used.has(k))return false;used.add(k);return true;}));};
 const model=()=>{if(used.has('stress_total'))return;content+='<h4>Stress assumptions</h4>'+stressEquationsHTML();['stress_total','stress_water','stress_effective'].forEach(k=>used.add(k));};
 const dmt=()=>block('DMT pressure reduction and indices','Marchetti reduction: A, B, ΔA and ΔB are in bar; p0 and p1 are in kPa. Gauge zero Zm = 0. DMT1/1a use initial corrections; final corrections marked overinflated are not averaged. Correlations require positive KD and effective stress, 0 ≤ ID < 1.2; B > 20 or rupture readings are excluded.',['dmt_p0','dmt_p1','dmt_kd','dmt_id']);
 if(which==='tau_sigma')block('Mohr circles and direct shear measurements','Effective stresses are in kPa. s′ is the Mohr-circle centre and R its radius; the upper semicircle has τ ≥ 0. Failure-plane points use the separately fitted friction angle for each triaxial specimen group (equations below). DSS uses overview AP (effective normal stress) and AO (shear stress) at 15% shear strain. Ring shear uses AS/AT, AU/AV and AW/AX as residual normal/shear stress pairs. Remoulded and reconstituted states remain separate. DSS source cautions about unusual results and very small water-content samples are retained.',['mean_plane_stress','mohr_radius','mohr_circle']);
 else if(profiles[which].stress)block('Effective stress definitions','All stresses are in kPa, selected from the numerical initial loading record with maximum |q/p′|. Original reported states are preserved separately. Signs are retained; axial extension can have negative q and t. Specimen states and imposed laboratory histories must be distinguished. Test numbers link to the specimen table, which gives wL (%) and calcite (%); no values are inferred from neighbouring samples.',['mean_stress','deviator_stress','mean_plane_stress','shear_stress']);
 if(['unit_weight','density'].includes(which)){
  if(methods.has('cpt_weight'))block('CPT-derived unit weight and bulk density','Robertson/Cabal correlation used in the MATLAB workflow. In these equations, γ is in kN/m³, qt and pa are in MPa (pa = 0.1 MPa), and fs is in kPa; Rf is expressed in percent. The factor 1000 reconciles the resistance units. Positive qt, fs, net resistance and effective stress, and depth ≥ 0.2 m, are required. This is an empirical estimate, not a measured density.',['cpt_weight','unnormalized_rf','density']);
  if(methods.has('seismic_weight'))block('Seismic estimate','γ is in kN/m³, Vs in m/s and depth z in m, both positive. The density conversion gives kg/m³. This independent correlation does not change the adopted geostatic stresses.',['seismic_weight','density']);
  if(methods.has('classification_weight')||methods.has('specimen_weight'))block('Classification and specimen measurements','For the AGS conversion, ρ is in Mg/m³ and γ is in kN/m³. The displayed bulk-density conversion gives ρ in kg/m³. Intact laboratory specimens and the supplementary property compilation may overlap; identical values are collapsed for drawing.',['ags_weight','density']);
 }
 if(['K0','OCR'].includes(which)){
  model();if(methods.has('cpt'))block('CPT stress-history correlations','Qt is dimensionless, with resistance and stresses in consistent kPa units. K0 uses provisional φ′ = 25°. Only positive valid stress/resistance values, depth ≥ 3.2 m and Ic ≥ 2.6 are included. The 3.2 m correlation screen is not the reviewed geological boundary at each location.',['normalized_qt','cpt_ocr','cpt_k0']);
  if(methods.has('dmt')){dmt();block('DMT stress-history correlations','KD and OCR are dimensionless. The clay-correlation qualification above is retained.',['dmt_ocr','dmt_k0']);}
  if(which==='K0'&&(methods.has('swell_1d')||methods.has('swell_triax')))block('Swell-test interpretation','p′swelling is the swelling mean effective stress; σ′v0 is the overview’s effective vertical stress in column O. Plot values are the workbook formula results. 1D swell: BF33–BF36 (four values); triaxial swelling stages: AN50–AN57 (eight values), on “Lab test data”. Range/upper-limit entries BF47–BF49 are not plotted as exact values. These are interpretations, not direct in-situ horizontal stress measurements.',['swell_k0']);
  if(which==='OCR'&&methods.has('oedometer'))block('Oedometer interpretation','σ′y denotes the recorded yield stress; σ′v0 is the adopted effective vertical stress at sample depth. Only intact laboratory results are used. Imposed triaxial consolidation pressure is not substituted for natural yield stress.',['oedometer_ocr']);
 }
 if(which==='sensitivity')block('Field-vane sensitivity','St is dimensionless. cfv is peak vane strength and cfvr is residual/remoulded vane strength, both in kPa from the same source row. Source: A070212_Vingeforsøg.xlsx, sheet Vingeforsøg; peak strength in column H, residual strength (source Crv) in K, and reported sensitivity in L. The plot recalculates the ratio from H and K; the source-reported sensitivity remains in the selected-record table and CSV. Small differences from reported sensitivity can reflect rounding. Missing, zero, negative or qualified strengths are excluded rather than plotted as exact ratios. No vane correction is applied.',['vane_sensitivity']);
 if(which==='strength'){
  if(methods.has('cpt_strength')){block('CPT strength',`Nkt is fitted to ${D.analysis.calibration_pairs} local vane pairs. Net resistance and stresses are in kPa; su is in kPa. Positive net resistance and depth ≥ 3.2 m are required. ${D.analysis.CPT_note}`,['cpt_strength','nkt']);model();}
  if(methods.has('dmt_strength')){dmt();block('DMT strength','su and σ′v0 are in kPa; KD is dimensionless.',['dmt_strength']);}
  if([...methods].some(m=>m.startsWith('lab')))block('Laboratory strengths',D.analysis.lab_note+' Reported strength values are retained; DSS uses reported shear strength. Test type, sample state and imposed pressures remain in the records.');
  if(methods.has('vane'))block('Field vane','Reported intact field-vane cfv is plotted without an additional vane correction. Field and laboratory strengths have different drainage, loading and sampling histories.');
 }
 if(['Bq','cpt_normalized'].includes(which))block('Pore-pressure ratio','Resistance and stresses use consistent kPa units. Positive net resistance and depth ≥ 0.2 m are required.',['pore_ratio']);
 if(['Ic','cpt_normalized'].includes(which))block('Normalized soil behaviour index','All resistance and stress terms use kPa; Fr is expressed in percent. Fr is the normalized friction ratio, not the unnormalized Rf. The MATLAB workflow iterates n 30 times, starting at n = 1. Valid positive stress/resistance/friction and depth ≥ 0.2 m are required. SBT is a soil behaviour classification, not a geological formation identification.',['atmospheric_pressure','normalized_qtn','normalized_fr','soil_index','stress_exponent']);
 if(['Bq','Ic','cpt_normalized','stress_model','cpt_chart'].includes(which))model();
 if(which==='G0')block('Small-strain shear modulus','G0 is in MPa, γ in kN/m³ and Vs in m/s. The imported seismic reduction uses its recorded unit weight; interval midpoint depths are retained.',['small_strain']);
 if(which.startsWith('dmt_')){dmt();block('Dilatometer modulus','p0 and p1 are in kPa; ED is in MPa. Intermediate indices are shown without the clay-correlation ID < 1.2 screen. ED is a dilatometer modulus, not directly Young’s modulus.',['dmt_ed']);}
 if(which==='cpt_measured')block('Corrected cone resistance','qc, u2 and qt use the same pressure unit. a is the cone net area ratio. SCPT0 uses owner-adopted a = 0.75; other soundings retain source-corrected qt values.',['corrected_cone']);
 if(which==='cpt_chart')block('CPT chart coordinates','Qt uses the stress exponent n = 1; Fr is in percent. Resistance and stress terms use consistent kPa units. The original classification chart remains logarithmic; depth panels remain linear.',['normalized_qt','normalized_fr']);
 if(which==='casagrande')block('Plasticity index and reference lines','Water contents, limits and plasticity index are in percent. A-line and U-line retain their original chart definitions.',['plasticity','a_line','u_line']);
 return content;
}
function xrdNormalizationHTML(options){return equationRows([options.background?'xrd_background':'xrd_raw','xrd_relative','xrd_angle'])+'<p class="meta">'+equationProse('I is measured intensity; J is the intensity used for normalization. ',{I:EQ.v('I'),J:EQ.v('J')})+(options.background?'The source fitted background is subtracted; negative residuals are clipped to zero. ':'No background subtraction is applied. ')+`Each scan with a positive displayed-range maximum is normalized independently within ${options.from}–${options.to}°. Invalid or zero-maximum scans have no plotted relative intensities. Conditions share the same 0–100% intensity axis; no vertical offset or smoothing is applied.</p>`;}
function mineralEquationsHTML(method){
 if(method==='bjoerslev')return equationRows(['bj_total','bj_split'])+'<p>Each A is an integrated EG area at the indicated spacing in Å. Divide the three terms of T by T and multiply by 100 for smectite, illite (I) and combined kaolinite plus chlorite. Subtract chlorite (C) from the combined percentage for kaolinite. A zero split denominator leaves both unresolved.</p>';
 let keys=method==='weighted'?['mineral_scale','mineral_kaolinite','mineral_chlorite','mineral_weights','mineral_fraction']:['mineral_unweighted','mineral_fraction'];return equationRows(keys)+'<p class="meta">'+equationProse((method==='weighted'?'A denotes selected reflection area; s scales the 550°C scan to EG using the illite 001 area. If the 550°C illite area is zero, the source script uses s = 1. Smectite and illite use the EG 17 Å and 10 Å areas. ':'A denotes selected EG reflection area, without 550°C subtraction or extra weighting. ')+'f is the selected-clay percentage. Indices Sme, Ill, Kao and Chl denote smectite, illite, kaolinite and chlorite. Percentages require a positive weighted area sum. These working assignments retain the uncertainty described below.',{A:EQ.v('A')})+'</p>';}

let scientificMathFontPromise;
function scientificMathFontData(){
 if(!scientificMathFontPromise)scientificMathFontPromise=fetch('assets/fonts/STIXTwoMath-Regular.ttf').then(r=>{if(!r.ok)throw new Error('Math font could not be loaded');return r.blob();}).then(blob=>new Promise((resolve,reject)=>{let reader=new FileReader();reader.onload=()=>resolve(reader.result);reader.onerror=reject;reader.readAsDataURL(blob);}));
 return scientificMathFontPromise;
}
async function embedScientificMathFont(svg){let data=await scientificMathFontData();svg.insertBefore(el('style',{},`@font-face{font-family:'STIX Two Math';src:url('${data}') format('truetype');font-weight:400;font-style:normal}`),svg.firstChild);}
function mathItalic(value){
 const greek='αβγδεζηθικλμνξοπρςστυφχψω';return [...value].map(c=>{let k=c.codePointAt(0);if(c==='h')return 'ℎ';if(k>=65&&k<=90)return String.fromCodePoint(0x1d434+k-65);if(k>=97&&k<=122)return String.fromCodePoint(0x1d44e+k-97);if(greek.includes(c))return String.fromCodePoint(0x1d6fc+greek.indexOf(c));return c;}).join('');
}

function appendMathLabel(host,value){let span=document.createElement('span');span.innerHTML=equationProse(value);host.append(span);}

function strengthMethodsHTML(){const prose=t=>equationProse(t,{m:EQ.v('m'),b:EQ.v('b')});return '<h4>Strength fits and resolved failure-plane stresses</h4><p>'+prose('Compression-positive effective stress convention. Every triaxial failure state is selected by maximum |q/p′| on its numerical initial loading branch, using finite positive p′. Least squares fits R = |t| against s′ separately by state, loading direction and NC/OC history. The NC reconstituted fit is constrained through the origin (b = c′ = 0); intact and OC fits have a free intercept. Only one NC failure summary is available, T11 / NC-200, so its origin-constrained line uses one point and has no reported R². Each selected specimen has equal weight; distinct effective stress levels are required. The fitted slope m equals sin φ′ and the intercept b equals c′ cos φ′. The origin constraints are the site owner’s requested interpretation. R² describes the regression in its fitted coordinates; p′–q lines are transformations of the s′–R fit, not independent regressions. Lateral extension may have positive q; signed meridian branches follow the actual axial/radial stresses.')+'</p>'+equationRows(['mean_plane_stress','shear_stress','mohr_radius','strength_line','strength_phi','strength_cohesion','strength_pq_c','strength_pq_e'])+'<p>'+prose('For τ–σ′n, intact compression failure points are resolved using the friction angle fitted to the selected intact compression specimens. Other compression groups use their own fitted angle, reported in the table. Undrained extension tests are excluded from τ–σ′n, including circles, inferred failure points, fits and exports; their failure data remain available in p′–q and s′–t. These are inferred failure-plane stresses, not independently measured direct-shear values. A separate τ–σ′n regression is added to each resolved triaxial group and to DSS. The NC resolved group is constrained through the origin; other triaxial groups and DSS retain free intercepts. Remoulded and reconstituted residual ring-shear results are pooled into one fit through the origin. The resulting trendline angle may differ slightly from the resolution angle. DSS points represent 15% shear strain; ring-shear points are residual results. DSS and triaxial results are not pooled with ring shear. R² is uncentered for origin-constrained fits and centered otherwise. Mohr circles can be toggled independently of failure points and fit lines.')+'</p>'+equationRows(['strength_sigma','strength_tau','strength_direct'])+'<p>'+prose('CIUc/CIUC and CIU are equivalent in the type filter; original source wording is retained. The 3.5 m TSH.B1-C specimen (T14 / GEO7AA) is excluded from strength and numerical triaxial plots as likely clay till, following the site owner’s interpretation. Original records remain downloadable. All triaxial states, including T22–T25, use maximum |q/p′| from the numerical initial loading branch. The previous overview and Camilla Shear_2 reported states are retained separately in reported_failure_state. NC/OC for T11–T13 follows the source specimen labels. Camilla T22–T25 are OC: effective radial stress at consolidation stage ends records loading followed by unloading; the source sheets/cells and interpreted laboratory OCR are retained. Camilla T22–T25 specimen codes match overview v4 rows 15–18: sample 17A at 8.35 m in TSH.B1-B, TSH.B2-B, TSH.B2-A and TSH.B3-B respectively. Original reported failure stresses and numerical curves are retained for provenance; current failure states use the uniform ratio criterion; specimen metadata and source-cell references come from the overview. Composite reconstituted specimens remain without a single borehole/depth. Regression lines may extend beyond the observed stress range for display; their fitted ranges and source IDs are in the downloadable records.')+'</p><p><a href="https://docs.software.vt.edu/abaqusv2026/English/SIMACAETHERefMap/simathe-c-mohrcoulomb.htm" target="_blank" rel="noopener">Abaqus theory: Mohr–Coulomb model</a> — Mohr geometry and meridian transformation, converted to compression-positive stresses. <a href="https://www.rocscience.com/help/slide3/documentation/material-properties/define-materials/strength-parameters/strength-parameters-2/failure-criterion/mohr-coulomb" target="_blank" rel="noopener">Rocscience: effective Mohr–Coulomb parameters</a>.</p>';}
