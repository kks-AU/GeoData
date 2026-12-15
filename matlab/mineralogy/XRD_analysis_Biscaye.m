%% XRD clay quantification from Bruker peak lists (COLUMN INDICES, R2020b safe)
% Quantification reflections (Cu Kα):
%  Smectite 001 ~17 Å  ->  2θ ≈ 5.15°  (EG)
%  Illite   001 ~10 Å  ->  2θ ≈ 8.90°  (EG)
%  Kaolinite001 ~7.15 Å->  2θ ≈ 12.40° (EG − scaled H550 residual)
%  Chlorite 003 ~4.75 Å->  2θ ≈ 18.78° (scaled H550 residual)
%
% Biscaye weighting: Sme=1, Ill=4, Kao=2, Chl=2
% Outputs: replicate-level %, mean ± std, stacked bar chart

clear; clc;

%% ====== USER SETTINGS ======

% Folder containing Excel peak lists
% Example macOS path:
% addpath('/Users/yourname/Documents/2022 DTU');
addpath('2022 DTU');   % <-- change to your real folder

% ---- COLUMN NUMBERS (1-based) ----
% Set these to match YOUR Bruker export layout
col_tth    = 2;   % column index for 2θ position (e.g. "Pos___2__")
col_area   = 12;   % column index for integrated area (e.g. "Area_cts__2__")
col_height = 16;   % column index for peak height     (optional QC)

% Biscaye weights
k_sme = 1; k_ill = 4; k_kao = 2; k_chl = 2;

% Target reflections (2θ, degrees) and windows
tth_sme = 5.15;   win_sme = 0.30;    % Smectite 001 (EG)
tth_ill = 8.90;   win_ill = 0.25;    % Illite   001 (EG)  + scaling ref
tth_kao = 12.40;  win_kao = 0.25;    % Kaolinite 001 (EG & H550)
tth_chl = 18.78;  win_chl = 0.25;    % Chlorite  003 (EG & H550)

% -------- Define samples (replicates A & B) --------
% Use exact filenames as on disk (addpath above should make them visible)
samples(1).name = 'B3-4.16';
samples(1).EG   = { ...
  'Hinge TSH B3_4.16-4.20 A_ethylenglycol - peak list.xlsx', ...
  'Hinge TSH B3_4.16-4.20 B_ethylenglycol - peak list.xlsx'};
samples(1).H550 = { ...
  'Hinge TSH B3_4.16-4.20 A_550 degrees - peak list.xlsx', ...
  'Hinge TSH B3_4.16-4.20 B_550 degrees - peak list.xlsx'};

samples(2).name = 'C-8.35';
samples(2).EG   = { ...
  'T5H B3-C A - 8.35-8.45 -ethylenglycol - peak list.xlsx', ...
  'T5H B3-C B - 8.35-8.45 -ethylenglycol - peak list.xlsx'};
samples(2).H550 = { ...
  'T5H B3-C A - 8.35-8.45 -550 degrees - peak list.xlsx', ...
  'T5H B3-C B - 8.35-8.45 -550 degrees - peak list.xlsx'};

samples(3).name = 'BH3-5.17';
samples(3).EG   = { ...
  'TSH BH3 5.17-5.20 A_ethylenglycol_peak list.xlsx', ...
  'TSH BH3 5.17-5.20 B_ethylenglycol_peak list.xlsx'};
samples(3).H550 = { ...
  'TSH BH3 5.17-5.20 A_550 degrees_peak list.xlsx', ...
  'TSH BH3 5.17-5.20 B_550 degrees_peak list.xlsx'};

samples(4).name = 'BH3-6.35';
samples(4).EG   = { ...
  'TSH BH3 6.35-6.40 A_ethylenglycol_peak list.xlsx', ...
  'TSH BH3 6.35-6.40 B_ethylenglycol_peak list.xlsx'};
samples(4).H550 = { ...
  'TSH BH3 6.35-6.40 A_550 degrees_peak list.xlsx', ...
  'TSH BH3 6.35-6.40 B_550 degrees_peak list.xlsx'};

%% ====== PROCESSING (replicates -> mean ± std) ======

all_results = table();     % replicate-level %
mean_results = [];         % per-sample mean
std_results  = [];         % per-sample std

