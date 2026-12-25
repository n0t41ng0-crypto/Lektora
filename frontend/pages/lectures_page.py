
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFrame,
    QListWidget, QListWidgetItem, QFileDialog
)
from PySide6.QtCore import Signal, Qt

from frontend.styles import (
    SURFACE, SURFACE_LIGHT, GREEN,
    GREEN_LIGHT, TEXT_PRIMARY,
    TEXT_SECONDARY, BORDER
)


class LecturesPage(QWidget):

    actionRequested = Signal(str)

    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(20)

        # Заголовок страницы.
        title = QLabel("Мои лекции")
        title.setStyleSheet(
            "font-size: 30px; font-weight: bold;"
        )

        subtitle = QLabel(
            "Загружай аудиолекции и превращай их в учебные материалы."
        )
        subtitle.setStyleSheet(
            f"color: {TEXT_SECONDARY};"
        )

        layout.addWidget(title)
        layout.addWidget(subtitle)

        # Панель действий.
        actions = QHBoxLayout()

        self.upload_button = QPushButton("＋  Загрузить аудио")
        self.upload_button.setMinimumHeight(45)

        self.analyze_button = QPushButton("Запустить анализ")
        self.analyze_button.setMinimumHeight(45)

        self.open_button = QPushButton("Открыть результаты")
        self.open_button.setMinimumHeight(45)

        actions.addWidget(self.upload_button)
        actions.addWidget(self.analyze_button)
        actions.addWidget(self.open_button)

        layout.addLayout(actions)

        # Карточка со списком лекций.
        card = QFrame()
        card.setObjectName("lectures_card")
        card.setStyleSheet(
            f"""
            QFrame#lectures_card {{
                background-color: {SURFACE};
                border: 1px solid {BORDER};
                border-radius: 16px;
            }}
            """
        )

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(20, 20, 20, 20)

        list_title = QLabel("Загруженные аудиофайлы")
        list_title.setStyleSheet(
            "font-size: 19px; font-weight: bold; border: none;"
        )

        self.lecture_list = QListWidget()
        self.lecture_list.setStyleSheet(
            f"""
            QListWidget {{
                background-color: {SURFACE};
                border: none;
                color: {TEXT_PRIMARY};
                padding: 8px;
            }}

            QListWidget::item {{
                padding: 13px;
                border-bottom: 1px solid {BORDER};
            }}

            QListWidget::item:selected {{
                background-color: #173c30;
                color: {GREEN_LIGHT};
            }}
            """
        )

        empty_item = QListWidgetItem(
            "Пока нет лекций. Загрузи первый аудиофайл."
        )
        self.lecture_list.addItem(empty_item)

        card_layout.addWidget(list_title)
        card_layout.addWidget(self.lecture_list)

        layout.addWidget(card, 1)

        # Сигналы для будущего подключения Backend.
        self.upload_button.clicked.connect(
            lambda: self.actionRequested.emit("upload_audio")
        )

        self.analyze_button.clicked.connect(
            lambda: self.actionRequested.emit("analyze_audio")
        )

        self.open_button.clicked.connect(
            lambda: self.actionRequested.emit("open_results")
        )
    def set_audio_files(self, audio_files):
        """
        Обновляет список аудиофайлов на странице.

        audio_files — список объектов Path.
        """

        self.lecture_list.clear()

        if not audio_files:
            self.lecture_list.addItem(
                "Пока нет лекций. Загрузи первый аудиофайл."
            )
            return

        for audio_path in audio_files:
            item = QListWidgetItem(audio_path.name)

            # Сохраняем полный путь прямо в элементе списка.
            item.setData(
                Qt.ItemDataRole.UserRole,
                str(audio_path)
            )

            self.lecture_list.addItem(item)

    def get_selected_audio(self):
        """
        Возвращает путь к выбранному аудиофайлу.
        """

        item = self.lecture_list.currentItem()

        if item is None:
            return None

        return item.data(Qt.ItemDataRole.UserRole)