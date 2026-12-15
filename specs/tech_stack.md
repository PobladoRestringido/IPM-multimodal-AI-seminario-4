# Tech Stack

What the project is built on, why each piece is there, and what state it is in.

## At a glance

| Layer             | Component            | Tech                                                 | State                            |
| ----------------- | -------------------- | ---------------------------------------------------- | -------------------------------- |
| Input (utterance) | typed text           | Python `str`, driven from `main.py`                  | demo                             |
| Input (voice)     | ASR                  | —                                                    | not implemented                  |
| Input (board)     | photo / frame        | `chessimg2pos` → `chess.Board` (`vision/`)           | done                             |
| Routing           | `Router`             | `intfloat/multilingual-e5-small`, cosine similarity  | done                             |
| Routing config    | `config.yaml`        | PyYAML — intents, prototypes, threshold              | done                             |
| Dispatch          | `Dispatcher`         | `intent_classifier/dispatcher.py`                    | done                             |
| Orchestration     | `pipeline/`          | dataclass `HandlerResult`, module state, handler map | done                             |
| Engine (analysis) | `StockfishAnalyzer`  | `python-chess` UCI to Stockfish                      | done                             |
| Engine (threats)  | `Lc0ThreatAnalyzer`  | `python-chess` UCI to Lc0                            | code done, binary missing → stub |
| Language          | `TrashTalker`        | `transformers` pipeline, `SmolLM2-360M-Instruct`     | done (with caveats)              |
| Drawing           | `draw_threat_arrows` | OpenCV (`cv2.arrowedLine`)                           | done                             |
| Runtime           | Python               | 3.12+ (project runs in a `.venv`)                    | —                                |

## Packages

### `intent_classifier/`

Embedding-based router. Maps a transcript to one of three intents or `unknown`.

- **Model:** `intfloat/multilingual-e5-small` via `sentence-transformers`.
  Chosen for bilingual (ES/EN) performance and small footprint.
- **Mechanism:** prototypes per intent in `config.yaml`; normalize → embed →
  cosine similarity against precomputed prototype embeddings → pick top intent
  if ≥ `threshold` (default `0.55`), else `unknown`.
- **Config editable without code.** Adding an intent is a YAML edit plus a
  handler registration in `pipeline/dispatch.py`.
- **Validation:** `validate.py` reports accuracy, unknown recall,
  false-abstention rate, latency (median and p95), and misclassifications on a
  frozen `test_set.json`. `--tune-on-prototypes` picks the threshold via
  leave-one-out CV on prototypes only (never the test set).

### `pipeline/`

The orchestration layer. Reuses `intent_classifier`'s `Router` and
`Dispatcher` — does not re-implement routing.

- **`HandlerResult`** dataclass — uniform return shape:
  `intent: str`, `payload: dict` (JSON-safe), `image: np.ndarray | None`.
- **Handlers** — one per intent, uniform signature
  `(transcript: str) -> HandlerResult`. The transcript is the routing trigger,
  ignored by the handler body.
- **State** — two module globals in `pipeline/state.py`: `CURRENT_IMAGE_PATH`,
  `FLIPPED`, set via `set_image(path, flipped=False)`.
- **Engines** — `StockfishAnalyzer` and `TrashTalker` instantiated once at
  import; `Lc0ThreatAnalyzer` lazy-loaded via `get_lc0()` with `_DummyLc0`
  fallback on `FileNotFoundError`. `close()` releases subprocesses.
- **Dispatcher** — a plain `intent -> handler` map; no per-handler branching.

### `vision/`

Image → board. Wraps `chessimg2pos` (bundled weights) for board detection,
perspective straightening, orientation normalisation, and FEN cleanup.

- `image_to_fen(image_path) -> chess.Board`. Note: returns a `Board`, not a FEN
  string. Callers use `board.fen()` where a string is needed.
- `board.is_valid()` is asserted in `pipeline.handlers._load_board()` before
  any engine sees the position.

### `game/`

Chess engines, trash talk, and drawing.

- **`StockfishAnalyzer`** — `python-chess` UCI wrapper. `analyze_position(fen,
depth=18)` returns `evaluation` (float or `"Mate in N"`), `best_move` (a
  `chess.Move` — callers convert with `.uci()`), `best_move_san`, `pv`.
- **`Lc0ThreatAnalyzer`** — `python-chess` UCI wrapper. `analyze_threats(board)`
  flips the side to move, runs multi-PV, returns ranked threats with `from`,
  `to`, `uci`, `san`, `rank`, `is_mate`, `mate_in`, `score_cp`.
- **`TrashTalker`** — `transformers` `text-generation` pipeline with
  `SmolLM2-360M-Instruct`. Called with `return_full_text=False`; the handler
  keeps the first line only.
- **`draw_threat_arrows(image_bgr, threats, flipped=False)`** — OpenCV. Rank
  1 arrow is thickest; `square_to_center_px` maps squares to pixel coords.
  `flipped=True` when the raw image is black-at-bottom.

## External dependencies

- **Stockfish** — Debian/Ubuntu package `stockfish`, default binary path
  `/usr/games/stockfish`. Required.
- **Lc0** — not packaged for Ubuntu noble; precompiled Linux binary from the
  Lc0 project, plus weights (`.pb.gz`). Optional — the stub fallback keeps the
  rest of the pipeline working.
- **Hugging Face models** — downloaded on first use into the standard cache:
  `intfloat/multilingual-e5-small` (~450 MB), `SmolLM2-360M-Instruct` (~700 MB).
  Subsequent runs are offline.

## What is deliberately not used

- **No LLM for routing.** A sentence encoder plus explicit prototypes makes
  routing deterministic and auditable.
- **No cloud APIs.** Everything runs locally, so the demo works offline and no
  data leaves the machine.
- **No `Session` class.** One board, one user, module globals; upgrade only if
  multi-board or concurrent use appears.
- **No ASR / camera loop yet.** Out of scope for this term; the pipeline API
  (`set_image`, typed `transcript`) is the seam where they'll plug in.
