from faster_whisper import WhisperModel
import sounddevice as sd
from scipy.io.wavfile import write

model = WhisperModel("base", device="cpu", compute_type="int8")


def listen(seconds=3):
    print("🎤 Speak...")

    fs = 16000

    audio = sd.rec(int(seconds * fs), samplerate=fs, channels=1, dtype="int16")

    sd.wait()

    write("temp.wav", fs, audio)

    segments, info = model.transcribe("temp.wav")

    text = "".join(segment.text for segment in segments).strip()

    print("You said:", text)

    return text


def parse_voice_command(text):
    text = text.lower()
    if text == "done":
        return "done"
    if text.startswith("remove"):
        square = text.split()[-1]
        return square, "."
    pieces = {
        "pawn": "P",
        "knight": "N",
        "bishop": "B",
        "rook": "R",
        "queen": "Q",
        "king": "K",
    }
    words = text.split()
    square = None
    piece = None
    for w in words:
        if len(w) == 2 and w[0] in "abcdefgh" and w[1] in "12345678":
            square = w
        if w in pieces:
            piece = pieces[w]
    if square and piece:
        return square, piece
    return None


def transcribe_audio_file(audio_path: str) -> str:
    """
    Convert an audio file into text.
    Supports wav, mp3, m4a, flac, etc.
    """

    segments, info = model.transcribe(audio_path, language="en", beam_size=1)

    text = " ".join(segment.text.strip() for segment in segments)

    print("You said:", text)

    return text
