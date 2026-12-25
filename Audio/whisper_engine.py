from pathlib import Path
import os

from faster_whisper import WhisperModel

class WhisperEngine:
    def __init__(self):
        # Название модели можно будет поменять без изменения кода.
        model_name = os.getenv("LEKTORA_WHISPER_MODEL", "large-v3-turbo")

        # По умолчанию используем CPU, чтобы модуль мог запуститься
        # и на компьютере без NVIDIA-видеокарты.
        device = os.getenv("LEKTORA_WHISPER_DEVICE", "cpu")
        compute_type = os.getenv("LEKTORA_WHISPER_COMPUTE", "int8")

        self.model = WhisperModel(
            model_name,
            device=device,
            compute_type=compute_type
        )

    def transcribe(self, audio_path: str) -> str:
        path = Path(audio_path)

        if not path.is_file():
            raise FileNotFoundError(f"Аудиофайл не найден: {path}")

        segments, info = self.model.transcribe(
            str(path),
            language="ru",
            beam_size=5,
            vad_filter=True
        )

        text_parts = []

        for segment in segments:
            segment_text = segment.text.strip()
            if segment_text:
                text_parts.append(segment_text)

        transcript = "\n".join(text_parts).strip()

        if not transcript:
            raise RuntimeError("Whisper не смог распознать речь в аудиофайле.")

        return transcript