from .router import Router, normalize
from .dispatcher import Dispatcher

__all__ = ["Router", "Dispatcher", "normalize", "classify", "get_router"]

_router: Router | None = None


def get_router() -> Router:
    global _router
    if _router is None:
        _router = Router()
    return _router


def classify(text: str) -> tuple[str, float]:
    return get_router().classify(text)
