# Changelog

All notable reproducibility and documentation updates to the journal-neutral release package are recorded here.

## 2026-12-22 (v2.0)

- **Yonhap News verification aggregates (`data/yonhap_verification/`):** Added 8 public aggregate files covering the 2005-2014 codepoint decomposition, 2010-2014 date-shifted sample (`n = 597`), blinded functional coding summaries (no private keys or article snippets), 2025-2026 sensitivity checks, and 1990-2009 U+002E check (`36/40`, 90.0%).
- **Small-cluster & aggregate verification (`scripts/reproduce_yonhap_verification.py`):** Added offline checks for Yonhap endpoint transitions, single-rounded coding counts, and small-cluster inference (`t(df = 12)` and exact null-imposed Rademacher wild cluster bootstrap, 8,192 sign combinations) across the 13 repeated news outlets.
- **Single source workbook (`source_data/Figure_Source_Data.xlsx`):** Replaced the 19-sheet workbook with the consolidated 23-sheet workbook reflecting mixed-genre separation, discipline 95% *t*-CIs, prevalence-matched KCI indices, and single-rounded Claude Opus 5 density (`5.054995` -> `5.05`).
- **Consolidated v2 instruction & density corrections (previously staged on 2026-12-16; supersedes `2880438` as latest `main` while preserving commit `2880438` permanently for preprint continuity):**
  - Replaced five abbreviated paraphrases in `data/prompts_and_identifiers.json` with verbatim Korean instructions and assembly templates verified against all 7,520 main requests, and added `data/auxiliary_prompt_identifiers.json` (40 Arena IDs/hashes, total 390 verified prompts).
  - Corrected KatFish human density denominator to Hangul syllables (`0.0072`) and harmonized all 68 rows of `summary_within_model_experiments.csv`.
  - Added the 8,000-row anonymized count matrix `data/panel_within_model_experiments.csv`.
  - Separated three-period government news (`summary_government_periods.csv`) and clarified GitHub monthly repository-first prevalence vs. all-post density columns.

## 2026-12-13 (commit `2880438`)

- Added `data/source_availability/synthetic_event_briefs.json` (`g01`-`g40`). Preprint-stage baseline preserved permanently via commit URL.

## 2026-12-10 (commit `ab776bc`)

- Initial journal-neutral release package (31 files).
