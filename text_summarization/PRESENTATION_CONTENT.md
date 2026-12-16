# Presentation-ready slide content

The six slides below use only the completed aggregate results. Replace the demonstration placeholders with actual notebook output after restoring the original candidate cache. Do not present a missing example as observed.

## 1. Extractive versus abstractive summarization

**Title:** Three approaches, one news test set

| | Lead-3 | Standard DistilBART | Factuality-reranked DistilBART |
|---|---|---|---|
| Mechanism | Copy first three article sentences | Use first of four beam outputs | Score same four outputs; select maximum |
| Architecture | Sentence segmentation, no model | 12/6-layer encoder–decoder Transformer | Same frozen Transformer + fixed proxy |
| Strength | Transparent source wording; low algorithmic cost | Flexible compression and paraphrase | Better measured source support; no training |
| Limit | Order bias and missed later facts | May invent or misplace facts | Proxy can reward misleading copying |

**Speaker note:** Exact copying makes Lead-3's expression-support scores high by construction, but does not establish a good or balanced summary. Lead-3 runtime was not measured.

## 2. Pretrained DistilBART architecture and advantages

**Title:** Reuse an already trained summarizer

**Diagram:** Source article → byte-level BPE → 12-layer bidirectional encoder → 6-layer causal decoder with cross-attention → four beam candidates → fixed support reranker.

**Callouts:** `sshleifer/distilbart-cnn-12-6`; approximately 306M parameters; 1024-token input limit; four deterministic beams; CNN/DailyMail summarization checkpoint. BART originated in denoising pretraining. DistilBART compresses the decoder stack and was already adapted to summarization. This project updates no model weights.

**Speaker note:** Reuse removes pretraining and fine-tuning compute and shortens development, though four-beam inference still costs memory and time.

## 3. Practical input–output demonstration

**Title:** One article through all three systems

**Visual layout:** Original source article → Lead-3 → candidate 0 (standard) → candidate 0–3 table → selected summary.

**Required live content:** Load the original `results/main.json`, then insert the exact source article and saved model summaries. Show the user-facing instruction separately from the article text sent to DistilBART.

**Speaker note:** Choose a real changed example, preferably with higher entity support. Also show a real case with lower entity support or ROUGE-1, or an unchanged selection if available. No candidate text is available in the tracked repository.

## 4. Candidate scoring and selection

**Title:** Why the reranker chose this candidate

**Formula:** 0.40 × entity support + 0.25 × number support + 0.35 × lexical grounding.

**Table columns:** Candidate 0–3; text; entity support; number support; lexical grounding; total; unsupported entities and numbers. Highlight the maximum and state the actual entity-support change versus candidate 0. Ties use earliest index.

**Speaker note:** Selection is deterministic and based on source-expression matches. If a changed example has no entity gain, say so. The score does not verify claims or relations.

## 5. Comparative experimental results

**Title:** Reranking raises source-support proxy with similar ROUGE

| System | R-1 | R-2 | R-L | Entity | Number | Lexical | Composite |
|---|---:|---:|---:|---:|---:|---:|---:|
| Lead-3 | .4036 | .1828 | .2497 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| Standard | .4522 | .2301 | .3223 | .9298 | 1.0000 | .9793 | .9647 |
| Reranked | .4513 | .2306 | .3215 | .9562 | 1.0000 | .9825 | .9763 |

**Visual:** Draw two grouped bar charts from the table above: ROUGE-1/2/L together and the four source-support proxies together. Label each axis as a mean over 50 documents. **Speaker note:** Seed 42. Reranked − standard entity support = +.0264 and composite = +.0116. These are proxies, not verified factuality.

## 6. Statistical findings

**Title:** Paired uncertainty analysis requires original document rows

**Current slide copy:** “The repository preserves only aggregate means. Paired p-values, bootstrap confidence intervals, and changed/unchanged candidate examples cannot be reconstructed from them. No statistical significance claim is made.”

**After restoring `main_metrics.csv`:** Calculate descriptive statistics and document-paired differences for all three systems. Insert the observed reranked-minus-standard differences with 95% bootstrap intervals and adjusted p-values only after running the analysis. Include Lead-3 comparisons as context. State sample size and that support metrics are not independent factuality judgments.
