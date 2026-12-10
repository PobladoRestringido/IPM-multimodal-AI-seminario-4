# IPM-multimodal-AI-seminario-4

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

## game/stockfish_analyzer.py

This module provides a simple wrapper around the Stockfish chess engine. It is responsible for analyzing chess positions represented as FEN strings and returning:

- The position evaluation

- The best move suggested by Stockfish

- The best move in Standard Algebraic Notation (SAN)

- The principal variation (engine's recommended continuation)

The module uses the python-chess library to communicate with the Stockfish engine and
encapsulates all engine-related logic in the ``StockfishAnalyzer`` class, making it easy to
integrate with the rest of the application.

## vision/image_to_fen.py

This module converts a chessboard image into a validated `python-chess` `Board` object. It wraps `chessimg2pos.predict_fen` to locate the board, straighten perspective, normalize orientation, and parse the resulting FEN string into a `chess.Board` instance.

## game/lc0_threat_analyzer.py

This module wraps the Leela Chess Zero (`lc0`) engine via UCI using `python-chess` to analyze opponent threats if the side to move were to pass its turn. Encapsulated in the `Lc0ThreatAnalyzer` class, it returns ranked candidate threat moves with:

- Origin and destination squares (`from`, `to`)

- Move notation in UCI and Standard Algebraic Notation (`uci`, `san`)

- Threat ranking (`rank`) and relative evaluation (`score_cp` or `mate_in`)

## vision/draw_arrows.py

This module maps algebraic chess squares (`a1`–`h8`) to pixel coordinates on a board image and renders threat arrows using OpenCV (`cv2.arrowedLine`). It provides `square_to_center_px` for square-to-pixel coordinate conversion and `draw_threat_arrows` to draw ranked arrows onto a board image.

## main.py

This script ties together `image_to_fen`, `StockfishAnalyzer`, `Lc0ThreatAnalyzer`, and `draw_threat_arrows` to run an end-to-end test from an image in `test_images/` (or a fallback FEN string), print position evaluations and opponent threats, and save an output image with drawn threat arrows.

