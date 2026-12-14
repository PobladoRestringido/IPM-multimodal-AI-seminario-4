"""Intent classifier package.

Quick usage:
    from intent_classifier import classify
    intent, conf = classify("analiza la posición")

    # Or with full dispatcher:
    from intent_classifier import Router, Dispatcher
    router = Router()
    dispatcher = Dispatcher(router, handlers={
        "analyze_position": lambda text: analyze_position(...),
        "trash_talk":       lambda text: generate_trash_talk(...),
        "draw_threats":     lambda text: draw_threats(...),
    })
    dispatcher.dispatch("dibuja las amenazas")
"""

from .router import Router, normalize
from .dispatcher import Dispatcher

__all__ = ["Router", "Dispatcher", "normalize", "classify", "get_router"]

_router: Router | None = None


def get_router(config_path=None) -> Router:
    global _router
    if _router is None:
        _router = Router(config_path=config_path)
    return _router


def classify(text: str, config_path=None) -> tuple[str, float]:
    return get_router(config_path).classify(text)
