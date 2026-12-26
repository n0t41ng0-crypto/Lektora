import sys

from PySide6.QtWidgets import QApplication, QMessageBox

from AI.Qwen_server import QwenServer
from frontend.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    qwen_server = QwenServer()

    try:
        print("\nЗапуск Lektora...")
        qwen_server.start()

        window = MainWindow()
        window.show()
        return app.exec()

    except Exception as error:
        QMessageBox.critical(
            None,
            "Ошибка запуска Lektora",
            f"Не удалось запустить приложение:\n\n{error}"
        )
        return 1

    finally:
        qwen_server.stop()


if __name__ == "__main__":
    sys.exit(main())