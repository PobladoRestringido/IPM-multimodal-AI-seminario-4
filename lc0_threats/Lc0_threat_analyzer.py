import chess
import chess.engine


class Lc0ThreatAnalyzer:
    def __init__(
        self,
        lc0_path: str = "lc0",
        weights_path: str | None = None,
        nodes: int = 800,
        multipv: int = 3,
    ):
        cmd = [lc0_path]
        if weights_path:
            cmd.append(f"--weights={weights_path}")
        self.engine = chess.engine.SimpleEngine.popen_uci(cmd)
        self.nodes = nodes
        self.multipv = multipv

    def analyze_threats(self, board: chess.Board, nodes: int | None = None, multipv: int | None = None):
        """
        Devuelve una lista de amenazas del rival si el bando activo pasara turno:
        [{"from": "d8", "to": "h4", "uci": "d8h4", "san": "Qh4", "rank": 1, "score_cp": ...}]
        """
        if board.is_check() or board.is_game_over():
            return []

        threat_board = board.copy()
        threat_board.turn = not board.turn
        threat_board.ep_square = None

        limit = chess.engine.Limit(nodes=nodes or self.nodes)
        info_list = self.engine.analyse(
            threat_board,
            limit,
            multipv=multipv or self.multipv,
        )

        threats = []
        for idx, info in enumerate(info_list):
            pv = info.get("pv")
            if not pv:
                continue
            move = pv[0]
            score = info.get("score")
            rel_score = score.relative if score else None

            threats.append({
                "from": chess.square_name(move.from_square),
                "to": chess.square_name(move.to_square),
                "uci": move.uci(),
                "san": threat_board.san(move),
                "rank": idx + 1,
                "is_mate": rel_score.is_mate() if rel_score else False,
                "mate_in": rel_score.mate() if (rel_score and rel_score.is_mate()) else None,
                "score_cp": rel_score.score() if (rel_score and not rel_score.is_mate()) else None,
            })

        return threats

    def close(self):
        self.engine.quit()
