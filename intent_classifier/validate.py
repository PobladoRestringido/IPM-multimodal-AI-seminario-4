"""Validation harness for the intent classifier.

Usage:
    python -m intent_classifier.validate
    python -m intent_classifier.validate --tune-on-prototypes
    python -m intent_classifier.validate --threshold 0.6
"""

from __future__ import annotations

import argparse
import json
import statistics
import time
from pathlib import Path

import numpy as np

from .router import Router

DEFAULT_TEST_SET = Path(__file__).parent / "test_set.json"


def load_test_set(path: str | Path) -> list[dict]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def evaluate(router: Router, test_set: list[dict]) -> dict:
    correct = 0
    unknown_total = unknown_correct = 0
    known_total = known_abstained = 0
    latencies: list[float] = []
    errors: list[tuple[str, str, str, float]] = []

    for item in test_set:
        text, gold = item["text"], item["label"]
        t0 = time.perf_counter()
        pred, conf = router.classify(text)
        latencies.append((time.perf_counter() - t0) * 1000)

        if pred == gold:
            correct += 1
        else:
            errors.append((text, gold, pred, round(conf, 3)))

        if gold == "unknown":
            unknown_total += 1
            unknown_correct += int(pred == "unknown")
        else:
            known_total += 1
            known_abstained += int(pred == "unknown")

    total = len(test_set)
    return {
        "total": total,
        "accuracy": correct / total if total else 0.0,
        "unknown_recall": unknown_correct / unknown_total if unknown_total else 0.0,
        "false_abstention_rate": known_abstained / known_total if known_total else 0.0,
        "latency_median_ms": statistics.median(latencies) if latencies else 0.0,
        "latency_p95_ms": float(np.percentile(latencies, 95)) if latencies else 0.0,
        "errors": errors,
    }


def tune_threshold_prototypes(router: Router) -> float:
    """Leave-one-out CV on prototypes to pick a threshold.

    For each prototype, compares it against all others (excluding itself).
    Sweeps thresholds and picks the one maximizing accuracy.
    """
    protos = list(zip(router._owners, router._proto_embeddings))
    n = len(protos)
    if n < 2:
        return router.threshold

    loo_scores: list[tuple[str, dict[str, float]]] = []
    for i, (gold, emb) in enumerate(protos):
        per_intent: dict[str, float] = {}
        for j, (owner, e) in enumerate(protos):
            if j == i:
                continue
            s = float(np.dot(e, emb))
            if owner not in per_intent or s > per_intent[owner]:
                per_intent[owner] = s
        loo_scores.append((gold, per_intent))

    best_t, best_acc = router.threshold, -1.0
    for t in np.linspace(0.0, 1.0, 51):
        correct = 0
        for gold, per_intent in loo_scores:
            best_intent = max(per_intent, key=per_intent.get)
            best_score = per_intent[best_intent]
            pred = best_intent if best_score >= t else "unknown"
            correct += int(pred == gold)
        acc = correct / n
        if acc > best_acc:
            best_acc = acc
            best_t = float(t)
    return best_t


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--test-set", default=str(DEFAULT_TEST_SET))
    parser.add_argument("--config", default=None)
    parser.add_argument(
        "--threshold", type=float, default=None, help="Override the config threshold"
    )
    parser.add_argument(
        "--tune-on-prototypes",
        action="store_true",
        help="Pick threshold via leave-one-out CV on prototypes",
    )
    args = parser.parse_args()

    router = Router(config_path=args.config)

    if args.tune_on_prototypes:
        t = tune_threshold_prototypes(router)
        print(f"[tune] chosen threshold (LOO on prototypes) = {t:.3f}")
        router.threshold = t

    if args.threshold is not None:
        router.threshold = args.threshold
        print(f"[override] threshold = {router.threshold:.3f}")

    print(f"[config] threshold = {router.threshold:.3f}")

    test_set = load_test_set(args.test_set)
    res = evaluate(router, test_set)

    print(f"\nTest set size:         {res['total']}")
    print(f"Accuracy:              {res['accuracy']:.3f}   (target >= 0.85)")
    print(f"Unknown recall:        {res['unknown_recall']:.3f}   (target >= 0.70)")
    print(
        f"False-abstention rate: {res['false_abstention_rate']:.3f}   (target <= 0.15)"
    )
    print(f"Latency median:        {res['latency_median_ms']:.2f} ms")
    print(f"Latency p95:           {res['latency_p95_ms']:.2f} ms   (target < 100 ms)")

    if res["errors"]:
        print(f"\nMisclassified ({len(res['errors'])}):")
        for text, gold, pred, conf in res["errors"]:
            print(f"  - [{gold} -> {pred} ({conf})] {text!r}")
    else:
        print("\nNo misclassifications.")


if __name__ == "__main__":
    main()
