from pathlib import Path
from datetime import datetime
import traceback
import faulthandler

from PySide6.QtCore import QObject, QThread, Signal
from PySide6.QtWidgets import QFileDialog

from Audio.audio_manager import AudioManager
from lecture_pipeline import LecturePipeline


# ============================================================
# Поток анализа лекции
# ============================================================

class AnalysisWorker(QThread):

    completed = Signal(str, str)
    failed = Signal(str)
    progress = Signal(str)

    def __init__(self, audio_path, parent=None):
        super().__init__(parent)
        self.audio_path = Path(audio_path)

    def run(self):
        project_root = Path(__file__).resolve().parents[1]

        logs_dir = project_root / "Storage" / "logs"
        logs_dir.mkdir(parents=True, exist_ok=True)

        log_path = logs_dir / "analysis_crash.log"

        try:
            with open(log_path, "a", encoding="utf-8") as log_file:

                log_file.write(
                    "\n\n" + "=" * 60 + "\n"
                )
                log_file.write(
                    f"Начало обработки: {datetime.now()}\n"
                )
                log_file.write(
                    f"Аудиофайл: {self.audio_path}\n"
                )
                log_file.flush()

                try:
                    faulthandler.enable(
                        file=log_file,
                        all_threads=True
                    )

                    self.progress.emit(
                        "Подготовка движков распознавания и анализа..."
                    )

                    log_file.write(
                        "[1] Создание LecturePipeline\n"
                    )
                    log_file.flush()

                    pipeline = LecturePipeline()

                    self.progress.emit(
                        "Whisper распознаёт аудиозапись, "
                        "Qwen готовит конспект. Это может занять время..."
                    )

                    log_file.write(
                        "[2] Запуск pipeline.analyze\n"
                    )
                    log_file.flush()

                    result_dir = pipeline.analyze(
                        str(self.audio_path)
                    )

                    self.progress.emit(
                        "Сохранение результата и завершение обработки..."
                    )

                    log_file.write(
                        "[3] Перемещение обработанного аудио\n"
                    )
                    log_file.flush()

                    audio_manager = AudioManager()

                    if self.audio_path.parent.name == "inbox":
                        processed_path = (
                            audio_manager.mark_as_processed(
                                self.audio_path
                            )
                        )
                    else:
                        processed_path = self.audio_path

                    log_file.write(
                        "Обработка успешно завершена.\n"
                    )
                    log_file.flush()

                    self.completed.emit(
                        str(result_dir),
                        str(processed_path)
                    )

                except Exception:
                    error_details = traceback.format_exc()

                    log_file.write(
                        "\nОШИБКА PYTHON:\n"
                        + error_details
                        + "\n"
                    )
                    log_file.flush()

                    self.failed.emit(error_details)

                finally:
                    if faulthandler.is_enabled():
                        faulthandler.disable()

        except Exception:
            error_details = traceback.format_exc()

            print(
                "Не удалось выполнить обработку или записать журнал:",
                error_details,
                flush=True
            )

            self.failed.emit(error_details)


# ============================================================
# Контроллер Backend
# ============================================================