for i = 1:numel(samples)
    rep_vals = [];  % rows = replicates, cols = [Sme Ill Kao Chl]
    for r = 1:numel(samples(i).EG)
        % Load peak lists (column number indexing; header names irrelevant)
        EG   = readtable(samples(i).EG{r},   'VariableNamingRule','preserve');
        H550 = readtable(samples(i).H550{r}, 'VariableNamingRule','preserve');

        % Sanity check: make sure table has enough columns
        minCols = max([col_tth, col_area, col_height]);
        if width(EG) < minCols || width(H550) < minCols
            error('Table in %s or %s has fewer than %d columns. Check col indices.', ...
                samples(i).EG{r}, samples(i).H550{r}, minCols);
        end

        % ===== 1) Cross-scan scaling using illite 001 (10 Å) =====
        ill_EG   = getAreaBy2Theta_idx(EG,   col_tth, col_area, tth_ill, win_ill);
        ill_H550 = getAreaBy2Theta_idx(H550, col_tth, col_area, tth_ill, win_ill);
        scale = 1; if ill_H550 > 0, scale = ill_EG / ill_H550; end

        % ===== 2) Areas from target reflections =====
        % Smectite (EG 17 Å)
        sme_area = getAreaBy2Theta_idx(EG,   col_tth, col_area, tth_sme, win_sme);

        % Illite (EG 10 Å) — use the same area we used for scaling
        ill_area = ill_EG;

        % Kaolinite 001 at 7 Å = EG − (scaled H550) to remove chlorite at ~7.1 Å
        kao_EG   = getAreaBy2Theta_idx(EG,   col_tth, col_area, tth_kao, win_kao);
        kao_H550 = getAreaBy2Theta_idx(H550, col_tth, col_area, tth_kao, win_kao);
        kao_area = max(kao_EG - scale * kao_H550, 0);

        % Chlorite 003 at 4.75 Å = scaled H550 residual
        chl_H550_raw = getAreaBy2Theta_idx(H550, col_tth, col_area, tth_chl, win_chl);
        chl_area     = scale * chl_H550_raw;

        % ===== 3) Biscaye weighting -> percentages =====
        [Sme, Ill, Kao, Chl] = biscuit2pct(sme_area, ill_area, kao_area, chl_area, ...
                                           k_sme,    k_ill,    k_kao,    k_chl);

        rep_vals = [rep_vals; Sme, Ill, Kao, Chl];

        % Store replicate-level
        all_results = [all_results; table( ...
            string(samples(i).name), r, Sme, Ill, Kao, Chl, ...
            'VariableNames', {'Sample','Rep','Smectite','Illite','Kaolinite','Chlorite'})];
    end

    % Per-sample mean and std across replicates
    mean_results = [mean_results; mean(rep_vals, 1, 'omitnan')];
    std_results  = [std_results;  std(rep_vals, 0, 1, 'omitnan')];
end

% Wrap up as tables (row names = sample names)
mean_tbl = array2table(mean_results, 'VariableNames',{'Smectite','Illite','Kaolinite','Chlorite'}, ...
                       'RowNames', {samples.name});
std_tbl  = array2table(std_results,  'VariableNames',{'Smectite','Illite','Kaolinite','Chlorite'}, ...
                       'RowNames', {samples.name});

%% ====== PLOTS & EXPORTS ======

% Stacked bar of per-sample averages
figure('Color','w'); 
bar(mean_tbl{:,:}, 'stacked', 'LineWidth', 1.2);
colormap([0.3 0.6 0.9; 0.9 0.6 0.0; 0.2 0.8 0.4; 0.6 0.3 0.7]); % Sme, Ill, Kao, Chl
set(gca,'XTickLabel',{samples.name},'FontSize',12,'FontWeight','bold');
ylabel('Clay mineral content (%)','FontSize',12);
xlabel('Sample','FontSize',12);
ylim([0 100]); grid on;
legend({'Smectite','Illite','Kaolinite','Chlorite'},'Location','eastoutside');
title('Clay mineral assemblages (EG + 550°C; fixed reflections; Biscaye weights)','FontSize',14);

% Exports
writetable(all_results, 'clay_results_replicates_Biscaye.csv');
writetable(mean_tbl,    'clay_results_means_Biscaye.csv', 'WriteRowNames',true);
writetable(std_tbl,     'clay_results_std_Biscaye.csv',   'WriteRowNames',true);

disp('Saved: clay_results_replicates_Biscaye.csv, clay_results_means_Biscaye.csv, clay_results_std_Biscaye.csv');

%% ====== LOCAL FUNCTIONS (must be at end for R2020b) ======

function A = getAreaBy2Theta_idx(tbl, col_tth, col_area, center_tth, half_window)
% Returns the maximum INTEGRATED AREA within a 2θ window using COLUMN INDICES.
% tbl: table; col_tth: column index for 2θ; col_area: column index for area
    tth  = tbl{:, col_tth};
    area = tbl{:, col_area};
    mask = abs(tth - center_tth) <= half_window;
    if any(mask)
        A = max(area(mask));   % take dominant peak in window
    else
        A = 0;
    end
end

function [Sme, Ill, Kao, Chl] = biscuit2pct(sme_area, ill_area, kao_area, chl_area, k_s, k_i, k_k, k_c)
% Biscaye weighting -> normalize to % of total clay
    w_s = sme_area * k_s;
    w_i = ill_area * k_i;
    w_k = kao_area * k_k;
    w_c = chl_area * k_c;
    total = w_s + w_i + w_k + w_c;
    if total <= 0
        Sme = NaN; Ill = NaN; Kao = NaN; Chl = NaN;
        return;
    end
    Sme = 100 * w_s / total;
    Ill = 100 * w_i / total;
    Kao = 100 * w_k / total;
    Chl = 100 * w_c / total;
end
