# korean-middot-llm

Derived datasets, figure source data, and reproducible analysis scripts accompanying the manuscript:

**Large language models bypass keyboard friction to spread the Korean middle dot**

- **Author:** Sangzin Ahn (Inje University College of Medicine, Busan, Republic of Korea)
- **Contact:** sangzinahn@inje.ac.kr
- **ORCID:** https://orcid.org/0000-0003-2749-0014

## Overview

This repository provides all derived summary tables, anonymized document- and response-level count matrices (without raw text), researcher-authored synthetic prompts, Chatbot Arena prompt identifiers with SHA-256 hashes, figure source data, and standalone Python scripts to reproduce the statistical analyses and figures offline.

## Repository contents

- `data/`
  - `summary_*.csv` (16 files): Aggregated summary tables for human genres, historical archives (1980-2026), the 83-model benchmark, cross-marker correlations, six longitudinal platforms (2018-2026), interrupted time series breaks, open-weight base-versus-post-trained pairs, exposed-reasoning comparisons, and within-model experiments.
  - `panel_*.csv` (5 files): Anonymized document- and response-level numeric count matrices for KCI abstracts, Korean newspapers, Korean GitHub issues and pull requests, paired Korean Wikipedia introductions, and the 83-model benchmark responses.
  - `prompts_and_identifiers.json`: Researcher-authored synthetic sources, two-shot templates, verbatim experiment instructions, and Chatbot Arena prompt row IDs with SHA-256 verification hashes.
- `source_data/`
  - `Figure_Source_Data.xlsx`: Plotted source values for primary figures (Figs. 1-5) and additional figures (Figs. A1-A3).
- `scripts/`
  - `metrics.py`: Deterministic rule-based detector for Hangul-flanked middle dots (`U+00B7`) and control punctuation marks.
  - `reproduce_stats.py`: Standalone script reproducing the statistical analyses directly from `data/`.
  - `reproduce_figures.py`: Standalone script reproducing verification plots for primary figures (Figs. 1-5) and additional figures (Figs. A1-A3) and rebuilding `Figure_Source_Data.xlsx`.
  - `reconstruct_arena_prompts.py`: Optional helper to recover the 200 benchmark and 150 replication Chatbot Arena Korean prompts from `lmarena-ai/arena-human-preference-140k` and verify SHA-256 hashes.
- `tests/`
  - `test_metrics.py`: Unit tests for `scripts/metrics.py`.

## Mapping of analysis modules to data files

| Analysis component | Figures and tables | File(s) in `data/` |
| --- | --- | --- |
| Human genre stratification and input friction | Fig. 1, primary tables | `summary_human_genres.csv`, `summary_llm_benchmark.csv` |
| Cross-ecosystem 83-model benchmark and controls | Fig. 2, Supplementary Tables S2a-c | `summary_llm_benchmark.csv`, `summary_cross_marker_correlations.csv`, `panel_llm_benchmark_responses.csv` |
| Six-platform longitudinal trends and GitHub monthly tracking | Fig. 3, Supplementary Tables S3a-b | `summary_platforms_longitudinal.csv`, `summary_github_monthly.csv`, `summary_kci_lexical_strata.csv`, `panel_github_issues.csv` |
| KCI disciplinary diffusion, placebo ITS and negative controls | Fig. 4, Supplementary Tables S3d-e | `summary_kci_disciplines.csv`, `summary_its_breaks.csv`, `summary_kci_halfyear_controls.csv`, `panel_kci_abstracts.csv`, `panel_news_articles.csv` |
| Post-training pairs, exposed reasoning and prompt control | Fig. 5, Supplementary Tables S4-S6 | `summary_openweight_pairs.csv`, `summary_reasoning_models.csv`, `summary_within_model_experiments.csv` |
| Historical authoring-software archives (1980-2026) | Additional Fig. A1, Supplementary Tables S1b-d | `summary_historical_archives.csv` |
| Character substitution and source or format controls | Additional Fig. A2, Supplementary Tables S2d, S6b-c | `summary_anthropic_substitution.csv`, `summary_within_model_experiments.csv` |
| Repeated news outlets and selective copy-editing gatekeeping | Additional Fig. A3, Supplementary Table S3c | `summary_news_repeated_outlets.csv`, `summary_gatekeeping_contrast.csv`, `panel_news_articles.csv`, `panel_github_issues.csv` |

## Reproduction (offline, Python 3.10+)

```bash
pip install -r requirements.txt
python -m unittest discover -s tests
python scripts/reproduce_stats.py
python scripts/reproduce_figures.py --out-dir figures_reproduced
```

## Third-party data note

In accordance with copyright, platform terms, and National Institute of Korean Language (NIKL) data-use agreements, raw third-party texts are not redistributed in this repository. All external sources can be reconstructed from their public endpoints and dataset snapshots documented in Supplementary Section S1 of the manuscript.

## License

Code in `scripts/` and `tests/` is licensed under the MIT License. Researcher-created derived data tables (`data/`, `source_data/`) and synthetic prompts are licensed under Creative Commons Attribution 4.0 International (CC BY 4.0). See `LICENSE` for details.
