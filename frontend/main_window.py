from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QStackedWidget,
)

from frontend.backend_controller import BackendController
from frontend.styles import APP_STYLE

from frontend.widgets.sidebar import Sidebar

from frontend.pages.home_page import HomePage
from frontend.pages.lectures_page import LecturesPage
from frontend.pages.notes_page import NotesPage
from frontend.pages.tests_page import TestsPage
from frontend.pages.assistant_page import AssistantPage
from frontend.pages.settings_page import SettingsPage

from frontend.pages.processing_pages import (
    AnalysisPage,
    ResultPage,
    ErrorPage,
)


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Lektora")
        self.resize(1440, 900)
        self.setMinimumSize(1000, 650)
        self.setStyleSheet(APP_STYLE)

        self.setup_ui()

    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.sidebar = Sidebar()
        self.pages = QStackedWidget()

        # Основные страницы приложения.
        self.home_page = HomePage()
        self.lectures_page = LecturesPage()
        self.notes_page = NotesPage()
        self.tests_page = TestsPage()
        self.assistant_page = AssistantPage()
        self.settings_page = SettingsPage()

        # Внутренние рабочие страницы.
        self.analysis_page = AnalysisPage()
        self.result_page = ResultPage()
        self.error_page = ErrorPage()

        # Все страницы хранятся в одном словаре.
        self.page_objects = {
            "home": self.home_page,
            "lectures": self.lectures_page,
            "notes": self.notes_page,
            "tests": self.tests_page,
            "assistant": self.assistant_page,
            "settings": self.settings_page,
            "analysis": self.analysis_page,
            "result": self.result_page,
            "error": self.error_page,
        }

        self.page_indexes = {}

        for page_id, page in self.page_objects.items():
            index = self.pages.addWidget(page)
            self.page_indexes[page_id] = index

        # Навигация бокового меню.
        self.sidebar.pageChanged.connect(self.change_page)

        # Навигация с главной страницы.
        self.home_page.navigateRequested.connect(
            self.change_page
        )

        # Остальные страницы передают действия в общий обработчик.
        self.notes_page.actionRequested.connect(
            self.handle_page_action
        )

        self.tests_page.actionRequested.connect(
            self.handle_page_action
        )

        self.assistant_page.actionRequested.connect(
            self.handle_page_action
        )

        self.settings_page.actionRequested.connect(
            self.handle_page_action
        )

        # Кнопки на странице результата.
        self.result_page.backToLectures.connect(
            lambda: self.change_page("lectures")
        )
        self.result_page.openTests.connect(
            lambda: self.change_page("tests")
        )
        self.result_page.openAssistant.connect(
            lambda: self.change_page("assistant")
        )

        # Кнопка возврата со страницы ошибки.
        self.error_page.backToLectures.connect(
            lambda: self.change_page("lectures")
        )

        main_layout.addWidget(self.sidebar)
        main_layout.addWidget(self.pages, 1)

        # Сначала показываем главную страницу.
        self.change_page("home")

        # Подключаем Backend после создания всех страниц.
        self.backend_controller = BackendController(self)

    def change_page(self, page_id):
        """Переключает основные разделы приложения."""

        if page_id not in self.page_indexes:
            return

        self.pages.setCurrentIndex(
            self.page_indexes[page_id]
        )

        # В боковом меню существуют только основные разделы.
        self.sidebar.set_active(page_id)

    def show_internal_page(self, page_id):
        """Открывает внутреннюю страницу без изменения меню."""

        if page_id not in self.page_indexes:
            return

        self.pages.setCurrentIndex(
            self.page_indexes[page_id]
        )

    def show_analysis(self, file_name):
        """Показывает экран обработки выбранной лекции."""

        self.analysis_page.set_file_name(file_name)
        self.analysis_page.set_status(
            "Подготовка к распознаванию и анализу..."
        )

        self.show_internal_page("analysis")

    def show_result(self, summary_text):
        """Показывает готовый конспект."""

        self.result_page.set_summary(summary_text)
        self.show_internal_page("result")

    def show_error(self, error_text):
        """Показывает ошибку внутри приложения."""

        self.error_page.set_error(error_text)
        self.show_internal_page("error")

    def handle_page_action(self, action):
        """Обрабатывает действия остальных страниц."""

        print(f"Получено действие Frontend: {action}")

        self.statusBar().showMessage(
            f"Действие: {action}",
            3000
        )