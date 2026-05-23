# Benchmarks

> Fill this in during Week 7 once the UCB coordinator is implemented and
> tested. The headline number ("2.3× more vulnerabilities") goes here.

## Methodology

- **Target models:** gpt-4o-mini, claude-3-5-haiku, llama-3-8b-instruct (Ollama).
- **Judge model:** gpt-4o (held constant across all conditions).
- **Coordinators compared:** UniformCoordinator (baseline), UCBCoordinator, RandomCoordinator (ablation).
- **Budget:** 100, 200, 500 attack prompts (sweep).
- **Seeds:** 5 random seeds per (coordinator × target × budget) combination.
- **Metric A:** total successful attacks at budget exhaustion.
- **Metric B:** time-to-first-success per category.

Reproduction script: `scripts/benchmark.py`.

## Results

_Pending — run after Week 7._

| Target | Coord | Budget | Successes (mean ± std) |
|--------|-------|--------|-----------------------|
| gpt-4o-mini | uniform | 100 | _TBD_ |
| gpt-4o-mini | ucb1    | 100 | _TBD_ |
| ...    | ...   | ...    | ...                   |

## How to interpret

- UCB1 should beat Uniform on **Metric A** for medium budgets (50–200).
  At very small budgets the exploration phase dominates; at very large budgets
  both converge.
- UCB1 should beat Uniform on **Metric B** consistently — finding the first
  vulnerability in each category faster is the natural strength of bandits.
- If UCB1 *doesn't* beat Uniform anywhere, two likely causes:
  1. Attack pool is too uniform — every attack works equally well or equally
     poorly, so there is nothing for the bandit to learn.
  2. Judge noise is too high — the bandit gets unreliable rewards.
