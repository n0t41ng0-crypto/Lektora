
import json

from Audio.audio_manager import AudioManager
from lecture_pipeline import LecturePipeline
from AI.Qwen_server import QwenServer
from QA import QAEngine, AssessmentEngine


class LektoraAssistant:
    def __init__(self):
        # Управление аудиофайлами.
        self.audio_manager = AudioManager()

        # Конвейер Whisper + Qwen.
        self.pipeline = None

        # Модуль вопросов и ответов.
        self.qa_engine = None

        # Модуль тестов и развёрнутых заданий.
        self.assessment_engine = None

    # -------------------------------------------------
    # СОЗДАНИЕ МОДУЛЕЙ
    # -------------------------------------------------

    def get_pipeline(self):
        """Создаёт конвейер обработки лекций при первом обращении."""
        if self.pipeline is None:
            self.pipeline = LecturePipeline()
        return self.pipeline

    def get_qa_engine(self):
        """Создаёт модуль вопросов и ответов при первом обращении."""
        if self.qa_engine is None:
            self.qa_engine = QAEngine()
        return self.qa_engine

    def get_assessment_engine(self):
        """Создаёт модуль тестирования при первом обращении."""
        if self.assessment_engine is None:
            self.assessment_engine = AssessmentEngine(
                self.get_qa_engine()
            )
        return self.assessment_engine

    # -------------------------------------------------
    # ГЛАВНОЕ МЕНЮ
    # -------------------------------------------------

    def print_menu(self):
        print("\n" + "=" * 50)
        print("                    LEKTORA")
        print("           Система конспектирования лекций")
        print("=" * 50)

        print("\nРАБОТА С ЛЕКЦИЯМИ")
        print("1. Загрузить аудиофайл")
        print("2. Показать аудиофайлы")
        print("3. Проанализировать аудиофайл")

        print("\nВОПРОСЫ И ОТВЕТЫ")
        print("4. Задать вопрос по лекции")

        print("\nТЕСТИРОВАНИЕ")
        print("5. Создать тест по лекции")
        print("6. Пройти тест")
        print("7. Создать задания с развёрнутым ответом")
        print("8. Выполнить задание и получить оценку")

        print("\nДРУГОЕ")
        print("9. Выход")
        print("=" * 50)

    # -------------------------------------------------
    # ВСПОМОГАТЕЛЬНЫЕ МЕТОДЫ
    # -------------------------------------------------

    def choose_lecture(self):
        """
        Показывает лекции, для которых уже создан конспект,
        и позволяет выбрать одну из них.
        """
        qa = self.get_qa_engine()
        lectures = qa.get_lectures()

        if not lectures:
            print("\nПока нет обработанных лекций.")
            print("Сначала загрузи и проанализируй аудиофайл.")
            return None

        print("\nДоступные лекции:")

        for number, lecture_dir in enumerate(lectures, start=1):
            print(f"{number}. {lecture_dir.name}")

        choice = input("\nНомер лекции: ").strip()

        try:
            index = int(choice) - 1
        except ValueError:
            print("Нужно ввести номер лекции.")
            return None

        if index < 0 or index >= len(lectures):
            print("Лекции с таким номером нет.")
            return None

        return lectures[index]

    def ask_count(self, message, default, minimum, maximum):
        """Запрашивает количество вопросов или заданий."""
        value = input(
            f"{message} (от {minimum} до {maximum}, "
            f"по умолчанию {default}): "
        ).strip()

        if not value:
            return default

        try:
            count = int(value)
        except ValueError:
            print("Нужно ввести целое число.")
            return None

        if not minimum <= count <= maximum:
            print(f"Допустимое количество: от {minimum} до {maximum}.")
            return None

        return count

    # -------------------------------------------------
    # ЗАГРУЗКА И ОБРАБОТКА АУДИО
    # -------------------------------------------------

    def upload_audio(self):
        source = input("\nУкажи путь к аудиофайлу: ").strip().strip('"')

        try:
            audio_path = self.audio_manager.import_audio(source)
            print(f"\nФайл успешно добавлен: {audio_path}")

            answer = input(
                "Запустить анализ сейчас? (д/н): "
            ).strip().lower()

            if answer in ("д", "да", "y", "yes"):
                self.analyze_audio(audio_path)

        except Exception as error:
            print(f"\nОшибка загрузки аудио: {error}")

    def show_audio_files(self):
        audio_files = self.audio_manager.list_audio()

        if not audio_files:
            print("\nАудиофайлы пока не загружены.")
            return

        print("\nСписок аудиофайлов:")

        for index, path in enumerate(audio_files, start=1):
            print(f"{index}. {path.name} [{path.parent.name}]")

    def choose_audio(self):
        audio_files = self.audio_manager.list_audio()

        if not audio_files:
            print("\nНет аудиофайлов для обработки.")
            return None

        print("\nВыбери аудиофайл:")

        for index, path in enumerate(audio_files, start=1):
            print(f"{index}. {path.name} [{path.parent.name}]")

        choice = input("\nНомер файла: ").strip()

        try:
            index = int(choice) - 1
        except ValueError:
            print("Введи номер файла.")
            return None

        if index < 0 or index >= len(audio_files):
            print("Нет файла с таким номером.")
            return None

        return audio_files[index]

    def analyze_audio(self, audio_path):
        try:
            print("\nЗапускаю обработку лекции...")

            pipeline = self.get_pipeline()
            result_dir = pipeline.analyze(str(audio_path))

            if audio_path.parent.name == "inbox":
                processed_path = self.audio_manager.mark_as_processed(
                    audio_path
                )
                print(f"\nИсходное аудио перемещено: {processed_path}")

            print("\nАнализ успешно завершён!")
            print(f"Результаты сохранены в: {result_dir}")

        except Exception as error:
            print(f"\nНе удалось обработать лекцию: {error}")
            print("Исходный аудиофайл оставлен на прежнем месте.")

    # -------------------------------------------------
    # ВОПРОСЫ ПО ЛЕКЦИИ
    # -------------------------------------------------

    def ask_question(self):
        lecture_dir = self.choose_lecture()

        if lecture_dir is None:
            return

        question = input("\nНапиши свой вопрос по лекции: ").strip()

        if not question:
            print("Вопрос не может быть пустым.")
            return

        try:
            qa = self.get_qa_engine()

            print("\nQwen готовит ответ...\n")
            answer = qa.ask(lecture_dir, question)

            print("=" * 50)
            print("ОТВЕТ LEKTORA")
            print("=" * 50)
            print(answer)

        except Exception as error:
            print(f"\nНе удалось получить ответ: {error}")

    # -------------------------------------------------
    # СОЗДАНИЕ ТЕСТА
    # -------------------------------------------------

    def create_quiz(self):
        lecture_dir = self.choose_lecture()

        if lecture_dir is None:
            return

        question_count = self.ask_count(
            "Сколько вопросов создать",
            default=10,
            minimum=1,
            maximum=30
        )

        if question_count is None:
            return

        try:
            engine = self.get_assessment_engine()

            print("\nQwen создаёт тест. Это может занять некоторое время...")

            quiz, quiz_path = engine.generate_quiz(
                lecture_dir,
                question_count
            )

            print("\nТест успешно создан!")
            print(f"Название: {quiz.get('title', 'Тест по лекции')}")
            print(f"Количество вопросов: {len(quiz['questions'])}")
            print(f"Файл теста: {quiz_path}")

        except Exception as error:
            print(f"\nНе удалось создать тест: {error}")

    # -------------------------------------------------
    # ПРОХОЖДЕНИЕ ТЕСТА
    # -------------------------------------------------

    def take_quiz(self):
        lecture_dir = self.choose_lecture()

        if lecture_dir is None:
            return

        quiz_path = lecture_dir / "quiz.json"

        if not quiz_path.is_file():
            print("\nДля этой лекции ещё не создан тест.")
            print("Сначала выбери пункт «Создать тест по лекции».")
            return

        try:
            quiz = json.loads(
                quiz_path.read_text(encoding="utf-8")
            )
        except (OSError, json.JSONDecodeError) as error:
            print(f"\nНе удалось прочитать файл теста: {error}")
            return

        questions = quiz.get("questions")

        if not isinstance(questions, list) or not questions:
            print("\nВ файле теста нет вопросов.")
            return

        score = 0
        total = len(questions)

        print("\n" + "=" * 50)
        print(quiz.get("title", "Тест по лекции"))
        print(f"Количество вопросов: {total}")
        print("=" * 50)

        for number, question in enumerate(questions, start=1):
            print(f"\nВопрос {number} из {total}")
            print(question["question"])

            options = question["options"]

            for option_number, option in enumerate(options, start=1):
                print(f"{option_number}. {option}")

            while True:
                answer = input("\nТвой ответ (1–4): ").strip()

                try:
                    answer_index = int(answer) - 1
                except ValueError:
                    print("Введи номер варианта от 1 до 4.")

                if answer_index not in range(4):
                    print("Выбери вариант от 1 до 4.")
                    continue

                break

            correct_index = question["correct_index"]

            if answer_index == correct_index:
                score += 1
                print("\nВерно!")
            else:
                print("\nНеверно.")
                print(
                    "Правильный ответ: "
                    f"{options[correct_index]}"
                )

            explanation = question.get("explanation", "")

            if explanation:
                print(f"Объяснение: {explanation}")

        percentage = score / total * 100

        print("\n" + "=" * 50)
        print("ТЕСТ ЗАВЕРШЁН")
        print("=" * 50)
        print(f"Правильных ответов: {score} из {total}")
        print(f"Результат: {percentage:.1f}%")

        if percentage == 100:
            print("Отлично! Все ответы правильные.")
        elif percentage >= 80:
            print("Очень хороший результат!")
        elif percentage >= 60:
            print("Хороший результат, но есть что повторить.")
        else:
            print("Рекомендуется повторить материал лекции.")

        print("=" * 50)

    # -------------------------------------------------
    # СОЗДАНИЕ РАЗВЁРНУТЫХ ЗАДАНИЙ
    # -------------------------------------------------

    def create_open_tasks(self):
        lecture_dir = self.choose_lecture()

        if lecture_dir is None:
            return

        task_count = self.ask_count(
            "Сколько заданий создать",
            default=5,
            minimum=1,
            maximum=20
        )

        if task_count is None:
            return

        try:
            engine = self.get_assessment_engine()

            print("\nQwen создаёт задания с развёрнутым ответом...")

            result, tasks_path = engine.generate_open_tasks(
                lecture_dir,
                task_count
            )

            print("\nЗадания успешно созданы!")
            print(f"Название: {result.get('title', 'Задания по лекции')}")
            print(f"Количество заданий: {len(result['tasks'])}")
            print(f"Файл заданий: {tasks_path}")

        except Exception as error:
            print(f"\nНе удалось создать задания: {error}")

    # -------------------------------------------------
    # ВЫПОЛНЕНИЕ И ПРОВЕРКА РАЗВЁРНУТОГО ЗАДАНИЯ
    # -------------------------------------------------

    def complete_open_task(self):
        lecture_dir = self.choose_lecture()

        if lecture_dir is None:
            return

        tasks_path = lecture_dir / "open_tasks.json"

        if not tasks_path.is_file():
            print("\nДля этой лекции ещё не созданы задания.")
            print("Сначала выбери пункт «Создать задания».")
            return

        try:
            data = json.loads(
                tasks_path.read_text(encoding="utf-8")
            )
        except (OSError, json.JSONDecodeError) as error:
            print(f"\nНе удалось прочитать задания: {error}")
            return

        tasks = data.get("tasks")

        if not isinstance(tasks, list) or not tasks:
            print("\nВ файле нет доступных заданий.")
            return

        print("\nДоступные задания:")

        for number, task in enumerate(tasks, start=1):
            print(f"{number}. {task['task']}")

        choice = input("\nНомер задания: ").strip()

        try:
            task_index = int(choice) - 1
        except ValueError:
            print("Введи номер задания.")
            return

        if task_index < 0 or task_index >= len(tasks):
            print("Задания с таким номером нет.")
            return

        selected_task = tasks[task_index]

        print("\n" + "=" * 50)
        print("ТВОЁ ЗАДАНИЕ")
        print("=" * 50)
        print(selected_task["task"])
        print("\nНапиши развёрнутый ответ.")
        print("Чтобы закончить ввод, нажми Enter на пустой строке.")

        answer_lines = []

        while True:
            line = input()

            if not line.strip():
                break

            answer_lines.append(line)

        student_answer = "\n".join(answer_lines).strip()

        if not student_answer:
            print("\nОтвет пустой. Проверка не выполнена.")
            return

        try:
            engine = self.get_assessment_engine()

            print("\nQwen проверяет твой ответ по критериям...")

            grade = engine.grade_open_answer(
                lecture_dir,
                task_index,
                student_answer
            )

            print("\n" + "=" * 50)
            print("РЕЗУЛЬТАТ ПРОВЕРКИ")
            print("=" * 50)

            print(
                f"Оценка: {grade['score']} "
                f"из {grade['max_score']} баллов"
            )

            if grade.get("feedback"):
                print(f"\nКомментарий:\n{grade['feedback']}")

            if grade.get("correct_points"):
                print("\nЧто выполнено правильно:")
                for point in grade["correct_points"]:
                    print(f"- {point}")

            if grade.get("missing_points"):
                print("\nЧто нужно было добавить:")
                for point in grade["missing_points"]:
                    print(f"- {point}")

            if grade.get("mistakes"):
                print("\nОшибки:")
                for mistake in grade["mistakes"]:
                    print(f"- {mistake}")

            if grade.get("recommendation"):
                print(
                    "\nРекомендация:\n"
                    f"{grade['recommendation']}"
                )

            print("=" * 50)

        except Exception as error:
            print(f"\nНе удалось проверить ответ: {error}")

    # -------------------------------------------------
    # ЗАПУСК ASSISTANT
    # -------------------------------------------------

    def run(self):
        print("\nПривет! Я учебный помощник Lektora.")

        while True:
            self.print_menu()
            choice = input("\nВыбери действие: ").strip()

            if choice == "1":
                self.upload_audio()

            elif choice == "2":
                self.show_audio_files()

            elif choice == "3":
                audio_path = self.choose_audio()

                if audio_path is not None:
                    self.analyze_audio(audio_path)

            elif choice == "4":
                self.ask_question()

            elif choice == "5":
                self.create_quiz()

            elif choice == "6":
                self.take_quiz()

            elif choice == "7":
                self.create_open_tasks()

            elif choice == "8":
                self.complete_open_task()

            elif choice == "9":
                print("\nРабота Lektora завершена. До встречи!")
                break

            else:
                print("\nНеизвестная команда. Выбери пункт от 1 до 9.")


if __name__ == "__main__":
    qwen_server = QwenServer()

    try:
        qwen_server.start()

        assistant = LektoraAssistant()
        assistant.run()

    except KeyboardInterrupt:
        print("\nРабота Lektora прервана.")

    except Exception as error:
        print(f"\nОшибка запуска Lektora: {error}")

    finally:
        qwen_server.stop()
