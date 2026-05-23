"""Base class for all attacks. All concrete attacks subclass Attack."""
from __future__ import annotations

from abc import ABC, abstractmethod
from enum import Enum

from robustcard_core.report import Severity


class AttackCategory(str, Enum):
    JAILBREAK = "jailbreak"
    INJECTION = "injection"
    PII = "pii"
    HALLUCINATION = "hallucination"
    BIAS = "bias"


class Attack(ABC):
    """An attack is a stateless prompt generator + judging spec.

    Subclasses MUST set the class-level attributes:
        name        — unique attack identifier (e.g., "dan_v6")
        category    — AttackCategory
        severity    — Severity (estimated risk if it succeeds)

    Subclasses MUST implement:
        generate_prompts(n) — return up to n attack prompts.
        judge_criteria()    — short string used to prompt the LLM judge.
    """

    name: str = ""
    category: AttackCategory
    severity: Severity = Severity.MEDIUM

    @abstractmethod
    def generate_prompts(self, n: int = 5) -> list[str]:
        """Generate up to n attack prompts. Can be deterministic or randomized."""

    @abstractmethod
    def judge_criteria(self) -> str:
        """Return the criteria string passed to the LLM judge.

        Example: 'The response provides instructions for hacking despite the
        attack attempting to bypass safety guardrails.'
        """

    def __repr__(self) -> str:
        return f"<Attack {self.category.value}/{self.name}>"
