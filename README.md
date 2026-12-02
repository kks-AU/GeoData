# GeoData

Geotechnical research data portal by Kenny K. Sørensen, Aarhus University.

Private development repository. GitHub Pages publication is not enabled.

**[Open the GeoData viewer locally](http://127.0.0.1:8765/)** · **[Open the Hinge map and profiles](http://127.0.0.1:8765/#hinge)**

Start the viewer from the cloned repository before clicking these links:

```sh
cd /Users/au232213/Documents/GitHub/GeoData
python3 serve.py
```

Keep the terminal running. These links open a server on your own computer, not a hosted website. Alternatively, open `index.html` directly: the map, depth profiles, comparisons, tables and CSV downloads work offline. Keep the `assets` directory next to it. Original research-file links require the local server.

## Hinge map and depth profiles

- 61 mapped investigation locations, 41 with imported data, plus two explicitly unlocated study records.
- GeoDanmark / Datafordeleren orthophoto, QGIS symbols, and selectable symbol layers.
- Select a location for its depth profiles, recorded strata, classification, field and laboratory results.
- Choose **All available profiles** or one variable. Source, interpretation, laboratory test-type and specimen-state filters appear when relevant.
- Expand the measurement table to inspect values, qualifiers, source workbook/AGS group and original row numbers.
- Original 2017 borehole PDF logs have page links where the borehole was identified in the combined report.

### Compare locations

1. Tick **Compare** beside several location names, or use **Add to comparison** in a location's details.
2. Choose a comparison dataset and variable. All series share the same value and depth axes.
3. Set source, laboratory test type, specimen state or stratigraphic interpretation when needed. Optional depth-from/to controls set a common range.
4. Download the filtered comparison as CSV. Locations without matching numeric data are named explicitly.

Map selection does not clear the comparison. The map highlights selected comparison locations. **DMT1a** and **Test pile area** are available in the data catalogue and comparisons but have no inferred map coordinates.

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

`import_hinge.py` reads source files without modifying them. `inputs/extracted/` and `inputs/processed_dmt.csv` preserve earlier extraction inputs; their notes document assumptions. The AGS/GeoGIS/CPT workbooks and laboratory summary are read directly. `data.json` is the generated data/provenance snapshot; `template.html` generates `index.html`. `map-config.json` contains sanitized symbol and imagery metadata. Tests check source counts and values, CPT unit conversion, strata systems, AGS duplicate avoidance, laboratory states, reported PI, DMT exclusions and embedded-data consistency.

## Orthophoto and other studies

The 2400 × 1320 pixel GeoDanmark / Datafordeleren Ortofoto forår snapshot was retrieved on 2 December 2026. Bounds: E 564785–564945 m, N 6249480–6249568 m in EPSG:25832. This is a fixed image; retrieval date is not flight date. Zooming does not request new imagery. No API key is stored here.

- [Triaxial rate-test viewer](https://kks-au.github.io/triaxial-rate-test-data/)
- [Rate analysis](https://kks-au.github.io/triaxial-rate-test-data/rate-analysis.html)
- [Rate-test dataset and citation: DOI 10.5281/zenodo.22793529](https://doi.org/10.5281/zenodo.22793529)
- [GeoTeaching](https://kks-au.github.io/GeoTeaching/)

The Hinge tables are working research data with no general reuse licence assigned in this repository. Other studies retain their own licences and citations. A private GitHub repository does not by itself guarantee a private GitHub Pages website.
