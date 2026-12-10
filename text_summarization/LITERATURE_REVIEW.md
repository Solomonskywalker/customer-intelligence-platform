# Focused literature review: factuality-aware summarization

**Scope and method.** I searched the ACL Anthology and arXiv records for work on abstractive summarization, factuality/faithfulness, factuality evaluation, and candidate ranking. The URLs below are stable publisher or archive records and should be checked again when this repository is rerun. The review informs the experiment; it does not claim that factuality-aware reranking is new.

## Selected papers

### 1. BART: Denoising Sequence-to-Sequence Pre-training for Natural Language Generation, Translation, and Comprehension

Lewis, Mike; Liu, Yinhan; Goyal, Naman; Ghazvininejad, Marjan; Mohamed, Abdelrahman; Levy, Omer; Stoyanov, Veselin; Zettlemoyer, Luke (2020). ACL 2020. [ACL Anthology](https://aclanthology.org/2020.acl-main.703/) · [arXiv:1910.13461](https://arxiv.org/abs/1910.13461).

The paper introduces BART, a denoising encoder-decoder Transformer, and reports strong generation results including summarization after task-specific fine-tuning. Its relevance is architectural: DistilBART is a compressed BART-family checkpoint. It does not solve hallucination by itself; generation remains conditional language modeling and can produce unsupported content.

### 2. Text Summarization with Pretrained Encoders

Liu, Yang; Lapata, Mirella (2019). EMNLP-IJCNLP 2019. [ACL Anthology](https://aclanthology.org/D19-1387/) · DOI: [10.18653/v1/D19-1387](https://doi.org/10.18653/v1/D19-1387).

This work adapts pretrained Transformer encoders for extractive and abstractive summarization and establishes strong pretrained-model baselines. It motivates comparing an extractive Lead-3 baseline with a pretrained abstractive system. Its limitation for this project is that ROUGE-centered evaluation does not fully measure factuality.

### 3. On Faithfulness and Factuality in Abstractive Summarization

Maynez, Joshua; Narayan, Shashi; Bohnet, Bernd; McDonald, Ryan (2020). ACL 2020. [ACL Anthology](https://aclanthology.org/2020.acl-main.173/) · DOI: [10.18653/v1/2020.acl-main.173](https://doi.org/10.18653/v1/2020.acl-main.173).

The authors analyze factual errors in abstractive summaries and show that high overlap scores can coexist with unsupported information, including entity and relationship errors. This directly motivates adding factuality-oriented measurements alongside ROUGE. The paper’s datasets, models, and annotations are not identical to this small CNN/DailyMail experiment.

### 4. Ranking Generated Summaries by Correctness: An Interesting but Challenging Application for Natural Language Inference

Falke, Tobias; Févry, Thibault; Gurevych, Iryna (2019). ACL 2019. [ACL Anthology](https://aclanthology.org/P19-1494/) · DOI: [10.18653/v1/P19-1494](https://doi.org/10.18653/v1/P19-1494).

This paper studies ranking candidate summaries with NLI-style entailment signals and finds that selecting the most correct candidate is challenging. It is the closest precedent for inference-time candidate reranking in this study. Our implementation differs by using a lightweight, transparent proxy (entity support, number support, lexical grounding) instead of a separately trained NLI ranker.

### 5. Evaluating the Factual Consistency of Abstractive Text Summarization

Kryscinski, Wojciech; McCann, Bryan; Xiong, Caiming; Socher, Richard (2020). EMNLP 2020. [ACL Anthology](https://aclanthology.org/2020.emnlp-main.750/) · DOI: [10.18653/v1/2020.emnlp-main.750](https://doi.org/10.18653/v1/2020.emnlp-main.750).

The paper introduces and evaluates factual-consistency assessment using entailment-oriented methods and highlights weaknesses of overlap metrics. It supports reporting factuality separately from ROUGE. A proxy based on lexical overlap and exact expression matching is cheaper but substantially less semantically capable than their learned approaches.

### 6. FEQA: A Question Answering Evaluation Framework for Faithfulness Assessment in Abstractive Summarization

Durmus, Esin; He, He; Diab, Mona (2020). EMNLP 2020. [ACL Anthology](https://aclanthology.org/2020.emnlp-main.623/) · DOI: [10.18653/v1/2020.emnlp-main.623](https://doi.org/10.18653/v1/2020.emnlp-main.623).

FEQA evaluates faithfulness by generating questions from a summary and checking whether answers can be recovered from the source. It offers stronger semantic coverage than exact matching but requires additional QA components and can inherit QA errors. This project intentionally uses a simpler, reproducible proxy for a few-hour study.

### 7. Annotating and Modeling Faithfulness in Abstractive Summarization

Goyal, Tanya; Durrett, Greg (2021). NAACL 2021. [ACL Anthology](https://aclanthology.org/2021.naacl-main.135/) · DOI: [10.18653/v1/2021.naacl-main.135](https://doi.org/10.18653/v1/2021.naacl-main.135).

This work provides human annotation and modeling analysis for faithfulness errors, emphasizing that factuality includes more than entity copying: relations, quantities, and event claims matter. It motivates the explicit number component and the limitation statement that matching alone cannot verify context.

### 8. Factuality-Aware Abstractive Summarization

Nan, Feng; Nallapati, Ramesh; Wang, Zhiguo; Nallapati, Zhiting; Zhang, Bing; Xiang, Meng; Tang, Bowen; Xiao, Jian; Radev, Dragomir (2021). NAACL 2021. [ACL Anthology](https://aclanthology.org/2021.naacl-main.220/) · DOI: [10.18653/v1/2021.naacl-main.220](https://doi.org/10.18653/v1/2021.naacl-main.220).

This paper is especially important because it demonstrates factuality-aware modeling during summarization. It establishes that factuality can be incorporated into model objectives or decoding-related decisions, so the proposed research gap must be framed as a lightweight implementation and evaluation question—not as the invention of factuality-aware reranking. The present study uses no additional fine-tuning and a fixed heuristic score.

## Synthesis and provisional gap

The literature supports three conclusions: (1) pretrained encoder-decoder models produce useful but imperfect abstractive summaries; (2) ROUGE is insufficient for factual consistency; and (3) candidate selection/ranking is a recognized route to factuality improvement, with learned entailment and QA approaches carrying additional cost and failure modes. Therefore the defensible gap is narrow: **whether a fixed, transparent, inference-time proxy reranker over four existing DistilBART beam candidates yields a measurable factuality/quality trade-off on a small, reproducible CNN/DailyMail sample without fine-tuning**. This is an empirical engineering question, not a claim of methodological novelty.

## Caveats

Exact entity and number matching misses aliases, abbreviations, coreference, paraphrases, and contextually incorrect reuse. Lexical grounding can reward copying irrelevant words. spaCy NER and any external factuality evaluator can also make errors. Human or entailment-based evaluation would be needed for a strong causal claim.
