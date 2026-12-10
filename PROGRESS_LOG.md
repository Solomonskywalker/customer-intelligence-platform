# Progress log

## 2026-12-10

- Inspected the repository: it contained an unrelated sentiment-analysis project and no summarization implementation.
- Confirmed Python 3.14.4, no CUDA, and no preinstalled `datasets`, `transformers`, `torch`, spaCy, ROUGE, pandas, or plotting stack.
- Added `requirements-summarization.txt` and isolated experiment code in `summarization_experiment.py`.
- Added the focused literature review in `LITERATURE_REVIEW.md` with ACL Anthology/arXiv/DOI links.
- Verified all eight ACL Anthology landing pages returned HTTP 200 on 2026-12-10.
- Implemented fixed-seed dataset selection, Lead-3, DistilBART four-candidate generation, entity/number/lexical proxy scoring, reranking, ROUGE, JSON/CSV outputs, and explicit runtime failures.
- Added an explicit `--eda` path for dataset length/compression summaries and PNG figures; approximate over-length screening is reported separately from true tokenizer truncation.
- Colab smoke test exposed HTTP 401 for the canonical Hugging Face `cnn_dailymail` identifier. Verified that the public `abisee/cnn_dailymail` mirror loads configuration 3.0.0 with `article`, `highlights`, and `id`; added it as a documented fallback.
- Colab main run completed with return code 0. Before final reporting, fixed metric export so Lead-3 receives the same factuality-proxy fields instead of NaN placeholders.
- Recorded the completed 50-document main-run table and interpretation in `RESULTS_SUMMARY.md`.
- Execution status: **not completed in this environment**. The first dependency install was blocked by sandbox DNS; the approved network-enabled attempt did not leave usable packages. No model, dataset, or metric result is claimed.
- A later install reached package metadata, but the Python 3.14 Torch wheel selected a large CUDA dependency set on this CPU-only host; that install was stopped before model execution.

## Reproduction command

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-summarization.txt
.venv/bin/python -m spacy download en_core_web_sm
.venv/bin/python summarization_experiment.py --smoke
.venv/bin/python summarization_experiment.py --pilot
.venv/bin/python summarization_experiment.py --main
```

The script saves selected indices under `data/`, raw rows under `results/*.json`, flattened metrics under `results/*_metrics.csv`, and the fixed configuration under `results/config.json`.
