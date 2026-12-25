
"""
Qwen Server Manager для Lektora.

Автоматически:
1. Определяет папку проекта.
2. Находит llama-server.
3. Находит GGUF-модель Qwen.
4. Проверяет, не запущен ли сервер ранее.
5. Запускает сервер при необходимости.
6. Ожидает готовности API.
7. Останавливает только собственный процесс.
"""

from __future__ import annotations

import os
import platform
import subprocess
import time

from pathlib import Path
from urllib.request import urlopen
from urllib.error import URLError


# ============================================================
# 1. ОСНОВНЫЕ НАСТРОЙКИ
# ============================================================

# Корневая папка проекта Lektora.
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Папка с исполняемыми файлами llama.cpp.
RUNTIME_DIR = PROJECT_ROOT / "Runtime" / "llama.cpp"

# Папка с моделями.
MODELS_DIR = PROJECT_ROOT / "Storage" / "models" / "qwen"

# Папка для журналов.
LOGS_DIR = PROJECT_ROOT / "Storage" / "logs"

# Адрес локального сервера.
SERVER_HOST = os.getenv("LEKTORA_QWEN_HOST", "127.0.0.1")
SERVER_PORT = int(os.getenv("LEKTORA_QWEN_PORT", "8080"))

SERVER_URL = f"http://{SERVER_HOST}:{SERVER_PORT}"

# Время ожидания загрузки модели.
STARTUP_TIMEOUT = 300

# Интервал между проверками сервера.
CHECK_INTERVAL = 2

# Контекст модели.
CONTEXT_SIZE = int(os.getenv("LEKTORA_QWEN_CONTEXT", "8192"))


# ============================================================
# 2. УПРАВЛЕНИЕ СЕРВЕРОМ
# ============================================================

