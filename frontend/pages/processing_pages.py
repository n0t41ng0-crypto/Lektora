from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QProgressBar,
    QTextBrowser,
    QTextEdit,
    QFrame,
)


# ============================================================
# Страница процесса анализа
# ============================================================

class AnalysisPage(QWidget):

    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 35, 40, 35)
        layout.setSpacing(22)

        title = QLabel("Обработка лекции")
        title.setStyleSheet(
            "font-size: 30px; font-weight: bold; color: #e8eee9;"
        )

        subtitle = QLabel(
            "Lektora анализирует аудиозапись и готовит учебные материалы."
        )
        subtitle.setStyleSheet("font-size: 14px; color: #9aa9a0;")

        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: #18251f;
                border: 1px solid #304239;
                border-radius: 16px;
            }
        """)

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(28, 28, 28, 28)
        card_layout.setSpacing(20)

        self.file_label = QLabel("Подготовка аудиофайла...")
        self.file_label.setStyleSheet(
            "font-size: 16px; font-weight: bold; color: #e8eee9;"
            "border: none;"
        )

        self.status_label = QLabel("Инициализация анализа...")
        self.status_label.setStyleSheet(
            "font-size: 14px; color: #b7c5bc; border: none;"
        )
        self.status_label.setWordWrap(True)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setFixedHeight(10)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                background-color: #304239;
                border: none;
                border-radius: 5px;
            }
            QProgressBar::chunk {
                background-color: #45b982;
                border-radius: 5px;
            }
        """)

        self.step_label = QLabel(
            "Этапы: Whisper → Qwen → Сохранение результата"
        )
        self.step_label.setStyleSheet(
            "font-size: 12px; color: #84968b; border: none;"
        )

        card_layout.addWidget(self.file_label)
        card_layout.addWidget(self.status_label)
        card_layout.addWidget(self.progress_bar)
        card_layout.addWidget(self.step_label)

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addWidget(card)
        layout.addStretch()

    def set_file_name(self, file_name):
        self.file_label.setText(f"Файл: {file_name}")

    def set_status(self, message):
        self.status_label.setText(message)


# ============================================================
# Страница готового конспекта
# ============================================================

class ResultPage(QWidget):

    backToLectures = Signal()
    openTests = Signal()
    openAssistant = Signal()

    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(18)

        title = QLabel("Конспект лекции")
        title.setStyleSheet(
            "font-size: 30px; font-weight: bold; color: #e8eee9;"
        )

        subtitle = QLabel(
            "Анализ завершён. Ниже находится подготовленный учебный материал."
        )
        subtitle.setStyleSheet("font-size: 14px; color: #9aa9a0;")

        self.summary_viewer = QTextBrowser()
        self.summary_viewer.setOpenExternalLinks(True)
        self.summary_viewer.setStyleSheet("""
            QTextBrowser {
                background-color: #18251f;
                color: #e8eee9;
                border: 1px solid #304239;
                border-radius: 14px;
                padding: 20px;
                font-size: 14px;
                selection-background-color: #286b4d;
            }
        """)

        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(10)

        self.back_button = QPushButton("К списку лекций")
        self.tests_button = QPushButton("Перейти к тестам")
        self.assistant_button = QPushButton("Задать вопрос")

        for button in (
            self.back_button,
            self.tests_button,
            self.assistant_button,
        ):
            button.setMinimumHeight(42)

        self.back_button.clicked.connect(self.backToLectures.emit)
        self.tests_button.clicked.connect(self.openTests.emit)
        self.assistant_button.clicked.connect(self.openAssistant.emit)

        buttons_layout.addWidget(self.back_button)
        buttons_layout.addStretch()
        buttons_layout.addWidget(self.tests_button)
        buttons_layout.addWidget(self.assistant_button)

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addWidget(self.summary_viewer, 1)
        layout.addLayout(buttons_layout)

    def set_summary(self, markdown_text):
        """Показывает конспект в формате Markdown."""
        self.summary_viewer.setMarkdown(markdown_text)


# ============================================================
# Страница ошибки
# ============================================================

class ErrorPage(QWidget):

    backToLectures = Signal()

    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 35, 40, 35)
        layout.setSpacing(20)

        title = QLabel("Не удалось обработать лекцию")
        title.setStyleSheet(
            "font-size: 28px; font-weight: bold; color: #ef7777;"
        )

        description = QLabel(
            "Во время обработки произошла ошибка. "
            "Проверь сообщение ниже. Подробности также записаны "
            "в диагностический журнал."
        )
        description.setWordWrap(True)
        description.setStyleSheet(
            "font-size: 14px; color: #b7c5bc;"
        )

        self.error_viewer = QTextEdit()
        self.error_viewer.setReadOnly(True)
        self.error_viewer.setStyleSheet("""
            QTextEdit {
                background-color: #18251f;
                color: #f0b0b0;
                border: 1px solid #704747;
                border-radius: 12px;
                padding: 15px;
                font-family: Consolas;
                font-size: 12px;
            }
        """)

        self.back_button = QPushButton("Вернуться к лекциям")
        self.back_button.setMinimumHeight(44)
        self.back_button.clicked.connect(self.backToLectures.emit)

        layout.addWidget(title)
        layout.addWidget(description)
        layout.addWidget(self.error_viewer, 1)
        layout.addWidget(self.back_button)

    def set_error(self, error_text):
        """Показывает текст ошибки."""
        self.error_viewer.setPlainText(error_text)