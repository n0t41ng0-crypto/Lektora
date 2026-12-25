
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFrame,
    QProgressBar,
    QGridLayout
)

from PySide6.QtCore import Signal, Qt

from frontend.styles import (
    SURFACE,
    SURFACE_LIGHT,
    GREEN,
    GREEN_LIGHT,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    BORDER
)


class HomePage(QWidget):

    navigateRequested = Signal(str)

    def __init__(self):
        super().__init__()

        self.setup_ui()

    def setup_ui(self):

        main_layout = QVBoxLayout(self)

        main_layout.setContentsMargins(25, 20, 25, 25)
        main_layout.setSpacing(20)

        # ======================================
        # ВЕРХНЯЯ ПАНЕЛЬ
        # ======================================

        top_bar = QHBoxLayout()

        search = QLabel("⌕")
        search.setStyleSheet(
            f"font-size: 25px; color: {GREEN};"
        )

        from PySide6.QtWidgets import QLineEdit

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "Поиск по лекциям..."
        )
        self.search_input.setMinimumHeight(42)

        notification = QLabel("♧")
        notification.setStyleSheet("font-size: 22px;")

        profile = QLabel("Д")
        profile.setAlignment(Qt.AlignmentFlag.AlignCenter)
        profile.setFixedSize(38, 38)
        profile.setStyleSheet(
            f"""
            background-color: #173c30;
            color: {GREEN_LIGHT};
            border-radius: 19px;
            font-weight: bold;
            """
        )

        top_bar.addWidget(search)
        top_bar.addWidget(self.search_input, 1)
        top_bar.addSpacing(15)
        top_bar.addWidget(notification)
        top_bar.addSpacing(15)
        top_bar.addWidget(profile)

        main_layout.addLayout(top_bar)

        # ======================================
        # ПРИВЕТСТВЕННЫЙ БАННЕР
        # ======================================

        banner = QFrame()

        banner.setMinimumHeight(230)

        banner.setObjectName("banner")

        banner.setStyleSheet(
            f"""
            QFrame#banner {{
                background-color: #0a2119;
                border: 1px solid {BORDER};
                border-radius: 20px;
            }}
            """
        )

        banner_layout = QHBoxLayout(banner)
        banner_layout.setContentsMargins(28, 25, 28, 25)

        banner_text = QVBoxLayout()

        title = QLabel("Lektora")
        title.setStyleSheet(
            f"""
            font-size: 38px;
            font-weight: bold;
            color: {TEXT_PRIMARY};
            """
        )

        subtitle = QLabel("Твой ИИ-помощник")
        subtitle.setStyleSheet(
            "font-size: 21px; font-weight: bold;"
        )

        description = QLabel(
            "Для записи и анализа лекций\n"
            "Загружай аудио и получай структурированные\n"
            "конспекты, тесты и учебные материалы."
        )

        description.setStyleSheet(
            f"color: {TEXT_SECONDARY}; font-size: 14px;"
        )

        start_button = QPushButton("Начать работу  →")
        start_button.setFixedWidth(175)
        start_button.setStyleSheet(
            f"""
            QPushButton {{
                background-color: {GREEN};
                color: #042017;
                font-weight: bold;
                border-radius: 18px;
                padding: 12px;
            }}
            QPushButton:hover {{
                background-color: {GREEN_LIGHT};
            }}
            """
        )

        start_button.clicked.connect(
            lambda: self.navigateRequested.emit("lectures")
        )

        banner_text.addWidget(title)
        banner_text.addWidget(subtitle)
        banner_text.addSpacing(8)
        banner_text.addWidget(description)
        banner_text.addSpacing(10)
        banner_text.addWidget(start_button)
        banner_text.addStretch()

        banner_visual = QLabel("♫\n\n▤\n\n◉")
        banner_visual.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        banner_visual.setStyleSheet(
            f"""
            color: {GREEN};
            font-size: 38px;
            font-weight: bold;
            """
        )

        banner_layout.addLayout(banner_text, 3)
        banner_layout.addWidget(banner_visual, 1)

        main_layout.addWidget(banner)

        # ======================================
        # БЫСТРЫЕ ДЕЙСТВИЯ
        # ======================================

        actions_title = QLabel("Быстрые действия")
        actions_title.setStyleSheet(
            "font-size: 21px; font-weight: bold;"
        )

        main_layout.addWidget(actions_title)

        actions_layout = QGridLayout()
        actions_layout.setSpacing(14)

        actions = [
            ("♩", "Записать\nлекцию", "lectures"),
            ("⇧", "Загрузить\naудиофайл", "lectures"),
            ("▤", "Мои\nконспекты", "notes"),
            ("☑", "Пройти\nтест", "tests"),
        ]


        for index, (icon, text, page_id) in enumerate(actions):

            card = QPushButton()
            card.setMinimumHeight(115)
            card.setCursor(Qt.CursorShape.PointingHandCursor)

            card.setStyleSheet(
                f"""
                QPushButton {{
                    background-color: {SURFACE};
                    border: 1px solid {BORDER};
                    border-radius: 16px;
                    padding: 8px;
                }}

                QPushButton:hover {{
                    background-color: {SURFACE_LIGHT};
                    border: 1px solid {GREEN};
                }}
                """
            )

            # Создаём расположение элементов внутри карточки.
            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(8, 8, 8, 8)
            card_layout.setSpacing(8)

            # Значок.
            icon_label = QLabel(icon)
            icon_label.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )
            icon_label.setStyleSheet(
                f"""
                QLabel {{
                    color: {GREEN};
                    font-size: 27px;
                    border: none;
                    background: transparent;
                }}
                """
            )

            # Название действия.
            text_label = QLabel(text)
            text_label.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )
            text_label.setStyleSheet(
                f"""
                QLabel {{
                    color: {TEXT_PRIMARY};
                    font-size: 14px;
                    border: none;
                    background: transparent;
                }}
                """
            )

            # Добавляем элементы в карточку.
            card_layout.addWidget(icon_label)
            card_layout.addWidget(text_label)

            # Подключаем нажатие.
            card.clicked.connect(
                lambda checked=False, name=page_id:
                self.navigateRequested.emit(name)
            )

            actions_layout.addWidget(
                card,
                index // 4,
                index % 4
            )


        main_layout.addLayout(actions_layout)

        # ======================================
        # НЕДАВНИЕ ЛЕКЦИИ И ПРОГРЕСС
        # ======================================

        bottom_layout = QHBoxLayout()
        bottom_layout.setSpacing(15)

        recent_card = QFrame()
        recent_card.setObjectName("recent_card")

        recent_card.setStyleSheet(
            f"""
            QFrame#recent_card {{
                background-color: {SURFACE};
                border: 1px solid {BORDER};
                border-radius: 16px;
            }}
            """
        )

        recent_layout = QVBoxLayout(recent_card)
        recent_layout.setContentsMargins(18, 18, 18, 18)

        recent_title = QLabel("Недавние лекции")
        recent_title.setStyleSheet(
            "font-size: 18px; font-weight: bold;"
        )

        recent_description = QLabel(
            "Твои обработанные лекции будут отображаться здесь."
        )
        recent_description.setStyleSheet(
            f"color: {TEXT_SECONDARY};"
        )

        recent_button = QPushButton("Открыть мои лекции  →")
        recent_button.clicked.connect(
            lambda: self.navigateRequested.emit("lectures")
        )

        recent_layout.addWidget(recent_title)
        recent_layout.addWidget(recent_description)
        recent_layout.addStretch()
        recent_layout.addWidget(recent_button)

        progress_card = QFrame()
        progress_card.setObjectName("progress_card")

        progress_card.setStyleSheet(
            f"""
            QFrame#progress_card {{
                background-color: {SURFACE};
                border: 1px solid {BORDER};
                border-radius: 16px;
            }}
            """
        )

        progress_layout = QVBoxLayout(progress_card)
        progress_layout.setContentsMargins(18, 18, 18, 18)

        progress_title = QLabel("Твой прогресс")
        progress_title.setStyleSheet(
            "font-size: 18px; font-weight: bold;"
        )

        progress_text = QLabel(
            "Прогресс обучения появится здесь."
        )
        progress_text.setStyleSheet(
            f"color: {TEXT_SECONDARY};"
        )

        progress_bar = QProgressBar()
        progress_bar.setRange(0, 100)
        progress_bar.setValue(0)
        progress_bar.setTextVisible(False)

        progress_layout.addWidget(progress_title)
        progress_layout.addWidget(progress_text)
        progress_layout.addStretch()
        progress_layout.addWidget(progress_bar)

        bottom_layout.addWidget(recent_card, 2)
        bottom_layout.addWidget(progress_card, 1)

        main_layout.addLayout(bottom_layout)
        main_layout.addStretch()
