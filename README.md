# NLP Research Projects

This repository contains two complete NLP experiments:

1. **Factuality-aware abstractive summarization** using CNN/DailyMail, DistilBART, and inference-time candidate reranking.
2. **Social-media sentiment analysis** comparing fine-tuned DistilBERT with a pretrained Twitter-RoBERTa classifier.

## Factuality-aware summarization

The summarization experiment evaluates whether a lightweight factuality proxy can rerank four deterministic DistilBART candidates to reduce unsupported information without substantially reducing ROUGE. It includes a Lead-3 baseline, fixed-seed sampling, entity and number support, lexical grounding, ROUGE evaluation, inference timing, and documented limitations.

- [Experiment notebook](./text_summarization/summarization_experiment.ipynb)
- [Experiment script](./text_summarization/summarization_experiment.py)
- [Literature review](./text_summarization/LITERATURE_REVIEW.md)
- [Main results](./text_summarization/RESULTS_SUMMARY.md)
- [Dependencies](./text_summarization/requirements-summarization.txt)
- [Research presentation PDF](./text_summarization/text_summarization_factuality_reranking.pdf)
- [Editable presentation deck](./text_summarization/text_summarization_factuality_reranking.pptx)
- [Presentation generator](./text_summarization/create_presentation.py)
- [Inferential statistics script](./text_summarization/inferential_statistics.py)

The completed 50-document test run is summarized in [RESULTS_SUMMARY.md](./text_summarization/RESULTS_SUMMARY.md). Raw Colab runtime outputs are not committed; the experiment can regenerate them.

### Inferential statistics

Inferential tests require the paired, per-document `results/main.json` output; they must not be reconstructed from aggregate means. After downloading that file from Colab, run:

```bash
python text_summarization/inferential_statistics.py \
  --input results/main.json \
  --output-dir results/inferential
```

The script reports paired t-tests, Wilcoxon signed-rank tests, Holm-adjusted p-values, bootstrap 95% confidence intervals, mean paired differences, and Cohen's *d*<sub>z</sub> for reranked versus standard summaries.

The two projects are separated into [sentiment_analysis/](./sentiment_analysis/) and [text_summarization/](./text_summarization/).

## Social-media sentiment analysis

**Author:** Dovlet

This project explores three-class sentiment analysis of social media
posts (tweets). It uses the TweetEval sentiment dataset and compares a
fine-tuned DistilBERT model with a pretrained Twitter-RoBERTa sentiment
classifier.

The task is to classify each tweet as:

-   **Negative**
-   **Neutral**
-   **Positive**

## Project overview

The project follows an NLP workflow:

1.  Load and inspect the TweetEval sentiment dataset.
2.  Explore the distribution of sentiment labels.
3.  Tokenize tweets for Transformer models.
4.  Prepare PyTorch datasets and data loaders.
5.  Fine-tune DistilBERT for three-class sentiment classification.
6.  Evaluate the model on the held-out test split.
7.  Evaluate a pretrained Twitter-RoBERTa sentiment classifier.
8.  Compare results and investigate misclassified examples and
    prediction confidence.

## Dataset

