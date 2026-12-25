
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFrame,
    QTextEdit, QLineEdit, QComboBox
)
from PySide6.QtCore import Signal

from frontend.styles import (
    SURFACE, GREEN, TEXT_PRIMARY,
    TEXT_SECONDARY, BORDER
)


class AssistantPage(QWidget):

    actionRequested = Signal(str)

    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(18)

        title = QLabel("ИИ-помощник")
        title.setStyleSheet(
            "font-size: 30px; font-weight: bold;"
        )

        subtitle = QLabel(
            "Задавай вопросы и изучай материал вместе с Qwen."
        )
        subtitle.setStyleSheet(
            f"color: {TEXT_SECONDARY};"
        )

        layout.addWidget(title)
        layout.addWidget(subtitle)

        self.lecture_combo = QComboBox()
        self.lecture_combo.addItem("Все лекции")

        layout.addWidget(QLabel("Контекст разговора:"))
        layout.addWidget(self.lecture_combo)

        # Окно переписки.
        chat_frame = QFrame()
        chat_frame.setStyleSheet(
            f"""
            QFrame {{
                background-color: {SURFACE};
                border: 1px solid {BORDER};
                border-radius: 16px;
            }}
            """
        )

        chat_layout = QVBoxLayout(chat_frame)

        self.chat_history = QTextEdit()
        self.chat_history.setReadOnly(True)
        self.chat_history.setPlaceholderText(
            "Здесь будет отображаться история общения."
        )

        self.chat_history.setStyleSheet(
            f"""
            QTextEdit {{
                background-color: {SURFACE};
                border: none;
                color: {TEXT_PRIMARY};
                padding: 15px;
            }}
            """
        )

        chat_layout.addWidget(self.chat_history)

        layout.addWidget(chat_frame, 1)

        # Поле ввода сообщения.
        input_layout = QHBoxLayout()

        self.message_input = QLineEdit()
        self.message_input.setPlaceholderText(
            "Напиши вопрос по лекции..."
        )
        self.message_input.setMinimumHeight(48)

        self.send_button = QPushButton("Отправить")
        self.send_button.setMinimumHeight(48)

        input_layout.addWidget(self.message_input, 1)
        input_layout.addWidget(self.send_button)

        layout.addLayout(input_layout)

        self.send_button.clicked.connect(
            lambda: self.actionRequested.emit("send_question")
        )

        self.message_input.returnPressed.connect(
            lambda: self.actionRequested.emit("send_question")
        )
