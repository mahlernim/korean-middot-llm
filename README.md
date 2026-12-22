# korean-middot-llm

Derived datasets, figure source data, and offline verification scripts accompanying:

**Writing technologies and the Korean middle dot: From historical archives to large language model outputs**

- **Author:** Sangzin Ahn (Inje University College of Medicine, Busan, Republic of Korea)
- **Contact:** sangzinahn@inje.ac.kr
- **ORCID:** https://orcid.org/0000-0003-2749-0014

## Overview

This repository provides derived summary tables, anonymized document- and response-level count matrices (no raw third-party texts), researcher-authored synthetic briefs, verbatim Korean experiment instructions with prompt assembly templates, Chatbot Arena prompt identifiers with SHA-256 hashes (390 unique prompts), Yonhap News multi-codepoint verification aggregates, a single 23-sheet figure source workbook, and standalone Python scripts for offline statistical verification.

Version **2.0** updates the earlier preprint baseline commit (`2880438`, preserved permanently for continuity with Research Square preprint `https://doi.org/10.21203/rs.3.rs-12027175/v1`) by replacing five abbreviated instruction paraphrases with exact sent Korean instructions, correcting the KatFish human density denominator to Hangul syllables, adding the Yonhap News verification aggregates (2005-2014 codepoint audit, 2010-2014 date-shifted sample, blinded coding summaries, and 1990-2009 U+002E check), and adding small-cluster inference checks for the 13 repeated news outlets. See `CHANGELOG.md` for full details.

## Repository contents

- `data/`
  - `summary_*.csv` (17 files): Aggregated summary tables for human genres, historical archives (1980-2026), the 83-model benchmark, cross-marker correlations, longitudinal corpora (2018-2026), three-period government policy news, monthly Korean GitHub samples, interrupted time series checks, open-weight pairs, exposed-reasoning comparisons, and within-model experiments.
  - `panel_*.csv` (6 files): Anonymized numeric count matrices for KCI abstracts, Korean newspapers, Korean GitHub issues and PRs, paired Wikipedia introductions, the 83-model benchmark, and the 8,000 within-model experiment responses.
  - `yonhap_verification/` (8 files): Public aggregate tables from the Yonhap News multi-codepoint audit, date-shifted sample (2010-2014), blinded coding summaries (no private keys or raw snippets), and pre-2010 U+002E check.
  - `prompts_and_identifiers.json`: Verbatim Korean instructions with assembly templates, two-shot templates, 40 short-rewrite synthetic sources, and 350 Chatbot Arena prompt row IDs/hashes (dataset revision `6322995ab34d7c2693e3f47dd13fa5caa0789a74`).
  - `source_availability/synthetic_event_briefs.json`: 40 synthetic Korean event briefs (`g01`-`g40`).
  - `auxiliary_prompt_identifiers.json`: 40 additional Arena prompt IDs/hashes (`p000`-`p039`).
- `source_data/`
  - `Figure_Source_Data.xlsx`: Single latest 23-sheet workbook matching all main and supplementary figure panels plus the pre-2010 U+002E check.
- `scripts/`
  - `metrics.py`: Deterministic rule-based detector for Hangul-flanked U+00B7 and auxiliary marks.
  - `reproduce_stats.py`: Offline verification of corpus, 83-model, ITS, and within-model paired statistics.
  - `reproduce_yonhap_verification.py`: Offline verification of Yonhap codepoint audit, blinded coding counts, and 13-outlet small-cluster inference (`t(12)` and exact Rademacher wild cluster bootstrap).
  - `reproduce_figures.py`: Reference plot verification script.
  - `reconstruct_arena_prompts.py`: Optional helper to recover Arena prompts externally and verify SHA-256 hashes.
- `tests/`
  - `test_metrics.py`: Unit tests for `scripts/metrics.py`.

## Verification scope

Offline scripts verify derived summaries, regressions, bootstrap intervals, and unit tests directly from `data/`. Re-harvesting external third-party corpora (App Store, GitHub, Infini-News, KCI, korea.kr, Supreme Court, Yonhap News), applying for licensed NIKL Modu Corpus access (`https://corpus.korean.go.kr`), running new LLM API calls, or reproducing private blinded human-coding interfaces requires external access not redistributed here.

```bash
pip install -r requirements.txt
python -m unittest discover -s tests
python scripts/reproduce_stats.py
python scripts/reproduce_yonhap_verification.py
```

## License

Code in `scripts/` and `tests/` is licensed under the MIT License. Researcher-created derived tables (`data/`, `source_data/`) and synthetic prompts are licensed under CC BY 4.0. See `LICENSE`.
