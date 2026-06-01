import importlib
import os
import time
from typing import Dict, Any, Optional, Generator

from .llm_provider import LLMProvider

class GeminiProvider(LLMProvider):
    def __init__(self, model_name: str = "gemini-2.5-flash", api_key: Optional[str] = None):
        super().__init__(model_name, api_key)

        effective_api_key = api_key or os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if not effective_api_key:
            raise ValueError(
                "GeminiProvider requires GEMINI_API_KEY or GOOGLE_API_KEY to be set."
            )

        try:
            genai = importlib.import_module("google.genai")
        except ModuleNotFoundError as exc:
            raise ModuleNotFoundError(
                "GeminiProvider requires the google.genai package. "
                "Install it with 'pip install google-genai'."
            ) from exc

        Client = getattr(genai, "Client", None)
        if Client is None:
            raise ImportError(
                "google.genai was imported, but no Client class was found. "
                "Please install a compatible version of google-genai."
            )

        self.client = Client(api_key=effective_api_key)
        self.sdk_mode = "genai_client"

    def _should_fallback_to_text(self, exception: Exception) -> bool:
        message = str(exception).lower()
        return (
            "not_found" in message
            or "not found" in message
            or "unsupported for generatecontent" in message
            or "unsupported for generate_text" in message
        )

    def _build_text_prompt(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        if system_prompt:
            return f"{system_prompt}\n\n{prompt}"
        return prompt

    def generate(self, prompt: str, system_prompt: Optional[str] = None) -> Dict[str, Any]:
        start_time = time.time()

        request_kwargs: Dict[str, Any] = {
            "model": self.model_name,
            "contents": prompt,
        }
        if system_prompt:
            request_kwargs["config"] = {"system_instruction": system_prompt}

        response = None
        try:
            response = self.client.models.generate_content(**request_kwargs)
        except Exception as exc:
            if hasattr(self.client.models, "generate_text") and self._should_fallback_to_text(exc):
                response = self.client.models.generate_text(
                    model=self.model_name,
                    prompt=self._build_text_prompt(prompt, system_prompt),
                )
            else:
                raise

        content = getattr(response, "text", "")
        usage = {
            "prompt_tokens": getattr(getattr(response, "usage", None), "prompt_tokens", None),
            "completion_tokens": getattr(getattr(response, "usage", None), "completion_tokens", None),
            "total_tokens": getattr(getattr(response, "usage", None), "total_tokens", None),
        }

        end_time = time.time()
        latency_ms = int((end_time - start_time) * 1000)

        return {
            "content": content,
            "usage": usage,
            "latency_ms": latency_ms,
            "provider": "gemini",
        }

    def stream(self, prompt: str, system_prompt: Optional[str] = None) -> Generator[str, None, None]:
        request_kwargs: Dict[str, Any] = {
            "model": self.model_name,
            "contents": prompt,
        }
        if system_prompt:
            request_kwargs["config"] = {"system_instruction": system_prompt}

        if hasattr(self.client.models, "generate_content_stream"):
            stream = self.client.models.generate_content_stream(**request_kwargs)
        elif hasattr(self.client.models, "generate_text_stream"):
            stream = self.client.models.generate_text_stream(
                model=self.model_name,
                prompt=self._build_text_prompt(prompt, system_prompt),
            )
        else:
            raise NotImplementedError(
                "The configured Gemini SDK does not support streaming on the available model methods."
            )

        for chunk in stream:
            text = getattr(chunk, "text", None)
            if text:
                yield text
