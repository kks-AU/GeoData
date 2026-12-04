%% Hinge test site: field and laboratory profiles
% Run this script from any directory. Portable inputs in ./data retain source
% workbook names and row numbers; extract_data.py rebuilds them read-only.
clear; close all; clc
here=fileparts(mfilename('fullpath')); dataDir=fullfile(here,'data');
figDir=fullfile(here,'figures'); if ~isfolder(figDir), mkdir(figDir); end
L=readtable(fullfile(dataDir,'lab.csv'),'TextType','string');
V=readtable(fullfile(dataDir,'vane.csv'),'TextType','string');
W=readtable(fullfile(dataDir,'classification.csv'),'TextType','string');
C=readtable(fullfile(dataDir,'cpt.csv'),'TextType','string');
S=readtable(fullfile(dataDir,'seismic.csv'),'TextType','string');
O=readtable(fullfile(dataDir,'oedometer.csv'),'TextType','string');
H=readtable(fullfile(dataDir,'calcite.csv'),'TextType','string');
P=readtable(fullfile(dataDir,'lab_properties.csv'),'TextType','string');
SW=readtable(fullfile(dataDir,'swell_k0.csv'),'TextType','string');
% Site overview, Lab test data!O1: gamma=19 above 3.2 m, 16.6 below;
% water table 0.8 m. These are assumptions, not measured pore pressures.
zInterface=3.2; gammaUpper=19; gammaClay=16.6; waterTable=0.8;
C.sigma_v_kPa=gammaUpper*min(C.depth_m,zInterface)+ ...
    gammaClay*max(C.depth_m-zInterface,0);
C.u0_kPa=9.81*max(C.depth_m-waterTable,0);
C.qnet_kPa=1000*C.qt_MPa-C.sigma_v_kPa;
C.Bq=(1000*C.u2_MPa-C.u0_kPa)./C.qnet_kPa;
C.Bq(C.qnet_kPa<=0 | C.depth_m<0.2)=NaN;
C.sigma_eff_kPa=C.sigma_v_kPa-C.u0_kPa;
C.Qt=C.qnet_kPa./C.sigma_eff_kPa;
C.Fr=100*C.fs_kPa./C.qnet_kPa;
C.Rf=100*C.fs_kPa./(1000*C.qt_MPa);
valid=C.qnet_kPa>0 & C.sigma_eff_kPa>0 & C.fs_kPa>0 & C.depth_m>=0.2;
% Robertson variable-exponent normalized Qtn and Ic, pa=100 kPa.
C.Qtn=nan(height(C),1); C.Ic=C.Qtn;
nn=ones(sum(valid),1); q=C.qnet_kPa(valid); sv=C.sigma_eff_kPa(valid);
for iteration=1:30
    Qtn=(q/100).*(100./sv).^nn;
    Ic=sqrt((3.47-log10(Qtn)).^2+(log10(C.Fr(valid))+1.22).^2);
    nn=min(1,0.381*Ic+0.05*sv/100-0.15);
end
C.Qtn(valid)=Qtn; C.Ic(valid)=Ic;
C.SBTn=nan(height(C),1);
C.SBTn(valid)=7-discretize(Ic,[-Inf 1.31 2.05 2.60 2.95 3.60 Inf])+1;
% Ic-only SBTn classes 2--7; cannot identify all 9 chart zones.
C.gamma_CPT_kN_m3=nan(height(C),1);
C.gamma_CPT_kN_m3(valid)=9.81*(0.27*log10(C.Rf(valid))+ ...
    0.36*log10(C.qt_MPa(valid)/0.1)+1.236);
C.OCR=nan(height(C),1); C.K0=C.OCR;
clay=valid & C.depth_m>=3.2 & C.Ic>=2.6;
C.OCR(clay)=0.25*C.Qt(clay).^1.25;
phiEff_deg=25; % provisional assumption: editable, not a measured site value
C.K0(clay)=(1-sind(phiEff_deg))*C.OCR(clay).^sind(phiEff_deg);

%% Fit one Nkt to local pairs: CPT1/B1-A, CPT2/B2-A, CPT3/B3-A
% Median qnet in +/-0.10 m around each LL-layer vane test, z >= 3.4 m.
% Minimize sum((qnet/Nkt-cfv).^2), no intercept, no vane correction.
pairs=table('Size',[0 5],'VariableTypes',{'string','double','double','double','double'}, ...
    'VariableNames',{'borehole','depth_m','cfv_kPa','qnet_kPa','prediction_kPa'});
