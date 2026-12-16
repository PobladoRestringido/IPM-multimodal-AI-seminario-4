# Intent Classifier

Embedding-based router that maps a transcribed utterance to one of three
intents — or `unknown` — so the chess AR assistant can dispatch to the right
action.

```
audio ─► ASR ─► [intent classifier] ─► dispatch ─► FEN+Stockfish / trash talk / arrows
```

| Intent             | Action                                             |
| ------------------ | -------------------------------------------------- |
| `analyze_position` | Extract FEN from position + analyze with Stockfish |
| `trash_talk`       | Generate relevant trash talk                       |
| `draw_threats`     | Draw threat arrows on the board                    |
| `unknown`          | Nothing — confidence below threshold               |

## How it works

A single sentence-embedding router, no LLM fallback, no slot extraction:

1. **Normalize** the transcript (lowercase, strip accents & punctuation).
2. **Embed** it with `intfloat/multilingual-e5-small`.
3. **Compare** by cosine similarity against a set of prototype utterances
   per intent (precomputed once at startup).
4. **Pick** the intent whose closest prototype has the highest similarity.
5. **Abstain** (`unknown`) if the top score is below the configured threshold.
   Intents are just labels. Adding, removing, or rewording one is an edit to
   the `CONFIG` dict in `router.py` — no other code changes.

## Package layout

```
intent_classifier/
├── README.md          ← this file
├── __init__.py        ← public API: classify(), Router, Dispatcher
├── router.py          ← normalize() + Router (embed, precompute, classify) + CONFIG
├── dispatcher.py      ← Dispatcher: classify → call the registered handler
├── test_set.json      ← held-out validation set (ES/EN, noisy + negatives)
└── validate.py        ← validation harness (accuracy, recall, latency, tuning)
```

## Quick start

### One-liner (lazy singleton)

```python
from intent_classifier import classify
intent, confidence = classify("analiza la posición")
# ('analyze_position', 0.83)
```

### Full dispatcher

```python
from intent_classifier import Router, Dispatcher
router = Router()
dispatcher = Dispatcher(router, handlers={
    "analyze_position": lambda text: analyze_position(...),
    "trash_talk":       lambda text: generate_trash_talk(...),
    "draw_threats":     lambda text: draw_threats(...),
})
result = dispatcher.dispatch("dibuja las amenazas")
# {'intent': 'draw_threats', 'confidence': 0.78, 'handled': True, 'result': ...}
```

If the intent is `unknown` or has no registered handler, `handled` is `False`
and `result` is `None`. The dispatcher never raises on missing handlers.

## Configuration — `CONFIG` in `router.py`

Everything the router needs to know lives in a module-level dict at the top
of `router.py`:

```python
CONFIG = {
    "intents": [
        {
            "name": "analyze_position",
            "description": "Extract FEN from position and analyze with Stockfish",
            "prototypes": [
                "analiza la posición",
                "analyze the position",
                # … 8–15 utterances, Spanish + English
            ],
        },
        {
            "name": "trash_talk",
            "description": "Generate relevant trash talk",
            "prototypes": [...],
        },
        {
            "name": "draw_threats",
            "description": "Draw threat arrows on the board",
            "prototypes": [...],
        },
    ],
    "threshold": 0.55,
}
```

### Adding a new intent

1. Append an entry to `CONFIG["intents"]` with `name`, `description`, and 8–15
   prototype utterances (mix Spanish + English, keep them short and in ASR
   style — lowercase, no punctuation — so they match what the ASR produces).
2. Restart the process so the router reloads the config.
3. Register a handler for the new intent in your `Dispatcher`.
   That's it — no other code changes in the router.

### Prototype writing tips

- **ASR style.** The router will see lowercase, unpunctuated text; write
  prototypes the same way even if you type them with accents in `CONFIG`.
  (`normalize()` strips accents/punctuation from both sides, so this is safe.)
- **Both languages.** Spanish + English prototypes are what make NFR-3 work.
- **Distinct verbs.** `analyze_position` and `draw_threats` are the closest
  pair — keep their verbs clearly distinct (`analiza/evalúa/extrae` vs
  `dibuja/marca/muestra`).
- **Paraphrases.** Multiple phrasings per intent improve separation. Aim for
  8–15 per intent.

### Threshold

`threshold` (default `0.55`) is the cosine-similarity cutoff below which the
router abstains. Tune it via `validate.py --tune-on-prototypes` (see below) —
never by hand on the test set.

## Normalization

`normalize()` is applied to every prototype at load time and to every query
at classify time:

- lowercase
- Unicode NFKD decomposition, strip combining marks (á → a, ñ → n)
- strip punctuation (including `¿`, `¡`, `?`, `,`, `.`)
- collapse whitespace, trim
  This means `"¿Qué dice Stockfish?"` and `"que dice stockfish"` produce the same
  normalized string, so accents and punctuation never cause spurious misses.
  Empty input short-circuits to `("unknown", 0.0)` before the model is invoked.

## Public API

