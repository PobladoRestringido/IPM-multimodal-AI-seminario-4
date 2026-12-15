from game import StockfishAnalyzer, Lc0ThreatAnalyzer, TrashTalker

stockfish = StockfishAnalyzer()
talker = TrashTalker()


class _DummyLc0:
    """Stand-in until the real lc0 binary is available."""

    def analyze_threats(self, board, nodes=None, multipv=None):
        print("  [lc0] STUB — returning fake threats")
        return [
            {
                "from": "d8",
                "to": "h4",
                "uci": "d8h4",
                "san": "Qh4",
                "rank": 1,
                "is_mate": False,
                "mate_in": None,
                "score_cp": 120,
            },
            {
                "from": "g8",
                "to": "f6",
                "uci": "g8f6",
                "san": "Nf6",
                "rank": 2,
                "is_mate": False,
                "mate_in": None,
                "score_cp": 60,
            },
        ]

    def close(self):
        pass


_lc0 = None


def get_lc0():
    global _lc0
    if _lc0 is None:
        try:
            _lc0 = Lc0ThreatAnalyzer()
            print("[lc0] real engine loaded")
        except FileNotFoundError:
            print("[lc0] binary not found — using stub")
            _lc0 = _DummyLc0()
    return _lc0


def close() -> None:
    stockfish.close()
    if _lc0 is not None:
        _lc0.close()
