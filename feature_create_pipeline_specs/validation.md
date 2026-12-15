# Validation

## Setup

- A test image of a legal chess position (white-at-bottom).
- A second test image with Black at bottom (for the `FLIPPED` check).
- A malformed / non-board image (for N1/N4).
- Stockfish and Lc0 installed and reachable at their configured paths.

## Interface conformance (R0)

- **V0 — Signature check**
  Inspect all three handlers: same parameter list `(transcript: str)` and
  return annotation `HandlerResult`. Assert
  `inspect.signature(h).parameters` is identical across the three.
- **V0a — Result shape**
  For each handler, assert the return value is a `HandlerResult` with
  `isinstance(payload, dict)` and `image` is `None` for
  `analyze_position` / `trash_talk` and an `np.ndarray` for `draw_threats`.
- **V0b — Dispatcher purity**
  Read the dispatcher mapping: it is a plain dict
  `intent -> handler` with no wrapper lambdas or per-handler branching.

## Manual checks

### V1 — Analyze position

1. Set `CURRENT_IMAGE_PATH` to the test image.
2. Dispatch `"analiza la posición"`.
3. Expect `HandlerResult.intent == "analyze_position"`; `payload.fen` matches
   the image; `evaluation` is numeric or `"Mate in N"`; `best_move_san`
   non-empty; `pv_uci` non-empty; `image is None`.
4. Confirm no `[analyze_position] would ...` print appears (stub gone).

### V2 — Trash talk

1. Dispatch `"roast my opponent"`.
2. Expect `HandlerResult.intent == "trash_talk"`; `payload.line` is one
   sentence **without** the prompt text; `image is None`.
3. Check `side_to_move` matches `board.turn`.

### V3 — Draw threats

1. Dispatch `"dibuja las amenazas"`.
2. Expect `payload.arrows` contains UCI strings; `payload.threats` is a list;
   `image` is a `np.ndarray` of the same shape as the source image.
3. Open the returned image and verify arrows are not mirrored.

### V4 — Flipped orientation

1. `CURRENT_IMAGE_PATH` = black-at-bottom image, `FLIPPED = True`.
2. Dispatch `"draw the threat arrows"`.
3. Expect arrows on correct squares; repeat with `FLIPPED = False` and expect
   mirrored arrows (confirms the flag is wired).

### V5 — Unknown intents

1. Dispatch `"ponme música"`, `"what time is it"`, `""`.
2. Expect `handled=False`, no handler called, no engine invocation.

### V6 — Invalid position

1. `CURRENT_IMAGE_PATH` = malformed image.
2. Dispatch `"analiza la posición"`.
3. Expect a clear error from `is_valid()` (or `image_to_fen`), not a
   Stockfish crash.

### V7 — Missing image

1. `CURRENT_IMAGE_PATH = None`.
2. Dispatch `"dibuja las amenazas"`.
3. Expect a clear error mentioning the missing image.

## Automated checks

- **Uniform interface**: for each handler, call it with a mocked
  `image_to_fen` and mocked engines; assert it returns a `HandlerResult` with
  `isinstance(payload, dict)` (R0, R0a).
- **R1**: mocked `image_to_fen` + mocked Stockfish; assert `payload` keys
  `fen`, `evaluation`, `best_move_san`, `pv_uci`.
- **R2**: mocked Stockfish + mocked `TrashTalker.generate` returning
  `"prompt...Trashtalk: Nice try."`; assert `payload.line == "Nice try."`.
- **R3**: mocked `Lc0ThreatAnalyzer` + temp image file; assert `payload.arrows`
  are UCI strings and `image` is the annotated array.
- **R4**: assert the stub functions no longer exist in `main`.
- **R5**: assert `Dispatcher.dispatch("")` returns `handled=False`.
- **N2**: assert engine constructors are called once across multiple dispatches.

## Regression

- Router classification output unchanged (`intent_classifier.py` untouched).
- Dispatcher remains a pure `intent -> handler` mapping (V0b).