The project uses the `sentiment` configuration of
[`cardiffnlp/tweet_eval`](https://huggingface.co/datasets/cardiffnlp/tweet_eval),
loaded with the Hugging Face `datasets` library.

  Split          Number of tweets
  ------------ ------------------
  Training                 45,615
  Validation                2,000
  Test                     12,284
  **Total**            **59,899**

The label IDs used in the notebook are:

    Label ID Sentiment
  ---------- -----------
           0 Negative
           1 Neutral
           2 Positive

The dataset is loaded directly from Hugging Face when the notebook runs;
the dataset files are not included in this repository.

## Models

### 1. DistilBERT --- fine-tuned in this project

DistilBERT is initialized from the `distilbert-base-uncased` checkpoint.
A three-class sequence-classification head is configured for Negative,
Neutral, and Positive labels. The model is then fine-tuned on the
TweetEval training split.

The notebook's training configuration is:

  Parameter                 Value
  ------------------------- ---------------------------
  Base checkpoint           `distilbert-base-uncased`
  Number of classes         3
  Maximum sequence length   128 tokens
  Batch size                32
  Epochs                    3
  Optimizer                 AdamW
  Learning rate             2e-5
  Loss function             Cross Entropy

The training workflow records training and validation loss, validation
accuracy, and validation macro F1 for each epoch. It saves the
checkpoint with the best validation loss and exports the epoch history
to `distilbert_training_history.csv`.

### 2. Twitter-RoBERTa --- pretrained sentiment classifier

The project also evaluates
`cardiffnlp/twitter-roberta-base-sentiment-latest`.

Unlike DistilBERT, this checkpoint is already fine-tuned for sentiment
analysis. In this project it is loaded and used for prediction; it is
**not fine-tuned again** by the DistilBERT training loop.

## Evaluation

The notebook evaluates predictions on the TweetEval test split and
reports:

-   Accuracy
-   Per-class precision, recall, and F1-score
-   Macro and weighted averages
-   Confusion matrix
-   Misclassified tweet examples
-   Most frequent actual-to-predicted error patterns
-   Prediction confidence, including high-confidence incorrect
    predictions

### Reported model results

The following accuracy values were obtained in the project experiments:

  ------------------------------------------------------------------------
  Model                 Training approach                    Test accuracy
  --------------------- --------------------- ----------------------------
  DistilBERT            Fine-tuned on                               68.04%
                        TweetEval training    
                        split                 

  Twitter-RoBERTa       Existing pretrained                         72.18%
                        sentiment checkpoint; 
                        inference only        
  ------------------------------------------------------------------------

Twitter-RoBERTa scored 4.14 percentage points higher in this evaluation.
This is an observed result, not proof that it will perform better on
every dataset.

**Evaluation caveat:** the Twitter-RoBERTa checkpoint is a CardiffNLP
sentiment model associated with the TweetEval benchmark. Its exact
training-data overlap with the test split should be checked before
treating this as a fully independent, like-for-like comparison. The two
models also have different training histories. Report this limitation
transparently.

## Repository contents

A simple repository layout is:

``` text
.
├── README.md
├── new_sentiment_analysis_reproducible.ipynb
└── distilbert_training_history.csv   # generated after running the training notebook
```

## Requirements

The notebook uses Python and the following packages:

-   `datasets`
-   `transformers`
-   `torch`
-   `scikit-learn`
-   `pandas`
-   `numpy`
-   `matplotlib`

Install the packages in a notebook cell or environment:

``` bash
pip install datasets transformers torch scikit-learn pandas numpy matplotlib
```

## How to run

1.  Clone or download this repository.
2.  Open `new_sentiment_analysis_reproducible.ipynb` in Google Colab or
    a local Jupyter environment.
3.  Install the required packages.
4.  Run the notebook from the first cell in order.
5.  Allow the Hugging Face dataset and model checkpoints to download.
6.  Run the DistilBERT training cell to fine-tune the model and generate
    the training history.
7.  Run the evaluation and error-analysis cells.
8.  Save the executed notebook and generated
    `distilbert_training_history.csv` in the repository.

A GPU is recommended for practical DistilBERT fine-tuning. CPU execution
is possible but may take substantially longer. The pretrained
Twitter-RoBERTa model can be used for inference without running the
DistilBERT training process.

## Reproducibility notes

For a reproducible project record:

-   Run the notebook from top to bottom in a fresh runtime.
-   Keep the training and validation splits separate from the test
    split.
-   Save the executed notebook with its outputs.
-   Keep the generated training-history CSV and evaluation results.
-   Record the Python, PyTorch, Transformers, and Datasets package
    versions used for the final run.
-   Record the runtime type (CPU or GPU) and random seed.
-   Do not present missing or unexecuted training outputs as completed
    experiments.

The training loop sets random seeds for Python, NumPy, and PyTorch.
Exact reproducibility can still vary across hardware and library
versions.

## Limitations

-   Sentiment classification can be difficult when tweets are short,
    sarcastic, ambiguous, or context-dependent.
-   Neutral examples can be confused with positive or negative
    sentiment.
-   A model's confidence score is not a guarantee that its prediction is
    correct.
-   The pretrained Twitter-RoBERTa checkpoint and fine-tuned DistilBERT
    model do not have identical training histories, so their results
    require careful interpretation.
-   The reported results should be reproduced from the final committed
    notebook before being treated as the definitive project results.

## Acknowledgements

-   TweetEval dataset: Cardiff NLP, available through Hugging Face.
-   DistilBERT base checkpoint: Hugging Face model
    `distilbert-base-uncased`.
-   Twitter sentiment checkpoint: Cardiff NLP model
    `twitter-roberta-base-sentiment-latest`.
-   Hugging Face Transformers and Datasets libraries.