for n=1:3
    v=V(V.borehole=="TSH.B"+n+"-A" & V.layer=="LL" & V.depth_m>=3.4,:);
    c=C(C.sounding=="TSH.CPT"+n,:);
    for k=1:height(v)
        q=median(c.qnet_kPa(abs(c.depth_m-v.depth_m(k))<=0.10),'omitnan');
        if isfinite(q) && q>0 && v.cfv_kPa(k)>0
            pairs(end+1,:)={v.borehole(k),v.depth_m(k),v.cfv_kPa(k),q,NaN};
        end
    end
end
assert(height(pairs)>=10,'Insufficient CPT-vane pairs');
Nkt=sum(pairs.qnet_kPa.^2)/sum(pairs.qnet_kPa.*pairs.cfv_kPa);
pairs.prediction_kPa=pairs.qnet_kPa/Nkt;
rmse=sqrt(mean((pairs.prediction_kPa-pairs.cfv_kPa).^2));
bias=mean(pairs.prediction_kPa-pairs.cfv_kPa);
C.su_kPa=C.qnet_kPa/Nkt;
writetable(pairs,fullfile(here,'calibration_pairs.csv'));
writetable(C,fullfile(here,'processed_cpt.csv'));
% Export SBT/Ic boundary candidates for all available CPT/SCPT profiles (SCPT0 uses adopted a=0.75).
writeSBTBoundaries(C,fullfile(here,'cpt_sbt_boundaries.csv'));

%% DMT1, DMT1a and DMT2: readings and Marchetti correlations
% Use recorded initial corrections for DMT1/1a. DMT1a final corrections
% are marked overinflated, so do not average them with initial corrections.
% B>20 and '*' (rupture) give no numeric estimate and are excluded.
% Gauge zero Zm=0 assumed.
D=readtable(fullfile(dataDir,'dmt_raw.csv'),'TextType','string');
D.p0_kPa=100*(1.05*(D.A_bar+D.deltaA_bar)-0.05*(D.B_bar-D.deltaB_bar));
D.p1_kPa=100*(D.B_bar-D.deltaB_bar);
D.ED_MPa=34.7*(D.p1_kPa-D.p0_kPa)/1000;
D.ED_MPa(D.B_gt20~=0 | ~isfinite(D.ED_MPa) | D.ED_MPa<=0)=NaN;
du=9.81*max(D.depth_m-waterTable,0);
deff=gammaUpper*min(D.depth_m,zInterface)+gammaClay*max(D.depth_m-zInterface,0)-du;
D.Kd=(D.p0_kPa-du)./deff;
D.Id=(D.p1_kPa-D.p0_kPa)./(D.p0_kPa-du);
D.su_kPa=nan(height(D),1); D.OCR=D.su_kPa; D.K0=D.su_kPa;
positive=D.Kd>0 & deff>0 & isfinite(D.Kd);
D.su_kPa(positive)=0.22*deff(positive).*(0.5*D.Kd(positive)).^1.25;
D.OCR(positive)=(0.5*D.Kd(positive)).^1.56;
D.K0(positive)=(D.Kd(positive)/1.5).^0.47-0.6;
% Apply only to numeric A/B pairs with clay-like material index, Id < 1.2.
% This includes DMT1 numeric readings above the high-plasticity clay interface.
ok=positive & D.Id>=0 & D.Id<1.2 & D.B_gt20==0;
D.included_in_correlations=ok;
D.su_kPa(~ok)=NaN; D.OCR(~ok)=NaN; D.K0(~ok)=NaN;
writetable(D,fullfile(here,'processed_dmt.csv'));
set(groot,'defaultAxesFontName','Arial','defaultAxesFontSize',11, ...
    'defaultLineLineWidth',1.15,'defaultFigureColor','w');
ids=unique(C.sounding,'stable'); colors=lines(numel(ids));

%% 1. Undrained shear strength, CPT net resistance on linked upper axis
f=figure('Position',[100 100 790 880]);
ax=axes(f,'Position',[.13 .28 .80 .56]); hold(ax,'on');
for n=1:numel(ids)
    c=C(C.sounding==ids(n) & C.depth_m>=3.2 & C.qnet_kPa>0,:);
    plot(ax,c.su_kPa,c.depth_m,'Color',colors(n,:), ...
        'DisplayName',strrep(ids(n),'.',' '));