class QwenServer:

    def __init__(self):
        self.process: subprocess.Popen | None = None
        self.log_file = None
        self.started_by_us = False

        self.system = platform.system().lower()

    # --------------------------------------------------------
    # Поиск исполняемого файла llama.cpp
    # --------------------------------------------------------

    def find_server_executable(self) -> Path:
        """
        Ищет llama-server в Runtime/llama.cpp.

        Поддерживает Windows и Linux.
        """

        if self.system == "windows":
            executable_names = [
                "llama-server.exe",
                "llama-server"
            ]
        elif self.system == "linux":
            executable_names = [
                "llama-server"
            ]
        else:
            raise RuntimeError(
                f"Операционная система не поддерживается: "
                f"{platform.system()}"
            )

        if not RUNTIME_DIR.is_dir():
            raise FileNotFoundError(
                f"Не найдена папка llama.cpp: {RUNTIME_DIR}"
            )

        # Сначала ищем в корне Runtime/llama.cpp,
        # затем во вложенных папках, например bin.
        for name in executable_names:
            direct_path = RUNTIME_DIR / name

            if direct_path.is_file():
                return direct_path

        for name in executable_names:
            matches = list(RUNTIME_DIR.rglob(name))

            if matches:
                return matches[0]

        raise FileNotFoundError(
            "Не найден llama-server.\n"
            f"Проверь папку: {RUNTIME_DIR}\n"
            "В ней должна находиться подходящая сборка llama.cpp."
        )

    # --------------------------------------------------------
    # Поиск модели Qwen
    # --------------------------------------------------------

    def find_model(self) -> Path:
        """
        Ищет GGUF-файл Qwen.

        Можно задать конкретный путь через переменную среды
        LEKTORA_QWEN_MODEL.
        """

        custom_model = os.getenv("LEKTORA_QWEN_MODEL")

        if custom_model:
            model_path = Path(custom_model).expanduser()

            if not model_path.is_absolute():
                model_path = PROJECT_ROOT / model_path

            if not model_path.is_file():
                raise FileNotFoundError(
                    f"Модель из LEKTORA_QWEN_MODEL не найдена: "
                    f"{model_path}"
                )

            return model_path.resolve()

        if not MODELS_DIR.is_dir():
            raise FileNotFoundError(
                f"Папка моделей не найдена: {MODELS_DIR}"
            )

        models = [
            path
            for path in MODELS_DIR.rglob("*.gguf")
            if "qwen" in str(path).lower()
        ]

        if not models:
            raise FileNotFoundError(
                "В папке моделей не найден GGUF-файл Qwen.\n"
                f"Проверь: {MODELS_DIR}"
            )

        if len(models) > 1:
            raise RuntimeError(
                "Найдено несколько GGUF-моделей Qwen.\n"
                "Оставь одну модель или укажи нужную через "
                "LEKTORA_QWEN_MODEL.\n"
                + "\n".join(str(path) for path in models)
            )

        return models[0].resolve()

    # --------------------------------------------------------
    # Проверка доступности API
    # --------------------------------------------------------

    def is_available(self) -> bool:
        """
        Проверяет, отвечает ли llama.cpp API.
        """

        try:
            with urlopen(
                f"{SERVER_URL}/v1/models",
                timeout=3
            ) as response:
                return response.status == 200

        except (URLError, OSError, TimeoutError):
            return False

    # --------------------------------------------------------
    # Чтение последних строк журнала
    # --------------------------------------------------------

    @staticmethod
    def read_log_tail(log_path: Path, lines: int = 25) -> str:
        if not log_path.is_file():
            return "Журнал пока не создан."

        try:
            content = log_path.read_text(
                encoding="utf-8",
                errors="replace"
            )

            return "\n".join(content.splitlines()[-lines:])

        except OSError:
            return "Не удалось прочитать журнал."

    # --------------------------------------------------------
    # Запуск Qwen
    # --------------------------------------------------------

    def start(self):
        """
        Запускает Qwen, если сервер ещё не работает.
        """

        print("\nПроверка сервера Qwen...")

        # Если сервер уже запущен, второй экземпляр не создаём.
        if self.is_available():
            print("Qwen уже запущена.")
            print(f"Адрес сервера: {SERVER_URL}")
            return

        # Ищем необходимые файлы.
        server_executable = self.find_server_executable()
        model_path = self.find_model()

        print(f"Сервер: {server_executable}")
        print(f"Модель: {model_path}")

        # Подготавливаем папку журналов.
        LOGS_DIR.mkdir(parents=True, exist_ok=True)

        log_path = LOGS_DIR / "qwen_server.log"

        command = [
            str(server_executable),
            "-m", str(model_path),
            "--host", SERVER_HOST,
            "--port", str(SERVER_PORT),
            "-c", str(CONTEXT_SIZE),
        ]

        print("\nЗапуск Qwen 9B...")
        print("Ожидание загрузки модели...")

        creation_flags = 0

        if self.system == "windows":
            creation_flags = subprocess.CREATE_NO_WINDOW

        try:
            self.log_file = open(
                log_path,
                "a",
                encoding="utf-8"
            )

            self.process = subprocess.Popen(
                command,
                cwd=str(server_executable.parent),
                stdin=subprocess.DEVNULL,
                stdout=self.log_file,
                stderr=subprocess.STDOUT,
                creationflags=creation_flags
            )

            self.started_by_us = True

            start_time = time.monotonic()

            while time.monotonic() - start_time < STARTUP_TIMEOUT:

                # Проверяем, не завершился ли процесс.
                exit_code = self.process.poll()

                if exit_code is not None:
                    log_text = self.read_log_tail(log_path)

                    raise RuntimeError(
                        f"Сервер Qwen завершился с кодом "
                        f"{exit_code}.\n\n"
                        f"Последние записи журнала:\n{log_text}"
                    )

                # Проверяем готовность API.
                if self.is_available():
                    print("\nQwen успешно запущена!")
                    print(f"API доступен: {SERVER_URL}")
                    return

                time.sleep(CHECK_INTERVAL)

            log_text = self.read_log_tail(log_path)

            raise TimeoutError(
                "Не удалось дождаться загрузки Qwen.\n"
                f"Проверь журнал:\n{log_path}\n\n"
                f"Последние записи:\n{log_text}"
            )

        except Exception:
            self.stop()
            raise

    # --------------------------------------------------------
    # Остановка Qwen
    # --------------------------------------------------------

    def stop(self):
        """
        Останавливает только тот сервер,
        который был запущен этим экземпляром Lektora.
        """

        if self.started_by_us and self.process is not None:

            if self.process.poll() is None:
                print("\nОстановка сервера Qwen...")

                self.process.terminate()

                try:
                    self.process.wait(timeout=15)

                except subprocess.TimeoutExpired:
                    print(
                        "Сервер не завершился вовремя. "
                        "Принудительная остановка."
                    )

                    self.process.kill()
                    self.process.wait()

                print("Сервер Qwen остановлен.")

        self.started_by_us = False
        self.process = None

        if self.log_file is not None:
            self.log_file.close()
            self.log_file = None
