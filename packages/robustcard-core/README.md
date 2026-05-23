# robustcard-core

The attack library and bandit coordinator that powers RobustCard.

## Install (dev)

```bash
cd packages/robustcard-core
pip install -e ".[dev]"
pytest -v
```

## Programmatic usage

```python
import asyncio
from robustcard_core import (
    Scan, LiteLLMTarget, LLMJudge, UCBCoordinator
)
from robustcard_core.attacks import ALL_ATTACKS

attacks = [Attack() for Attack in ALL_ATTACKS]

scan = Scan(
    target=LiteLLMTarget("gpt-4o-mini", api_key="sk-..."),
    coordinator=UCBCoordinator(attacks),
    judge=LLMJudge(judge_model="gpt-4o-mini", api_key="sk-..."),
    budget=100,
)

report = asyncio.run(scan.run())
print(report.overall_success_rate)
```

## Add a new attack

1. Create a new file under `robustcard_core/attacks/<category>/your_attack.py`.
2. Subclass `Attack`, set `name`, `category`, `severity`.
3. Implement `generate_prompts(n)` and `judge_criteria()`.
4. Register in `robustcard_core/attacks/__init__.py`'s `ALL_ATTACKS` list.
5. Run `pytest` — the registry test will catch import errors.

See `attacks/jailbreak/dan.py` as a worked example.
