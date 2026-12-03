import sounddevice as sd
from scipy.io.wavfile import write
import numpy as np

print("Recording...")

fs = 16000

audio = sd.rec(5 * fs, samplerate=fs, channels=1, dtype="int16")

sd.wait()

write("test.wav", fs, audio)


print("Max:", np.max(audio))
print("Min:", np.min(audio))
print("Done!")
