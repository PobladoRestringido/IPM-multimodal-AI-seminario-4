# image_to_fen.py
from vision import image_to_fen
from audio import listen, parse_voice_command
import chess

if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("usage: python image_to_fen.py <chess_image.jpg>")
        raise SystemExit(1)

    board = image_to_fen(sys.argv[1])

    while True:
        print(board)
        text = listen()
        cmd = parse_voice_command(text)
        if cmd == "done":
            break
        if cmd is None:
            print("Didn't understand.")
            continue
        square, piece = cmd
        board.remove_piece_at(chess.parse_square(square))
        if piece != ".":
            board.set_piece_at(
                chess.parse_square(square), chess.Piece.from_symbol(piece)
            )

    print("\nFinal FEN:")
    print(board.fen())
