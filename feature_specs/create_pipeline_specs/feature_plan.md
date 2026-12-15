# Feature Plan: Unified Handler Interface + Real Vision/Engine Pipeline

## Goal

Replace the three stub handlers with the real implementations **and** give them
a single, uniform callable interface, so the dispatcher stays a pure routing
table instead of a patchwork of adapters.

Two problems are being solved together:

1. **Stubs → real code.** The three handlers currently print and return
   hardcoded dicts. They must call `vision/`, `StockfishAnalyzer`,
   `Lc0ThreatAnalyzer`, `TrashTalker`, and `draw_threat_arrows`.
2. **Interface mismatch.** `Dispatcher` calls `handler(transcript: str)`, but
   the real functions take a FEN / `chess.Board` / image / Stockfish output.
   Rather than papering over this with three differently-shaped closures, the
   handlers get a **unified interface**.

## Unified handler interface

All three feature functions share one signature:

```python
def handler(transcript: str) -> HandlerResult
```

where

```python
@dataclass
class HandlerResult:
    intent: str
    payload: dict
    image: np.ndarray | None = None   # annotated image, only for draw_threats
```

Rules:

- **Same signature for all three** — `(transcript: str) -> HandlerResult`.
- **`payload` is JSON-safe** (no `chess.Move` objects; convert with `.uci()` /
  `.san()`).
- **`image`** carries the annotated numpy array when the handler produces one
  (`draw_threats`); `None` otherwise.
- The transcript is accepted and ignored by all three (it is the routing
  trigger, not an input to the work).

The dispatcher is a plain mapping `intent -> handler` and does **not** know
which handler needs an image, a FEN, or Stockfish output.

## Shared state

- `CURRENT_IMAGE_PATH: str | None` — set by the camera / screenshot handoff.
- `FLIPPED: bool` — whether the raw image is black-at-bottom.

## Per-handler behavior (inside the unified interface)

- **analyze_position** → `image_to_fen(path)` → `board.fen()` →
  `StockfishAnalyzer.analyze_position(fen, depth=18)` → `HandlerResult`
  with `payload={fen, evaluation, best_move_san, pv_uci}`.
- **trash_talk** → `image_to_fen(path)` → Stockfish → `TrashTalker.generate(...)`
  → `HandlerResult` with `payload={line}` (prompt stripped).
- **draw_threats** → `image_to_fen(path)` → `Lc0ThreatAnalyzer.analyze_threats(board)`
  → `cv2.imread(path)` → `draw_threat_arrows(...)` → `HandlerResult` with
  `payload={arrows, threats}` and `image=<annotated array>`.

## Files touched

- `main.py` — remove stubs; implement three handlers against the unified
  `HandlerResult` interface; wire real engines/vision.
- `intent_classifier.py` — **unchanged** (`Router`, `Dispatcher` keep their
  `(transcript: str)` calling convention).
- `vision/`, engine, talker, arrows modules — unchanged.

## Out of scope

- Caching `image_to_fen` results across utterances.
- Camera capture loop / UI for setting `CURRENT_IMAGE_PATH`.
- Orientation auto-detection for `FLIPPED`.
- Thread safety between camera and speech loops.
- Changing `Dispatcher` to pass state explicitly (the unified handler
  interface is the chosen boundary).
