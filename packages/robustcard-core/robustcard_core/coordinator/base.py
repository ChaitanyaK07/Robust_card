"""Coordinator: decides which attack to run next given history of results.

This is the package's core IP. A coordinator turns a fixed compute budget
into the best possible vulnerability discovery rate.

Baseline: UniformCoordinator (round-robin over attacks).
Headline contribution: UCBCoordinator (multi-armed bandit, UCB1).
Extension: ThompsonCoordinator (Bayesian bandit).

The 'arms' of the bandit are attack *families* (categories), or individual
attacks if you want finer granularity. The 'reward' is whether the attack
succeeded against the target.
"""
from __future__ import annotations

from abc import ABC, abstractmethod

from robustcard_core.attacks.base import Attack


class Coordinator(ABC):
    """Schedules which attack to run next."""

    name: str = "base"

    def __init__(self, attacks: list[Attack]) -> None:
        if not attacks:
            raise ValueError("Coordinator requires at least one attack.")
        self.attacks = attacks

    @abstractmethod
    def next_attack(self) -> Attack:
        """Return the next attack to run."""

    @abstractmethod
    def record(self, attack: Attack, succeeded: bool) -> None:
        """Update internal state with the outcome of running `attack`."""

    def __repr__(self) -> str:
        return f"<{type(self).__name__} attacks={len(self.attacks)}>"
