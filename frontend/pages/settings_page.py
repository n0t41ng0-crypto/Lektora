from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFrame,
    QComboBox, QCheckBox, QSpinBox
)

from frontend.styles import (
    SURFACE, GREEN, TEXT_PRIMARY,
    TEXT_SECONDARY, BORDER
)


class SettingsPage(QWidget):
    actionRequested = Signal(str)

    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(20)

        title = QLabel("Настройки")
        title.setStyleSheet(
            "font-size: 30px; font-weight: bold;"
        )

        subtitle = QLabel(
            "Управление параметрами приложения и моделей."
        )
        subtitle.setStyleSheet(
            f"color: {TEXT_SECONDARY};"
        )

        layout.addWidget(title)
        layout.addWidget(subtitle)

        # Настройки распознавания.
        whisper_card = self.create_section("Распознавание речи")

        whisper_layout = whisper_card.layout()

        whisper_layout.addWidget(
            QLabel("Модель Whisper:")
        )

        self.whisper_model = QComboBox()
        self.whisper_model.addItems([
            "large-v3-turbo",
            "large-v3",
            "medium",
            "small"
        ])

        whisper_layout.addWidget(self.whisper_model)

        # Настройки Qwen.
        qwen_card = self.create_section("Искусственный интеллект")

        qwen_layout = qwen_card.layout()

        qwen_layout.addWidget(QLabel("Модель:"))

        self.qwen_model = QLabel("Qwen 9B")
        self.qwen_model.setStyleSheet(
            "font-size: 16px; font-weight: bold; border: none;"
        )

        qwen_layout.addWidget(self.qwen_model)

        qwen_layout.addWidget(
            QLabel("Адрес локального сервера:")
        )

        self.server_address = QLabel(
            "http://127.0.0.1:8080"
        )

        qwen_layout.addWidget(self.server_address)

        # Общие настройки.
        general_card = self.create_section("Общие настройки")
        general_layout = general_card.layout()

        self.confirm_before_analysis = QCheckBox(
            "Подтверждать запуск анализа"
        )
        self.confirm_before_analysis.setChecked(True)

        self.auto_open_results = QCheckBox(
            "Открывать результаты после обработки"
        )
        self.auto_open_results.setChecked(True)

        general_layout.addWidget(self.confirm_before_analysis)
        general_layout.addWidget(self.auto_open_results)

        layout.addWidget(whisper_card)
        layout.addWidget(qwen_card)
        layout.addWidget(general_card)

        self.save_button = QPushButton("Сохранить настройки")
        self.save_button.setMinimumHeight(45)
        self.save_button.clicked.connect(
            lambda: self.actionRequested.emit("save_settings")
        )
        layout.addWidget(self.save_button)
        layout.addStretch()

    def create_section(self, title):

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

        section_layout = QVBoxLayout(card)
        section_layout.setContentsMargins(20, 18, 20, 18)

        heading = QLabel(title)
        heading.setStyleSheet(
            "font-size: 18px; font-weight: bold; border: none;"
        )

        section_layout.addWidget(heading)

        return card
