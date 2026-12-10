"""Paired inferential analysis for the main summarization experiment.

Run from the repository root after the Colab experiment has produced
``results/main.json``::

    python text_summarization/inferential_statistics.py \
        --input results/main.json \
        --output-dir results/inferential

The unit of analysis is the document. Standard and reranked summaries are
paired because they are generated from the same source article and candidate
pool. The script never reconstructs document-level observations from
aggregate means.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path
from typing import Any

import numpy as np


METRICS = (
    "rouge1",
    "rouge2",
    "rougeL",
    "entity_support",
    "number_support",
    "lexical_grounding",
    "factuality_score",
)


def paired_values(rows: list[dict[str, Any]], metric: str) -> tuple[np.ndarray, np.ndarray]:
    standard, reranked = [], []
    for row in rows:
        try:
            a = float(row["standard"][metric])
            b = float(row["reranked"][metric])
        except (KeyError, TypeError, ValueError):
            continue
        if math.isfinite(a) and math.isfinite(b):
            standard.append(a)
            reranked.append(b)
    return np.asarray(standard, dtype=float), np.asarray(reranked, dtype=float)


def bootstrap_ci(differences: np.ndarray, seed: int, n_boot: int = 20_000) -> tuple[float, float]:
    rng = np.random.default_rng(seed)
    samples = rng.choice(differences, size=(n_boot, differences.size), replace=True).mean(axis=1)
    return float(np.quantile(samples, 0.025)), float(np.quantile(samples, 0.975))


def paired_tests(differences: np.ndarray) -> tuple[float | None, float | None]:
    try:
        from scipy.stats import ttest_1samp, wilcoxon
    except ImportError:
        return None, None
    t_p = float(ttest_1samp(differences, 0.0).pvalue)
    nonzero = differences[differences != 0]
    if len(nonzero) == 0:
        return t_p, 1.0
    try:
        w_p = float(wilcoxon(differences, alternative="two-sided", zero_method="wilcox").pvalue)
    except ValueError:
        w_p = 1.0
    return t_p, w_p


def holm_adjust(p_values: list[float | None]) -> list[float | None]:
    available = [(i, p) for i, p in enumerate(p_values) if p is not None and math.isfinite(p)]
    adjusted: list[float | None] = [None] * len(p_values)
    running = 0.0
    for rank, (i, p) in enumerate(sorted(available, key=lambda x: x[1])):
        value = min(1.0, (len(available) - rank) * p)
        running = max(running, value)
        adjusted[i] = running
    return adjusted


def analyse(rows: list[dict[str, Any]], seed: int) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    for metric in METRICS:
        standard, reranked = paired_values(rows, metric)
        differences = reranked - standard
        if len(differences) == 0:
            continue
        t_p, wilcoxon_p = paired_tests(differences)
        ci_low, ci_high = bootstrap_ci(differences, seed + len(results))
        sd = float(np.std(differences, ddof=1)) if len(differences) > 1 else float("nan")
        results.append({
            "metric": metric,
            "n_pairs": int(len(differences)),
            "standard_mean": float(np.mean(standard)),
            "reranked_mean": float(np.mean(reranked)),
            "mean_difference_reranked_minus_standard": float(np.mean(differences)),
            "median_difference": float(np.median(differences)),
            "difference_sd": sd,
            "bootstrap_ci95_low": ci_low,
            "bootstrap_ci95_high": ci_high,
            "paired_t_p": t_p,
            "wilcoxon_p": wilcoxon_p,
            "cohens_dz": float(np.mean(differences) / sd) if sd > 0 else None,
        })
    for key in ("paired_t_p", "wilcoxon_p"):
        adjusted = holm_adjust([r[key] for r in results])
        for result, value in zip(results, adjusted):
            result[f"{key}_holm"] = value
    return results


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=Path("results/main.json"))
    parser.add_argument("--output-dir", type=Path, default=Path("results/inferential"))
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    if not args.input.exists():
        raise FileNotFoundError(
            f"Missing {args.input}. Run the Colab main experiment and download results/main.json first."
        )
    rows = json.loads(args.input.read_text())
    results = analyse(rows, args.seed)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "inferential_statistics.json").write_text(json.dumps({
        "input": str(args.input),
        "n_documents": len(rows),
        "comparison": "reranked minus standard; paired by dataset document",
        "bootstrap_replicates": 20_000,
        "seed": args.seed,
        "results": results,
    }, indent=2))
    if results:
        with (args.output_dir / "inferential_statistics.csv").open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=results[0].keys())
            writer.writeheader(); writer.writerows(results)
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
