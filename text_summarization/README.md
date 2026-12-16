# Factuality-Aware Text Summarization

**Author:** Solomon Shekpami Kyauta | Natural Language Processing research project

## Overview
This study compares extractive and abstractive summarization and investigates whether lightweight inference-time candidate reranking improves measured source support without additional model training.

## Methodology
- Lead-3: extract the first three sentences.
- Standard DistilBART: select the first model-ranked beam candidate.
- Proposed method: select the highest-scoring candidate from the same four beams using `F = 0.40 E + 0.25 N + 0.35 L`, where E is entity support, N is numerical support and L is lexical grounding.

The already fine-tuned checkpoint `sshleifer/distilbart-cnn-12-6` is frozen. No additional training or distillation is performed. Input limit: 1024 tokens; generation: 30–128 new tokens, four beams, four returned sequences, no sampling, no-repeat trigram constraint.

## Dataset
CNN/DailyMail 3.0.0 (public mirror `abisee/cnn_dailymail` used in the reported run). Seed 42; 5 validation documents for smoke testing, 10 for pilot testing, 50 test documents for main evaluation.

## Reported results
| Metric | Lead-3 | DistilBART | Reranked |
|---|---:|---:|---:|
| ROUGE-1 F1 | .4036 | .4522 | .4513 |
| ROUGE-2 F1 | .1828 | .2301 | .2306 |
| ROUGE-L F1 | .2497 | .3223 | .3215 |
| Entity support | 1.0000 | .9298 | .9562 |
| Number support | 1.0000 | 1.0000 | 1.0000 |
| Lexical grounding | 1.0000 | .9793 | .9825 |
| Composite proxy | 1.0000 | .9647 | .9763 |

Entity support improved by 2.64 percentage points and composite proxy by 1.16 points, with nearly unchanged ROUGE. These are descriptive results, not independently verified factual accuracy. Separate precision, recall and significance results are not yet reported.

## Run in Google Colab
Use a GPU runtime for generation. From the repository's `text_summarization` directory:

```bash
pip install -r requirements-summarization.txt
python -m spacy download en_core_web_sm
python summarization_experiment.py --smoke
python summarization_experiment.py --main
```

The script writes `results/main.json`, `results/main_metrics.csv` and `results/config.json`, plus sampled indices under `data/`. Preserve these exports for reproducibility. If available, reuse the original JSON rather than regenerating summaries.

## Repository files
- `summarization_experiment.py`: generation, scoring and evaluation.
- `summarization_experiment.ipynb`: notebook workflow.
- `inferential_statistics.py`: statistical analysis script.
- `requirements-summarization.txt`: dependencies.
- `RESULTS_SUMMARY.md`: reported aggregate results.

## Limitations
The reranker optimizes the same proxy used for evaluation. Exact matching cannot verify contextual relationships, and empty entity/number lists receive full support. Lead-3 is favored by source-overlap metrics. The sample is small, inputs can be truncated, and independent claim-level factuality evaluation and statistical uncertainty remain necessary. Lead-3 was not timed separately; the neural systems share a recorded generation-and-scoring time of 6.009 seconds, not separately measured reranking overhead.

## References
- Lewis et al. (2020), [BART](https://aclanthology.org/2020.acl-main.703/).
- Maynez et al. (2020), [Faithfulness and factuality](https://aclanthology.org/2020.acl-main.173/).
- Falke et al. (2019), [Ranking generated summaries](https://aclanthology.org/P19-1494/).
