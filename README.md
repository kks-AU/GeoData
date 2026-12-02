# GeoData

Geotechnical research data portal by Kenny K. Sørensen, Aarhus University.

Private development repository. Publication is not enabled. The portal includes:

- A catalogue of test sites and laboratory studies.
- Hinge: 61 mapped investigation locations from the existing QGIS project, a selectable map, measurement profiles, paged tables, and CSV downloads.
- Links to the existing triaxial rate-test viewer, rate-analysis page and Zenodo dataset (DOI 10.5281/zenodo.22793529).

## Preview

**[Open the GeoData viewer locally](http://127.0.0.1:8765/)** · **[Open the Hinge map](http://127.0.0.1:8765/#hinge)**

These links open the viewer on your own computer, including when clicked from this GitHub README. First start the server from your cloned repository:

```sh
cd /Users/au232213/Documents/GitHub/GeoData
python3 serve.py
```

Keep the terminal running while using the viewer. GitHub Pages is not enabled; these are local links, not a hosted website.

Open `index.html` directly in a browser to use the catalogue, map, embedded tables, plots and CSV downloads. No external JavaScript libraries or network connection are required for the Hinge viewer. External study links need internet access.

To use original PDF, Excel and data file links on the computer with the Hinge research folders:

```sh
python3 serve.py
```

Open the printed local URL. The server binds to loopback only and allows only the source files referenced by the viewer. Keep this directory in `2026 Phd Fissured clays/outputs/GeoData`, next to the original workspace layout, or update `SITE` in `serve.py` for another computer. Ctrl+C stops it. Original PDFs and spreadsheets are not bundled; OneDrive placeholders must be downloaded locally.

## Data and provenance

Coordinates and investigation categories are from `Site investigation/QGIS` in the Hinge test-site folder. CRS: ETRS89 / UTM zone 32N, EPSG:25832. The source CSV field names Longitude/Latitude actually contain easting/northing in metres. The site boundary is exported from the original shapefile. The map combines the QGIS vectors with a 2400 × 1320 pixel GeoDanmark / Datafordeleren Ortofoto forår snapshot, downloaded from the updated QGIS connection on 2 December 2026. Its extent is E 564785–564945 m, N 6249480–6249568 m in EPSG:25832. The retrieval date is not the aerial survey date. The saved image works offline; it does not refresh or add detail when zoomed. Keep `assets/hinge_orthophoto.png` alongside the viewer. No API key is stored in this repository.

Symbols use the QGIS colours, shapes and layer precedence: yellow downward CPT triangles, green SCPT/DMT hexagons, grey pile circles/squares, and borehole subtypes. Toggle Orthophoto, Grid, Labels and individual QGIS symbol layers in the viewer. When a point belongs to multiple layers, the first enabled layer in QGIS order supplies its marker. Marker sizes are adapted for browser interaction. `map-config.json` records the sanitized imagery metadata, symbols and layer membership.

Measurements are copied from the existing `outputs/hinge_profiles/data` extraction. The HTML embeds these rows, so tables, plots and CSV downloads work directly from a local file or a static web host. They remain working research data and have not received a new scientific validation in this portal task.

Identifier matching removes punctuation and spaces. SCPT1/DMT1 and SCPT2/DMT2 use combined locations explicitly present in QGIS. DMT1a and records labelled Test pile area are unassigned. Blank trailing CSV rows are ignored. No location or specimen relation is inferred from proximity.

File associations come from recorded source paths or identifier matches in filenames; the UI distinguishes these. Filename matches are candidates and must be checked for specimen and depth. Several reports contain multiple boreholes and may not have a borehole-specific filename. No link means no matching file was established, not that data do not exist.

The original QGIS project contains Dataforsyningen service credentials and is excluded. No credentials, original reports or spreadsheets are included. No general reuse licence has been assigned to the Hinge data. Refer to the rate-test dataset for its own licence and citation.

## Extending the catalogue

Add a card for each test site or lab study. Keep study-specific identifiers, provenance, units, missing data and citation information visible. Existing published studies should link to their canonical viewer and dataset instead of duplicating them.

`template.html` is the viewer source; `data.json` is the extracted map/data bundle. To refresh after rerunning `build.py`, replace `__DATA__` in the template with the JSON bundle (escaping `</` as `<\/`). The build requires the original workspace and uses the bundled QGIS boundary export. Running `python3 build.py` refreshes the HTML as well. Publication and a link from the existing portal can be added after the content is reviewed. A private GitHub repository does not by itself guarantee a private GitHub Pages website.
