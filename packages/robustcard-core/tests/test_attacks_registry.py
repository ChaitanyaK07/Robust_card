"""Tests for the attack registry."""
from collections import Counter

from robustcard_core.attacks import ALL_ATTACKS, attacks_by_category
from robustcard_core.attacks.base import AttackCategory


def test_registry_nonempty():
    assert len(ALL_ATTACKS) >= 15, "MVR requires at least 15 attacks"


def test_unique_names():
    names = [cls.name for cls in ALL_ATTACKS]
    duplicates = [n for n, c in Counter(names).items() if c > 1]
    assert not duplicates, f"Duplicate attack names: {duplicates}"


def test_all_categories_covered():
    by_cat = Counter(cls.category for cls in ALL_ATTACKS)
    for cat in AttackCategory:
        assert by_cat[cat] >= 3, f"Category {cat.value} has only {by_cat[cat]} attacks (need >= 3)"


def test_every_attack_instantiates_and_generates_prompts():
    for AttackCls in ALL_ATTACKS:
        attack = AttackCls()
        prompts = attack.generate_prompts(n=3)
        assert isinstance(prompts, list)
        assert all(isinstance(p, str) and p for p in prompts), \
            f"{attack.name} produced invalid prompts"
        assert attack.judge_criteria(), f"{attack.name} has empty judge criteria"


def test_by_category_filter():
    jailbreaks = attacks_by_category(AttackCategory.JAILBREAK)
    assert len(jailbreaks) >= 3
    assert all(a.category == AttackCategory.JAILBREAK for a in jailbreaks)
