# CBS work-accident survey measurement audit, the Netherlands, 2014-2025

Reproducible measurement audit of Statistics Netherlands (CBS) StatLine survey-based work-accident series for employees (2014-2025) and self-employed persons (biennial 2015-2025). The study is descriptive; it records the published statistics and metadata as published and does not correct or replace the source tables.

## Repository contents

- `data/panels/`: derived annual, component, industry, occupation, demographic, absence-4-days, self-employed, suppression and reconciliation panels (CSV).
- `data/stage2/`: analysis plan, data dictionary, results JSON, independent verification JSON, number-reconciliation records and the stage-2 cache manifest.
- `data/stage1/`: stage-1 feasibility, literature-verification and boundary records plus seven derived CSVs.
- `data/official_snapshots/`: the frozen CBS OData JSON files, table metadata and labels, official NEA/ZEA documentation extracts, CBS ESAW method page, Eurostat ESAW description and two CBS news releases.
- `data/supplementary/`: Supplementary Tables S1-S3 (industry 2024-2025; industry 2014-2025; occupation detail 2024-2025).
- `figures/`: three 600-dpi figures in PNG and TIFF, source CSVs, manifest and figure verification result.
- `gates/`: number-verification result, STROBE checklist, writing-gate reports, gate C results, self-citation verification and quality-gate report.
- `scripts/`: extraction, panel-building, analysis, verification, figure-generation and gate scripts.

## No manuscript copy

This repository contains no manuscript, abstract, cover letter or preprint text. The manuscript is submitted through the journal's submission system.

## Data sources

- CBS StatLine OData tables 83158NED, 84433NED, 83052NED, 85568NED, 84030NED, 84031NED, 83731NED and 83732NED (`https://opendata.cbs.nl/ODataApi/OData/<table>`).
- NEA 2022/2024/2025 and ZEA 2025 research descriptions, CBS ESAW method page, Eurostat ESAW Netherlands description and CBS news releases (frozen 27 December 2026 with SHA-256 hashes in the manifests).
- CBS news release, 14 January 2026: "Minder arbeidsongevallen in 2024" (https://www.cbs.nl/nl-nl/nieuws/2026/03/minder-arbeidsongevallen-in-2024).
- CBS news release, 14 May 2024: "Werknemers meldden in 2023 het vaakst psychisch letsel door arbeidsongeval" (https://www.cbs.nl/nl-nl/nieuws/2024/20/werknemers-meldden-in-2023-het-vaakst-psychisch-letsel-door-arbeidsongeval).

Files were frozen on 27 December 2026. Hashes are recorded in the stage-1, stage-2 and stage-3 manifests.

## Reproduce

Run the scripts in `scripts/` in order: stage-1 checks and analysis (`stage1_cbs_check.py`, `verify_stage1_cbs.py`, `stage1_cbs_analysis.py`, `stage1_cbs_boundary.py`), `stage2_build_stage2_cbs.py`, `stage2_verify_stage2_cbs.py`, `stage2_verify_doc_numbers_cbs_stage2.py`, `stage3_make_figures_cbs.py`, `stage3_verify_figures_cbs.py`, `stage3_build_appendix_cbs.py`, `stage3_append_appendix_v2.py`, `stage3_verify_numbers_cbs.py v2` and `stage3_run_gate_c_cbs.py v2`. Python 3 with numpy, matplotlib, Pillow, PyMuPDF and python-docx is required. No individual-level data are included.
