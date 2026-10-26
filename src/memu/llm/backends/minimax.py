from __future__ import annotations

import os
from typing import Any, cast

from memu.llm.backends.base import LLMBackend


class MinimaxLLMBackend(LLMBackend):
    """Backend for Minimax LLM API (OpenAI-compatible)."""

    name = "minimax"
    summary_endpoint = "/chat/completions"

    def _get_api_key(self) -> str:
        return os.getenv("MINIMAX_API_KEY", "")

    def _get_base_url(self) -> str:
        return os.getenv("MINIMAX_BASE_URL", "https://api.minimax.chat/v1")

    def build_summary_payload(
        self, *, text: str, system_prompt: str | None, chat_model: str, max_tokens: int | None
    ) -> dict[str, Any]:
        prompt = system_prompt or "Summarize the text in one short paragraph."
        return {
            "model": chat_model,
            "messages": [
                {"role": "system", "content": prompt},
                {"role": "user", "content": text},
            ],
            "temperature": 0.2,
            "max_tokens": max_tokens,
        }

    def parse_summary_response(self, data: dict[str, Any]) -> str:
        return cast(str, data["choices"][0]["message"]["content"])

    def build_vision_payload(
        self,
        *,
        prompt: str,
        base64_image: str,
        mime_type: str,
        system_prompt: str | None,
        chat_model: str,
        max_tokens: int | None,
    ) -> dict[str, Any]:
        """Build payload for Minimax Vision API."""
        messages: list[dict[str, Any]] = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})

        messages.append({
            "role": "user",
            "content": [
                {"type": "text", "text": prompt},
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:{mime_type};base64,{base64_image}",
                    },
                },
            ],
        })

        return {
            "model": chat_model,
            "messages": messages,
            "temperature": 0.2,
            "max_tokens": max_tokens,
        }
