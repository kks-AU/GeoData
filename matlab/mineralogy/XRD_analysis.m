%% Hinge DTU 2022 | Bjørslev, XRD eksempel.xls, Data table 3
% Run from this folder or set GEODATA_HINGE_ROOT for the GeoData copy.
root=fileparts(mfilename('fullpath'));
source=root;
if ~isfolder(fullfile(source,'2022 DTU'))
 source=fullfile(getenv('GEODATA_HINGE_ROOT'),'Lab testing','XRD');
end
book=fullfile(source,'Bjørslev regneark','XRD eksempel.xls');
inputs=readmatrix(book,'Sheet','Data','Range','BK7:BO17','UseExcel',false);
expected=readmatrix(book,'Sheet','Data','Range','GG7:GJ17','UseExcel',false);
assert(isequal(size(expected),[11 4]) && all(abs(ole_quantify(inputs)-expected)<1e-9,'all'));
ids=["B3-4.16";"BH3-5.17";"BH3-6.35";"C-8.35"];
depth=["4.16-4.20","5.17-5.20","6.35-6.40","8.35-8.45"];
files=dir(fullfile(source,'2022 DTU','*ethylenglycol*scan data.xlsx'));
% Windows are reconstruction choices in degrees 2theta. Avoid the intense
% low-angle feature below 4 degrees. No smoothing or display normalization.
wins=[4.10 6.65;8.35 9.40;11.70 13.25;17.15 18.30;18.30 19.25];
bands=[4.6 5.7;8.5 9.15;12 13;17.4 18;18.55 19.05];
areas=zeros(8,5); snr=areas; signed=areas;
Sample=repelem(ids,2); Rep=repmat([1;2],4,1);
fig=figure('Visible','off','Color','white','Position',[50 50 1500 1300]);
tiledlayout(8,5,'TileSpacing','compact'); labels=["17","10","7","5","4.7"];
for i=1:8
 letter=char(64+Rep(i));
 names=string({files.name});
 hit=contains(names,depth(ceil(i/2))) & ~startsWith(names,'~$') & ...
     (contains(names," "+letter+"_") | contains(names," "+letter+" -"));
 assert(nnz(hit)==1,'Ambiguous or missing EG scan for %s %s',Sample(i),letter);
 file=files(hit);
 scan=readmatrix(fullfile(file.folder,file.name),'Range','B2:C372','UseExcel',false);
 assert(size(scan,1)==371 && all(isfinite(scan),'all') && all(diff(scan(:,1))>0));
 for j=1:5
  z=xrd_peak(scan(:,[1 1 2]),wins(j,:),50,bands(j,:));
  areas(i,j)=z.area; signed(i,j)=z.signedArea; snr(i,j)=z.heightNoiseRatio;
  nexttile;plot(z.x,z.y,'k-',z.x,z.bg,'r--');grid on;
  title(Sample(i)+" "+letter+" / "+labels(j)+" Å"); 
 end
end
[p,kc,ok]=ole_quantify(areas);
assert(all(isfinite(kc)) && all(abs(sum(p(:,1:2),2)+kc-100)<1e-9));
% A screen for weak signals, not a calibrated detection limit.
qualified=ok & all(snr(:,3:5)>3 & areas(:,3:5)>0,2);
groups=[p(:,1:2) kc];
columns={'Smectite','Illite','KplusC'};
reps=[table(Sample,Rep) array2table(groups,'VariableNames',columns)];
qc=array2table([signed snr p(:,3:4) double(qualified)],'VariableNames', ...
 {'Net17','Net10','Net7','Net5','Net47','SNR17','SNR10','SNR7','SNR5','SNR47','RawChlorite','RawKaolinite','SplitQualified'});
reps=[reps qc];
pair=reshape(groups,2,4,3);
means=array2table(squeeze(mean(pair,1)),'VariableNames',columns,'RowNames',cellstr(ids));
deviations=array2table(squeeze(std(pair,0,1)),'VariableNames',columns,'RowNames',cellstr(ids));
writetable(reps,fullfile(root,'clay_results_replicates.csv'));
writetable(means,fullfile(root,'clay_results_means.csv'),'WriteRowNames',true);
writetable(deviations,fullfile(root,'clay_results_std.csv'),'WriteRowNames',true);
exportgraphics(fig,fullfile(root,'Bjoerslev_integration.png'),'Resolution',135);close(fig);
fig=figure('Visible','off','Color','white');
bar(means{:,:},'stacked');xticks(1:4);xticklabels(ids);ylim([0 100]);
ylabel('Selected clay minerals (%)');legend('Smectite','Illite','Kaolinite + chlorite','Location','southoutside','Orientation','horizontal');
title('Hinge | Bjørslev EG | A/B means');
exportgraphics(fig,fullfile(root,'Bjoerslev_means.png'),'Resolution',160);close(fig);
disp(means);disp(deviations);disp(qc);

function [p,kc,ok]=ole_quantify(a)
% Data!BK:BO EG integrated areas [17 10 7 5 4.7] A, one specimen per row.
% Raw Data!GG:GJ percentages [smectite illite chlorite kaolinite].
validateattributes(a,{'double'},{'2d','ncols',5,'finite','nonnegative','nonempty'});
w=a(:,1:3).*[1 2.5 .9];
g=100*w./sum(w,2); % zero sum -> undefined
kc=g(:,3);
half=a(:,5)/2;
c=g(:,2).*half./(half+a(:,4)); % GI uses GH (illite), not EC (K+C)
p=[g(:,1:2),c,kc-c];
ok=all(isfinite(p) & p>=0,2);
end

function z=xrd_peak(data,limits,q,heightWindow)
assert(limits(1)>=data(1,1) && limits(2)<=data(end,1),'Integration window exceeds scan coverage');
use=data(:,1)>=limits(1)&data(:,1)<=limits(2);
z.x=data(use,1);z.y=data(use,3);
assert(numel(z.x)>5,'Insufficient points in window');
n=max(3,round(numel(z.x)*.10));
yl=prctile(z.y(1:n),q);yr=prctile(z.y(end-n+1:end),q);
xl=mean(z.x(1:n));xr=mean(z.x(end-n+1:end));
z.bg=yl+(yr-yl)*(z.x-xl)/(xr-xl);net=z.y-z.bg;
z.signedArea=trapz(z.x,net);
z.area=max(z.signedArea,0);
z.rectifiedArea=trapz(z.x,max(net,0)); % diagnostic only; old biased estimator
target=find(z.x>=heightWindow(1)&z.x<=heightWindow(2));
assert(~isempty(target),'No samples in diagnostic reflection band');
[height,j]=max(net(target));idx=target(j);
z.height=max(height,0);z.peakX=z.x(idx);z.peakBG=z.bg(idx);
z.noise=std([net(1:n);net(end-n+1:end)]);
z.heightNoiseRatio=z.height/max(z.noise,eps);
z.resolved=z.height>3*z.noise; % descriptive screen, not calibrated detection limit
z.edgePointCount=n;
z.edgeResidual=[net(1:n);net(end-n+1:end)];
end




