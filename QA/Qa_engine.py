
from pathlib import Path
import json

from AI.qwen_engine import QwenEngine


class QAEngine:
    """Вопросы и ответы по сохранённым лекциям Lektora."""

    def __init__(self, qwen_engine=None, results_dir=None):
        self.project_root = Path(__file__).resolve().parents[1]

        self.results_dir = (
            Path(results_dir)
            if results_dir
            else self.project_root / "Storage" / "results"
        )

        self.results_dir.mkdir(parents=True, exist_ok=True)

        # Используем уже существующее подключение к Qwen.
        self.qwen = qwen_engine or QwenEngine()

    def get_lectures(self):
        """Возвращает папки лекций, в которых есть summary.md."""
        if not self.results_dir.exists():
            return []

        lectures = [
            folder
            for folder in self.results_dir.iterdir()
            if folder.is_dir() and (folder / "summary.md").is_file()
        ]

        return sorted(
            lectures,
            key=lambda folder: folder.stat().st_mtime,
            reverse=True
        )

    def load_summary(self, lecture_dir):
        """Загружает конспект выбранной лекции."""
        lecture_dir = Path(lecture_dir).resolve()
        results_root = self.results_dir.resolve()

        # Не позволяем загружать файлы за пределами Storage/results.
        if not lecture_dir.is_relative_to(results_root):
            raise ValueError("Папка лекции находится вне Storage/results.")

        summary_path = lecture_dir / "summary.md"

        if not summary_path.is_file():
            raise FileNotFoundError(
                f"Конспект не найден: {summary_path}"
            )

        summary = summary_path.read_text(encoding="utf-8").strip()

        if not summary:
            raise ValueError("Конспект лекции пуст.")

        return summary

    def _history_path(self, lecture_dir):
        return Path(lecture_dir) / "qa_history.json"

    def _load_history(self, lecture_dir):
        """Загружает историю общения по конкретной лекции."""
        history_path = self._history_path(lecture_dir)

        if not history_path.exists():
            return []

        try:
            data = json.loads(history_path.read_text(encoding="utf-8"))

            if isinstance(data, list):
                return data[-12:]

        except (json.JSONDecodeError, OSError):
            pass

        return []

    def _save_history(self, lecture_dir, history):
        """Сохраняет последние 12 сообщений (6 пар вопрос-ответ)."""
        history_path = self._history_path(lecture_dir)

        history_path.write_text(
            json.dumps(
                history[-12:],
                ensure_ascii=False,
                indent=2
            ),
            encoding="utf-8"
        )

    def ask(self, lecture_dir, question):
        """Отвечает на вопрос по выбранной лекции."""
        question = question.strip()

        if not question:
            raise ValueError("Введи вопрос.")

        summary = self.load_summary(lecture_dir)
        history = self._load_history(lecture_dir)

        system_prompt = """
Ты — учебный помощник Lektora.

Твоя задача — отвечать на вопросы пользователя по выбранной лекции.

Правила:
1. В первую очередь используй только содержание предоставленного конспекта.
2. Не придумывай факты, числа, определения и утверждения.
3. Если ответа нет в конспекте, прямо сообщи об этом.
4. Если используешь общеизвестные дополнительные сведения,
   обязательно обозначь их как дополнительное пояснение,
   а не как содержание лекции.
5. Объясняй материал понятным русским языком.
6. При необходимости используй списки и примеры.
7. Учитывай предыдущие вопросы и ответы в этой беседе.
8. Не повторяй весь конспект, если пользователь спрашивает
   об отдельной теме.
"""

        previous_dialogue = []

        for message in history[-12:]:
            role = message.get("role")
            content = message.get("content", "")

            if role == "user":
                previous_dialogue.append(
                    f"Пользователь: {content}"
                )
            elif role == "assistant":
                previous_dialogue.append(
                    f"Lektora: {content}"
                )

        dialogue = "\n".join(previous_dialogue)

        user_prompt = f"""
КОНСПЕКТ ВЫБРАННОЙ ЛЕКЦИИ:

{summary}

ПРЕДЫДУЩИЙ ДИАЛОГ:

{dialogue if dialogue else "Предыдущих сообщений нет."}

НОВЫЙ ВОПРОС ПОЛЬЗОВАТЕЛЯ:

{question}

Дай точный и понятный ответ.
"""

        answer = self.qwen.generate(
            system_prompt,
            user_prompt,
            max_tokens=1500,
            temperature=0.2
        )

        if not answer or not answer.strip():
            raise RuntimeError("Qwen вернула пустой ответ.")

        history.append({
            "role": "user",
            "content": question
        })

        history.append({
            "role": "assistant",
            "content": answer.strip()
        })

        self._save_history(lecture_dir, history)

        return answer.strip()

    def clear_history(self, lecture_dir):
        """Удаляет историю вопросов по выбранной лекции."""
        history_path = self._history_path(lecture_dir)

        if history_path.exists():
            history_path.unlink()
