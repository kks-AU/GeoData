%% Clay minerals from EG only (17, 10, 7, 4.75 Å) -> % sum to 100
% Exact approach per paper: take areas on glycolated pattern only (no 550C),
% at d ≈ 17 Å (smectite), 10 Å (illite), 7 Å (kaolinite), 4.75 Å (chlorite),
% then normalize so Sme+Ill+Kao+Chl = 100%.
% R2020b-safe: local functions at end; uses COLUMN INDICES.

clear; clc;

%% ===== USER SETTINGS =====
% Folder with your EG peak-list XLSX files
% Example macOS path:
% addpath('/Users/yourname/Documents/2022 DTU');
addpath('2022 DTU');  % <-- change to your real folder

% Column indices (1-based) in your peak-list tables
col_tth  = 2;  % 2θ position column
col_area = 12;  % integrated area column (e.g., Area_cts)

% Target reflections (Cu Kα) and windows (in 2θ, degrees)
tth_sme = 5.15;  win_sme = 0.30;   % Smectite 001 ~17 Å
tth_ill = 8.90;  win_ill = 0.25;   % Illite   001 ~10 Å
tth_kao = 12.40; win_kao = 0.25;   % Kaolinite 001 ~7.15 Å
tth_chl = 18.78; win_chl = 0.25;   % Chlorite  003 ~4.75 Å

% -------- Define samples (EG replicates A & B) --------
samples(1).name = 'B3-4.16';
samples(1).EG   = { ...
  'Hinge TSH B3_4.16-4.20 A_ethylenglycol - peak list.xlsx', ...
  'Hinge TSH B3_4.16-4.20 B_ethylenglycol - peak list.xlsx'};

samples(2).name = 'C-8.35';
samples(2).EG   = { ...
  'T5H B3-C A - 8.35-8.45 -ethylenglycol - peak list.xlsx', ...
  'T5H B3-C B - 8.35-8.45 -ethylenglycol - peak list.xlsx'};

samples(3).name = 'BH3-5.17';
samples(3).EG   = { ...
  'TSH BH3 5.17-5.20 A_ethylenglycol_peak list.xlsx', ...
  'TSH BH3 5.17-5.20 B_ethylenglycol_peak list.xlsx'};

samples(4).name = 'BH3-6.35';
samples(4).EG   = { ...
  'TSH BH3 6.35-6.40 A_ethylenglycol_peak list.xlsx', ...
  'TSH BH3 6.35-6.40 B_ethylenglycol_peak list.xlsx'};

%% ===== PROCESSING =====
all_results = table();     % replicate-level %
mean_results = [];         % per-sample mean
std_results  = [];         % per-sample std

for i = 1:numel(samples)
    rep_vals = [];  % rows = replicates, cols = [Sme Ill Kao Chl]
    for r = 1:numel(samples(i).EG)
        EG = readtable(samples(i).EG{r}, 'VariableNamingRule','preserve');
        minCols = max([col_tth, col_area]);
        if width(EG) < minCols
            error('Table %s has fewer than %d columns. Check col indices.', ...
                samples(i).EG{r}, minCols);
        end

        % Areas on EG at fixed lines
        smeA = getAreaBy2Theta_idx(EG, col_tth, col_area, tth_sme, win_sme);
        illA = getAreaBy2Theta_idx(EG, col_tth, col_area, tth_ill, win_ill);
        kaoA = getAreaBy2Theta_idx(EG, col_tth, col_area, tth_kao, win_kao);
        chlA = getAreaBy2Theta_idx(EG, col_tth, col_area, tth_chl, win_chl);

        % Normalize to 100% (no additional weighting; exact paper approach)
        A = [smeA, illA, kaoA, chlA];
        if all(A<=0 | isnan(A))
            Sme=NaN; Ill=NaN; Kao=NaN; Chl=NaN;
        else
            tot = sum(A,'omitnan');
            Sme = 100 * smeA / tot;
            Ill = 100 * illA / tot;
            Kao = 100 * kaoA / tot;
            Chl = 100 * chlA / tot;
        end

        rep_vals = [rep_vals; Sme, Ill, Kao, Chl];
        all_results = [all_results; table( ...
            string(samples(i).name), r, Sme, Ill, Kao, Chl, ...
            'VariableNames', {'Sample','Rep','Smectite','Illite','Kaolinite','Chlorite'})];
    end

    mean_results = [mean_results; mean(rep_vals, 1, 'omitnan')];
    std_results  = [std_results;  std(rep_vals, 0, 1, 'omitnan')];
end

mean_tbl = array2table(mean_results, 'VariableNames',{'Smectite','Illite','Kaolinite','Chlorite'}, ...
                       'RowNames',{samples.name});
std_tbl  = array2table(std_results,  'VariableNames',{'Smectite','Illite','Kaolinite','Chlorite'}, ...
                       'RowNames',{samples.name});

%% ===== PLOT & EXPORT =====
figure('Color','w');
bar(mean_tbl{:,:}, 'stacked', 'LineWidth', 1.2);
colormap([0.3 0.6 0.9; 0.9 0.6 0.0; 0.2 0.8 0.4; 0.6 0.3 0.7]); % Sme Ill Kao Chl
set(gca,'XTickLabel',{samples.name},'FontSize',12,'FontWeight','bold');
ylabel('Clay mineral content (%)');
xlabel('Sample');
ylim([0 100]); grid on;
legend({'Smectite','Illite','Kaolinite','Chlorite'},'Location','eastoutside');
title('Clay assemblages from EG only (17Å,10Å,7Å,4.75Å → %)', 'FontSize', 14);

writetable(all_results, 'clay_results_replicates_EGonly.csv');
writetable(mean_tbl,    'clay_results_means_EGonly.csv', 'WriteRowNames',true);
writetable(std_tbl,     'clay_results_std_EGonly.csv',   'WriteRowNames',true);
disp('Saved: clay_results_replicates_EGonly.csv, clay_results_means_EGonly.csv, clay_results_std_EGonly.csv');

%% ===== LOCAL FUNCTIONS =====
function A = getAreaBy2Theta_idx(tbl, col_tth, col_area, center_tth, half_window)
    tth  = tbl{:, col_tth};
    area = tbl{:, col_area};
    mask = abs(tth - center_tth) <= half_window;
    if any(mask)
        A = max(area(mask));  % dominant peak in window
    else
        A = 0;
    end
end