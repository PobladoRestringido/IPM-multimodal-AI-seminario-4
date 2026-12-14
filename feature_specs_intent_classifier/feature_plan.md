# Feature Plan — Intent Classifier

## Goal

Map a transcribed utterance to one of 3 intents (or `unknown`), so the chess
AR assistant can dispatch to the right action:

| Intent             | Action                                             |
| ------------------ | -------------------------------------------------- |
| `analyze_position` | Extract FEN from position + analyze with Stockfish |
| `trash_talk`       | Generate relevant trash talk                       |
| `draw_threats`     | Draw threat arrows on the board                    |

```
audio ─► ASR ─► [intent classifier] ─► dispatch ─► FEN+Stockfish / trash talk / arrows
```

## Approach

A single embedding-based router:

- Model: `intfloat/multilingual-e5-small` (or any small multilingual
  sentence-transformer).
- For each intent, store 8–15 prototype utterances (Spanish + English).
- Classify by cosine similarity: pick the closest intent prototype.
- If the top score is below a threshold, return `unknown`.

No LLM fallback, no slot extraction. Intents are just labels.

## Components

- **Route config** — one entry per intent: name, description, prototype
  utterances. Editable without touching code.
- **Router** — loads the embedding model, precomputes prototype embeddings,
  exposes `classify(text) -> (intent, confidence)`.
- **Dispatcher** — calls the router and routes to the right function.

## Interface

```python
def classify(text: str) -> tuple[str, float]:
    """Returns (intent, confidence). intent is 'unknown' if below threshold."""
```

## Phases

| Phase | Deliverable                                 |
| ----- | ------------------------------------------- |
| 0     | Define the 3 intents + prototype utterances |
| 1     | Router + threshold                          |
| 2     | Small test set                              |
| 3     | Wire into pipeline                          |

## Risks

| Risk                                                          | Mitigation                                                |
| ------------------------------------------------------------- | --------------------------------------------------------- |
| ASR noise                                                     | Write prototypes in ASR style (lowercase, no punctuation) |
| Prototype bias                                                | Include paraphrases; test on held-out utterances          |
| Unknown utterances misrouted                                  | Tune threshold on a validation set                        |
| Language drift                                                | Prototypes in both Spanish and English                    |
| `analyze_position` confused with `draw_threats` (both visual) | Distinct verbs in prototypes; check on validation set     |
