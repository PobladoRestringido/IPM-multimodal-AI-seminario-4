import ollama


class TrashTalker:
    def __init__(self, model="phi3:mini"):
        self.model = model

    def generate(
        self,
        evaluation,
        best_move,
        side_to_move="White",
    ):
        """
        Generate a chess-themed trash talk sentence.
        Parameters
        ----------
        evaluation : float | str
            Engine evaluation. For example:
            +2.3
            -1.5
            "Mate in 4"
        best_move : str
            Best move suggested by Stockfish.
        side_to_move : str
            "White" or "Black"
        """
        prompt = f"""
You are a funny chess trash talker.
Position evaluation: {evaluation}
Best move: {best_move}
Side to move: {side_to_move}
Rules:
- One sentence only.
- Maximum 20 words.
- Funny.
- Chess related.
- Playful, not offensive.
- Mention the move if natural.
- No emojis.
- Trash talk should be related to evaluation and last move.
"""
        response = ollama.chat(
            model=self.model, messages=[{"role": "user", "content": prompt}]
        )
        print(response)

        return response["message"]["content"].strip()
