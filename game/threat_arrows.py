import cv2
import chess


def square_to_center_px(square_name: str, board_size: int, flipped: bool = False) -> tuple[int, int]:
    sq = chess.parse_square(square_name)
    file_idx = chess.square_file(sq)  # 0..7 (a..h)
    rank_idx = chess.square_rank(sq)  # 0..7 (1..8)

    cell = board_size / 8.0
    if not flipped:
        col = file_idx
        row = 7 - rank_idx
    else:
        col = 7 - file_idx
        row = rank_idx

    cx = int((col + 0.5) * cell)
    cy = int((row + 0.5) * cell)
    return cx, cy


def draw_threat_arrows(image_bgr, threats: list[dict], flipped: bool = False):
    h, w = image_bgr.shape[:2]
    board_size = min(h, w)
    out = image_bgr.copy()

    colors = {
        1: (0, 0, 220),     # Rojo principal (BGR)
        2: (0, 140, 255),   # Naranja secundario
        3: (0, 215, 255),   # Amarillo terciario
    }

    for t in threats:
        p1 = square_to_center_px(t["from"], board_size, flipped=flipped)
        p2 = square_to_center_px(t["to"], board_size, flipped=flipped)
        color = colors.get(t["rank"], (0, 215, 255))
        thickness = 5 if t["rank"] == 1 else 3

        cv2.arrowedLine(out, p1, p2, color, thickness=thickness, tipLength=0.22)

    return out
