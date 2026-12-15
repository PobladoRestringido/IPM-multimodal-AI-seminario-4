# Requirements

## Unified interface

**R0 — Uniform handler signature**
All three feature handlers expose the same callable signature
`(transcript: str) -> HandlerResult`, where `HandlerResult` has fields
`intent: str`, `payload: dict`, `image: np.ndarray | None`.
No handler has a bespoke signature; the dispatcher maps intents to handlers
without per-handler adaptation.

**R0a — Uniform payload contract**
Every handler returns a `HandlerResult`. `payload` is a JSON-safe dict.
`image` is non-`None` only for `draw_threats`.

## Functional

**R1 — Analyze position handler**
When routed to `analyze_position`, the handler must:

- obtain a board via `image_to_fen(CURRENT_IMAGE_PATH)`;
- call `StockfishAnalyzer.analyze_position(board.fen(), depth=18)`;
- return `HandlerResult(intent="analyze_position", payload={...})` with at
  least `fen`, `evaluation`, `best_move_san`, `pv_uci` (list of UCI strings).

**R2 — Trash talk handler**
When routed to `trash_talk`, the handler must:

- obtain a board via `image_to_fen(CURRENT_IMAGE_PATH)`;
- run Stockfish on `board.fen()` to get `evaluation` and `best_move_san`;
- derive `side_to_move` from `board.turn` (`"White"` / `"Black"`);
- call `TrashTalker.generate(evaluation, best_move_san, side_to_move)`;
- return `HandlerResult` with `payload={"line": <completion only>}` — the
  prompt must be stripped.

**R3 — Draw threats handler**
When routed to `draw_threats`, the handler must:

- obtain a board via `image_to_fen(CURRENT_IMAGE_PATH)`;
- call `Lc0ThreatAnalyzer.analyze_threats(board)`;
- load the image with `cv2.imread(CURRENT_IMAGE_PATH)`;
- call `draw_threat_arrows(image_bgr, threats, flipped=FLIPPED)`;
- return `HandlerResult(intent="draw_threats", payload={"arrows": [...], "threats": [...]},
image=<annotated array>)`.

**R4 — Stubs removed**
The three stub functions are deleted. The dispatcher points only at the real
handlers, all conforming to R0.

**R5 — Unknown intents**
Utterances classified as `unknown` (including empty string) are not dispatched;
`Dispatcher.dispatch` returns `handled=False` as before.

## Non-functional

**N1 — Board validity**
After `image_to_fen`, the board must satisfy `board.is_valid()`. Invalid
positions raise before reaching an engine.

**N2 — Engine reuse**
`StockfishAnalyzer`, `Lc0ThreatAnalyzer`, and `TrashTalker` are instantiated
once, not per utterance.

**N3 — JSON-safe payloads**
Handler `payload` dicts contain no `chess.Move` objects; moves are converted
with `.uci()` / `.san()`.

**N4 — Missing image**
If `CURRENT_IMAGE_PATH` is `None`, or `cv2.imread` returns `None`, the handler
raises a clear error rather than crashing inside `draw_threat_arrows`.

**N5 — Orientation**
`FLIPPED` is passed to `draw_threat_arrows` so arrows are not mirrored when the
camera is on Black's side.

## Constraints

- `intent_classifier.py` (`Router`, `Dispatcher`) is not modified.
- The dispatcher is a pure `intent -> handler` mapping with no per-handler
  adaptation logic.
- No `Session` class; state is limited to `CURRENT_IMAGE_PATH` and `FLIPPED`.
