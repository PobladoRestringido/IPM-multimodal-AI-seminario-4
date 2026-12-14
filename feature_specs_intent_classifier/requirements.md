# Requirements — Intent Classifier

## Functional

- **FR-1** — Given a transcript, return one intent from
  `{analyze_position, trash_talk, draw_threats}` or `unknown`.
- **FR-2** — Return a confidence score in `[0, 1]`.
- **FR-3** — If confidence is below a configurable threshold, return `unknown`.
- **FR-4** — Adding/removing an intent requires only editing config, not code.
- **FR-5** — Input is normalized (lowercase, strip punctuation) before
  classification.
- **FR-6** — Empty input returns `unknown`.

## Non-functional

- **NFR-1** — Router runs offline on CPU.
- **NFR-2** — Router latency < 100 ms p95.
- **NFR-3** — Supports Spanish and English.
- **NFR-4** — Deterministic: same input → same output.
- **NFR-5** — Pure function: `classify(text) -> (intent, confidence)`.

## Config

```yaml
intents:
  - name: analyze_position
    description: Extract FEN from position and analyze with Stockfish
    prototypes:
      - "analiza la posición"
      - "evalúa la posición"
      - "qué dice stockfish"
      - "extrae el fen"
      - "analyze the position"
      - "evaluate the position"
      - "what does stockfish say"
      - "extract the fen"
  - name: trash_talk
    description: Generate relevant trash talk
    prototypes:
      - "dile algo a mi rival"
      - "genera trash talk"
      - "insulta a mi oponente"
      - "molesta a mi rival"
      - "generate trash talk"
      - "trash talk"
      - "say something to my opponent"
      - "insult my opponent"
  - name: draw_threats
    description: Draw threat arrows on the board
    prototypes:
      - "dibuja las amenazas"
      - "marca las amenazas"
      - "dibuja flechas"
      - "señala las amenazas"
      - "draw threat arrows"
      - "draw the threats"
      - "mark the threats"
      - "show the threats"

threshold: 0.55
```

## Acceptance

- Accuracy ≥ 85% on a held-out set (with `unknown` counted as a class).
- Router latency p95 < 100 ms.
- A new intent can be added by editing config only.
