import os
import tempfile
from pathlib import Path
from faster_whisper import WhisperModel


_model = None


def get_model(model_size: str = "base"):
    global _model
    if _model is None:
        _model = WhisperModel(model_size, device="auto", compute_type="auto")
    return _model


def transcribe(audio_path: str, model_size: str = "base", language: str = "ru") -> dict:
    model = get_model(model_size)

    segments, info = model.transcribe(audio_path, language=language, beam_size=5)

    full_text = " ".join(seg.text.strip() for seg in segments)

    return {
        "text": full_text,
        "language": info.language,
        "duration": round(info.duration, 2),
    }