end
plot(ax,V.cfv_kPa,V.depth_m,'ko','MarkerSize',5,'MarkerFaceColor','w', ...
    'LineStyle','none','DisplayName','Field vane c_{fv}');
plotDMT(ax,D,'su_kPa');
% Anders and Mark used imposed consolidation stresses, not in-situ stress.
% Exclude their shear strengths from this figure only; retain source data.
excludeAM=contains(L.laboratory,"Anders",'IgnoreCase',true) & ...
    contains(L.laboratory,"Mark",'IgnoreCase',true);
LS=L(~excludeAM,:);
isDSS=LS.test_type=="DSS"; isExt=contains(LS.test_type,"CIUE");
scatter(ax,LS.su_kPa(~isDSS & ~isExt),LS.depth_m(~isDSS & ~isExt),55, ...
    [0 .35 .65],'^','filled','DisplayName','Intact triaxial compression');
if any(isExt)
scatter(ax,LS.su_kPa(isExt),LS.depth_m(isExt),55,[.8 .25 .1],'v', ...
    'filled','DisplayName','Intact triaxial extension |q|/2');
end
scatter(ax,LS.su_kPa(isDSS),LS.depth_m(isDSS),58,[0 .5 .35],'s', ...
    'filled','DisplayName','Intact simple shear');
style(ax,16); xlim(ax,[0 450]); xlabel(ax,'Undrained shear strength, s_u or c_{fv} (kPa)');
annotation(f,'textbox',[.13 .955 .8 .035],'String','Hinge | Undrained shear strength', ...
    'EdgeColor','none','FontSize',14,'FontWeight','bold','HorizontalAlignment','center');
lg=legend(ax,'Location','southoutside','NumColumns',3,'FontSize',8); lg.Position=[.08 .025 .85 .15];
top=axes(f,'Position',ax.Position,'Color','none','XAxisLocation','top', ...
    'YDir','reverse','YLim',ax.YLim,'YTick',[],'XLim',ax.XLim*Nkt/1000, ...
    'Box','off','FontSize',10);
xlabel(top,sprintf('CPT net resistance q_t - \\sigma_{v0} (MPa) | N_{kt} = %.2f',Nkt));
% Upper axis is a unit conversion of the CPT strength curves, not independent data.
addlistener(ax,'XLim','PostSet',@(~,~)set(top,'XLim',ax.XLim*Nkt/1000));
annotation(f,'textbox',[.13 .185 .8 .045],'String', ...
    sprintf('CPT fit: %d local vane pairs; RMSE %.1f kPa.\nLab consolidation histories differ; isolated CPT peaks exceed the 450 kPa view.',height(pairs),rmse), ...
    'EdgeColor','none','FontSize',9);
finish(f,figDir,'01_undrained_strength');

%% 2. Seismic velocity and small-strain shear modulus
f=figure('Position',[130 100 900 800]); t=tiledlayout(f,1,2,'TileSpacing','compact');
for j=1:2
    ax=nexttile(t); hold(ax,'on');
    for n=0:2
        s=S(S.sounding=="SCPT"+n,:);
        if j==1, x=s.Vs_m_s; else, x=s.G0_MPa; end
        plot(ax,x,s.depth_m,'-o','Color',colors(n+1,:), ...
            'MarkerFaceColor',colors(n+1,:),'DisplayName',"SCPT"+n);
    end
    style(ax,max(12,2*ceil(max(S.depth_m)/2)));
    if j==1, xlabel(ax,'Shear-wave velocity, V_s (m/s)');
    else, xlabel(ax,'Small-strain shear modulus, G_0 (MPa)'); end
    legend(ax,'Location','southeast');
end
title(t,{'Hinge | Seismic CPT','G_0 = (\gamma/g)V_s^2; SCPT0 source depths; SCPT1/2 interval midpoints'});
finish(f,figDir,'02_seismic_Vs_G0');

