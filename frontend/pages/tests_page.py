
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFrame,
    QComboBox, QSpinBox, QTextEdit
)
from PySide6.QtCore import Signal

from frontend.styles import (
    SURFACE, GREEN, TEXT_PRIMARY,
    TEXT_SECONDARY, BORDER
)


class TestsPage(QWidget):

    actionRequested = Signal(str)

    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(20)

        title = QLabel("Тестирование")
        title.setStyleSheet(
            "font-size: 30px; font-weight: bold;"
        )

        subtitle = QLabel(
            "Проверяй знания и закрепляй изученный материал."
        )
        subtitle.setStyleSheet(
            f"color: {TEXT_SECONDARY};"
        )

        layout.addWidget(title)
        layout.addWidget(subtitle)

        # Выбор лекции.
        lecture_label = QLabel("Выбери лекцию:")
        self.lecture_combo = QComboBox()
        self.lecture_combo.addItem("Выбери лекцию")

        layout.addWidget(lecture_label)
        layout.addWidget(self.lecture_combo)

        # Карточки режимов.
        cards = QHBoxLayout()
        cards.setSpacing(15)

        self.create_quiz_card = self.create_card(
            "Создание теста",
            "Qwen создаст вопросы с четырьмя вариантами ответа.",
            "Создать тест"
        )

        self.take_quiz_card = self.create_card(
            "Прохождение теста",
            "Ответь на вопросы и узнай свой результат.",
            "Пройти тест"
        )

        self.open_tasks_card = self.create_card(
            "Развёрнутые задания",
            "Отвечай самостоятельно и получай оценку Qwen.",
            "Открыть задания"
        )

        cards.addWidget(self.create_quiz_card)
        cards.addWidget(self.take_quiz_card)
        cards.addWidget(self.open_tasks_card)

        layout.addLayout(cards)

        # Область текущего теста.
        test_frame = QFrame()
        test_frame.setStyleSheet(
            f"""
            QFrame {{
                background-color: {SURFACE};
                border: 1px solid {BORDER};
                border-radius: 15px;
            }}
            """
        )

        test_layout = QVBoxLayout(test_frame)

        test_title = QLabel("Рабочая область")
        test_title.setStyleSheet(
            "font-size: 19px; font-weight: bold; border: none;"
        )

        self.test_area = QTextEdit()
        self.test_area.setPlaceholderText(
            "Здесь появятся вопросы теста или задания."
        )

        self.test_area.setStyleSheet(
            f"""
            QTextEdit {{
                background-color: {SURFACE};
                border: none;
                color: {TEXT_PRIMARY};
                padding: 10px;
            }}
            """
        )

        test_layout.addWidget(test_title)
        test_layout.addWidget(self.test_area)

        layout.addWidget(test_frame, 1)

    def create_card(self, title, description, button_text):

        card = QFrame()
        card.setStyleSheet(
            f"""
            QFrame {{
                background-color: {SURFACE};
                border: 1px solid {BORDER};
                border-radius: 15px;
            }}
            """
        )

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(18, 18, 18, 18)

        heading = QLabel(title)
        heading.setStyleSheet(
            "font-size: 18px; font-weight: bold; border: none;"
        )

        text = QLabel(description)
        text.setWordWrap(True)
        text.setStyleSheet(
            f"color: {TEXT_SECONDARY}; border: none;"
        )

        button = QPushButton(button_text)
        button.setMinimumHeight(40)

        card_layout.addWidget(heading)
        card_layout.addWidget(text)
        card_layout.addStretch()
        card_layout.addWidget(button)

        if button_text == "Создать тест":
            action = "create_quiz"
        elif button_text == "Пройти тест":
            action = "take_quiz"
        else:
            action = "open_tasks"

        button.clicked.connect(
            lambda: self.actionRequested.emit(action)
        )

        return card
