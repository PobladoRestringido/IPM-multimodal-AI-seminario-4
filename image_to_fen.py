# image_to_fen.py
import chess
from chessimg2pos import predict_fen


def image_to_fen(image_path: str) -> chess.Board:
    """
    Simplest possible path:
      image file  ->  FEN string  ->  validated python-chess Board

    chessimg2pos handles:
      - locating the board inside the image
      - perspective straightening
      - orientation (black-at-bottom is normalised)
      - a legality cleanup step
    """
    fen = predict_fen(image_path)  # one line, bundled weights
    board = chess.Board(fen)  # raises on malformed FEN
    # assert board.is_valid(), f"Illegal position: {fen}"
    return board


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("usage: python image_to_fen.py <chess_image.jpg>")
        raise SystemExit(1)

    board = image_to_fen(sys.argv[1])

    while True:
        print(board)

        move = input("\nCorrection (e.g. 'e4 P', 'a3 .') or 'done': ")

        if move.lower() == "done":
            break

        square, piece = move.split()

        board.remove_piece_at(chess.parse_square(square))

        if piece != ".":
            board.set_piece_at(
                chess.parse_square(square), chess.Piece.from_symbol(piece)
            )

    print("\nFinal FEN:")
    print(board.fen())