```python
# intent_classifier/__init__.py
classify(text: str) -> tuple[str, float]
```

- `text` — raw transcript (any case, any punctuation, may be empty).
- returns `(intent, confidence)` where:
  - `intent` ∈ `{"analyze_position", "trash_talk", "draw_threats", "unknown"}`
  - `confidence` ∈ `[0.0, 1.0]` (the top per-intent cosine similarity,
    regardless of whether it cleared the threshold — useful for logging).
    Pure function: same input → same output (NFR-4, NFR-5).

### Lower-level classes

```python
from intent_classifier.router import Router, normalize
router = Router()
intent, conf = router.classify("draw the threats")
router.classify_batch(["hola", "analiza"])   # convenience wrapper
```

```python
from intent_classifier.dispatcher import Dispatcher
dispatcher = Dispatcher(router, handlers={...})
dispatcher.register("trash_talk", my_handler)   # add handlers later
dispatcher.dispatch("insulta a mi oponente")
```

## Validation

`validate.py` runs the router over the held-out test set and prints the
metrics from `feature_specs_intent_classifier/validation.md`.

### Run it

```bash
# Baseline — uses the hard-coded threshold from router.CONFIG
python -m intent_classifier.validate
# Pick threshold via leave-one-out CV on the prototypes (does NOT touch the test set)
python -m intent_classifier.validate --tune-on-prototypes
# Try a specific threshold
python -m intent_classifier.validate --threshold 0.6
# Different test set
python -m intent_classifier.validate --test-set path/to/test.json
```

### What it reports

- **Accuracy** — correct / total, with `unknown` counted as a class.
- **Unknown recall** — fraction of true-`unknown` utterances predicted `unknown`.
- **False-abstention rate** — fraction of known-intent utterances predicted `unknown`.
- **Latency** — median and p95, measured with `time.perf_counter()` per call.
- **Misclassifications** — each error with its gold label, predicted label,
  and confidence, so you can group them by cause (ASR noise, ambiguous intent,
  missing paraphrase).

### Targets

| Metric                | Target   |
| --------------------- | -------- |
| Accuracy              | ≥ 85%    |
| Unknown recall        | ≥ 70%    |
| False-abstention rate | ≤ 15%    |
| Router latency p95    | < 100 ms |

### Test set

`test_set.json` is frozen before running. It contains ~20–30 utterances per
intent plus ~30 negatives (`unknown`), a mix of clean, ASR-style noisy, and
paraphrased utterances, in both Spanish and English. **No test utterance
overlaps with a prototype** — if you add prototypes later, re-check for
overlap before re-running.
Format:

```json
[
  { "text": "analiza la posición", "label": "analyze_position" },
  { "text": "tira mierda de mi rival", "label": "trash_talk" },
  { "text": "ponme música", "label": "unknown" }
]
```

### Threshold tuning

`--tune-on-prototypes` runs **leave-one-out cross-validation on the prototype
set**: each prototype is classified against the remaining prototypes only, and
the threshold maximizing prototype accuracy is chosen. The test set is never
consulted for tuning — that keeps the reported accuracy honest.
The tuned value is printed at the top of the run:

```
[tune] chosen threshold (LOO on prototypes) = 0.600
[config] threshold = 0.600
```

If you prefer to bake the tuned value in permanently, edit
`CONFIG["threshold"]` in `router.py` and drop the flag next time.

## Requirements

Added to project `requirements.txt`:

```
sentence-transformers>=2.7
```

Install with `pip install -r requirements.txt`.
First run downloads `intfloat/multilingual-e5-small` (~450 MB) into the
Hugging Face cache. Subsequent runs are fully offline (NFR-1).

## Design notes

- **E5 prefix.** Both prototypes and queries get the `"query: "` prefix.
  This is the recommended symmetric setup for `multilingual-e5-*` models and
  gives noticeably better cosine separation than raw text — a common
  E5 gotcha.
- **Prototype embeddings are precomputed once** at `Router()` construction.
  Only the query is embedded per call, which is what keeps p95 latency well
  under 100 ms (NFR-2).
- **Confidence is always the top per-intent score**, not a softmax over
  intents. Thresholding is then a simple `if score < threshold: unknown`,
  which is easier to reason about and tune than an uncalibrated probability.
- **No LLM fallback, no slot extraction.** If a transcript is ambiguous or
  out-of-scope, `unknown` is the correct answer — the dispatcher ignores it.
- **Deterministic.** No randomness anywhere; `encode()` on identical inputs
  returns identical tensors, so repeated classifications are stable (NFR-4).
- **Config is code.** Intents, prototypes, and threshold live in `CONFIG` at
  the top of `router.py` — no YAML loader, no `config_path` argument, no
  `pyyaml` dependency. Editing intents is a one-file edit.

## Spec references

- `feature_specs_intent_classifier/feature_plan.md` — design & phases
- `feature_specs_intent_classifier/requirements.md` — FR/NFR + config
- `feature_specs_intent_classifier/validation.md` — test procedure & targets
