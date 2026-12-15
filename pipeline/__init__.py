from intent_classifier import get_router, Dispatcher
from pipeline.handlers import (
    handle_analyze_position,
    handle_trash_talk,
    handle_draw_threats,
)
from pipeline.handlers import HandlerResult
from pipeline.state import set_image
from pipeline.engines import close
from pipeline.dispatch import router, dispatcher

__all__ = ["HandlerResult", "set_image", "close", "router", "dispatcher"]

# Reuse the singleton router owned by intent_classifier
router = get_router()

dispatcher = Dispatcher(
    router,
    handlers={
        "analyze_position": handle_analyze_position,
        "trash_talk": handle_trash_talk,
        "draw_threats": handle_draw_threats,
    },
)
