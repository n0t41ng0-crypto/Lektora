
"""Подключение Lektora к локальной модели Qwen через llama.cpp."""

from __future__ import annotations

import requests


class QwenEngine:
    """Отправляет запросы локальной модели Qwen."""

    def __init__(
        self,
        server_url: str = "http://127.0.0.1:8080",
        timeout: int = 600,
    ):
        self.server_url = server_url.rstrip("/")
        self.timeout = timeout

    def is_available(self) -> bool:
        """Проверяет доступность локального сервера."""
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
        prompt: str,
        system_prompt: str = "Ты учебный помощник Lektora. Отвечай на русском языке.",
        max_tokens: int = 3000,
        temperature: float = 0.2,
    ) -> str:
        """Отправляет запрос Qwen и возвращает готовый ответ."""

        if not prompt.strip():
            raise ValueError("Текст запроса пустой.")

        payload = {
            "messages": [
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": prompt,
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
                f"Не удалось обратиться к Qwen: {error}"
            ) from error

        data = response.json()

        try:
            message = data["choices"][0]["message"]
            answer = message.get("content", "")

            if not answer and message.get("reasoning_content"):
                raise RuntimeError(
                    "Qwen вернула рассуждения, но не сформировала ответ."
                )

            if not isinstance(answer, str) or not answer.strip():
                raise RuntimeError("Qwen вернула пустой ответ.")

            return answer.strip()

        except (KeyError, IndexError, TypeError) as error:
            raise RuntimeError(
                f"Неожиданный формат ответа Qwen: {data}"
            ) from error
