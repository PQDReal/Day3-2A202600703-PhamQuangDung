import os
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, Generator

class LLMProvider(ABC):
    """
    Abstract Base Class for LLM Providers.
    Supports OpenAI, Gemini, and Local models.
    """

    def __init__(self, model_name: str, api_key: Optional[str] = None):
        self.model_name = model_name
        self.api_key = api_key

    @abstractmethod
    def generate(self, prompt: str, system_prompt: Optional[str] = None) -> Dict[str, Any]:
        """
        Produce a non-streaming completion.
        Returns:
            Dict containing:
            - content: The response text
            - usage: { 'prompt_tokens', 'completion_tokens' }
            - latency_ms: Response time
        """
        pass

    @abstractmethod
    def stream(self, prompt: str, system_prompt: Optional[str] = None) -> Generator[str, None, None]:
        """Produce a streaming completion."""
        pass


def create_provider(
    provider: str,
    model_name: Optional[str] = None,
    api_key: Optional[str] = None,
    local_model_path: Optional[str] = None,
) -> LLMProvider:
    """Create an LLM provider instance by name."""
    provider_key = provider.strip().lower()

    if provider_key == "openai":
        from src.core.openai_provider import OpenAIProvider

        return OpenAIProvider(
            model_name=model_name or os.getenv("DEFAULT_MODEL") or "gpt-4o",
            api_key=api_key or os.getenv("OPENAI_API_KEY"),
        )

    if provider_key in {"gemini", "google"}:
        from src.core.gemini_provider import GeminiProvider

        return GeminiProvider(
            model_name=model_name or os.getenv("DEFAULT_MODEL") or "gemini-3.0",
            api_key=api_key or os.getenv("GEMINI_API_KEY"),
        )

    if provider_key == "local":
        from src.core.local_provider import LocalProvider

        model_path = local_model_path or os.getenv("LOCAL_MODEL_PATH")
        if not model_path:
            raise ValueError(
                "Local provider requires LOCAL_MODEL_PATH or local_model_path to be set."
            )
        return LocalProvider(model_path=model_path)

    raise ValueError(
        f"Unsupported provider '{provider}'. Supported providers: openai, gemini, local."
    )
