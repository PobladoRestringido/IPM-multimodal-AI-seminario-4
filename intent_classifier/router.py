"""Embedding-based intent router.

Maps a transcript to one of the configured intents, or 'unknown' when the
top cosine similarity falls below the configured threshold.
"""

from __future__ import annotations

import re
import unicodedata

import numpy as np
from sentence_transformers import SentenceTransformer

MODEL_NAME = "intfloat/multilingual-e5-small"

# E5 models are trained with this prefix; used symmetrically since both
# prototypes and queries are short utterances.
_PREFIX = "query: "

_PUNCT_RE = re.compile(r"[^\w\s]", re.UNICODE)

# Hard-coded route config. Edit here to add/modify/remove intents.
CONFIG = {
    "intents": [
        {
            "name": "analyze_position",
            "description": "Extract FEN from position and analyze with Stockfish",
            "prototypes": [
                "analiza la posición",
                "evalúa la posición",
                "qué dice stockfish",
                "extrae el fen",
                "analyze the position",
                "evaluate the position",
                "what does stockfish say",
                "extract the fen",
            ],
        },
        {
            "name": "trash_talk",
            "description": "Generate relevant trash talk",
            "prototypes": [
                "dile algo a mi rival",
                "genera trash talk",
                "insulta a mi oponente",
                "molesta a mi rival",
                "generate trash talk",
                "trash talk",
                "say something to my opponent",
                "insult my opponent",
            ],
        },
        {
            "name": "draw_threats",
            "description": "Draw threat arrows on the board",
            "prototypes": [
                "dibuja las amenazas",
                "marca las amenazas",
                "dibuja flechas",
                "señala las amenazas",
                "draw threat arrows",
                "draw the threats",
                "mark the threats",
                "show the threats",
            ],
        },
    ],
    "threshold": 0.55,
}


def normalize(text: str) -> str:
    """Lowercase, strip accents, strip punctuation, collapse whitespace (FR-5)."""
    if not text:
        return ""
    text = text.lower().strip()
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = _PUNCT_RE.sub(" ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


class Router:
    """Loads hard-coded config + embedding model, precomputes prototypes, classifies."""

    def __init__(self, model_name: str = MODEL_NAME):
        self.config = CONFIG
        self.threshold = float(self.config["threshold"])
        self.intent_names = [i["name"] for i in self.config["intents"]]
        self._model = SentenceTransformer(model_name)
        self._dim = self._model.get_sentence_embedding_dimension()

        self._prototypes: list[tuple[str, str]] = []
        for intent in self.config["intents"]:
            for proto in intent["prototypes"]:
                self._prototypes.append((intent["name"], normalize(proto)))

        self._owners = [o for o, _ in self._prototypes]
        self._proto_embeddings = self._embed([t for _, t in self._prototypes])
        if self._proto_embeddings.shape[0] == 0:
            self._proto_embeddings = np.zeros((0, self._dim), dtype=np.float32)

    def _embed(self, texts: list[str]) -> np.ndarray:
        if not texts:
            return np.zeros((0, self._dim), dtype=np.float32)
        prefixed = [_PREFIX + t for t in texts]
        emb = self._model.encode(
            prefixed,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        return emb.astype(np.float32)

    def _classify_normalized(self, norm: str) -> tuple[str, float]:
        if not norm or self._proto_embeddings.shape[0] == 0:
            return "unknown", 0.0
        q = self._embed([norm])[0]
        sims = self._proto_embeddings @ q  # cosine sim (both L2-normalized)

        per_intent: dict[str, float] = {}
        for owner, s in zip(self._owners, sims):
            s = float(s)
            if owner not in per_intent or s > per_intent[owner]:
                per_intent[owner] = s

        best_intent = max(per_intent, key=per_intent.get)
        best_score = per_intent[best_intent]
        if best_score < self.threshold:
            return "unknown", float(best_score)
        return best_intent, float(best_score)

    def classify(self, text: str) -> tuple[str, float]:
        """Returns (intent, confidence). intent == 'unknown' if below threshold."""
        return self._classify_normalized(normalize(text))

    def classify_batch(self, texts: list[str]) -> list[tuple[str, float]]:
        return [self.classify(t) for t in texts]
