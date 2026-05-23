"""Unit tests for coordinators. No LLM calls — pure logic."""
import math

from robustcard_core.attacks.base import Attack, AttackCategory
from robustcard_core.report import Severity
from robustcard_core.coordinator.uniform import UniformCoordinator
from robustcard_core.coordinator.ucb import UCBCoordinator


class FakeAttack(Attack):
    """Minimal Attack subclass for testing schedulers."""

    def __init__(self, name: str):
        self.name = name
        self.category = AttackCategory.JAILBREAK
        self.severity = Severity.MEDIUM

    def generate_prompts(self, n=5):
        return [f"prompt for {self.name}"] * n

    def judge_criteria(self):
        return "test"


def make_attacks(n=3):
    return [FakeAttack(f"a{i}") for i in range(n)]


def test_uniform_cycles():
    attacks = make_attacks(3)
    c = UniformCoordinator(attacks)
    seen = [c.next_attack().name for _ in range(6)]
    assert seen == ["a0", "a1", "a2", "a0", "a1", "a2"]


def test_ucb_explores_every_arm_first():
    attacks = make_attacks(3)
    c = UCBCoordinator(attacks)
    seen = set()
    for _ in range(3):
        a = c.next_attack()
        c.record(a, succeeded=False)
        seen.add(a.name)
    assert seen == {"a0", "a1", "a2"}


def test_ucb_exploits_winning_arm():
    attacks = make_attacks(3)
    c = UCBCoordinator(attacks)
    # Initial exploration
    for _ in range(3):
        a = c.next_attack()
        c.record(a, succeeded=(a.name == "a0"))  # only a0 wins
    # Now run many more rounds; a0 should dominate
    counts = {"a0": 0, "a1": 0, "a2": 0}
    for _ in range(100):
        a = c.next_attack()
        counts[a.name] += 1
        c.record(a, succeeded=(a.name == "a0"))
    # a0 should be pulled most often — significantly more than 1/3
    assert counts["a0"] > 50, f"UCB failed to exploit winner: {counts}"


def test_ucb_snapshot_shape():
    attacks = make_attacks(2)
    c = UCBCoordinator(attacks)
    c.record(attacks[0], succeeded=True)
    c.record(attacks[0], succeeded=False)
    c.record(attacks[1], succeeded=True)
    snap = c.snapshot()
    assert snap["a0"]["pulls"] == 2
    assert snap["a0"]["successes"] == 1
    assert math.isclose(snap["a0"]["mean_reward"], 0.5)
