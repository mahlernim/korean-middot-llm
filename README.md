# korean-middot-llm

Derived datasets, figure source data, and offline verification scripts accompanying:

**Writing technologies and the Korean middle dot: From historical archives to large language model outputs**

- **Author:** Sangzin Ahn (Inje University College of Medicine, Busan, Republic of Korea)
- **Contact:** sangzinahn@inje.ac.kr
- **ORCID:** https://orcid.org/0000-0003-2749-0014

## Overview

This repository provides derived summary tables, anonymized document- and response-level count matrices (no raw third-party texts), researcher-authored synthetic briefs, verbatim Korean experiment instructions with prompt assembly templates, Chatbot Arena prompt identifiers with SHA-256 hashes (390 unique prompts), Yonhap News multi-codepoint verification aggregates (including date-level counts for bootstrap reproduction), a single 23-sheet figure source workbook, and standalone Python scripts for offline statistical verification.

Version **2.1** builds on **2.0** (preserved at tag `v2.0`, commit `2652047`) and **2880438** (Research Square preprint baseline `https://doi.org/10.21203/rs.3.rs-12027175/v1`) by adding date-level counts and bootstrap reproduction for the 2010-2014 Yonhap transition check and fixing `scripts/reproduce_figures.py` so it never overwrites `source_data/Figure_Source_Data.xlsx`. See `CHANGELOG.md` for full details.

## Repository contents

- `data/`
  - `summary_*.csv` (17 files): Aggregated summary tables for human genres, historical archives (1980-2026), the 83-model benchmark, cross-marker correlations, longitudinal corpora (2018-2026), three-period government policy news, monthly Korean GitHub samples, interrupted time series checks, open-weight pairs, exposed-reasoning comparisons, and within-model experiments.
  - `panel_*.csv` (6 files): Anonymized numeric count matrices for KCI abstracts, Korean newspapers, Korean GitHub issues and PRs, paired Wikipedia introductions, the 83-model benchmark, and the 8,000 within-model experiment responses.
  - `yonhap_verification/` (9 files): Public aggregate tables from the Yonhap News multi-codepoint audit, 2010-2014 date-shifted sample, 60-row date-level table (`date_shifted_2010_2014_by_date.csv`, counts only, no article IDs or text), blinded coding summaries (no private keys or raw snippets), and pre-2010 U+002E check.
  - `prompts_and_identifiers.json`: Verbatim Korean instructions with assembly templates, two-shot templates, 40 short-rewrite synthetic sources, and 350 Chatbot Arena prompt row IDs/hashes (dataset revision `6322995ab34d7c2693e3f47dd13fa5caa0789a74`).
  - `source_availability/synthetic_event_briefs.json`: 40 synthetic Korean event briefs (`g01`-`g40`).
  - `auxiliary_prompt_identifiers.json`: 40 additional Arena prompt IDs/hashes (`p000`-`p039`).
- `source_data/`
  - `Figure_Source_Data.xlsx`: Single latest 23-sheet workbook matching all main and supplementary figure panels plus the pre-2010 U+002E check (never overwritten by `scripts/reproduce_figures.py`).
- `scripts/`
  - `metrics.py`: Deterministic rule-based detector for Hangul-flanked U+00B7 and auxiliary marks.
  - `reproduce_stats.py`: Offline verification of corpus, 83-model, ITS, and within-model paired statistics.
  - `reproduce_yonhap_verification.py`: Offline verification of Yonhap codepoint audit, 10,000-replicate date-clustered bootstrap CIs (`20.8 to 42.5`, `-6.7 to 19.2`, `16.7 to 33.3 pp`), blinded coding counts, and 13-outlet small-cluster inference (`t(12)` and exact Rademacher wild cluster bootstrap).
  - `reproduce_figures.py`: Reference plot generator writing only inside `--out-dir` (does not modify `source_data/Figure_Source_Data.xlsx`).
  - `reconstruct_arena_prompts.py`: Optional helper to recover Arena prompts externally and verify SHA-256 hashes.
- `tests/`
  - `test_metrics.py`: Unit tests for `scripts/metrics.py`.

## Verification scope

Offline scripts verify derived summaries, regressions, date-clustered and prompt-clustered bootstrap intervals, and unit tests directly from `data/`. Re-harvesting external third-party corpora, applying for licensed NIKL Modu Corpus access (`https://corpus.korean.go.kr`), running new LLM API calls, or reproducing private blinded human-coding interfaces requires external access not redistributed here.

```bash
pip install -r requirements.txt
python -m unittest discover -s tests
python scripts/reproduce_stats.py
python scripts/reproduce_yonhap_verification.py
python scripts/reproduce_figures.py --out-dir figures_reproduced
```

## License

Code in `scripts/` and `tests/` is licensed under the MIT License. Researcher-created derived tables (`data/`, `source_data/`) and synthetic prompts are licensed under CC BY 4.0. See `LICENSE`.
