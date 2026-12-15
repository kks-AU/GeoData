# GeoData

Geotechnical research data portal by Kenny K. Sørensen, Aarhus University.

Public research repository and GitHub Pages viewer.

**[Open the public GeoData viewer](https://kks-au.github.io/GeoData/)** · **[Open the public Hinge viewer](https://kks-au.github.io/GeoData/#hinge)**

The public viewer includes maps, data plots, CSV exports and the Google Earth fly-in. Original research-file links require the local companion server.

**[Open the GeoData viewer locally](http://127.0.0.1:8765/)** · **[Open the Hinge map and profiles](http://127.0.0.1:8765/#hinge)**

Start the viewer from the cloned repository before clicking these links:

```sh
cd /Users/au232213/Documents/GitHub/GeoData
python3 serve.py
```

Keep the terminal running. These links open a server on your own computer, not a hosted website. Alternatively, open `index.html` directly: the map, depth profiles, comparisons, tables and CSV downloads work offline. Keep the `assets` directory next to it. Original research-file links require the local server.

## Hinge overview and one plotting workspace

The overview shows the QGIS site outline and the internal divider. Zone A is west of the divider (51 mapped locations), and Zone B is east (10). The zone polygons are constructed from that outline and divider, extended by the small digitization gaps to intersect the outline. No east/west easting threshold is substituted for the QGIS divider.

All location and profile selection controls sit **beside the single plot**, below the overview. There are no separate individual-test or comparison plotting sections.

1. Choose **Full site**, **Zone A · west**, or **Zone B · east** in the plotting sidebar. Full site includes the two explicitly unlocated Hinge study records; zone presets include only confirmed mapped locations.
2. Open **Locations** to select/deselect individual names or filter the list. A customised selection retains its area preset as a starting point. Map points also toggle the same selection.
3. Choose a **Profile**: mixed-method undrained shear strength, unit weight, bulk density, water content/Atterberg limits, seismic properties, CPT variables, OCR/K0, carbonate, strata, samples or DMT/lab variables.
4. Toggle **Test methods** to combine field and laboratory evidence in the same axes. Optional source, laboratory type/state and depth/value ranges refine the selection. Source/type/state filters affect applicable records; lab-only filters do not remove field measurements.
5. Download selected values as CSV or the plot as SVG with its legend. Values outside an imposed horizontal display range remain in the CSV and are counted in the status. The source table and file links use this same selection.

### MATLAB-style mixed profiles

The mixed strength view follows `plot_hinge_profiles.m`: CPT curves use calibrated Nkt = 5.8780146367 (39 local vane pairs); field vane results use open circles; interpreted DMT uses diamonds; intact triaxial compression/extension and DSS use separate symbols. CPT net resistance is shown on a linked upper axis. Strength curves start at 3.2 m with positive net resistance; the default strength window is 0–450 kPa and can be changed. Anders/Mark imposed-pressure strengths are excluded by default, as in MATLAB; an explicit checkbox includes them. Non-intact lab strengths are excluded from this profile.

Unit-weight/bulk-density profiles combine measured classification and intact specimen values with separate CPT and Vs correlations. Natural water content is taken from classification records; specimen initial water contents are not substituted for in-situ values. Paired wP–wL values are linked. Identical discrete values at the same location/depth/method are collapsed for drawing only, and the CSV retains their combined source references.

`site_analysis.py` ports the equations and exclusions in the earlier MATLAB script. The calculated fields were checked against all 6,298 rows in its processed CPT output. The same saved Nkt is also applied to TFCPT1–10: this extends the original six-sounding analysis and is identified in the assumptions. Adopted stresses use γ = 19 / 16.6 kN/m³, interface 3.2 m and GWT 0.8 m. CPT OCR/K0 use the MATLAB clay screen and provisional φ′ = 25°. Correlations are distinguished from measured results and do not replace the assumed unit-weight profile.

**DMT1a** and **Test pile area** have no inferred map coordinates. They can be selected individually and are included in Full site, but are excluded from Zone A/B presets.

## Included source data

| Dataset | Imported records | Source / coverage |
| --- | ---: | --- |
| CPT / CPTu | 19,532 | TFCPT1–10, TSH.CPT1–4, SCPT1–2; full workbook resolution |
| SCPT seismic | 19 | Existing SCPT1–2 extraction, Vs and derived G0 |
| DMT raw | 74 | DMT1, DMT1a, DMT2; original qualifiers retained |
| DMT interpreted | 74 | Existing analysis, assumptions and exclusions identified |
| Vane | 63 | 61 GeoGIS results and two AGS results |
| Classification | 433 | 193 AGS, 80 GeoGIS, 160 supplementary compilation records |
| 2019 strata intervals | 23 | 11 GEUS (T) and 12 Rambøll (X) intervals; selectable separately |
| Strata boundaries | 9 | GeoGIS M observations; not treated as intervals |
| 2017 sample descriptions | 201 | AGS sample depths and descriptions |
| Laboratory summaries | 50 | Triaxial, DSS, ring shear, oedometer and index properties from the site compilation |
| Laboratory inventory | 43 | Study/sample test-availability flags; not numeric results |
| Calcite / carbonate | 85 | Existing extracts plus 26 AGS carbonate records |

Additional laboratory-property and oedometer extracts are retained. **Record counts are source rows, not independent test counts.** The supplementary classification grid includes missing results, and laboratory compilations can repeat values from other sources. Keep source filters and specimen identities in mind when comparing. Raw laboratory acquisition curves remain linked source files; this edition imports laboratory summary results and inventory, not every stress–strain or oedometer acquisition series.

### 2017 stratigraphy limitation

Neither supplied 2017 AGS export contains a `GEOL` table. The viewer therefore shows sample descriptions at their recorded depths and links the original PDF logs; it does not invent continuous 2017 strata intervals from sample descriptions. To add numeric interval logs for those boreholes, export `GEOL` or supply a checked interval transcription from the PDFs. The files' dictionary definitions mention fissures and indurations, but no populated `FISS` or `INDU` groups are present.

The later `91011_gg2020_export_v12.ags` is used. The earlier export is not appended, because it repeats the same physical records with different internal sample IDs. The 2019 GeoGIS classification export is included once, avoiding its duplicate in the later classification folder.

### Units, qualifiers and laboratory comparisons

- Coordinates: ETRS89 / UTM zone 32N, EPSG:25832. The original columns named Longitude/Latitude contain easting/northing in metres.
- Depth increases downward from ground level. Ground-level metadata, when available, retain their source.
- CPT qt/qc/u2 use MPa; fs is converted from MPa to kPa. Negative measurements are retained. Cached formula errors stay missing.
- AGS water content and Atterberg limits use percent. PI is calculated only from paired numeric wL/wP values in the same record; the reported PI remains separate. Two source records have inconsistent reported PI values.
- DMT `>20` and rupture qualifiers remain in the tables. Flagged readings are excluded from numeric profiles and derived results; raw numeric A readings remain available. Existing interpretation assumptions and field-equipment notes are in `inputs/EXTRACTION-NOTES.txt`.
- Laboratory sample state, test type, laboratory, imposed consolidation pressure and yield stress remain separate. Imposed triaxial pc is not natural preconsolidation stress. Lab strengths at different consolidation histories are not interchangeable in-situ strength measurements.
- Source filenames establish candidate links only; recorded source links and shared PDF reports are labelled separately.

## Original file links

The loopback-only server allows only source files referenced by the viewer. It finds the current Hinge folder on this computer without requiring the Git clone to live next to it. For another source location:

```sh
python3 serve.py --site "/path/to/Test site Hinge - high plasticity clay"
```

Or set `GEODATA_HINGE_ROOT`. OneDrive placeholders must be available locally. Original PDFs, workbooks, raw acquisitions and the QGIS project are not bundled. The QGIS project contains service credentials and is excluded.

## Rebuild and validation

The static viewer needs no installation. To re-import the original sources, use Python 3.10+ and install `requirements.txt` in your own environment, then:

```sh
python3 build.py --site "/path/to/Test site Hinge - high plasticity clay"
python3 -m unittest discover -s tests -v
```

`import_hinge.py` reads source files without modifying them. `inputs/extracted/` and `inputs/processed_dmt.csv` preserve earlier extraction inputs; their notes document assumptions. The AGS/GeoGIS/CPT workbooks and laboratory summary are read directly. `data.json` is the generated data/provenance snapshot; `template.html` generates `index.html`. `map-config.json` contains sanitized symbol and imagery metadata. `site_analysis.py` adds the QGIS zone polygons and MATLAB-style derived CPT/Vs profiles; `inputs/calibration_pairs.csv` preserves the earlier calibration pairs. Tests check source counts and values, CPT unit conversion, strata systems, AGS duplicate avoidance, laboratory states, reported PI, DMT exclusions and embedded-data consistency.

## Orthophoto and other studies

The 2400 × 1320 pixel GeoDanmark / Datafordeleren Ortofoto forår snapshot was retrieved on 2 December 2026. Bounds: E 564785–564945 m, N 6249480–6249568 m in EPSG:25832. This is a fixed image; retrieval date is not flight date. Zooming does not request new imagery. No API key is stored here.

- [Triaxial rate-test viewer](https://kks-au.github.io/triaxial-rate-test-data/)
- [Rate analysis](https://kks-au.github.io/triaxial-rate-test-data/rate-analysis.html)
- [Rate-test dataset and citation: DOI 10.5281/zenodo.22793529](https://doi.org/10.5281/zenodo.22793529)
- [GeoTeaching](https://kks-au.github.io/GeoTeaching/)

The Hinge tables are working research data with no general reuse licence assigned in this repository. Other studies retain their own licences and citations. 

### Southwest–northeast cross sections

Below the shared profile plot, select Zone A or Zone B for a southwest–northeast projection through the zone area centroid, parallel to the longest Zone A site boundary. The adjacent Eocene boundary map colours included BHs/CPTs and interpolated shading by boundary elevation (m DVR90). An optional maximum perpendicular-offset filter limits the section and its map; excluded locations remain faintly visible. The view selector switches to a rotatable full-site 3D terrain/Eocene model, which uses both zones independently of section selections and offset filtering. Terrain uses all eligible ground levels; boundary depth uses valid picks. Inverse-distance weighting (power 2) is restricted to the data convex hull and site zones. These are provisional surfaces, not surveyed terrain. Boundary edits update both views. The main overview has no section lines or yellow selection rings. Zone A includes eight boreholes and ten CPT/SCPT locations; Zone B includes two boreholes and six CPTs. The two displayed layers are **Clay till / fill** and **Eocene / Søvind Marl**. Three borehole boundaries are the recorded GEUS basal Eocene interval tops (2.8, 3.4 and 3.25 m); seven more are the overview’s “Depth to Eocene clay” values. These boundary picks do not invent continuous 2017 AGS geology.

Terrain levels come from `Test site hinge_overview_v4.xlsx`, column I in **Boreholes** and **CPTU SCPT**, explicitly labelled **DVR90**. Every section location has a matched terrain level with sheet, row and cell provenance. Elevation = ground level minus investigation depth. The precise 2019 GeoGIS boundary depth takes precedence over the overview’s rounded depth (3.25 m versus 3.3 m at TSH.B3-A).

CPT section picks use the start of a **settled Ic regime near 3**, after the transition and overshoot. Working tolerances: 0.25 m median bins; ≥80% of bins in a 2 m window in **2.8–3.2**, |Ic slope| ≤0.05/m, and ≥75% in band in the next 2 m. If no Ic candidate qualifies, use a **steadily rising measured qc** alternative: ≥0.1 MPa/m in each of two successive 2 m windows, R² ≥0.7 for the first 2 m and whole 4 m, and ≥80% non-decreasing first-window steps with 0.05 MPa tolerance. Search 1–8 m; no pick if neither qualifies. Ic takes precedence; CSV exports retain both candidates and the selected criterion. The settled-Ic rule places TSH.CPT2 at 3.5 m, consistent with the annotated example. These are working interpretation tolerances, not a geological formation classifier. Borehole boundaries remain recorded observations; all elevations use the overview’s DVR90 terrain levels.

All eligible locations in each QGIS zone are projected to their mean northing; the overview shows the line and perpendicular offsets. Offsets and source links are listed. Dashed terrain/boundary connectors are schematic interpolation in projection; no continuous geological surface is asserted. Columns end at the recorded investigation depth. Section controls are independent of depth-profile controls. Exclude individual investigations, export picks and terrain/boundary elevations as CSV, or export the section as SVG. User edits last for the browser session; export CSV to retain them.

### Google Earth export

[Download Hinge boundaries, test piles and CPT locations](exports/Hinge_boundaries_piles_CPT.kml). Download the raw KML from GitHub and open it in Google Earth. Separate folders contain the site outline and zones, 8 bored test piles, 2 driven test piles, 17 CPT locations and 2 combined SCPT/DMT locations. Coordinates are transformed from EPSG:25832 to WGS84; features clamp to Google Earth terrain. Rebuild with `python3 scripts/export_hinge_kml.py` using the installed QGIS/GDAL executable.

### Hinge fly-in video

Above the Hinge site overview, expand **Watch the Hinge test site fly-in** to play or download the Google Earth animation. Playback starts on request; the MP4 is not preloaded. Keep `assets/hinge-fly-in.mp4` with the viewer. Restart `serve.py` after this update so its asset route is available.

### MATLAB verification (4 December 2026)

The [MATLAB script](matlab/hinge_profiles/plot_hinge_profiles.m) and portable `data/` inputs cover TFCPT1–10, TSH.CPT1–4 and SCPT1–2: 19,532 rows, including source-measured qc. The normalized Ic/SBTn equations are unchanged; the section boundary rule now detects steady regimes as described above. Run the script to recreate the profiles and export [boundary candidates and criteria](matlab/hinge_profiles/cpt_sbt_boundaries.csv). [All-CPT SBT profiles](exports/Hinge_all_CPT_SBT_profiles.png) were regenerated in MATLAB R2025b. Every Ic/SBTn row and all sixteen boundary results are checked against the viewer calculation. The original workspace copy of the MATLAB and extraction scripts is updated too.

The settled-regime revision was rerun in MATLAB R2025b and checked against all sixteen viewer picks. Twenty-three checks pass, including overshoot rejection, sustained qc growth, short-peak rejection and no-pick cases. Both Ic and qc candidate depths and the selected criterion are retained in the boundary CSV.

TFCPT8 has a user-reviewed boundary at **3.0 m depth / 54.9 m DVR90**, based on the steady rise in measured qc. `matlab/hinge_profiles/data/section_reviews.csv` preserves this review for future rebuilds. The automatic 6.75 m candidate is retained separately; reviewed picks use square markers and an explicit criterion label. MATLAB retains automatic results in `cpt_sbt_boundaries.csv` and exports the adopted interpretation in `cpt_reviewed_boundaries.csv`.

### Swell-test K0

The K0 profile includes separately selectable 1D swell (4 values, overview v4 `Lab test data!BF33:BF36`) and triaxial swelling-stage interpretations (8 values, `AN50:AN57`). Cached workbook results are retained with sample, depth, source row and method. The workbook interprets K0 as `(3 p′swelling / σ′v0 − 1)/2`, using its adopted effective vertical stress. These are swell-based interpretations, rather than direct in-situ horizontal stress measurements. Three qualified BF entries (rows 47–49) are retained as reported strings, not plotted as exact values. MATLAB receives the same twelve numeric results through `data/swell_k0.csv`.

Plot styling prioritises laboratory observations: white-filled markers with stronger outlines are drawn above curves and field markers. K0 uses teal DMT diamonds, blue open 1D swell squares and orange open triaxial swell triangles; SVG exports retain the same styling.

Methods and assumptions appear in a collapsible section below the parameter–depth plot. Its content follows the selected parameter and enabled methods, including density/unit-weight correlations, CPT and DMT K0/OCR equations, swell interpretations, stress assumptions, units and validity screens.

Effective strength plots **p′–q** and **s′–t** use overview v4 effective stresses at failure; no full stress paths or fitted envelope is implied. Intact compression, intact extension, intact drained and reconstituted compression are separate selectable series. Composite reconstituted material remains unlocated with its reported depth ranges; Full site includes it, while zone and numeric depth filters do not invent an assignment. Point numbers link to a table below the plot containing the original laboratory number, specimen state, wL and calcite values; qualified text is retained and missing entries show —.

The **τ–σ′n** view combines triaxial failure Mohr semicircles with four DSS points and nine residual ring-shear stress pairs (three specimens, each at 25/50/100 kPa). Direct shear is not converted into triaxial p′–q. DSS values use AP/AO at 15% shear strain; source notes flag unusual results. Ring-shear remoulded and reconstituted states remain separate. Numbers D01–D04 and R01a–R03c link to the specimen key below; CSV distinguishes Mohr-circle geometry from direct points. No failure-plane angle or shared peak/residual envelope is assumed.

The parameter menu is condensed: bulk density, sample descriptions, stratigraphy, lab yield stress and imposed consolidation pressure are removed from the menu. Individual CPT and DMT variables are replaced by three shared-depth multiplots: **DMT KD/ED/ID**, **CPT Qtn/Fr/Bq/Ic/SBTn**, and **CPT u₂/fs/qt**. Location colours and depth limits are shared across each group; horizontal axes have separate units/scales. All normalized CPT panels use linear horizontal axes. CSV exports identify each panel and its units; the SVG contains the whole grouped plot. Underlying source data and the geological cross sections remain available.

Correlation sources and local assumptions are listed in [REFERENCES.md](REFERENCES.md) and linked beneath each relevant parameter plot.

## Hinge topic pages

The Hinge viewer now has seven separately addressable pages. Area and individual-location selections carry between the plotting pages:

- [Site overview](https://kks-au.github.io/GeoData/#hinge/site): investigation locations, zones, the QGIS DHM 0.5 m contour snapshot, Denmark locator and fly-in.
- [Engineering Geology](https://kks-au.github.io/GeoData/#hinge/geology): supplied Simonsen (2018) succession and GEUS Geoatlas geomorphology figures, plus the existing southwest–northeast cross sections.
- [Soil composition](https://kks-au.github.io/GeoData/#hinge/composition): calcite profiles and a pore-water Mg/Na/K/Ca results table. Five supplied SEM images and the XRD patterns/mineralogy are included; additional chemical composition can be added later.
- [State and Index properties](https://kks-au.github.io/GeoData/#hinge/state): water content/Atterberg limits, unit weight, Casagrande chart and adopted pore-pressure/vertical-stress profiles.
- [Engineering properties](https://kks-au.github.io/GeoData/#hinge/engineering): remaining profiles and effective-strength plots, including the CPT soil-behaviour chart split into Clay till / Fill and Eocene / Søvind Marl.

`site_pages.py` reads `Plots/Plots of results_Hinge_v2.xlsx`, `Soil comp!B73:H79`: four pore-water samples at 6, 7, 12 and 14 m. Their A1/A2 area attribution is retained without assigning coordinates or equating that label with the QGIS zones. Select Full site to include them. These are four measured cations, not a complete ionic analysis or measured salinity. SCPT1 already had 1,100 CPTu readings and ten seismic intervals; the seismic intervals are now re-read directly from the tabulated source, retaining midpoint depths and averaging upper/lower source unit weights for G0.

The CPT classification chart uses **Qt with n=1** and Fr, overlaid on the supplied high-resolution Craig’s Soil Mechanics (9th edition), Figure 6.9. The original 5902 × 3559 TIFF is converted losslessly to web-compatible PNG; the plot frame is calibrated independently of the surrounding text. Its original logarithmic axes are retained; **normalized depth-profile panels remain linear**. Layer splits use adopted section picks (including the TFCPT8 review), with the same steady-regime interpretation for other soundings. TFCPT9 has no accepted pick and is omitted from this two-layer chart, remaining available in depth profiles. Outside-frame values remain in CSV. Casagrande IP is calculated only from wL and wP in the same record; reported PI remains unchanged.

The terrain layer is a transparent WMS snapshot from the QGIS DHM 0.5 m contour connection, retrieved 4 December 2026 over the orthophoto extent. No service credentials are bundled. The WMS image does not establish an elevation datum; cross sections continue using overview DVR90 levels. Regional Denmark map: owner-supplied figure showing near-surface Eocene-clay bands and the test site circled near Randers. Supplied regional geology images retain their captions and credits; their pixels are not used to infer site boundaries.

SCPT0 is the distinct 9 July 2018 investigation (Geo project 92151.14, overview CPTU SCPT row 23). It adds **2,281 raw cone readings and 38 left/right-mean seismic depths**. As authorized by the site owner, **a=0.75**, matching SCPT1/2, gives qt=qc+0.25u₂. Its terrain proxy is SCPT1’s **57.9 m DVR90**; no nearest-location relationship can be established without SCPT0 coordinates. SCPT0 remains unlocated with no confirmed zone, available under Full site; it is not placed arbitrarily on the map or cross-section projection. Cone results use reported penetration length as nominal depth without inclination correction (recorded inclinations reach about 8.9°). The two-layer CPT chart includes its inferred 3.25 m boundary; qt, stress normalization and this boundary remain assumption-dependent. Seismic Vs is the arithmetic mean of corresponding left/right results; G0 uses the source γ=18 kN/m³. Individual source Gmax values remain in the records. Portable MATLAB inputs also include SCPT0 and the seismic plots include SCPT0–2.

The GEUS geomorphology map now marks the owner-specified site location, matched from the annotated screenshot. This regional marker is indicative, not a surveyed footprint. Pore-water chemistry is presented as a four-sample table with reported totals, provenance and CSV download; it is no longer a depth-chart option.


## SEM and XRD

[SEM gallery](https://kks-au.github.io/GeoData/#hinge/composition/sem-panel), [XRD sample plots](https://kks-au.github.io/GeoData/#hinge/composition/xrd-panel) and [MATLAB mineralogy](https://kks-au.github.io/GeoData/#hinge/composition/mineral-interpretation) are on Soil composition. The five SEM TIFFs are converted losslessly to full-resolution PNG, with instrument strips and scale bars intact. The Word overview identifies TSH B3-C at **3.7 m for Cryo SEM**, **6.3 m for sample1-1_013** and **3.8 m for so-03_035**. The gallery keeps dry and cryo preparation separate; images open at full resolution.

`mineralogy.py` imports **40 XRD scan workbooks / 18,824 measured points**: four sample depths, A/B replicates and bulk, water saturated, ethylene glycol, 350°C and 550°C treatments. One selectable sample is shown at a time; all selected conditions overlay on a common 0–100% axis and replicates retain solid/dashed line styles. Angle range, replicate, treatment and optional source-background subtraction can be changed. By default Irel=100 I/Imax, with Imax calculated independently for each scan in the displayed angle range. No smoothing is applied. Displayed values can be exported as CSV with raw counts, fitted background, normalization maximum and exact source rows; plots export as standalone SVG.

[XRD_analysis.m](matlab/mineralogy/XRD_analysis.m) implements the default Bjørslev calculation. Run it in the Hinge XRD folder or set GEODATA_HINGE_ROOT to the site folder for the repository copy. It checks all 11 examples in Bjørslev regneark/XRD eksempel.xls (Data, table 3) before integrating eight raw EG scans. Rebuild the viewer after regenerating the CSV files.

The workbook supplies the calibration. The integration windows and quality checks are analysis choices. A straight line through the edge medians defines the background. The 17 Å window starts at 4.10° to avoid the intense low-angle signal. Negative net areas contribute zero. Smectite, illite and combined kaolinite plus chlorite use factors of 1, 2.5 and 0.9. The 5 and 4.7 Å areas determine a provisional split. Only BH3-6.35 passes the screen in both replicates. The plotted peak-list candidates are independent of these integrations.

A/B sample standard deviations quantify repeatability only. Baseline choice, overlapping reflections and preferred orientation introduce additional uncertainty. Percentages describe the selected clay assemblage. Workbook agreement checks arithmetic only. The previous Awadalkarim 2011 reproduction attempt remains unresolved.

The importer checks Bjørslev estimates against the raw EG scans and the [Biscaye](matlab/mineralogy/XRD_analysis_Biscaye.m) and [unweighted](matlab/mineralogy/XRD_analysis_no_scaling.m) alternatives against peak lists. All three scripts and nine CSVs are in `matlab/mineralogy/`. Original scans and peak lists remain linked through the local server. Borehole suffixes are retained only when specified by the source.

The site now includes separate Literature and Parameter overview pages. Published-paper links point to AU Pure/ResearchGate records where identified; student projects are bibliographic references only. The Søvind Marl overview reports screened record-level ranges and medians, with counts, source fields and depth coverage in CSV. Measured values, correlations, clay interpretations and unlocated area chemistry are identified separately; missing site-wide parameters remain unquantified. XRD now uses one selectable sample and overlaid conditions with candidate peak labels. Interpretation uncertainty includes systematic method effects beyond the A/B repeatability statistics. Site overview uses the owner-supplied Google Earth screenshot with the Hinge location labelled. The original regional Eocene-clay map is retained on Engineering Geology. Terrain contours display the original QGIS WMS snapshot without added styling or elevation labels.

The regional Eocene-clay figure on Engineering Geology is extracted directly from Simonsen & Sørensen (2018), Figure 1 (539 × 821 pixels). Site overview uses the supplied Google Earth screenshot. Terrain contours retain the unmodified QGIS WMS snapshot.


### Scientific figure presentation

The plotting pages use white backgrounds, Arial/Helvetica text, framed axes with inward ticks, consistent mathematical subscripts, and optional horizontal gridlines (off by default). CPT/DMT panels share depth ticks and use panel letters. Location colours and line patterns remain stable when filtering; open laboratory markers are drawn over the continuous field curves. XRD condition keys sit below the data.

Use **Expand figure** beside the main plot to inspect a multipanel figure across the available window. Its **Download SVG** button exports the same selected data as the standard SVG button, with editable text, vector traces, wrapped legends and selection information. Effective-strength exports also include aligned specimen references, state, water-limit and calcite columns below the figure. The original measurements, reductions, exclusions and axis scaling conventions are retained; no smoothing or downsampling is introduced.

The presentation follows the axis, typography and accessibility principles in the [Nature research figure guide](https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/). Final dimensions, type size and file format should be set for the receiving journal.


### Equations and mathematical notation

Methods and assumptions use native MathML with the bundled **STIX Two Math** font: stacked fractions, roots, powers, primes and indexed variables. Variables use mathematical italic letters; function names, descriptive indices and units remain upright. Equations are numbered within each methods panel. The same notation is used in parameter headings, specimen-table headings and plot labels. XRD normalization equations remain in the existing methods dropdown; the two mineralogy interpretations have their own calculation dropdown.

The equation renderer transcribes the existing CPT, DMT, geostatic-stress, swell, triaxial/Mohr, plasticity and XRD relationships; it does not calculate plotted values. All 48 existing data/reduction checks pass. The original STIX font and SIL Open Font License are retained in `assets/fonts/`. SVG downloads embed the font to preserve mathematical glyphs when transferred to another computer.


### Field-vane sensitivity

Engineering properties includes **Sensitivity · field vane**, calculated as peak vane strength divided by residual/remoulded vane strength for the same source row in `A070212_Vingeforsøg.xlsx` (`Vingeforsøg`, columns H/K). The 60 valid pairs cover TSH.B1-A, TSH.B2-A and TSH.B3-A, all in Zone A, at depths 0.3–10.7 m. The stone-qualified 0.7 m record at TSH.B2-A has no residual value and is excluded; the coverage dropdown identifies it. Qualified, missing, non-positive and non-finite strengths cannot produce a plotted ratio.

The plot uses dimensionless sensitivity, open location-coloured symbols and the existing area, location and depth filters. CSV and SVG export and the expanded figure view are supported. CSV records retain both strengths, the recalculated ratio, reported sensitivity and original source cells. The source `Crv` field is labelled as residual strength (c_fvr); its original field name and value are preserved.


Parameter–depth plots include a dashed horizontal reference for the **top of Eocene clay at 3.2 m below ground**. Each CPT/DMT depth panel has the same reference; the legend identifies it below the graph. The line appears when 3.2 m is within the displayed depth interval and is retained in expanded views and SVG exports. It is a display reference and adds no source or CSV measurements.

### Oedometer and triaxial response curves

Engineering properties includes first-reported-stage `cv` and `k` depth profiles (11 tests), oedometer compression curves (`ε100` or derived void ratio against effective vertical stress), and numerical triaxial p′–q, s′–t, stress–strain and pore-pressure-change curves (25 specimens; 563,388 numerical records). Study, location, specimen and state selections share one plot. Stress paths can use a common signed axial-strain colour scale; CSV and SVG export and the expanded figure retain the selected view. Compression stress axes can be logarithmic or linear.

`lab_response.py` reads original sources without modifying them. Oedometer coefficients come from the first PDF stage reporting both coefficients; preceding blank/uninterpretable stages are retained in provenance. Compression points use reported stage tables, with 21A/21B compression stages from the original workbooks. Void ratio is derived from the same specimen’s initial void ratio and reported ε100; 25B has no valid initial void ratio, so only its strain curve is available. The TFSP6/TFSP9 conflict in specimen 25D’s PDF header is flagged; filename and overview row 32 establish its TFSP9 association. Laboratory stress and temperature are not in-situ values.

Triaxial curves come exclusively from numerical `.xlsx`/`.xlsm` data files: GEO–COWI (2023), Mark/Anders (2018 folder), Camilla Gillibrand (2019), and Astrid/Victor (2022). GEO’s source-defined shear row limits and height-corrected strain are retained. The other series use their recorded shear sheets / documented shear-sequence stages, including source pauses, rate steps and load reversals. No smoothing or downsampling. Raw source strain signs and pore-pressure changes are preserved; for drained CID, pressure change is not assumed to be excess above back pressure. The four Camilla specimens originally named Rmld are categorised as reconstituted at the site owner’s direction; original source names are retained in provenance. These laboratory identifiers remain unlocated where coordinates are unconfirmed. Each downloadable curve record identifies its source worksheet and row.

Curve assets load on demand from `assets/lab-response/`, keeping them out of the initial page payload. Rebuild these additions using `python3 lab_response.py`; the full importer also calls this extraction before the parameter overview. Original reports and workbooks remain available only through the companion local server.
