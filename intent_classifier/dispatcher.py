"""Dispatches a transcript to a handler based on the router's intent."""

from __future__ import annotations

from typing import Callable, Any


class Dispatcher:
    def __init__(self, router, handlers: dict[str, Callable[[str], Any]] | None = None):
        self.router = router
        self.handlers: dict[str, Callable[[str], Any]] = dict(handlers or {})

    def register(self, intent: str, handler: Callable[[str], Any]) -> None:
        self.handlers[intent] = handler

    def classify(self, text: str) -> tuple[str, float]:
        return self.router.classify(text)

    def dispatch(self, text: str) -> dict[str, Any]:
        intent, confidence = self.router.classify(text)
        handler = self.handlers.get(intent)
        result = handler(text) if handler else None
        return {
            "intent": intent,
            "confidence": confidence,
            "handled": handler is not None,
            "result": result,
        }
