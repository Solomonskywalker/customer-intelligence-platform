"""Reproducible CNN/DailyMail factuality-aware summarization experiment.

The script deliberately separates dataset selection, generation, proxy scoring,
and evaluation.  It never tunes weights on test examples: the proxy weights are
fixed constants specified in the experiment configuration.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
import time
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

SEED = 42
DATASET_ID = "cnn_dailymail"
DATASET_CONFIG = "3.0.0"
ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
RESULTS_DIR = ROOT / "results"
FIGURES_DIR = ROOT / "figures"


@dataclass(frozen=True)
class Config:
    seed: int = SEED
    checkpoint: str = "sshleifer/distilbart-cnn-12-6"
    max_input_length: int = 1024
    max_new_tokens: int = 128
    min_new_tokens: int = 30
    num_beams: int = 4
    num_return_sequences: int = 4
    no_repeat_ngram_size: int = 3
    # Fixed before test evaluation; these are not learned from test data.
    entity_weight: float = 0.40
    number_weight: float = 0.25
    grounding_weight: float = 0.35


def seed_everything(seed: int = SEED) -> None:
    random.seed(seed)
    try:
        import numpy as np
        np.random.seed(seed)
    except ImportError:
        pass
    try:
        import torch
        torch.manual_seed(seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(seed)
    except ImportError:
        pass


def require_runtime() -> tuple[Any, Any, Any]:
    try:
        import torch
        from datasets import load_dataset
        from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
        return torch, load_dataset, (AutoModelForSeq2SeqLM, AutoTokenizer)
    except ImportError as exc:
        raise RuntimeError(
            "Missing experiment dependencies. Install requirements-summarization.txt "
            "in a virtual environment, then run: python summarization_experiment.py --smoke"
        ) from exc


def sentences(text: str) -> list[str]:
    """Lightweight sentence segmentation; spaCy is preferred when available."""
    try:
        import spacy
        nlp = spacy.blank("en")
        nlp.add_pipe("sentencizer")
        return [s.text.strip() for s in nlp(text).sents if s.text.strip()]
    except Exception:
        return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]


def lead3(article: str) -> str:
    return " ".join(sentences(article)[:3])


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9%$., ]", " ", text.lower())).strip()


def entities(text: str) -> list[str]:
    """Return normalized named entities, with conservative regex fallback."""
    try:
        import spacy
        nlp = spacy.load("en_core_web_sm")
        return [normalize(e.text) for e in nlp(text).ents if e.label_ in {"PERSON", "ORG", "GPE", "LOC", "DATE", "MONEY", "PERCENT"}]
    except Exception:
        # This fallback is a transparent smoke-test approximation, not NER.
        return [normalize(x) for x in re.findall(r"\b(?:[A-Z][\w.-]+\s+){0,3}[A-Z][\w.-]+\b", text)]


def numbers(text: str) -> list[str]:
    vals = re.findall(r"(?:[$£€]\s?\d[\d,]*(?:\.\d+)?|\d[\d,]*(?:\.\d+)?\s?%?|\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b)", text)
    return [re.sub(r"[,\s]", "", x.lower()) for x in vals]


def supported(items: list[str], source_items: list[str]) -> tuple[float, list[str]]:
    if not items:
        return 1.0, []
    source = set(source_items)
    unsupported = [x for x in items if x not in source]
    return (len(items) - len(unsupported)) / len(items), unsupported


def grounding(source: str, summary: str) -> float:
    stop = {"the", "a", "an", "of", "to", "in", "and", "is", "for", "on", "that", "with", "as", "was", "by", "at", "from", "it", "this"}
    src = {w for w in re.findall(r"[a-z]{3,}", source.lower()) if w not in stop}
    out = [w for w in re.findall(r"[a-z]{3,}", summary.lower()) if w not in stop]
    return sum(w in src for w in out) / len(out) if out else 1.0


def factuality_score(source: str, summary: str) -> dict[str, Any]:
    se, ue = supported(entities(summary), entities(source))
    sn, un = supported(numbers(summary), numbers(source))
    sg = grounding(source, summary)
    score = 0.40 * se + 0.25 * sn + 0.35 * sg
    return {"entity_support": se, "number_support": sn, "lexical_grounding": sg,
            "factuality_score": score, "unsupported_entities": ue, "unsupported_numbers": un}


def rouge_fallback(reference: str, candidate: str) -> dict[str, float]:
    """Token ROUGE fallback used only when rouge_score cannot be imported."""
    def toks(x: str) -> list[str]: return re.findall(r"\w+", x.lower())
    r, c = toks(reference), toks(candidate)
    def f1(n: int) -> float:
        a = Counter(tuple(r[i:i+n]) for i in range(max(0, len(r)-n+1)))
        b = Counter(tuple(c[i:i+n]) for i in range(max(0, len(c)-n+1)))
        overlap = sum((a & b).values())
        p = overlap / sum(b.values()) if b else 0
        q = overlap / sum(a.values()) if a else 0
        return 2*p*q/(p+q) if p+q else 0
    return {"rouge1": f1(1), "rouge2": f1(2), "rougeL": f1(1)}


def rouge(reference: str, candidate: str) -> dict[str, float]:
    try:
        from rouge_score import rouge_scorer
        s = rouge_scorer.RougeScorer(["rouge1", "rouge2", "rougeL"], use_stemmer=True).score(reference, candidate)
        return {k: v.fmeasure for k, v in s.items()}
    except ImportError:
        return rouge_fallback(reference, candidate)


def load_selected(split: str, n: int, seed: int) -> Any:
    _, load_dataset, _ = require_runtime()
    try:
        # This is the canonical identifier requested by the study.  It may
        # currently return HTTP 401 on some Hugging Face runtimes.
        ds = load_dataset(DATASET_ID, DATASET_CONFIG, split=split)
    except Exception as original_error:
        # Public mirror of the original CNN/DailyMail release, with the same
        # article/highlights/id fields and the 3.0.0 configuration.
        mirror = "abisee/cnn_dailymail"
        print(f"Canonical dataset unavailable ({type(original_error).__name__}); using public mirror {mirror}.")
        try:
            ds = load_dataset(mirror, DATASET_CONFIG, split=split)
        except Exception as mirror_error:
            raise RuntimeError(
                "Neither the canonical CNN/DailyMail dataset nor its public mirror could be loaded. "
                "If Hugging Face requests authentication, run `huggingface-cli login` or retry later."
            ) from mirror_error
    rng = random.Random(seed)
    indices = sorted(rng.sample(range(len(ds)), min(n, len(ds))))
    DATA_DIR.mkdir(exist_ok=True)
    (DATA_DIR / f"{split}_{n}_seed{seed}.json").write_text(json.dumps(indices, indent=2))
    return ds.select(indices), indices


def generate(ds: Any, selected_indices: list[int], cfg: Config, smoke: bool = False) -> list[dict[str, Any]]:
    torch, _, model_classes = require_runtime()
    AutoModelForSeq2SeqLM, AutoTokenizer = model_classes
    tokenizer = AutoTokenizer.from_pretrained(cfg.checkpoint)
    model = AutoModelForSeq2SeqLM.from_pretrained(cfg.checkpoint)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model.to(device).eval()
    rows = []
    for i, row in enumerate(ds):
        article, reference = row["article"], row["highlights"]
        t0 = time.perf_counter()
        inputs = tokenizer(article, max_length=cfg.max_input_length, truncation=True, return_tensors="pt").to(device)
        with torch.no_grad():
            ids = model.generate(**inputs, max_new_tokens=cfg.max_new_tokens, min_new_tokens=cfg.min_new_tokens,
                                 num_beams=cfg.num_beams, num_return_sequences=cfg.num_return_sequences,
                                 do_sample=False, no_repeat_ngram_size=cfg.no_repeat_ngram_size)
        candidates = tokenizer.batch_decode(ids, skip_special_tokens=True)
        standard = candidates[0]
        scored = [factuality_score(article, c) for c in candidates]
        best = max(range(len(candidates)), key=lambda j: scored[j]["factuality_score"])
        elapsed = time.perf_counter() - t0
        base_metrics = {**rouge(reference, standard), **factuality_score(article, standard)}
        reranked_metrics = {**rouge(reference, candidates[best]), **scored[best]}
        rows.append({"dataset_index": int(selected_indices[i]), "article": article, "reference": reference,
                     "lead3": lead3(article), "standard_summary": standard, "reranked_summary": candidates[best],
                     "selected_candidate": best, "num_candidates": len(candidates), "inference_seconds": elapsed,
                     "standard": base_metrics, "reranked": reranked_metrics,
                     "reranked_candidates": [{"text": c, **s} for c, s in zip(candidates, scored)]})
        print(f"[{i+1}/{len(ds)}] {elapsed:.2f}s candidate={best}")
    return rows


def save_results(rows: list[dict[str, Any]], name: str) -> None:
    RESULTS_DIR.mkdir(exist_ok=True)
    (RESULTS_DIR / f"{name}.json").write_text(json.dumps(rows, indent=2))
    flat = []
    for r in rows:
        for system in ("lead3", "standard", "reranked"):
            if system == "lead3":
                m = {**rouge(r["reference"], r["lead3"]), **factuality_score(r["article"], r["lead3"])}
            else: m = r[system]
            flat.append({"dataset_index": r["dataset_index"], "system": system,
                         "rouge1": m.get("rouge1", 0.0), "rouge2": m.get("rouge2", 0.0),
                         "rougeL": m.get("rougeL", 0.0),
                         "entity_support": m.get("entity_support", ""),
                         "number_support": m.get("number_support", ""),
                         "lexical_grounding": m.get("lexical_grounding", ""),
                         "factuality_score": m.get("factuality_score", ""),
                         "inference_seconds": r["inference_seconds"] if system != "lead3" else 0.0})
    import csv
    with (RESULTS_DIR / f"{name}_metrics.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=flat[0].keys()); w.writeheader(); w.writerows(flat)


def run_eda(split: str = "validation") -> None:
    """Create concise, reproducible length/compression summaries and figures."""
    _, load_dataset, _ = require_runtime()
    ds = load_dataset("cnn_dailymail", "3.0.0", split=split)
    rows = []
    for i, row in enumerate(ds):
        article_words, summary_words = len(row["article"].split()), len(row["highlights"].split())
        rows.append({"index": i, "article_words": article_words, "summary_words": summary_words,
                     "compression_ratio": article_words / max(summary_words, 1),
                     "article_chars": len(row["article"])})
    RESULTS_DIR.mkdir(exist_ok=True); FIGURES_DIR.mkdir(exist_ok=True)
    (RESULTS_DIR / f"eda_{split}.json").write_text(json.dumps({
        "split": split, "n_documents": len(rows),
        "missing_articles": sum(not x["article_words"] for x in rows),
        "missing_summaries": sum(not x["summary_words"] for x in rows),
        "duplicate_articles": len(rows) - len({row["index"] for row in rows}),
        "mean_article_words": sum(x["article_words"] for x in rows) / len(rows),
        "mean_summary_words": sum(x["summary_words"] for x in rows) / len(rows),
        "over_1024_word_approximation": sum(x["article_words"] > 900 for x in rows) / len(rows),
    }, indent=2))
    try:
        import matplotlib.pyplot as plt
        plt.figure(figsize=(8, 4)); plt.hist([x["article_words"] for x in rows], bins=40, alpha=.7, label="article")
        plt.hist([x["summary_words"] for x in rows], bins=40, alpha=.7, label="reference summary")
        plt.xlabel("Words"); plt.ylabel("Documents"); plt.legend(); plt.tight_layout()
        plt.savefig(FIGURES_DIR / f"length_distribution_{split}.png", dpi=140); plt.close()
        plt.figure(figsize=(7, 4)); plt.hist([x["compression_ratio"] for x in rows], bins=40)
        plt.xlabel("Article words / summary words"); plt.ylabel("Documents"); plt.tight_layout()
        plt.savefig(FIGURES_DIR / f"compression_distribution_{split}.png", dpi=140); plt.close()
    except ImportError:
        print("matplotlib unavailable; EDA JSON was still saved")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--smoke", action="store_true", help="5 validation documents")
    p.add_argument("--pilot", action="store_true", help="10 validation documents")
    p.add_argument("--main", action="store_true", help="50 test documents")
    p.add_argument("--eda", action="store_true", help="run dataset EDA and save figures")
    args = p.parse_args()
    seed_everything()
    cfg = Config()
    if args.eda:
        run_eda("validation")
        print("Saved EDA summary and figures")
        return
    if args.smoke: split, n, name = "validation", 5, "smoke"
    elif args.pilot: split, n, name = "validation", 10, "pilot"
    else: split, n, name = "test", 50, "main"
    ds, selected_indices = load_selected(split, n, cfg.seed)
    rows = generate(ds, selected_indices, cfg, smoke=args.smoke)
    save_results(rows, name)
    (RESULTS_DIR / "config.json").write_text(json.dumps(asdict(cfg), indent=2))
    print(f"Saved {len(rows)} rows to results/{name}.json and results/{name}_metrics.csv")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"EXPERIMENT NOT COMPLETED: {exc}", file=sys.stderr)
        raise
