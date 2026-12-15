from intent_classifier import get_router, Dispatcher
from pipeline.handlers import (
    handle_analyze_position,
    handle_trash_talk,
    handle_draw_threats,
)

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
