import chess
import chess.engine


class StockfishAnalyzer:
    def __init__(self, engine_path="/usr/games/stockfish"):
        self.engine = chess.engine.SimpleEngine.popen_uci(engine_path)

    def analyze_position(self, fen, depth=18):
        """
        Analyze a position and return:
        - evaluation
        - best move
        - principal variation
        """
        board = chess.Board(fen)

        info = self.engine.analyse(board, chess.engine.Limit(depth=depth))

        score = info["score"].relative

        if score.is_mate():
            evaluation = f"Mate in {score.mate()}"
        else:
            evaluation = score.score() / 100.0

        best_move = info["pv"][0]

        return {
            "evaluation": evaluation,
            "best_move": best_move,
            "best_move_san": board.san(best_move),
            "pv": info["pv"],
        }

    def close(self):
        self.engine.quit()
