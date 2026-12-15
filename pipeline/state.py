CURRENT_IMAGE_PATH: str | None = None
FLIPPED: bool = False


def set_image(path: str, flipped: bool = False) -> None:
    global CURRENT_IMAGE_PATH, FLIPPED
    CURRENT_IMAGE_PATH = path
    FLIPPED = flipped


def get_image_path() -> str | None:
    return CURRENT_IMAGE_PATH


def get_flipped() -> bool:
    return FLIPPED
