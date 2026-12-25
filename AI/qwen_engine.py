
"""Подключение Lektora к локальной модели Qwen через llama.cpp."""

from __future__ import annotations

import requests


class QwenEngine:
    """Управляет запросами к локальной модели Qwen 9B."""

    def __init__(
        self,
        server_url: str = "http://127.0.0.1:8080",
        timeout: int = 600,
    ):
        self.server_url = server_url.rstrip("/")
        self.timeout = timeout

    def is_available(self) -> bool:
        """Проверяет доступность llama-server."""

        try:
            response = requests.get(
                f"{self.server_url}/v1/models",
                timeout=5,
            )
            response.raise_for_status()
            return True

        except requests.RequestException:
            return False

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        max_tokens: int = 3000,
        temperature: float = 0.2,
    ) -> str:
        """Отправляет запрос Qwen и возвращает готовый текст."""

        if not user_prompt.strip():
            raise ValueError("Текст запроса пустой.")

        payload = {
            "messages": [
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": user_prompt,
                },
            ],
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": False,
            "chat_template_kwargs": {
                "enable_thinking": False
            },
        }

        try:
            response = requests.post(
                f"{self.server_url}/v1/chat/completions",
                json=payload,
                timeout=self.timeout,
            )
            response.raise_for_status()

        except requests.RequestException as error:
            raise RuntimeError(
                f"Ошибка подключения к Qwen: {error}"
            ) from error

        try:
            data = response.json()
            message = data["choices"][0]["message"]
            answer = message.get("content", "")

            if not isinstance(answer, str) or not answer.strip():
                raise RuntimeError(
                    "Qwen не вернула готовый текстовый ответ. "
                    "Проверь настройки модели и лимит токенов."
                )

            return answer.strip()

        except (ValueError, KeyError, IndexError, TypeError) as error:
            raise RuntimeError(
                "Не удалось прочитать ответ Qwen."
            ) from error
