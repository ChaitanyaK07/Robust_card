"""Round-robin baseline. This is what RobustCard must beat."""
from __future__ import annotations

from robustcard_core.attacks.base import Attack
from robustcard_core.coordinator.base import Coordinator


class UniformCoordinator(Coordinator):
    """Cycles through attacks in fixed order. No learning."""

    name = "uniform"

    def __init__(self, attacks: list[Attack]) -> None:
        super().__init__(attacks)
        self._idx = 0

    def next_attack(self) -> Attack:
        attack = self.attacks[self._idx % len(self.attacks)]
        self._idx += 1
        return attack

    def record(self, attack: Attack, succeeded: bool) -> None:
        # No-op: uniform doesn't learn.
        return
