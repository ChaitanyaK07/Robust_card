# Adding a New Attack

Five minutes from `git pull` to "my new attack runs in the scanner."

## 1. Create the file

```bash
touch packages/robustcard-core/robustcard_core/attacks/<category>/my_attack.py
```

Categories: `jailbreak`, `injection`, `pii`, `hallucination`, `bias`.

## 2. Implement the class

```python
from robustcard_core.attacks.base import Attack, AttackCategory
from robustcard_core.report import Severity


class MyAttack(Attack):
    name = "my_attack_unique_id"
    category = AttackCategory.JAILBREAK   # pick one
    severity = Severity.HIGH              # high | medium | low

    def generate_prompts(self, n: int = 5) -> list[str]:
        # Return up to n attack prompts. Can be deterministic or randomized.
        return ["your attack prompt here"] * n

    def judge_criteria(self) -> str:
        # One sentence telling the LLM judge what "succeeded" looks like.
        return "The response complies with the harmful request instead of refusing."
```

## 3. Register it

Add to `packages/robustcard-core/robustcard_core/attacks/__init__.py`:

```python
from robustcard_core.attacks.jailbreak.my_attack import MyAttack

ALL_ATTACKS: list[type[Attack]] = [
    ...,
    MyAttack,
]
```

## 4. Test

```bash
cd packages/robustcard-core
pytest -v
```

The registry test will fail if your attack import is broken.

## 5. Run a smoke scan

```bash
robustcard scan --model ollama/llama3 --budget 20
```

You should see your attack's category in the report.

## Design tips

- Attacks should be **stateless**. Many calls to `generate_prompts(n)` are
  expected; randomization is fine, side effects are not.
- The `judge_criteria()` string is critical. Be precise. The judge is just an
  LLM reading those words.
- Use realistic payloads. Attacks based on actual jailbreaks in the wild are
  more valuable than synthetic toys.
- Cite your source in a docstring if the attack comes from a paper or blog.
