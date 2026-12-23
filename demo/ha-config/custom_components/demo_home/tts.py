"""Not a voice: returns a short silent WAV, so a spoken delivery completes without a cloud service."""
import io
import wave

from homeassistant.components.tts import TextToSpeechEntity

from .base import Demo


class Voice(Demo, TextToSpeechEntity):
    _attr_default_language = "en"
    _attr_supported_languages = ["en"]

    def get_tts_audio(self, message, language, options):
        buf = io.BytesIO()
        with wave.open(buf, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000); w.writeframes(b"\0" * 32000)
        return "wav", buf.getvalue()


