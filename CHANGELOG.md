# Changelog

All notable reproducibility and documentation updates to the journal-neutral release package are recorded here.

## 2026-12-22 (v2.1)

- **Date-level Yonhap bootstrap reproduction (`data/yonhap_verification/date_shifted_2010_2014_by_date.csv`, `scripts/reproduce_yonhap_verification.py`):** Added a 60-row date-level count table (`target_date`, `year`, `n_articles`, `n_u00b7`, `n_all_dots_or_period`; no article IDs or text) and exact 10,000-replicate date-clustered bootstrap verification (`seed = 20261221`) reproducing all three 2010-2014 endpoint CIs (`20.8 to 42.5`, `-6.7 to 19.2`, and `16.7 to 33.3 pp`).
- **Fixed `scripts/reproduce_figures.py` overwrite bug:** `export_source_data()` now writes a reference workbook inside `--out-dir` (`reference_source_data.xlsx`) instead of overwriting `source_data/Figure_Source_Data.xlsx`, preserving the authoritative 23-sheet workbook untouched.
- **Byte-consistent line endings:** Normalized all text files to LF endings so archives generated from the tagged release match the repository tree byte-for-byte.
- **Updated Excel README metadata (`source_data/Figure_Source_Data.xlsx`):** Clarified nine primary corpora (plus newspaper cross-check and KatFish mixed benchmark) and clarified `Fig2b` non-standard dot series excluding `U+00B7` co-occurrence.

## 2026-12-22 (v2.0, commit `2652047`)

- Added 8 public aggregate Yonhap verification files (`data/yonhap_verification/`), small-cluster news inference script (`scripts/reproduce_yonhap_verification.py`), single 23-sheet `source_data/Figure_Source_Data.xlsx`, verbatim Korean instructions (`data/prompts_and_identifiers.json`), 40 auxiliary Arena IDs (`data/auxiliary_prompt_identifiers.json`), KatFish Hangul-syllable density fix, and the 8,000-row anonymized within-model panel (`data/panel_within_model_experiments.csv`).

## 2026-12-13 (commit `2880438`)

- Added `data/source_availability/synthetic_event_briefs.json` (`g01`-`g40`). Preprint-stage baseline preserved permanently via commit URL.

## 2026-12-10 (commit `ab776bc`)

- Initial journal-neutral release package (31 files).