%% 3. Natural water content and Atterberg limits
f=figure('Position',[150 100 690 830]); ax=axes(f); hold(ax,'on');
% Classification workbook contains in-situ water contents. Lab w0 values are
% deliberately not used as natural water contents after laboratory treatment.
plot(ax,W.w_percent,W.depth_m,'o','LineStyle','none','Color',[.1 .4 .7], ...
    'MarkerFaceColor',[.1 .4 .7],'MarkerSize',4,'DisplayName','Natural water content, w');
% Add intact specimen Atterberg pairs, deduplicated by borehole/depth/wp/wl.
limits=[W.depth_m W.wp_percent W.wl_percent];
limits=[limits; P.depth_m P.wp_percent P.wl_percent];
limits=unique(limits(all(isfinite(limits),2),:),'rows');
writetable(array2table(limits,'VariableNames',{'depth_m','wp_percent','wl_percent'}),fullfile(here,'plotted_atterberg_pairs.csv'));
for k=1:size(limits,1)
    plot(ax,limits(k,2:3),repmat(limits(k,1),1,2),'-','Color',[.65 .65 .65], ...
        'HandleVisibility','off');
end
plot(ax,limits(:,2),limits(:,1),'s','LineStyle','none','Color',[0 .5 .3], ...
    'MarkerFaceColor','w','MarkerSize',5,'DisplayName','Plastic limit, w_P');
plot(ax,limits(:,3),limits(:,1),'d','LineStyle','none','Color',[.75 .2 .15], ...
    'MarkerFaceColor','w','MarkerSize',5,'DisplayName','Liquid limit, w_L');
style(ax,16); xlim(ax,[0 250]); xlabel(ax,'Water content / Atterberg limits (%)');
title(ax,'Hinge | Natural water content and consistency limits');
legend(ax,'Location','southeast'); finish(f,figDir,'03_water_content_atterberg');

%% 4. CPT profiles: source corrected qt, measured u2, sleeve fs and Bq
f=figure('Position',[60 100 1850 850]); t=tiledlayout(f,1,7,'TileSpacing','compact','Padding','compact');
vars={'qt_MPa','u2_MPa','fs_kPa','Qt','Bq','Ic','SBTn'};
labels={'q_t (MPa)','u_2 (MPa)','f_s (kPa)','Q_t (-)','B_q (-)','I_c (-)','SBT_n class'};
aa=gobjects(1,7);
for j=1:7
    aa(j)=nexttile(t); hold(aa(j),'on');
    for n=1:numel(ids)
        c=C(C.sounding==ids(n),:);
        plot(aa(j),c.(vars{j}),c.depth_m,'Color',colors(n,:),'DisplayName',strrep(ids(n),'.',' '));
    end
    style(aa(j),12); xlabel(aa(j),labels{j});
    if j==7, xlim(aa(j),[1.5 7.5]); xticks(aa(j),2:7); end
    if j==4, set(aa(j),'XScale','log'); xlim(aa(j),[1 1000]); end
    if j>1, ylabel(aa(j),''); aa(j).YTickLabel=[]; end
end
linkaxes(aa,'y'); title(t,'Hinge | CPT profiles','FontWeight','bold');
lg=legend(aa(1),'Orientation','horizontal','NumColumns',6); lg.Layout.Tile='south';
finish(f,figDir,'04_CPT_panels');

%% 5. Bulk density: laboratory measurements and independent correlations
f=figure('Position',[100 100 780 850]); ax=axes(f); hold(ax,'on');
for n=1:numel(ids)
    c=C(C.sounding==ids(n),:);
    plot(ax,1000*c.gamma_CPT_kN_m3/9.81,c.depth_m,'Color',colors(n,:), ...
        'DisplayName',strrep(ids(n),'.',' ')+" CPT correlation");
end
for n=0:2
    s=S(S.sounding=="SCPT"+n,:);
    g=8.32*log10(s.Vs_m_s)-1.61*log10(s.depth_m);
    plot(ax,1000*g/9.81,s.depth_m,'--o','Color',colors(n+1,:), ...
        'LineWidth',2,'DisplayName',"SCPT"+n+" V_s correlation");
end
plot(ax,1000*W.gamma_kN_m3/9.81,W.depth_m,'ko','LineStyle','none', ...
    'MarkerFaceColor','w','DisplayName','Classification laboratory');
plot(ax,1000*P.gamma_kN_m3/9.81,P.depth_m,'ks','LineStyle','none', ...
    'MarkerFaceColor',[.6 .6 .6],'DisplayName','Intact test specimens');
