# Roadmap

Phases are ordered. Items in a finished phase are shipped; items in later
phases are planning notes, not commitments.

## Phase 0 — Foundations ✅

Loose modules, no orchestration yet.

- `vision.image_to_fen` — `chessimg2pos` → `chess.Board`.
- `game.StockfishAnalyzer`, `game.Lc0ThreatAnalyzer`, `game.TrashTalker`,
  `game.draw_threat_arrows`.
- `intent_classifier/` — `Router`, `Dispatcher`, `config.yaml`, `validate.py`,
  `test_set.json`.

**Exit:** each module works in isolation; router validation passes on the
test set.

## Phase 1 — Pipeline ✅

Replace stub handlers with real code, unify the handler interface, and move
wiring out of `main.py`.

- `pipeline/` package: `handlers.py`, `state.py`, `engines.py`, `dispatch.py`,
  `__init__.py`.
- `HandlerResult` dataclass; uniform `(transcript: str) -> HandlerResult`
  signature for all three handlers.
- `set_image(path, flipped=False)` and `close()` as the public entry points.
- Reuse of `intent_classifier.get_router()` and `intent_classifier.Dispatcher`
  — no second router.
- Lazy Lc0 loader with `_DummyLc0` fallback on `FileNotFoundError`.
- Trash-talk prompt-leak fix: `return_full_text=False` in `TrashTalker.generate`,
  first-line extraction in `handle_trash_talk`.
- `main.py` reduced to a thin driver (imports `router`, `dispatcher`,
  `set_image`, `close`, `HandlerResult` from `pipeline`).

**Exit:** `python main.py` runs the demo loop from a real board image with
correct routing, FEN, Stockfish payload, and (stubbed) threat arrows — no
source edits between demos. **Done.**

## Phase 2 — Integration polish ⏳ (next)

Tighten what Phase 1 built.

- **Automated tests** for the checks listed in
  `feature_specs_pipeline/validation.md` — signature conformance,
  `HandlerResult` shape, dispatcher purity, engine reuse, lazy Lc0 fallback,
  prompt hygiene, `close()` idempotence.
- **Router boundary tuning.** `"ponme música"` currently classifies as
  `analyze_position` (~0.85). Levers: raise `threshold`, add negative
  prototypes / out-of-domain examples to `config.yaml`, or add a margin rule.
  Tune on prototypes only (`validate.py --tune-on-prototypes`), verify on the
  test set.
- **Install the real Lc0 binary.** Put `lc0` on `PATH` (or pass `lc0_path=`
  and `weights_path=`); `get_lc0()` then loads the real engine and the stub
  drops out of the log. Re-verify `draw_threats` against a real board.
- **Error surfacing in `main.py`.** Catch and print the `RuntimeError` from
  `_load_board` (missing image) and the `ValueError` from `cv2.imread` (bad
  path) instead of letting the traceback kill the loop.
- **Docs consolidation.** Keep `intent_classifier/README.md`,
  `pipeline/README.md`, and the top-level `README.md` in sync.

**Exit:** tests pass; the demo runs cleanly even with Lc0 absent; docs are
consistent.

## Phase 3 — Real multimodal input

Add the two missing input stages so the README diagram is true.

- **Microphone + ASR** (Spanish + English). Small local model or a cloud
  speech-to-text API. Output feeds `router.classify(text)` unchanged.
- **Camera capture loop / image handoff.** Some UI or hotkey to take a new
  frame and call `pipeline.set_image(path, flipped=...)`. This is the seam the
  pipeline was built around — no pipeline code should need to change.
- **`FLIPPED` set from the rig** — once at startup or per camera position,
  passed through `set_image`.

**Exit:** say a phrase, show a board, get the matching action end-to-end.

## Phase 4 — Hardening

- **Thread safety.** If camera and speech loops run concurrently, protect
  `CURRENT_IMAGE_PATH` / `FLIPPED` (or snapshot them per dispatch). Today it's
  a single-threaded demo.
- **Vision caching.** `image_to_fen` runs on every dispatch; cache by image
  path (a one-line memo in `state.py` is enough — don't reintroduce a class
  unless multi-board appears).
- **`FLIPPED` auto-detection** from the vision output instead of manual setup.
- **Trash-talk quality.** Options in order of effort: a cheap profanity /
  prompt-fragment post-filter, then a larger instruct model
  (`SmolLM2-1.7B-Instruct` or `Qwen2.5-0.5B-Instruct`), then a short
  few-shot prompt.
- **`Session` object** — only if multi-board, replay, or concurrent sessions
  become a requirement.

## Phase 5 — Stretch (out of scope for the term)

- Web or mobile UI.
- Multi-turn dialogue, slot filling, memory across utterances.
- Online chess server integration (Lichess / chess.com) for live positions.
- Additional intents — `read_board`, `save_position`, `reset`.

## Known issues carried forward

- `"ponme música"` and `"what time is it"` route to `analyze_position`
  (router precision, not a pipeline bug).
- `TrashTalker` output can be off-tone; the 360M model is a size limit.
- `Lc0` stub returns fixed threats regardless of `flipped` — the mirroring
  check (V4) is not meaningful until the real binary is installed.
- `draw_threat_arrows` assumes the image aspect matches a square-ish board;
  non-square images are clipped rather than letterboxed.
