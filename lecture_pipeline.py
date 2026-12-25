from pathlib import Path

from Audio.whisper_engine import WhisperEngine
from AI.qwen_engine import QwenEngine


class LecturePipeline:
    def __init__(self):
        self.whisper = WhisperEngine()
        self.qwen = QwenEngine()

        self.project_root = Path(__file__).resolve().parent
        self.results_dir = self.project_root / "Storage" / "results"
        self.results_dir.mkdir(parents=True, exist_ok=True)

    def analyze(self, audio_path: str) -> Path:
        audio_path = Path(audio_path)

        if not audio_path.is_file():
            raise FileNotFoundError(
                f"Аудиофайл не найден: {audio_path}"
            )

        print("\n[1/3] Распознавание лекции через Whisper...")

        transcript = self.whisper.transcribe(str(audio_path))

        if not transcript or not transcript.strip():
            raise ValueError(
                "Whisper не обнаружил речь в аудиофайле."
            )

        # Создаём папку результатов для этой лекции.
        lecture_dir = self.results_dir / audio_path.stem
        lecture_dir.mkdir(parents=True, exist_ok=True)

        print("\n[2/3] Создание конспекта через Qwen...")

        summary = self._create_summary(transcript)

        if not summary or not summary.strip():
            raise ValueError(
                "Qwen вернула пустой конспект."
            )

        print("\n[3/3] Сохранение конспекта...")

        summary_path = lecture_dir / "summary.md"

        summary_path.write_text(
            summary,
            encoding="utf-8"
        )

        print(f"\nКонспект сохранён: {summary_path}")

        return lecture_dir

    def _create_summary(self, transcript: str) -> str:
        system_prompt = """
Ты — интеллектуальный учебный помощник Lektora.

Твоя задача — преобразовать лекцию в качественный учебный конспект.

Правила:
1. Сохраняй все важные факты, определения и объяснения.
2. Убирай повторы, слова-паразиты и несущественные отступления.
3. Не придумывай информацию, которой нет в лекции.
4. Не сокращай материал до нескольких общих предложений.
5. Сохраняй важные примеры и причинно-следственные связи.
6. Выделяй основные темы и подтемы.
7. Используй понятный русский язык.

Структура результата:
# Название лекции
## Краткое содержание
## Основные темы и подтемы
## Подробный учебный конспект
## Важные определения
## Примеры и пояснения
## Итоговые выводы

Если информации для какого-либо раздела нет, не выдумывай её.
"""

        # Ограничиваем размер одного запроса.
        # Если лекция длинная, сначала обрабатываем её частями.
        chunks = self._split_text(transcript, max_chars=9000)

        if len(chunks) == 1:
            return self.qwen.generate(
                system_prompt,
                "Проанализируй лекцию:\n\n" + chunks[0],
                max_tokens=3500
            )

        partial_notes = []

        for index, chunk in enumerate(chunks, start=1):
            print(f"Обработка части {index} из {len(chunks)}...")

            note = self.qwen.generate(
                system_prompt,
                (
                    f"Это часть {index} из {len(chunks)} одной лекции. "
                    "Составь содержательный конспект этой части. "
                    "Сохрани определения, факты, примеры и связи между понятиями.\n\n"
                    + chunk
                ),
                max_tokens=2500
            )

            partial_notes.append(note)

        print("Объединение частей лекции...")

        return self.qwen.generate(
            system_prompt,
            (
                "Ниже находятся конспекты разных частей одной лекции. "
                "Объедини их в единый последовательный учебный материал. "
                "Удали повторы между частями, но не теряй важные сведения.\n\n"
                + "\n\n".join(partial_notes)
            ),
            max_tokens=4500
        )

    @staticmethod
    def _split_text(text: str, max_chars: int = 9000):
        paragraphs = text.splitlines()
        chunks = []
        current = ""

        for paragraph in paragraphs:
            paragraph = paragraph.strip()

            if not paragraph:
                continue

            if len(paragraph) > max_chars:
                if current:
                    chunks.append(current)
                    current = ""

                for start in range(0, len(paragraph), max_chars):
                    chunks.append(paragraph[start:start + max_chars])

                continue

            if len(current) + len(paragraph) + 1 > max_chars:
                if current:
                    chunks.append(current)

                current = paragraph
            else:
                current = f"{current}\n{paragraph}" if current else paragraph

        if current:
            chunks.append(current)

        return chunks