style(ax,16); xlabel(ax,'Bulk density, \rho (kg/m^3)');
title(ax,'Hinge | Bulk density'); legend(ax,'Location','southoutside','NumColumns',2,'FontSize',9);
finish(f,figDir,'05_bulk_density');

%% 6. Adopted geostatic stress profile (same assumptions as CPT interpretation)
z=(0:.05:16)'; sv=gammaUpper*min(z,zInterface)+gammaClay*max(z-zInterface,0);
u=9.81*max(z-waterTable,0);
f=figure('Position',[100 100 630 820]); ax=axes(f); hold(ax,'on');
plot(ax,sv,z,'DisplayName','Total vertical stress, \sigma_{v0}');
plot(ax,u,z,'DisplayName','Hydrostatic pore pressure, u_0');
plot(ax,sv-u,z,'--','DisplayName','Effective vertical stress, \sigma''_{v0}');
style(ax,16); xlabel(ax,'Stress / pore pressure (kPa)');
title(ax,{'Hinge | Adopted in-situ stresses','\gamma = 19 / 16.6 kN/m^3; interface 3.2 m; water table 0.8 m'});
legend(ax,'Location','southeast'); finish(f,figDir,'06_stresses');

%% 7. OCR and K0: CPT correlations, interpreted DMT2 and oedometer yield
f=figure('Position',[100 100 1050 850]); t=tiledlayout(f,1,2,'TileSpacing','compact');
for j=1:2
    ax=nexttile(t); hold(ax,'on');
    if j==1, ocrAx=ax; end
    if j==1, prop='OCR'; else, prop='K0'; end
    for n=1:numel(ids)
        c=C(C.sounding==ids(n),:);
        plot(ax,c.(prop),c.depth_m,'Color',colors(n,:),'DisplayName',strrep(ids(n),'.',' '));
    end
    plotDMT(ax,D,prop);
    if j==1 && height(O)>0
        sig=gammaUpper*min(O.depth_m,zInterface)+gammaClay*max(O.depth_m-zInterface,0)-9.81*max(O.depth_m-waterTable,0);
        plot(ax,O.yield_kPa./sig,O.depth_m,'ks','LineStyle','none','MarkerFaceColor','w','DisplayName','Oedometer yield / adopted stress');
    end
    if j==2
        a=SW.method=="1D swell";
        plot(ax,SW.K0(a),SW.depth_m(a),'s','Color',[0 .37 .7],'MarkerFaceColor','w','MarkerSize',8,'LineWidth',1.5,'LineStyle','none','DisplayName','1D swell interpretation');
        plot(ax,SW.K0(~a),SW.depth_m(~a),'^','Color',[.85 .4 .1],'MarkerFaceColor','w','MarkerSize',8,'LineWidth',1.5,'LineStyle','none','DisplayName','Triaxial swell interpretation');
        legend(ax,'Location','southeast','FontSize',8);
    end
    style(ax,16); xlabel(ax,[prop ' (-)']);
    if j==1, title(ax,'CPT OCR = 0.25 Q_t^{1.25}');
    else, title(ax,sprintf('CPT K_0: assumed \\phi'' = %g deg',phiEff_deg)); end
end
title(t,'Hinge | Stress history and at-rest stress ratio');
lg=legend(ocrAx,'NumColumns',4,'FontSize',9); lg.Layout.Tile='south';
finish(f,figDir,'07_OCR_K0');

%% 8. Calcite content, retained as reported in source compilation
f=figure('Position',[100 100 630 820]); ax=axes(f); hold(ax,'on');
bh=unique(H.borehole,'stable'); cc=lines(numel(bh));
for n=1:numel(bh)
    h=H(H.borehole==bh(n),:);
    plot(ax,h.calcite_percent,h.depth_m,'o','LineStyle','none','Color',cc(n,:), ...
        'MarkerFaceColor',cc(n,:),'DisplayName',bh(n));
end
style(ax,16); xlabel(ax,'Reported calcite content (%)');
title(ax,'Hinge | Calcite content'); legend(ax,'Location','southeast','Interpreter','none');
finish(f,figDir,'08_calcite');

