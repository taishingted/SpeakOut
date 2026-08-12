from typing import Optional

import numpy as np
from faster_whisper import WhisperModel


class Transcriber:
    def __init__(self, model_size: str = "small", device: str = "cpu", compute_type: str = "int8"):
        self.model = WhisperModel(model_size, device=device, compute_type=compute_type)

    def transcribe(self, audio: np.ndarray, language: Optional[str] = None) -> str:
        if audio.size == 0:
            return ""
        segments, _ = self.model.transcribe(audio, language=language, vad_filter=True)
        return "".join(seg.text for seg in segments).strip()
