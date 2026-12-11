# Correlations used in the Hinge viewer

The parameter-specific **Methods and assumptions** dropdown below the plot links the enabled methods to these sources. Published correlations give estimates; the data screens and local assumptions are documented separately.

| Application | Reference and equation used |
|---|---|
| CPT unit weight | Robertson, P.K. & Cabal, K.L. (2010), [Estimating soil unit weight from CPT](https://cpt-robertson.com/PublicationsPDF/Unit%20Weight%20Rob%20%26%20Cabal%20CPT10.pdf), CPT’10. γ/γw = 0.27 log10(Rf) + 0.36 log10(qt/pa) + 1.236. |
| CPT normalization and soil behaviour | Robertson, P.K. (2009), [Interpretation of cone penetration tests—a unified approach](https://doi.org/10.1139/T09-065), Canadian Geotechnical Journal 46, 1337–1355. Qtn, Fr, Ic and stress exponent n. The workflow uses 30 iterations; SBTn is a behaviour classification, not a formation identification. |
| CPT OCR | Robertson, P.K. & Cabal, K.L. (2015), [Guide to Cone Penetration Testing, 6th edition](https://cpt-robertson.com/PublicationsPDF/CPT%20Guide%206th%202015.pdf), printed p. 40, presenting Robertson (2009): OCR = 0.25 Qt^1.25. Qt here uses stress exponent 1, rather than the iterated Qtn. |
| OCR to K0 | Mayne, P.W. & Kulhawy, F.H. (1982), [K0–OCR relationships in soil](https://doi.org/10.1061/AJGEB6.0001306), Journal of the Geotechnical Engineering Division 108(6), 851–872. K0 = (1−sin φ′) OCR^(sin φ′). |
| Seismic unit weight | Mayne, P.W. (2007), [Cone Penetration Testing, NCHRP Synthesis 368](https://www.geoengineer.org/storage/publication/24048/publication_file/7872/568ed98382174-Mayne_2007___NCHRP_368___Cone_Penetration_Testing.pdf), printed p. 31. γ = 8.32 log10(Vs) − 1.61 log10(z), with Vs in m/s and z in m. Also reproduced in [FHWA GEC 3 (2011)](https://highways.dot.gov/media/180496), Figure 4-8. |
| DMT reduction and clay correlations | Marchetti, S., Monaco, P., Totani, G. & Calabrese, M. (2001), [The Flat Dilatometer Test (DMT) in Soil Investigations](https://www.marchetti-dmt.it/conference/dmt15/papers%20DMT%202015%20%28pdf%29/TC16%20DMT%20Report%202001.pdf), ISSMGE TC16 report. ID = (p1−p0)/(p0−u0); KD = (p0−u0)/σ′v0; ED = 34.7(p1−p0); OCR = (0.5 KD)^1.56; K0 = (KD/1.5)^0.47−0.6; su = 0.22 σ′v0 (0.5 KD)^1.25. ED is a dilatometer modulus, not directly Young’s modulus. |
| CPT undrained strength | Robertson & Cabal (2015), guide above: su = (qt−σv0)/Nkt. The cone factor used here is calibrated locally, as described below. |

## Local assumptions and interpretations

- **CPT cone factor:** Nkt = 5.8780146367, fitted to 39 local field-vane pairs in the MATLAB workflow. See [calibration pairs](inputs/calibration_pairs.csv). This value is not a literature recommendation.
- **Adopted stresses:** γ = 19 kN/m³ above 3.2 m and 16.6 kN/m³ below; groundwater at 0.8 m. These are local modelling assumptions. They are not updated by the displayed empirical unit-weight estimates.
- **CPT K0:** φ′ = 25° is provisional. The depth ≥3.2 m and Ic ≥2.6 screens are implementation choices, not a published universal applicability limit.
- **DMT:** initial membrane corrections are used for DMT1/1a. Overinflated/ruptured readings are excluded. Clay correlations use ID <1.2; intermediate ID/KD/ED panels retain valid readings outside that clay screen. ED is converted from kPa to MPa for plotting.
- **Swell K0:** the source is *Test site hinge_overview_v4.xlsx*, “Lab test data”, BF33–BF36 and AN50–AN57, using effective vertical stress in column O. K0 = (3 p′swelling/σ′v0−1)/2 is the workbook’s interpretation, obtained by rearranging mean effective stress. Its use of swelling pressure as representative mean stress is an interpretation, not a direct measurement of in-situ K0. Qualified upper-limit records are not plotted as exact values.
- **Oedometer OCR:** reported yield stress divided by the adopted effective overburden stress; intact specimens only.
- **G0:** G0 = ρ Vs² is the elastic identity, not an empirical correlation. Imported seismic results retain their recorded unit weight.
- **Laboratory strengths and classification:** reported results are retained. The p′–q, s′–t and Mohr-circle plots use stress transformations, without fitting a failure envelope or inferring friction angle. DSS and ring-shear normal/shear stresses come from the overview. Intact, reconstituted and remoulded states remain distinct.
- **Geological boundary:** the steady Ic near 3 / increasing qc criterion and the reviewed TFCPT8 pick are site interpretations, not a published Ic-to-geological-age correlation. See [the README](README.md) for the boundary review workflow.

Units, validity screens, exclusions and exact formulas are shown alongside each parameter in the viewer. References document provenance; they do not establish that the empirical relationships are calibrated for Søvind Marl.

## Classification charts and geological figures

- Casagrande, A. (1948), [Classification and Identification of Soils](https://doi.org/10.1061/TACEAT.0006109), Transactions ASCE 113, 901–930. Plasticity chart; A-line IP = 0.73(wL−20), U-line IP = 0.9(wL−8). Paired source-record limits are used; classification is not inferred from unpaired measurements.
- Robertson (1990), normalized Qt–Fr soil-behaviour chart, reproduced in [Robertson & Cabal, Guide to CPT, Figure 24](https://www.cpt-robertson.com/PublicationsPDF/CPT-Guide-7th-2024.pdf). The higher-resolution background for the split geological panels is the owner-supplied Craig’s Soil Mechanics (9th edition), Figure 6.9, from the instructor resources (5902 × 3559 TIFF, converted losslessly to PNG). Qt uses n=1, while the separate normalized depth panel uses iterative Qtn. SBT zones and geological formation groups are distinct.
- Simonsen (2018), Eocene succession in the Danish Basin, redrawn after King et al. (2016). User-supplied figure and attribution; Søvind Marl Formation shaded grey. Full bibliographic details have not been supplied.
- Geomorphology: Geoatlas © GEUS. User-supplied regional screenshot and site interpretation: transgressed marginal moraine, with clay pits south and west of the site.
- Pore-water chemistry: Mark and Anders (2017), as attributed in `Plots/Plots of results_Hinge_v2.xlsx`, `Soil comp!B70:I79`. No additional salinity or chemical-speciation correlation is applied.
- Denmark coastline: [Natural Earth](https://www.naturalearthdata.com/), public-domain 1:50m country geometry. Terrain contours: Datafordeleren DHM, `dhm_kurve_0_5_m`, from the site QGIS connection; retrieved 4 December 2026.

SCPT0 (2018) assumptions authorized by the site owner: cone area ratio a=0.75 as for SCPT1/2, qt=qc+(1−a)u₂, and a 57.9 m DVR90 terrain proxy from SCPT1. These are not SCPT0 calibration or surveyed metadata. Raw cone penetration length is retained as nominal depth. Source seismic mean Vs uses paired left/right values and source γ=18 kN/m³ for G0. Coordinates and QGIS zone remain unconfirmed.


## SEM and clay mineralogy

- *SEM overview DTU 2023.docx*, table 1: TSH B3-C, Cryo SEM at 3.7 m, dry SEM image series sample1-1 at 6.3 m and so-03 at 3.8 m. Original image scale bars, magnifications and DTU Nanolab instrument strips are preserved.
- [XRD_analysis.m](matlab/mineralogy/XRD_analysis.m), supplied main MATLAB analysis: EG/550°C processing with fixed peak windows and weights labelled “Biscaye” in the script. Its exact equations and outputs are reproduced, without treating the estimates as calibrated bulk mineral mass fractions.
- [XRD_analysis_no_scaling.m](matlab/mineralogy/XRD_analysis_no_scaling.m), supplied alternative: unweighted EG-only areas normalized to 100%. The script refers to an unspecified paper; that reference has not been inferred.
- [USGS, A Laboratory Manual for X-Ray Powder Diffraction, clay mineral identification](https://pubs.usgs.gov/of/2001/of01-041/htmldocs/flow/d6/d6f4.htm): treatment-dependent mineral identification context. The viewer’s actual label windows and quantification come from the supplied MATLAB scripts and local peak lists, rather than a new automatic mineral identification procedure.

Denmark regional map: Simonsen & Sørensen (2018), *Performance of Vibrating Wire Piezometers in Very Low Permeable Clay*, Figure 1 (PDF page 3). The native 539 × 821 figure is extracted directly from the locally supplied paper, retaining the original grey Eocene-clay bands and red site circle.

### Effective strength fitting (11 December 2026)

- [Abaqus theory: Mohr–Coulomb model](https://docs.software.vt.edu/abaqusv2026/English/SIMACAETHERefMap/simathe-c-mohrcoulomb.htm): Mohr-circle geometry and compression/extension meridians, converted here to compression-positive stress.
- [Rocscience: Mohr–Coulomb strength parameters](https://www.rocscience.com/help/slide3/documentation/material-properties/define-materials/strength-parameters/strength-parameters-2/failure-criterion/mohr-coulomb): effective cohesion and friction angle.
- OLS fits `R = m s′ + b` to each enabled state/loading/history group; NC reconstituted uses `b = 0`, while intact and OC retain a free intercept; `φ′ = asin(m)` and `c′ = b/cos(φ′)`. The same fit is transformed to signed p′–q and s′–t envelopes. Intact compression pools enabled CIU/CIUc and CID data; deselect CID for CIU only. Source lateral extension retains positive q.
- Resolve triaxial failure-plane stresses using `σ′n = s′ − R sin(φ′ref)` and `τ = R cos(φ′ref)`. Intact compression uses its fitted angle; other compression groups use their own. Exclude all undrained axial and lateral extension tests from τ–σ′n (points, circles, fits and exports); retain these tests in p′–q and s′–t. Separately fit τ against σ′n for resolved triaxial groups and DSS. NC triaxial fits have zero intercept; intact, OC and DSS have free intercepts. Pool all enabled remoulded and reconstituted residual ring-shear results in a single through-origin fit. The direct-fit angle is distinct from the resolution angle. DSS is at 15% shear strain; ring shear is residual. No shared triaxial/DSS/ring-shear fit. R² is uncentered for origin fits, centered for free-intercept fits; omit R² for n = 1.
- Owner interpretation: exclude T14 / GEO7AA / TSH.B1-C at 3.5 m as likely clay till. Retain all original data and numerical curves. CIUc and CIU are equivalent in the type filter. Four added reconstituted Camilla 2019 failure summaries T22–T25 use source-selected Shear_2 summary cells, with exact axial/radial invariants recomputed rather than selecting maxima across later cycles. No coordinates/depth inferred for these specimens.

- NC/OC provenance: T11 (NC-200) is the only NC failure summary; T12 and T13 are labelled OC5 and OC7. Camilla T22–T25 were unloaded after consolidation: stage-end effective radial stress records imply laboratory OCR ≈ 7.13, 7.14, 2.00 and 3.33 respectively. These are OC and excluded from the NC origin-constrained fit. All stage-end source cells are retained.