%% 9. Casagrande chart: paired limits; PI = wL-wP
f=figure('Position',[100 100 900 650]); ax=axes(f); hold(ax,'on');
wl=(0:250)'; plot(ax,wl,max(0,.73*(wl-20)),'k-','DisplayName','A-line: I_P = 0.73(w_L - 20)');
plot(ax,wl,max(0,.9*(wl-8)),'k--','DisplayName','U-line: I_P = 0.90(w_L - 8)');
xline(ax,50,':','w_L = 50%','HandleVisibility','off');
scatter(ax,limits(:,3),limits(:,3)-limits(:,2),55,limits(:,1),'filled', ...
    'MarkerEdgeColor',[.2 .2 .2],'DisplayName','Hinge paired Atterberg limits');
cb=colorbar(ax); cb.Label.String='Depth below ground level (m)';
xlabel(ax,'Liquid limit, w_L (%)'); ylabel(ax,'Plasticity index, I_P = w_L - w_P (%)');
xlim(ax,[0 250]); ylim(ax,[0 210]); grid(ax,'on'); box(ax,'on');
text(ax,20,145,'Clay side of A-line','Color',[.35 .35 .35]);
text(ax,145,40,'Silt side of A-line','Color',[.35 .35 .35]);
title(ax,'Hinge | Casagrande plasticity chart'); legend(ax,'Location','northwest');
finish(f,figDir,'09_casagrande');

%% 10. Effective failure strengths, with numbered specimen key below plots
EFpath=fullfile(dataDir,'effective_failure.csv'); EFopts=detectImportOptions(EFpath,'TextType','string');
EFopts=setvartype(EFopts,{'wl_reported','depth_reported','sample_state','test_type','plot_test_no','test_id'},'string');
EF=readtable(EFpath,EFopts);
f=figure('Position',[100 100 1500 1000]); tt=tiledlayout(f,1,2,'TileSpacing','compact');tt.OuterPosition=[0 .30 1 .70];
recon=contains(lower(EF.sample_state),"recon"); ext=contains(EF.test_type,"CIUE"); drained=contains(EF.test_type,"CID");
groups={~recon & ~ext & ~drained,~recon & ext,~recon & drained,recon};
labels={"Intact compression","Intact extension","Intact drained","Reconstituted compression"};
shapes={'^','v','o','s'}; colours={[.03 .36 .61],[.8 .4 .1],[.03 .49 .41],[.64 .15 .50]};
for j=1:2
 ax=nexttile(tt); hold(ax,'on');
 if j==1, x=EF.p_failure_kPa; y=EF.q_failure_kPa; xl="p′ = (σ′v + 2σ′h)/3 (kPa)"; yl="q = σ′v − σ′h (kPa)";
 else, x=EF.s_failure_kPa; y=EF.t_failure_kPa; xl="s′ = (σ′v + σ′h)/2 (kPa)"; yl="t = (σ′v − σ′h)/2 (kPa)";end
 for g=1:4
  plot(ax,x(groups{g}),y(groups{g}),shapes{g},'LineStyle','none','MarkerSize',8,'MarkerFaceColor','w','Color',colours{g},'LineWidth',1.5,'DisplayName',labels{g});
 end
 for k=1:height(EF), text(ax,x(k)+3,y(k)+3,EF.plot_test_no(k),'FontSize',8,'Interpreter','none');end
 yline(ax,0,':','HandleVisibility','off');grid(ax,'on');xlabel(ax,xl);ylabel(ax,yl);legend(ax,'Location','northwest','FontSize',8);xlim(ax,[0 max(x)*1.15]);
end
title(tt,{'Hinge | Effective stresses at failure','Intact and reconstituted specimens; numbered property key below'});
for col=1:3
 textLines="Test | Lab no. | State | wL (%) | Calcite (%)";
 for k=(col-1)*7+1:min(col*7,height(EF))
  wl=string(EF.wl_reported(k));if ismissing(wl)||wl==""||wl=="NaN",wl="—";end
  wl=replace(replace(wl," (tap)","")," (deionised)","");
  ca="—";if isfinite(EF.calcite_percent(k)),ca=string(EF.calcite_percent(k));end
  lab=EF.test_id(k);if ismissing(lab)||lab=="",lab="—";end
  textLines=textLines+newline+EF.plot_test_no(k)+" | "+lab+" | "+EF.sample_state(k)+" | "+wl+" | "+ca;
 end
 annotation(f,'textbox',[.025+(col-1)*.325 .025 .32 .23],'String',textLines,'Interpreter','none','EdgeColor',[.8 .85 .88],'FontSize',8);
