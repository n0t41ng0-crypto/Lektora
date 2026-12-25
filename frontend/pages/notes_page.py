
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFrame,
    QListWidget, QTextEdit
)
from PySide6.QtCore import Signal

from frontend.styles import (
    SURFACE, GREEN, TEXT_PRIMARY,
    TEXT_SECONDARY, BORDER
)


class NotesPage(QWidget):

    actionRequested = Signal(str)

    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(18)

        title = QLabel("Конспекты")
        title.setStyleSheet(
            "font-size: 30px; font-weight: bold;"
        )

        subtitle = QLabel(
            "Все учебные материалы, созданные на основе лекций."
        )
        subtitle.setStyleSheet(
            f"color: {TEXT_SECONDARY};"
        )

        layout.addWidget(title)
        layout.addWidget(subtitle)

        content = QHBoxLayout()
        content.setSpacing(15)

        # Список конспектов.
        list_card = QFrame()
        list_card.setStyleSheet(
            f"""
            QFrame {{
                background-color: {SURFACE};
                border: 1px solid {BORDER};
                border-radius: 15px;
            }}
            """
        )

        list_layout = QVBoxLayout(list_card)

        list_label = QLabel("Список лекций")
        list_label.setStyleSheet(
            "font-size: 18px; font-weight: bold; border: none;"
        )

        self.notes_list = QListWidget()
        self.notes_list.addItem("Здесь появятся готовые конспекты.")
        self.notes_list.setStyleSheet(
            f"""
            QListWidget {{
                background-color: {SURFACE};
                border: none;
                color: {TEXT_PRIMARY};
            }}
            QListWidget::item {{
                padding: 12px;
            }}
            """
        )

        list_layout.addWidget(list_label)
        list_layout.addWidget(self.notes_list)

        # Просмотр выбранного конспекта.
        viewer_card = QFrame()
        viewer_card.setStyleSheet(
            f"""
            QFrame {{
                background-color: {SURFACE};
                border: 1px solid {BORDER};
                border-radius: 15px;
            }}
            """
        )

        viewer_layout = QVBoxLayout(viewer_card)

        viewer_title = QLabel("Просмотр конспекта")
        viewer_title.setStyleSheet(
            "font-size: 18px; font-weight: bold; border: none;"
        )

        self.notes_viewer = QTextEdit()
        self.notes_viewer.setReadOnly(True)
        self.notes_viewer.setPlaceholderText(
            "Выбери лекцию, чтобы открыть её конспект."
        )

        self.notes_viewer.setStyleSheet(
            f"""
            QTextEdit {{
                background-color: {SURFACE};
                border: none;
                color: {TEXT_PRIMARY};
                padding: 10px;
            }}
            """
        )

        viewer_layout.addWidget(viewer_title)
        viewer_layout.addWidget(self.notes_viewer)

        content.addWidget(list_card, 1)
        content.addWidget(viewer_card, 2)

        layout.addLayout(content, 1)

        # Кнопки.
        buttons = QHBoxLayout()

        self.refresh_button = QPushButton("Обновить список")
        self.export_button = QPushButton("Экспортировать конспект")

        buttons.addWidget(self.refresh_button)
        buttons.addWidget(self.export_button)

        layout.addLayout(buttons)

        self.refresh_button.clicked.connect(
            lambda: self.actionRequested.emit("refresh_notes")
        )

        self.export_button.clicked.connect(
            lambda: self.actionRequested.emit("export_note")
        )