class BackendController(QObject):

    def __init__(self, main_window):
        super().__init__(main_window)

        self.window = main_window
        self.audio_manager = AudioManager()
        self.worker = None

        self.lectures_page = self.window.lectures_page

        # Подключаем действия страницы лекций.
        self.lectures_page.actionRequested.connect(
            self.handle_lecture_action
        )

        # Загружаем список аудиофайлов при запуске.
        self.refresh_audio_list()

    # --------------------------------------------------------
    # Обработка действий страницы лекций
    # --------------------------------------------------------

    def handle_lecture_action(self, action):

        if action == "upload_audio":
            self.upload_audio()

        elif action == "analyze_audio":
            self.analyze_audio()

        elif action == "open_results":
            self.open_results()

    # --------------------------------------------------------
    # Обновление списка аудиофайлов
    # --------------------------------------------------------

    def refresh_audio_list(self):

        audio_files = self.audio_manager.list_audio()

        self.lectures_page.set_audio_files(audio_files)

    # --------------------------------------------------------
    # Загрузка аудио
    # --------------------------------------------------------

    def upload_audio(self):

        file_path, _ = QFileDialog.getOpenFileName(
            self.window,
            "Выбрать аудиолекцию",
            "",
            (
                "Аудиофайлы (*.wav *.mp3 *.m4a "
                "*.flac *.ogg *.aac *.wma)"
            )
        )

        if not file_path:
            return

        try:
            saved_path = self.audio_manager.import_audio(
                file_path
            )

            self.refresh_audio_list()

            self.window.statusBar().showMessage(
                f"Аудиофайл добавлен: {saved_path.name}",
                5000
            )

        except Exception:
            error_details = traceback.format_exc()
            print(error_details)

            self.window.show_error(error_details)

    # --------------------------------------------------------
    # Запуск анализа
    # --------------------------------------------------------

    def analyze_audio(self):

        # Проверяем, не работает ли уже другой анализ.
        if self.worker is not None and self.worker.isRunning():

            self.window.statusBar().showMessage(
                "Дождись завершения текущего анализа.",
                4000
            )
            return

        audio_path = self.lectures_page.get_selected_audio()

        if not audio_path:

            self.window.statusBar().showMessage(
                "Сначала выбери аудиолекцию из списка.",
                4000
            )
            return

        self.worker = AnalysisWorker(audio_path, self.window)

        # Подключаем сигналы потока.
        self.worker.progress.connect(
            self.update_analysis_status
        )

        self.worker.completed.connect(
            self.analysis_completed
        )

        self.worker.failed.connect(
            self.analysis_failed
        )

        self.worker.finished.connect(
            self.analysis_finished
        )

        # Показываем страницу анализа.
        self.window.show_analysis(
            Path(audio_path).name
        )

        self.window.statusBar().showMessage(
            "Выполняется анализ лекции..."
        )

        self.worker.start()

    # --------------------------------------------------------
    # Обновление состояния анализа
    # --------------------------------------------------------

    def update_analysis_status(self, message):

        self.window.analysis_page.set_status(message)

    # --------------------------------------------------------
    # Успешное завершение анализа
    # --------------------------------------------------------

    def analysis_completed(self, result_dir, processed_path):

        self.refresh_audio_list()

        result_dir = Path(result_dir)
        summary_path = result_dir / "summary.md"

        try:
            if not summary_path.is_file():
                raise FileNotFoundError(
                    f"Файл конспекта не найден: {summary_path}"
                )

            summary_text = summary_path.read_text(
                encoding="utf-8"
            )

            if not summary_text.strip():
                raise ValueError(
                    "Файл конспекта существует, но он пустой."
                )

            self.window.show_result(summary_text)

            self.window.statusBar().showMessage(
                "Анализ завершён. Конспект готов.",
                7000
            )

        except Exception:
            error_details = traceback.format_exc()
            print(error_details)

            self.window.show_error(error_details)

    # --------------------------------------------------------
    # Ошибка анализа
    # --------------------------------------------------------

    def analysis_failed(self, error):

        print("\n" + "=" * 60)
        print("ОШИБКА ПРИ ОБРАБОТКЕ ЛЕКЦИИ")
        print("=" * 60)
        print(error)
        print("=" * 60 + "\n")

        self.window.show_error(error)

        self.window.statusBar().showMessage(
            "Не удалось обработать лекцию.",
            7000
        )

    # --------------------------------------------------------
    # Завершение потока
    # --------------------------------------------------------

    def analysis_finished(self):

        self.worker = None

    # --------------------------------------------------------
    # Открытие последнего результата
    # --------------------------------------------------------

    def open_results(self):

        project_root = Path(__file__).resolve().parents[1]
        results_dir = project_root / "Storage" / "results"

        if not results_dir.exists():

            self.window.statusBar().showMessage(
                "Пока нет сохранённых результатов.",
                4000
            )
            return

        summary_files = list(
            results_dir.glob("*/summary.md")
        )

        if not summary_files:

            self.window.statusBar().showMessage(
                "Сохранённых конспектов пока нет.",
                4000
            )
            return

        # Выбираем последний изменённый конспект.
        latest_summary = max(
            summary_files,
            key=lambda path: path.stat().st_mtime
        )

        try:
            summary_text = latest_summary.read_text(
                encoding="utf-8"
            )

            self.window.show_result(summary_text)

        except Exception:
            error_details = traceback.format_exc()
            print(error_details)

            self.window.show_error(error_details)