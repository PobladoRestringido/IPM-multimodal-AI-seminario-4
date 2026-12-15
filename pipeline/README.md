# Pipeline

Turns a routed intent into a real action: FEN extraction + Stockfish, trash
talk, or threat arrows.

```
transcript ─► intent_classifier ─► Dispatcher ─► pipeline handler ─► result
```

Routing lives in `intent_classifier/`. The pipeline **reuses** it — it does
not define its own router. Its only job is to register three handlers with
`intent_classifier.Dispatcher` and wire them to the real vision / engines /
talker / arrows code.

## Package layout

```
pipeline/
├── __init__.py     ← public API
├── handlers.py     ← HandlerResult + the three handle_* functions
├── state.py        ← current image path + flipped flag
├── engines.py      ← Stockfish, TrashTalker, lazy Lc0, close()
└── dispatch.py     ← Dispatcher built from intent_classifier.get_router()
```

## Quick start

```python
from pipeline import router, dispatcher, set_image, close, HandlerResult

set_image("test_board.png")          # hand off the current photo

result = dispatcher.dispatch("analiza la posición")
if result["handled"]:
    hr: HandlerResult = result["result"]
    print(hr.payload)
    if hr.image is not None:
        import cv2; cv2.imwrite("out.png", hr.image)

close()                              # release engine subprocesses
```

## Handler interface

Every handler has the same signature:

```python
def handler(transcript: str) -> HandlerResult
```

```python
@dataclass
class HandlerResult:
    intent: str
    payload: dict
    image: np.ndarray | None = None
```

- `payload` is **JSON-safe** (no `chess.Move` objects).
- `image` is the annotated array for `draw_threats`, `None` otherwise.
- The transcript is accepted and ignored — the routing trigger, not input to
  the work.

| Intent             | Handler                   | `payload`                                      | `image`         |
| ------------------ | ------------------------- | ---------------------------------------------- | --------------- |
| `analyze_position` | `handle_analyze_position` | `fen`, `evaluation`, `best_move_san`, `pv_uci` | `None`          |
| `trash_talk`       | `handle_trash_talk`       | `line`                                         | `None`          |
| `draw_threats`     | `handle_draw_threats`     | `arrows`, `threats`                            | annotated array |

## Public API

```python
from pipeline import (
    HandlerResult,   # dataclass returned by every handler
    router,          # intent_classifier.get_router() singleton
    dispatcher,      # intent_classifier.Dispatcher with the 3 handlers
    set_image,       # set_image(path, flipped=False)
    close,           # close()
)
```

- **`set_image(path, flipped=False)`** — point the pipeline at the current
  board image. `flipped=True` when the camera is on Black's side (the FEN is
  normalised by vision, but the raw image is not).
- **`close()`** — releases Stockfish and (if constructed) Lc0.

## Engines

`StockfishAnalyzer` and `TrashTalker` are created once when `pipeline` is
imported. `Lc0ThreatAnalyzer` is **lazy**: constructed on the first
`draw_threats` call via `get_lc0()`.

If the `lc0` binary is missing, `get_lc0()` prints
`[lc0] binary not found — using stub` and returns a `_DummyLc0` that returns
two fixed threats (`d8h4`, `g8f6`). That lets `analyze_position` and
`trash_talk` run while Lc0 is unresolved. Drop the real binary on `PATH` (or
pass `lc0_path=` / `weights_path=` to `Lc0ThreatAnalyzer`) and the stub
disappears automatically.

## Shared state

Two module globals, set via `set_image`:

- `CURRENT_IMAGE_PATH: str | None`
- `FLIPPED: bool`

The handlers read them through `get_image_path()` / `get_flipped()`. No
`Session` class — this is a single-board demo.

## Notes

- **Prompt hygiene (trash talk).** `TrashTalker.generate` uses
  `return_full_text=False`, and the handler keeps the first line only. This
  prevents the small model (`SmolLM2-360M-Instruct`) from echoing prompt
  fragments into `payload["line"]`.
- **Board validity.** `handlers._load_board()` calls `image_to_fen` then
  `assert board.is_valid()` — invalid vision output raises before reaching
  Stockfish or Lc0.
- **`main.py` is a driver.** It imports from `pipeline`, sets the image, runs
  the demo loop, calls `close()`. It does not construct a `Router`,
  `Dispatcher`, or any engine itself.

## Not done here

- Caching `image_to_fen` across utterances (vision re-runs per dispatch).
- Camera capture / UI for setting `CURRENT_IMAGE_PATH`.
- Auto-detecting `FLIPPED`.
- Thread safety between camera and speech loops.
- Real Lc0 integration (currently stubbed).
