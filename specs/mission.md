# Mission

## What

A multimodal chess assistant. The user shows the system a chessboard (photo or
camera frame), speaks or types a short utterance in Spanish or English, and the
system performs the matching action:

| Intent             | Action                                                                                   |
| ------------------ | ---------------------------------------------------------------------------------------- |
| `analyze_position` | Read the board from the image, extract the FEN, ask Stockfish for evaluation + best move |
| `trash_talk`       | Generate a one-line playful insult grounded in the position's evaluation                 |
| `draw_threats`     | Analyse opponent threats and draw arrows on the board image                              |

## Why

A small, end-to-end multimodal pipeline that is:

- **Honest about its boundaries** — three intents, one board, one user, no
  free-form dialogue. Anything else abstains as `unknown`.
- **Grounded** — every answer derives from the actual board state
  (vision → FEN → engine), not from an LLM inventing an evaluation.
- **Routable without an LLM** — a sentence-embedding router with explicit
  prototypes and a threshold, so behaviour is predictable and editable in YAML.
- **Composable** — routing, orchestration, vision, and engine layers are
  separate packages; each can be swapped or tested independently.

The project is coursework for a Human–Machine Interaction seminar. It is graded
on the pipeline's coherence, not on chess strength or model size.

## Scope

**In scope (v1):**

- Short utterances in Spanish and English, three intents, `unknown` abstention.
- One static board image per session — the path is set via `pipeline.set_image`.
- Stockfish evaluation and best move; Lc0 threat analysis (currently stubbed).
- One-line trash talk from a small instruct model.
- An annotated output image for `draw_threats`.

**Out of scope (v1):**

- Real-time video / continuous camera loop.
- Voice (ASR) — utterances are typed into the demo driver. The README diagram
  shows the intended audio path but the ASR stage is not implemented.
- Multi-turn dialogue, slot filling, or memory across utterances.
- Move legality validation, full move suggestions, or game-tree search.
- Online play, chess server integration, persistence across sessions.
- Mobile or web UI.

## Success criteria

The project "works" for a demo when:

- All three intents route correctly on the held-out test set: accuracy ≥ 85%,
  unknown recall ≥ 70% (`intent_classifier/validate.py`).
- Each intent produces a correct `HandlerResult` from a real board image —
  FEN matches the image, Stockfish payload is populated, threat arrows are
  drawn onto the image.
- An unknown utterance (`""`, `"play music"`) does not trigger a handler.
- The system starts and runs end-to-end from `main.py` with no source edits —
  only `pipeline.set_image(...)` between demos.

## Known limitations

- **Lc0 is not installed.** `draw_threats` runs against `_DummyLc0`, which
  returns two fixed threats (`d8h4`, `g8f6`). The other two intents are
  unaffected. Installing `lc0` on `PATH` removes the stub automatically.
- **Trash talk quality.** `SmolLM2-360M-Instruct` is very small; output is one
  line and sometimes off-tone. Prompt leak (`Trashtalk:`, `Side to move:`) is
  fixed in the pipeline, but tone is a model-size limit.
- **Router precision at the boundary.** Spanish imperatives like
  `"ponme música"` classify as `analyze_position` (~0.85) rather than
  `unknown`. Threshold tuning and prototype additions are the levers.
- **No ASR, no camera loop.** `CURRENT_IMAGE_PATH` is set by hand.
- **Thread safety.** Camera and speech loops are not coordinated; single-
  threaded demo only.
