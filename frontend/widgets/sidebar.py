
from PySide6.QtWidgets import (
    QFrame,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QWidget,
    QSizePolicy
)

from PySide6.QtCore import Signal, Qt

from frontend.styles import (
    SIDEBAR,
    GREEN,
    GREEN_LIGHT,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    BORDER
)


class Sidebar(QFrame):

    # Сигнал сообщает главному окну,
    # какой раздел выбрал пользователь.
    pageChanged = Signal(str)

    def __init__(self):
        super().__init__()

        self.setFixedWidth(220)
        self.setStyleSheet(
            f"""
            QFrame {{
                background-color: {SIDEBAR};
                border-right: 1px solid {BORDER};
            }}
            """
        )

        self.buttons = {}

        self.setup_ui()

    def setup_ui(self):

        layout = QVBoxLayout(self)

        layout.setContentsMargins(18, 24, 18, 20)
        layout.setSpacing(12)

        # Логотип.

        logo = QLabel("≋  Lektora")
        logo.setStyleSheet(
            f"""
            color: {GREEN_LIGHT};
            font-size: 25px;
            font-weight: bold;
            padding: 5px;
            """
        )

        layout.addWidget(logo)
        layout.addSpacing(30)

        # Названия разделов и их идентификаторы.

        menu_items = [
            ("⌂", "Главная", "home"),
            ("▣", "Мои лекции", "lectures"),
            ("▤", "Конспекты", "notes"),
            ("☑", "Тесты", "tests"),
            ("✧", "ИИ-помощник", "assistant"),
            ("⚙", "Настройки", "settings"),
        ]

        for icon, title, page_id in menu_items:

            button = QPushButton(f"{icon}   {title}")

            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setMinimumHeight(46)
            button.setSizePolicy(
                QSizePolicy.Policy.Expanding,
                QSizePolicy.Policy.Fixed
            )

            button.clicked.connect(
                lambda checked=False, name=page_id:
                self.pageChanged.emit(name)
            )

            self.buttons[page_id] = button
            layout.addWidget(button)

        layout.addStretch()

        # Нижняя часть меню.

        version = QLabel("LEKTORA  •  VERSION 1.0")
        version.setStyleSheet(
            f"""
            color: {TEXT_SECONDARY};
            font-size: 10px;
            padding: 8px;
            """
        )

        layout.addWidget(version)

        self.set_active("home")

    def set_active(self, page_id):

        for name, button in self.buttons.items():

            if name == page_id:
                button.setStyleSheet(
                    f"""
                    QPushButton {{
                        background-color: #10382c;
                        color: {GREEN_LIGHT};
                        border: 1px solid {GREEN};
                        border-radius: 12px;
                        text-align: left;
                        padding-left: 14px;
                        font-weight: bold;
                    }}
                    """
                )

            else:
                button.setStyleSheet(
                    f"""
                    QPushButton {{
                        background-color: transparent;
                        color: {TEXT_SECONDARY};
                        border: 1px solid transparent;
                        border-radius: 12px;
                        text-align: left;
                        padding-left: 14px;
                    }}

                    QPushButton:hover {{
                        background-color: #10231b;
                        color: {TEXT_PRIMARY};
                    }}
                    """
                )
