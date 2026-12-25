
from pathlib import Path
import json
import re

from QA.Qa_engine import QAEngine


class AssessmentEngine:
    """
    Создание тестов и заданий с развёрнутым ответом
    на основе сохранённых конспектов Lektora.
    """

    def __init__(self, qa_engine=None):
        # Используем уже существующий QAEngine.
        self.qa = qa_engine or QAEngine()

        # Берём тот же объект подключения к Qwen.
        self.qwen = self.qa.qwen

    def _parse_json(self, text):
        """
        Преобразует ответ Qwen в Python-словарь.
        Убирает Markdown-обрамление, если модель его добавила.
        """

        text = text.strip()

        # Удаляем ```json и ``` в начале и конце ответа.
        text = re.sub(
            r"^```(?:json)?\s*|\s*```$",
            "",
            text,
            flags=re.IGNORECASE
        ).strip()

        try:
            return json.loads(text)

        except json.JSONDecodeError:
            # Если модель добавила пояснение вокруг JSON,
            # пытаемся извлечь JSON-объект.
            start = text.find("{")
            end = text.rfind("}")

            if start == -1 or end == -1:
                raise ValueError(
                    "Qwen не вернула корректный JSON."
                )

            return json.loads(text[start:end + 1])

    def _save_json(self, lecture_dir, filename, data):
        """Сохраняет учебные материалы в папке лекции."""

        lecture_dir = Path(lecture_dir)

        file_path = lecture_dir / filename

        file_path.write_text(
            json.dumps(
                data,
                ensure_ascii=False,
                indent=2
            ),
            encoding="utf-8"
        )

        return file_path

    def generate_quiz(self, lecture_dir, question_count=10):
        """
        Создаёт тест с вариантами ответов.
        Один вопрос — четыре варианта — один правильный ответ.
        """

        if not 1 <= question_count <= 30:
            raise ValueError(
                "Количество вопросов должно быть от 1 до 30."
            )

        summary = self.qa.load_summary(lecture_dir)

        system_prompt = """
Ты — преподаватель и специалист по созданию учебных тестов.

Создавай тесты исключительно на основе предоставленного конспекта.

Правила:
1. Не добавляй факты, которых нет в конспекте.
2. Создавай вопросы разной сложности.
3. Каждый вопрос должен проверять конкретное знание.
4. У каждого вопроса ровно четыре варианта ответа.
5. Только один вариант должен быть правильным.
6. Неправильные варианты должны выглядеть правдоподобно.
7. Не допускай двусмысленных вопросов.
8. Не повторяй один и тот же вопрос разными словами.
9. Объяснение должно показывать, почему ответ правильный.
10. Верни только корректный JSON без Markdown и пояснений.

Формат:

{
  "title": "Название теста",
  "questions": [
    {
      "question": "Текст вопроса",
      "options": [
        "Вариант А",
        "Вариант Б",
        "Вариант В",
        "Вариант Г"
      ],
      "correct_index": 0,
      "explanation": "Объяснение правильного ответа"
    }
  ]
}

correct_index — номер правильного варианта:
0 — первый, 1 — второй, 2 — третий, 3 — четвёртый.
"""

        user_prompt = f"""
Создай тест из {question_count} вопросов.

КОНСПЕКТ ЛЕКЦИИ:

{summary}

Верни ровно {question_count} вопросов в указанном JSON-формате.
"""

        response = self.qwen.generate(
            system_prompt,
            user_prompt,
            max_tokens=3500,
            temperature=0.3
        )

        quiz = self._parse_json(response)

        questions = quiz.get("questions")

        if not isinstance(questions, list):
            raise ValueError(
                "В ответе Qwen отсутствует список вопросов."
            )

        if len(questions) != question_count:
            raise ValueError(
                f"Ожидалось {question_count} вопросов, "
                f"получено {len(questions)}."
            )

        for number, question in enumerate(questions, start=1):
            if not isinstance(question, dict):
                raise ValueError(
                    f"Вопрос №{number} имеет неправильный формат."
                )

            options = question.get("options")
            correct_index = question.get("correct_index")

            if not isinstance(question.get("question"), str):
                raise ValueError(
                    f"У вопроса №{number} отсутствует текст."
                )

            if (
                not isinstance(options, list)
                or len(options) != 4
                or not all(isinstance(item, str) for item in options)
            ):
                raise ValueError(
                    f"У вопроса №{number} должно быть "
                    "ровно четыре варианта ответа."
                )

            if (
                not isinstance(correct_index, int)
                or isinstance(correct_index, bool)
                or correct_index not in range(4)
            ):
                raise ValueError(
                    f"У вопроса №{number} неправильный "
                    "номер правильного ответа."
                )

            if not isinstance(question.get("explanation"), str):
                raise ValueError(
                    f"У вопроса №{number} отсутствует объяснение."
                )

        quiz["title"] = quiz.get(
            "title",
            "Тест по лекции"
        )

        quiz["questions"] = questions

        quiz_path = self._save_json(
            lecture_dir,
            "quiz.json",
            quiz
        )

        return quiz, quiz_path

    def generate_open_tasks(self, lecture_dir, task_count=5):
        """
        Создаёт задания, требующие развёрнутого ответа.
        """

        if not 1 <= task_count <= 20:
            raise ValueError(
                "Количество заданий должно быть от 1 до 20."
            )

        summary = self.qa.load_summary(lecture_dir)

        system_prompt = """
Ты — преподаватель, создающий задания для проверки понимания лекции.

Создавай задания исключительно на основе конспекта.

Правила:
1. Вопросы должны требовать объяснения, а не простого угадывания.
2. Проверяй понимание причин, функций, различий и взаимосвязей.
3. Не добавляй факты, которых нет в лекции.
4. Для каждого задания подготовь образцовый ответ.
5. Выдели ключевые элементы, которые должны присутствовать
   в хорошем ответе ученика.
6. Составь критерии оценивания.
7. Максимальная оценка каждого задания — 10 баллов.
8. Верни только корректный JSON без Markdown и пояснений.

Формат:

{
  "title": "Задания по лекции",
  "tasks": [
    {
      "task": "Текст задания",
      "model_answer": "Образцовый ответ",
      "key_points": [
        "Первый ключевой элемент",
        "Второй ключевой элемент"
      ],
      "rubric": [
        {
          "criterion": "Название критерия",
          "points": 5
        },
        {
          "criterion": "Другой критерий",
          "points": 5
        }
      ],
      "max_score": 10
    }
  ]
}
"""

        user_prompt = f"""
Создай {task_count} заданий с развёрнутым ответом.

КОНСПЕКТ ЛЕКЦИИ:

{summary}

Верни ровно {task_count} заданий в указанном JSON-формате.
"""

        response = self.qwen.generate(
            system_prompt,
            user_prompt,
            max_tokens=4000,
            temperature=0.3
        )

        result = self._parse_json(response)

        tasks = result.get("tasks")

        if not isinstance(tasks, list):
            raise ValueError(
                "В ответе Qwen отсутствует список заданий."
            )

        if len(tasks) != task_count:
            raise ValueError(
                f"Ожидалось {task_count} заданий, "
                f"получено {len(tasks)}."
            )

        for number, task in enumerate(tasks, start=1):
            if not isinstance(task, dict):
                raise ValueError(
                    f"Задание №{number} имеет неправильный формат."
                )

            if not isinstance(task.get("task"), str):
                raise ValueError(
                    f"У задания №{number} отсутствует текст."
                )

            if not isinstance(task.get("model_answer"), str):
                raise ValueError(
                    f"У задания №{number} отсутствует образцовый ответ."
                )

            if not isinstance(task.get("key_points"), list):
                raise ValueError(
                    f"У задания №{number} отсутствуют ключевые элементы."
                )

            if not isinstance(task.get("rubric"), list):
                raise ValueError(
                    f"У задания №{number} отсутствуют критерии."
                )

            max_score = task.get("max_score")

            if (
                not isinstance(max_score, int)
                or isinstance(max_score, bool)
                or max_score <= 0
            ):
                raise ValueError(
                    f"У задания №{number} неправильная максимальная оценка."
                )

            rubric = task["rubric"]

            if not all(
                isinstance(item, dict)
                and isinstance(item.get("criterion"), str)
                and isinstance(item.get("points"), int)
                and not isinstance(item.get("points"), bool)
                and item["points"] >= 0
                for item in rubric
            ):
                raise ValueError(
                    f"Критерии задания №{number} имеют неправильный формат."
                )

            if sum(item["points"] for item in rubric) != max_score:
                raise ValueError(
                    f"Сумма баллов критериев задания №{number} "
                    "не совпадает с max_score."
                )

        result["title"] = result.get(
            "title",
            "Задания по лекции"
        )

        result["tasks"] = tasks

        tasks_path = self._save_json(
            lecture_dir,
            "open_tasks.json",
            result
        )

        return result, tasks_path

    def grade_open_answer(
        self,
        lecture_dir,
        task_index,
        student_answer
    ):
        """
        Проверяет развёрнутый ответ ученика по критериям задания.
        """

        student_answer = student_answer.strip()

        if not student_answer:
            raise ValueError("Ответ ученика не может быть пустым.")

        tasks_path = (
            Path(lecture_dir) / "open_tasks.json"
        )

        if not tasks_path.is_file():
            raise FileNotFoundError(
                "Сначала необходимо создать задания."
            )

        data = json.loads(
            tasks_path.read_text(encoding="utf-8")
        )

        tasks = data.get("tasks", [])

        if not 0 <= task_index < len(tasks):
            raise IndexError("Задания с таким номером нет.")

        task = tasks[task_index]

        system_prompt = """
Ты — строгий, справедливый и доброжелательный преподаватель.

Оцени ответ ученика по заданию и критериям.

Правила:
1. Максимальная оценка указана в задании.
2. Не ставь баллы за сведения, которых ученик не написал.
3. Учитывай смысл ответа, а не только совпадение слов.
4. Не требуй дословного повторения образцового ответа.
5. Отмечай правильные части ответа.
6. Указывай ошибки и пропущенные важные сведения.
7. Не завышай оценку из вежливости.
8. Не занижай оценку за другой корректный способ объяснения.
9. Верни только JSON.

Формат:

{
  "score": 7,
  "max_score": 10,
  "feedback": "Общий комментарий",
  "correct_points": [
    "Что ученик объяснил правильно"
  ],
  "missing_points": [
    "Что необходимо добавить"
  ],
  "mistakes": [
    "Какие ошибки допущены"
  ],
  "recommendation": "Что повторить"
}
"""

        user_prompt = f"""
ЗАДАНИЕ:

{task["task"]}

КРИТЕРИИ ОЦЕНИВАНИЯ:

{json.dumps(task["rubric"], ensure_ascii=False, indent=2)}

КЛЮЧЕВЫЕ ЭЛЕМЕНТЫ ОТВЕТА:

{json.dumps(task["key_points"], ensure_ascii=False, indent=2)}

ОБРАЗЦОВЫЙ ОТВЕТ:

{task["model_answer"]}

ОТВЕТ УЧЕНИКА:

{student_answer}

Оцени ответ по критериям.
Максимум: {task["max_score"]} баллов.
"""

        response = self.qwen.generate(
            system_prompt,
            user_prompt,
            max_tokens=1500,
            temperature=0.1
        )

        grade = self._parse_json(response)

        score = grade.get("score")
        max_score = task["max_score"]

        if (
            not isinstance(score, (int, float))
            or isinstance(score, bool)
            or not 0 <= score <= max_score
        ):
            raise ValueError(
                "Qwen вернула недопустимое количество баллов."
            )

        grade["max_score"] = max_score

        return grade
