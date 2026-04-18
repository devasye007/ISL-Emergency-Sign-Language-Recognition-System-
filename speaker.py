from gtts import gTTS
from playsound import playsound
import sys
import os
import uuid

def speak(text, lang="en"):
    filename = f"voice_{uuid.uuid4().hex}.mp3"

    try:
        tts = gTTS(text=text, lang=lang)
        tts.save(filename)

        playsound(filename)

    except Exception as e:
        print("Speech Error:", e)

    finally:
        if os.path.exists(filename):
            os.remove(filename)

if __name__ == "__main__":
    text = sys.argv[1]
    lang = sys.argv[2] if len(sys.argv) > 2 else "en"

    speak(text, lang)