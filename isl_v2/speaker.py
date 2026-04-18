"""
speaker.py — Premium Edge-TTS Engine for ISL v2.
Uses Microsoft Edge Neural Voices for high-quality, natural speech.

Voices:
- English: en-US-AriaNeural
- Hindi: hi-IN-SwaraNeural
- Tamil: ta-IN-PallaviNeural

Requirements:
    pip install edge-tts
"""
import asyncio
import os
import subprocess
import sys
import threading
import uuid
from typing import Optional

# Configuration
VOICES = {
    "en": "en-US-AriaNeural",
    "hi": "hi-IN-SwaraNeural",
    "ta": "ta-IN-PallaviNeural"
}

TEMP_DIR = "/tmp/isl_v2_speech"
os.makedirs(TEMP_DIR, exist_ok=True)

class EdgeSpeaker:
    def __init__(self):
        self.lock = threading.Lock()
        self.current_proc: Optional[subprocess.Popen] = None

    async def _generate_and_play(self, text: str, lang: str):
        import edge_tts
        
        voice = VOICES.get(lang, VOICES["en"])
        filename = os.path.join(TEMP_DIR, f"{uuid.uuid4().hex}.mp3")
        
        try:
            # Generate the TTS
            communicate = edge_tts.Communicate(text, voice)
            await communicate.save(filename)
            
            # Play using afplay (macOS native, very stable, no mic activation)
            with self.lock:
                if self.current_proc and self.current_proc.poll() is None:
                    self.current_proc.kill()
                
                self.current_proc = subprocess.Popen(
                    ["afplay", filename],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )
            
            # Wait for playback to finish or be interrupted
            self.current_proc.wait()
            
        except Exception as e:
            print(f"[EdgeSpeaker] Error: {e}", file=sys.stderr)
        finally:
            if os.path.exists(filename):
                try:
                    os.remove(filename)
                except:
                    pass

    def speak(self, text: str, lang: str = "en"):
        """Non-blocking call to speak text using edge-tts."""
        def run_async():
            asyncio.run(self._generate_and_play(text, lang))
            
        t = threading.Thread(target=run_async, daemon=True)
        t.start()

    def stop(self):
        """Interrupt current speech."""
        with self.lock:
            if self.current_proc and self.current_proc.poll() is None:
                self.current_proc.kill()

# Singleton instance
_speaker = EdgeSpeaker()

def speak_nonblocking(text: str, lang: str = "en"):
    """Global helper for simple calls."""
    _speaker.speak(text, lang)

def kill_speech():
    """Global helper to stop speech."""
    _speaker.stop()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python speaker.py <text> [lang]", file=sys.stderr)
        sys.exit(1)

    _text = sys.argv[1]
    _lang = sys.argv[2] if len(sys.argv) > 2 else "en"
    
    # Simple blocking call for CLI usage
    asyncio.run(_speaker._generate_and_play(_text, _lang))