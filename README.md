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
