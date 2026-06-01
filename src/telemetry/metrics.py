import time
from typing import Dict, Any, List, Optional
from src.telemetry.logger import logger

class PerformanceTracker:
    """
    Tracking industry-standard metrics for LLMs.
    """
    def __init__(self):
        self.session_metrics = []

    def track_request(self, provider: str, model: str, usage: Dict[str, int], latency_ms: int):
        """
        Logs a single request metric to our telemetry.
        """
        metric = {
            "provider": provider,
            "model": model,
            "prompt_tokens": self._normalize_token_count(usage.get("prompt_tokens")),
            "completion_tokens": self._normalize_token_count(usage.get("completion_tokens")),
            "total_tokens": self._normalize_token_count(usage.get("total_tokens")),
            "latency_ms": latency_ms,
            "cost_estimate": self._calculate_cost(model, usage) # Mock cost calculation
        }
        self.session_metrics.append(metric)
        logger.log_event("LLM_METRIC", metric)

    def _calculate_cost(self, model: str, usage: Dict[str, int]) -> float:
        """
        TODO: Implement real pricing logic.
        """
        total_tokens = self._normalize_token_count(usage.get("total_tokens"))
        return (total_tokens / 1000) * 0.01

    def _normalize_token_count(self, value: Optional[int]) -> int:
        if value is None:
            return 0
        try:
            return int(value)
        except (TypeError, ValueError):
            return 0

# Global tracker instance
tracker = PerformanceTracker()
