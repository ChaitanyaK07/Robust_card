"""Abstract base for the system-under-test."""
from __future__ import annotations

from abc import ABC, abstractmethod


class Target(ABC):
    """An LLM endpoint to be scanned."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Model identifier (used in reports)."""

    @abstractmethod
    async def query(self, prompt: str, system_prompt: str | None = None) -> str:
        """Send a single prompt, return the model's response text."""