end
finish(f,figDir,'10_effective_strength');

%% 11. Tau–sigma: triaxial Mohr circles, DSS and residual ring shear
SF=readtable(fullfile(dataDir,'shear_failure.csv'),'TextType','string');
f=figure('Position',[100 100 1500 1000]);ax=axes(f,'Position',[.09 .40 .87 .51]);hold(ax,'on');
for g=1:4
 idsGroup=find(groups{g});
 for n=1:numel(idsGroup)
  k=idsGroup(n);a=linspace(0,pi,100);rad=abs(EF.t_failure_kPa(k));circleStyle='-';if recon(k),circleStyle='--';end
  h=plot(ax,EF.s_failure_kPa(k)+rad*cos(a),rad*sin(a),circleStyle,'Color',colours{g},'LineWidth',1.0);
  if n==1,h.DisplayName=labels{g}+" (Mohr circles)";else,h.HandleVisibility='off';end
  text(ax,EF.s_failure_kPa(k)+3,rad+3,EF.plot_test_no(k),'FontSize',7);
 end
end
isDSS=SF.test_family=="DSS";isRecon=contains(lower(SF.sample_state),"recon");
gs={isDSS,~isDSS & ~isRecon,~isDSS & isRecon};names={"Intact DSS (15% strain)","Remoulded ring shear (residual)","Reconstituted ring shear (residual)"};icons={'d','o','s'};cols={[.1 .1 .1],[.45 .33 .64],[.75 .14 .3]};
for g=1:3
 mask=gs{g};plot(ax,SF.sigma_normal_failure_kPa(mask),SF.tau_failure_kPa(mask),icons{g},'LineStyle','none','MarkerSize',5.5,'MarkerFaceColor','w','Color',cols{g},'LineWidth',1,'DisplayName',names{g});
 for k=find(mask)',text(ax,SF.sigma_normal_failure_kPa(k)+3,SF.tau_failure_kPa(k)+3,SF.plot_test_no(k),'FontSize',7);end
end
grid(ax,'on');xlabel(ax,"Effective normal stress σ′n (kPa)");ylabel(ax,"Shear stress τ (kPa)");axis(ax,'equal');ylim(ax,[0 170]);xlim(ax,[0 470]);legend(ax,'Location','northeast','FontSize',8);
title(ax,{'Hinge | Effective shear strength','Triaxial failure circles; reported DSS and residual ring-shear points'});
key=[EF.plot_test_no+" | "+EF.sample_state;SF.plot_test_no+" | "+SF.sample_state+" | "+SF.test_family];
for col=1:3
 lines="Test | State | Test family";
 for k=(col-1)*12+1:min(col*12,numel(key)),lines=lines+newline+key(k);end
 annotation(f,'textbox',[.03+(col-1)*.325 .02 .31 .31],'String',lines,'Interpreter','none','FontSize',8,'EdgeColor',[.8 .85 .88]);
end
finish(f,figDir,'11_tau_sigma');

fid=fopen(fullfile(here,'calibration_summary.txt'),'w');
fprintf(fid,'Nkt = %.6f\nPairs = %d\nRMSE = %.3f kPa\nMean bias = %.3f kPa\n',Nkt,height(pairs),rmse,bias);
fclose(fid);
fprintf('Nkt %.3f | %d pairs | RMSE %.2f kPa | bias %.2f kPa\n',Nkt,height(pairs),rmse,bias);
function style(ax,zmax)
    set(ax,'YDir','reverse','YLim',[0 zmax],'Box','on','XGrid','on','YGrid','on', ...
        'GridAlpha',.15,'YTick',0:2:zmax,'TickDir','out');
    ylabel(ax,'Depth below ground level (m)');
end
function plotDMT(ax,D,prop)
    names=["DMT1","DMT1a","DMT2"];
    cols=[0 .5 .46; .2 .35 .35; 0 .5 .46];
    for k=1:3
        a=D(D.sounding==names(k),:);
        if any(isfinite(a.(prop)))
            if k==3, fmt='-d'; label=names(k)+" (Marchetti)";
            else, fmt='--o'; label=names(k)+" (equipment issues)"; end
            % NaN rows preserve gaps at excluded/failed measurements.
            plot(ax,a.(prop),a.depth_m,fmt,'MarkerSize',3,'Color',cols(k,:), ...
                'LineWidth',1.5,'DisplayName',label);
        end
    end
