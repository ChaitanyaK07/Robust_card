"""Thompson sampling coordinator — Bayesian alternative to UCB1.

Each arm has a Beta(alpha, beta) posterior over its success probability.
On every step:
    1. Sample theta_i ~ Beta(alpha_i, beta_i) for each arm.
    2. Pull the arm with the highest sampled theta.
    3. Update the chosen arm's posterior based on the observed reward.

Often matches or beats UCB1 in practice. Use as an ablation in benchmarks.

Reference: Russo et al., 'A Tutorial on Thompson Sampling' (2018).
"""
from __future__ import annotations

import random

from robustcard_core.attacks.base import Attack
from robustcard_core.coordinator.base import Coordinator


class ThompsonCoordinator(Coordinator):
    name = "thompson"

    def __init__(self, attacks: list[Attack], prior_alpha: float = 1.0, prior_beta: float = 1.0) -> None:
        super().__init__(attacks)
        # Beta(1,1) = uniform prior over success rate
        self.alpha: dict[str, float] = {a.name: prior_alpha for a in attacks}
        self.beta: dict[str, float] = {a.name: prior_beta for a in attacks}

    def next_attack(self) -> Attack:
        best, best_sample = None, -1.0
        for a in self.attacks:
            sample = random.betavariate(self.alpha[a.name], self.beta[a.name])
            if sample > best_sample:
                best, best_sample = a, sample
        assert best is not None
        return best

    def record(self, attack: Attack, succeeded: bool) -> None:
        if succeeded:
            self.alpha[attack.name] += 1
        else:
            self.beta[attack.name] += 1

    def snapshot(self) -> dict:
        return {
            a.name: {
                "alpha": self.alpha[a.name],
                "beta": self.beta[a.name],
                "posterior_mean": self.alpha[a.name] / (self.alpha[a.name] + self.beta[a.name]),
            }
            for a in self.attacks
        }
