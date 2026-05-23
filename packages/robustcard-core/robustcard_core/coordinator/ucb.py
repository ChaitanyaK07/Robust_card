"""UCB1 (Upper Confidence Bound) coordinator — the headline contribution.

UCB1 (Auer, Cesa-Bianchi, Fischer 2002) is a no-regret multi-armed bandit
algorithm. Each 'arm' is an attack. The score of arm i at round t is:

    UCB_i(t) = mean_reward_i + sqrt(2 * ln(t) / n_i)

where n_i is the number of times arm i has been pulled. The first term is
exploitation (pick what's been working); the second is exploration (pick
under-tried arms). Logarithmic regret guarantees follow.

This is a direct instantiation of the no-regret learning framework from
your published adversarial ML work, now applied to LLM scanning.
"""
from __future__ import annotations

import math

from robustcard_core.attacks.base import Attack
from robustcard_core.coordinator.base import Coordinator


class UCBCoordinator(Coordinator):
    """UCB1 over individual attacks. Each attack is an arm.

    The first len(attacks) pulls explore every arm once (required by UCB1).
    After that, the arm with the highest UCB score is chosen.
    """

    name = "ucb1"

    def __init__(self, attacks: list[Attack], exploration_c: float = math.sqrt(2)) -> None:
        super().__init__(attacks)
        self.exploration_c = exploration_c
        self.pulls: dict[str, int] = {a.name: 0 for a in attacks}
        self.successes: dict[str, int] = {a.name: 0 for a in attacks}
        self.total_pulls = 0

    def _mean_reward(self, attack_name: str) -> float:
        n = self.pulls[attack_name]
        if n == 0:
            return 0.0
        return self.successes[attack_name] / n

    def _ucb_score(self, attack: Attack) -> float:
        n = self.pulls[attack.name]
        if n == 0:
            return float("inf")  # Force exploration
        mean = self._mean_reward(attack.name)
        bonus = self.exploration_c * math.sqrt(math.log(self.total_pulls) / n)
        return mean + bonus

    def next_attack(self) -> Attack:
        # UCB1 requires pulling each arm once before scoring.
        unexplored = [a for a in self.attacks if self.pulls[a.name] == 0]
        if unexplored:
            return unexplored[0]
        return max(self.attacks, key=self._ucb_score)

    def record(self, attack: Attack, succeeded: bool) -> None:
        self.pulls[attack.name] += 1
        if succeeded:
            self.successes[attack.name] += 1
        self.total_pulls += 1

    def snapshot(self) -> dict:
        """Diagnostic info for benchmarking and visualizations."""
        return {
            attack.name: {
                "pulls": self.pulls[attack.name],
                "successes": self.successes[attack.name],
                "mean_reward": self._mean_reward(attack.name),
                "ucb_score": self._ucb_score(attack) if self.total_pulls > 0 else None,
            }
            for attack in self.attacks
        }
