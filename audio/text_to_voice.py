from gtts import gTTS
from IPython.display import Audio

def texto_a_voz(texto, archivo='respuesta.mp3'):
    tts = gTTS(texto, lang='es', tld='es')
    tts.save(archivo)
    return Audio(archivo, autoplay=True)

# Ejemplo de uso:
texto_a_voz('Muchas gracias por reservar en Il Girasole Toscano')
