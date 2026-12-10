# Experimental results

## Main run

These are the values displayed by the completed Colab run on 50 CNN/DailyMail test documents, using seed 42 and configuration 3.0.0. The factuality columns are lightweight proxy measurements, not human factuality judgments.

| System | ROUGE-1 | ROUGE-2 | ROUGE-L | Entity support | Number support | Lexical grounding | Factuality proxy | Mean inference seconds |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Lead-3 | 0.4036 | 0.1828 | 0.2497 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.000 |
| Standard DistilBART | 0.4522 | 0.2301 | 0.3223 | 0.9298 | 1.0000 | 0.9793 | 0.9647 | 6.009 |
| Factuality-reranked | 0.4513 | 0.2306 | 0.3215 | 0.9562 | 1.0000 | 0.9825 | 0.9763 | 6.009 |

## Interpretation

Relative to the standard DistilBART candidate, factuality-aware reranking increased entity support by 0.0264 and the composite proxy by 0.0116. ROUGE-1, ROUGE-L, and ROUGE-2 changed only slightly downward/upward at the displayed precision. This is consistent with H1 for the implemented proxy, with a small quality trade-off, but it does not establish improved factuality in the human or entailment-based sense.

Lead-3 factuality was computed by exact entity/number matching and lexical grounding; its runtime is recorded as `0.000` because the current script does not time the extractive baseline separately. It should not be interpreted as a measured speed benchmark.

## Limitations

- The sample contains 50 test documents, so uncertainty intervals and significance tests were not estimated.
- Entity and numerical support use exact normalized matching and cannot verify relations, context, aliases, coreference, or event correctness.
- Lexical grounding can reward irrelevant source-word overlap.
- The model input is truncated at 1024 tokens where necessary.
- The dataset was loaded through the public `abisee/cnn_dailymail` mirror after the canonical Hugging Face identifier returned HTTP 401 in Colab; the configuration and fields were verified as 3.0.0-compatible.