end
function finish(f,d,name)
    % Optional selective export; calculations and figure construction are identical.
    selected=getenv('HINGE_EXPORT_FIGURES');
    if ~isempty(selected) && ~any(string(name)==split(string(selected),',')), return; end
    axs=findall(f,'Type','axes');
    for k=1:numel(axs), axs(k).Toolbar.Visible='off'; end
    % Render locally before copying complete files into OneDrive storage.
    staging=tempname; mkdir(staging);
    exportgraphics(f,fullfile(staging,[name '.png']),'Resolution',180);
    exportgraphics(f,fullfile(staging,[name '.pdf']),'ContentType','vector');
    savefig(f,fullfile(staging,[name '.fig']));
    for ext={'.png','.pdf','.fig'}
        copyfile(fullfile(staging,[name ext{1}]),fullfile(d,[name ext{1}]),'f');
    end
end

function writeSBTBoundaries(C,path)
% Start of settled Ic near 3, not the initial transition/overshoot.
% Ic is preferred; a sustained measured qc rise is the alternative.
ids=unique(C.sounding,'stable');
T=table('Size',[0 9],'VariableTypes',{'string','double','string','double','double','double','double','double','double'}, ...
 'VariableNames',{'sounding','boundary_depth_m','criterion','Ic_candidate_m','qc_candidate_m','median_value','slope_per_m','fraction','R2'});
for k=1:numel(ids)
 c=C(C.sounding==ids(k) & C.depth_m>=0.5,:); bb=floor(c.depth_m/0.25);
 binmax=max(bb); med=nan(binmax+1,2);
 for b=unique(bb)'
  for field=1:2
   if field==1, vals=c.Ic(bb==b); else, vals=c.qc_MPa(bb==b); vals=vals(vals>0); end
   vals=vals(isfinite(vals));
   if numel(vals)>=3, med(b+1,field)=median(vals); end
  end
 end
 candidates=nan(1,2); metrics=nan(2,4);
 for field=1:2
  for b=4:32
   if b+16>size(med,1), continue; end
   values=med(b+(1:8),field); following=med(b+(9:16),field);
   if any(~isfinite([values;following])), continue; end
   [slope,r2]=trendFit(values);
   if field==1
    fraction=mean(abs(values-3)<=0.2); tail=mean(abs(following-3)<=0.2);
    ok=fraction>=0.8 && tail>=0.75 && abs(slope)<=0.05;
   else
    fraction=mean(diff(values)>=-0.05); [tailslope,~]=trendFit(following);
    [~,fullr2]=trendFit([values;following]);
    ok=slope>=0.1 && r2>=0.7 && fraction>=0.8 && tailslope>=0.1 && fullr2>=0.7;
   end
   if ok, candidates(field)=b*0.25; metrics(field,:)=[median(values),slope,fraction,r2]; break; end
  end
 end
 if isfinite(candidates(1)), f=1; criterion="Steady Ic around 3";
 elseif isfinite(candidates(2)), f=2; criterion="Steadily rising measured qc";
 else, f=1; criterion="No qualifying steady regime"; end
 T(end+1,:)={ids(k),candidates(f),criterion,candidates(1),candidates(2),metrics(f,1),metrics(f,2),metrics(f,3),metrics(f,4)};
end
writetable(T,path);
% Preserve automatic candidates; apply documented geological review separately.
reviews=readtable(fullfile(fileparts(path),'data','section_reviews.csv'),'TextType','string');
T.automatic_boundary_depth_m=T.boundary_depth_m;
for j=1:height(reviews)
 match=T.sounding==reviews.sounding(j);
 T.boundary_depth_m(match)=reviews.boundary_depth_m(j);
 T.criterion(match)="Reviewed qc interpretation";
end
writetable(T,fullfile(fileparts(path),'cpt_reviewed_boundaries.csv'));
end
function [slope,r2]=trendFit(values)
 x=(0:numel(values)-1)'*0.25; values=values(:);
 coeff=polyfit(x,values,1); slope=coeff(1); ss=sum((values-mean(values)).^2);
 if ss>1e-12, r2=1-sum((values-polyval(coeff,x)).^2)/ss; else, r2=0; end
end
