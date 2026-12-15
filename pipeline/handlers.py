import cv2
import numpy as np
import chess
from dataclasses import dataclass

from vision import image_to_fen
from game import draw_threat_arrows
from pipeline.state import get_image_path, get_flipped
from pipeline.engines import stockfish, talker, get_lc0


@dataclass
class HandlerResult:
    intent: str
    payload: dict
    image: np.ndarray | None = None


def _load_board() -> chess.Board:
    path = get_image_path()
    if path is None:
        raise RuntimeError(
            "CURRENT_IMAGE_PATH is not set — provide an image before dispatching."
        )
    board = image_to_fen(path)
    assert board.is_valid(), f"Illegal position from vision: {board.fen()}"
    return board


def handle_analyze_position(transcript: str) -> HandlerResult:
    board = _load_board()
    res = stockfish.analyze_position(board.fen(), depth=18)
    return HandlerResult(
        intent="analyze_position",
        payload={
            "fen": board.fen(),
            "evaluation": res["evaluation"],
            "best_move_san": res["best_move_san"],
            "pv_uci": [m.uci() for m in res["pv"]],
        },
    )


def handle_trash_talk(transcript: str) -> HandlerResult:
    board = _load_board()
    res = stockfish.analyze_position(board.fen(), depth=18)
    side = "White" if board.turn else "Black"
    raw = talker.generate(res["evaluation"], res["best_move_san"], side_to_move=side)
    line = raw.strip().splitlines()[0].split("Trashtalk:")[-1].strip()
    return HandlerResult(intent="trash_talk", payload={"line": line})


def handle_draw_threats(transcript: str) -> HandlerResult:
    board = _load_board()
    threats = get_lc0().analyze_threats(board)

    path = get_image_path()
    img = cv2.imread(path)
    if img is None:
        raise ValueError(f"cv2 could not read image: {path!r}")

    annotated = draw_threat_arrows(img, threats, flipped=get_flipped())
    return HandlerResult(
        intent="draw_threats",
        payload={"arrows": [t["uci"] for t in threats], "threats": threats},
        image=annotated,
    )
