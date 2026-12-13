from transformers import pipeline


class TrashTalker:
    def __init__(self, model="HuggingFaceTB/SmolLM2-360M-Instruct"):
        self.pipe = pipeline("text-generation", model=model, trust_remote_code=True)

    def generate(self, evaluation, best_move, side_to_move="White"):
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

Trashtalk:
"""
        result = self.pipe(
            prompt,
            max_new_tokens=30,
            do_sample=True,
            temperature=0.9,
        )
        return result[0]["generated_text"]
