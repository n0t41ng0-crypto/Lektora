from __future__ import annotations

import shutil
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]

AUDIO_DIR = PROJECT_ROOT / "Storage" / "audio"
INBOX_DIR = AUDIO_DIR / "inbox"
PROCESSED_DIR = AUDIO_DIR / "processed"

SUPPORTED_FORMATS = {
    ".wav",
    ".mp3",
    ".m4a",
    ".flac",
    ".ogg",
    ".aac",
    ".wma",
}


class AudioManager:
    """Загрузка, поиск и управление аудиофайлами Lektora."""

    def __init__(self):
        INBOX_DIR.mkdir(parents=True, exist_ok=True)
        PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    def import_audio(self, source: str) -> Path:
        """
        Копирует аудиофайл в Storage/audio/inbox.
        Можно передать полный путь или путь к файлу.
        """
        source_path = Path(source).expanduser()

        if not source_path.exists() or not source_path.is_file():
            raise FileNotFoundError(
                f"Файл не найден: {source_path}"
            )

        if source_path.suffix.lower() not in SUPPORTED_FORMATS:
            raise ValueError(
                f"Формат {source_path.suffix} не поддерживается. "
                f"Допустимые форматы: {', '.join(sorted(SUPPORTED_FORMATS))}"
            )

        destination = INBOX_DIR / source_path.name

        # Не перезаписываем существующий файл.
        if destination.exists():
            number = 1
            while True:
                new_name = (
                    f"{source_path.stem}_{number}"
                    f"{source_path.suffix.lower()}"
                )
                destination = INBOX_DIR / new_name

                if not destination.exists():
                    break

                number += 1

        shutil.copy2(source_path, destination)
        return destination

    def find_audio(self, filename: str) -> Path:
        """
        Ищет аудио только по имени файла.
        Сначала проверяет папку inbox, затем processed.
        """
        filename = filename.strip()

        if not filename:
            raise ValueError("Название файла не может быть пустым.")

        # Запрещаем передавать пути вместо имени.
        if Path(filename).name != filename:
            raise ValueError(
                "Введите только название файла, например biology.wav"
            )

        for folder in (INBOX_DIR, PROCESSED_DIR):
            candidate = folder / filename

            if candidate.exists() and candidate.is_file():
                return candidate

        raise FileNotFoundError(
            f"Аудиофайл '{filename}' не найден в папках Lektora."
        )

    def list_audio(self) -> list[Path]:
        """Возвращает список аудиофайлов проекта."""
        files = []

        for folder in (INBOX_DIR, PROCESSED_DIR):
            files.extend(
                file
                for file in folder.iterdir()
                if file.is_file()
                and file.suffix.lower() in SUPPORTED_FORMATS
            )

        return sorted(files, key=lambda file: file.name.lower())

    def mark_as_processed(self, audio_path: Path) -> Path:
        """Перемещает обработанный файл в папку processed."""
        audio_path = audio_path.resolve()

        if audio_path.parent not in {
            INBOX_DIR.resolve(),
            PROCESSED_DIR.resolve(),
        }:
            raise ValueError(
                "Можно перемещать только аудио из хранилища Lektora."
            )

        if audio_path.parent == PROCESSED_DIR.resolve():
            return audio_path

        destination = PROCESSED_DIR / audio_path.name

        if destination.exists():
            destination = (
                PROCESSED_DIR /
                f"{audio_path.stem}_processed{audio_path.suffix}"
            )

        shutil.move(str(audio_path), str(destination))
        return destination