import sys

from PySide6.QtWidgets import QApplication, QMessageBox

from AI.Qwen_server import QwenServer
from frontend.main_window import MainWindow


def main():
    # 1. Создаём приложение Qt.
    app = QApplication(sys.argv)

    # 2. Создаём менеджер Qwen.
    qwen_server = QwenServer()

    try:
        # 3. Запускаем Qwen и ждём готовности API.
        print("\nЗапуск Lektora...")
        qwen_server.start()

        # 4. Только после готовности Qwen открываем главное окно.
        window = MainWindow()
        window.show()

        # 5. Запускаем цикл обработки событий.
        return app.exec()

    except Exception as error:
        QMessageBox.critical(
            None,
            "Ошибка запуска Lektora",
            f"Не удалось запустить приложение:\n\n{error}"
        )
        return 1

    finally:
        # 6. Останавливаем Qwen, если его запустила эта программа.
        qwen_server.stop()


if __name__ == "__main__":
    sys.exit(main())