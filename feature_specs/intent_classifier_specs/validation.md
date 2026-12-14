# Validation — Intent Classifier

## Test set

- 20–30 utterances per intent (3 intents), plus 20–30 negatives (true label =
  `unknown`).
- Mix of clean, ASR-style noisy, and paraphrased utterances.
- Both Spanish and English.
- Must not overlap with prototype utterances.
- Freeze the set before running.

Format:

```json
[
  { "text": "analiza la posición", "label": "analyze_position" },
  { "text": "tira mierda de mi rival", "label": "trash_talk" },
  { "text": "ponme música", "label": "unknown" }
]
```

## Procedure

1. Run `classify(text)` over the test set.
2. Count:
   - **Accuracy** = correct / total (with `unknown` as a class).
   - **Unknown recall** = fraction of true `unknown` utterances predicted
     `unknown`.
   - **False-abstention rate** = fraction of known-intent utterances predicted
     `unknown`.
3. Measure latency per call with `time.perf_counter()`; report median and p95.

## Targets

| Metric                | Target   |
| --------------------- | -------- |
| Accuracy              | ≥ 85%    |
| Unknown recall        | ≥ 70%    |
| False-abstention rate | ≤ 15%    |
| Router latency p95    | < 100 ms |

## Tuning

Pick `threshold` on a separate validation split (or via cross-validation on the
prototypes), **not** on the test set. Report the chosen value.

## Report

Short write-up with:

- Test set size and composition.
- Chosen threshold.
- Accuracy, unknown recall, false-abstention rate.
- Latency (median, p95) and hardware.
- Any utterances that were misclassified, grouped by likely cause (e.g. "ASR
  noise", "ambiguous intent", "missing paraphrase").
