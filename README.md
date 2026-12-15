# IPM-multimodal-AI-seminario-4

Multimodal chess assistant: it takes a spoken/typed utterance and a photo of
the board, routes the utterance to an intent, and performs the matching action
— Stockfish analysis, trash talk, or drawing threat arrows.

```
photo ─► vision ─► board
audio ─► ASR ─► intent_classifier ─► pipeline ─► FEN+Stockfish / trash talk / arrows
```

## Installation

### 1. Clone the repository

```bash
git clone <repository-url>
cd <repository-folder>
```

### 2. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 3. Install Stockfish

On Debian/Ubuntu:

```bash
sudo apt update
sudo apt install stockfish
```

Verify the installation:

```bash
stockfish
```

You should see the Stockfish engine start in the terminal.

### 4. Install Lc0 (optional)

Lc0 is used by `Lc0ThreatAnalyzer` for threat-arrow analysis. Ubuntu's default
repositories do not ship it, so download a precompiled Linux binary from the
Lc0 project and make it reachable on `PATH`, or pass its location explicitly
when constructing `Lc0ThreatAnalyzer(lc0_path=..., weights_path=...)`.

If `lc0` is missing, the pipeline falls back to a stub (see `pipeline/` below)
so the other two intents keep working — no code change needed.

### 5. (First run) Hugging Face models

Two models download on first use:

- `intfloat/multilingual-e5-small` — the intent embedding model
- `HuggingFaceTB/SmolLM2-360M-Instruct` — the trash-talk generator

Both land in the standard Hugging Face cache; subsequent runs are offline.

## Project structure

```
intent_classifier/    embedding-based router + dispatcher
pipeline/             handlers wired to vision / engines / talker
vision/               image → chess board
game/                 Stockfish, Lc0, trash talker, arrow drawing
main.py               end-to-end driver (smoke test)
```

## intent_classifier/

Embedding-based router that maps a transcript to one of three intents —
`analyze_position`, `trash_talk`, `draw_threats` — or `unknown`. A single
`intfloat/multilingual-e5-small` encoder compares the query against a set of
prototype utterances per intent (configured in `config.yaml`); below the
configured threshold the router abstains. Ships with its own README,
`config.yaml`, validation harness, and held-out test set.

Public API: `classify(text) -> (intent, confidence)`, plus `Router` and
`Dispatcher` classes. `Dispatcher` is a pure `intent -> handler` mapping —
`pipeline/` is where the handlers get registered.

## pipeline/

Wires `intent_classifier.Dispatcher` to the real handlers (one per intent) and
owns the small amount of shared state those handlers need — the current image
path and the camera-orientation flag.

Public API:

```python
from pipeline import router, dispatcher, set_image, close, HandlerResult

set_image("test_board.png")            # hand off the current photo
result = dispatcher.dispatch("analiza la posición")
if result["handled"]:
    hr: HandlerResult = result["result"]
    # hr.payload — JSON-safe dict
    # hr.image   — annotated numpy array (only for draw_threats)
close()                                 # release engine subprocesses
```

Every handler has the same signature `(transcript: str) -> HandlerResult`.
`HandlerResult` bundles `intent`, a JSON-safe `payload`, and an optional
`image` numpy array. The transcript is the routing trigger, not an input to
the work — the handlers read the current board / image from `pipeline.state`.

## vision/

Converts a chessboard photograph into a validated `python-chess` `Board`.

- **`image_to_fen(image_path) -> chess.Board`** — wraps
  `chessimg2pos.predict_fen` to locate the board, straighten perspective,
  normalise orientation, and parse the FEN into a `chess.Board`. Note: it
  returns a `Board`, not a raw FEN string.

## game/

Chess engines, trash talker, and arrow drawing.

- **`StockfishAnalyzer`** — wrapper around Stockfish. `analyze_position(fen,
depth=18)` returns evaluation, best move (as `chess.Move`), SAN, and the
  principal variation.
- **`Lc0ThreatAnalyzer`** — wrapper around Leela Chess Zero via UCI.
  `analyze_threats(board)` analyses the position with the side to move flipped
  and returns ranked candidate threat moves (`from`, `to`, `uci`, `san`,
  `rank`, `score_cp` / `mate_in`).
- **`TrashTalker`** — text-generation pipeline
  (`SmolLM2-360M-Instruct`) that produces a one-line insult given a Stockfish
  evaluation, best move, and side to move.
- **`draw_threat_arrows(image_bgr, threats, flipped=False)`** — renders ranked
  threat arrows on a board image with OpenCV. `square_to_center_px` converts
  algebraic squares (`a1`–`h8`) to pixel coordinates.

## main.py

End-to-end smoke test. Imports the ready-made `router` and `dispatcher` from
`pipeline`, sets the test image, runs a list of utterances through the router,
and prints each `HandlerResult`. For `draw_threats` the annotated image is
written to `threats_output.png`. `main.py` is a thin driver — it does not
construct a `Router`, `Dispatcher`, or any engine itself.
