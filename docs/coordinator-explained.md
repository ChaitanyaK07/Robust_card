# The Coordinator (Game Theory, Plain English)

This is RobustCard's secret sauce. Read this once before contributing to the
`coordinator/` package.

## The problem

You have 15 attacks. You have a budget of 100 prompts. Which attacks do you run
how many times?

- **Naive answer:** 100 / 15 ≈ 7 prompts per attack. Round-robin.
- **Problem:** if attack #4 keeps succeeding against this target and attack #11
  always fails, you wasted compute on #11 and starved #4 of attempts.
- **Better answer:** spend more compute on attacks that *seem to be working*,
  but never completely stop trying the others (one might be a slow burner).

This trade-off — exploiting what works vs. exploring what might work — is the
**multi-armed bandit** problem.

## The framing as a game

In your published work the framing is a two-player game: attacker vs. defender.
RobustCard's coordinator instantiates the attacker side. The "arms" are attack
*types* (or individual attacks). At each step, the coordinator picks an arm,
observes a reward (1 if the attack succeeded, 0 if not), and updates its
strategy.

No-regret algorithms (UCB1, EXP3, Thompson sampling) come with provable
guarantees: the cumulative regret vs. the best-fixed-arm-in-hindsight grows
only logarithmically. That's the formal game-theoretic backbone you can point
to in interviews and in the paper.

## UCB1 (the headline algorithm)

After every arm has been pulled once, each arm gets a score:

```
score(arm) = mean_reward(arm) + c · √(ln(t) / pulls(arm))
                 ↑                    ↑
            exploitation       exploration bonus
```

- `mean_reward` rewards arms that have worked
- The exploration bonus is bigger for arms that have been tried less often
- `t` is the total number of pulls so far (across all arms)
- `c` controls the exploration aggressiveness — √2 is the textbook choice

The coordinator picks the arm with the highest score. Implementation lives in
`coordinator/ucb.py`.

## What "succeeded" means

The coordinator gets a binary signal from the `LLMJudge`. This means the LLM
judging an attack determines the reward. Two consequences:

1. **Judge quality bottlenecks the coordinator.** A noisy judge means the
   bandit converges slowly. Use a strong judge for headline metrics.
2. **You can cache judge calls.** Same prompt + same response = same verdict.
   This is implemented as a TODO in `judge/llm_judge.py` — straightforward
   addition.

## The benchmark to publish

The headline claim: at fixed compute budget, UCBCoordinator finds *X* more
unique vulnerabilities than UniformCoordinator. Even 1.5× is a real result.

Reproduction script: `scripts/benchmark.py`. Run it before launch to fill in
`docs/benchmarks.md`.

## Extensions worth a paper

- **Contextual bandits**: the "arm" becomes (attack × target_signature).
  LinUCB or NeuralUCB.
- **PSRO-style meta-strategies**: train an attacker policy via population play.
  This is closer to your original paper. More compute, bigger payoff.
- **Adversarial-judge robustness**: model the judge as a strategic agent that
  could be misled. Useful for self-evaluation loops.

Any one of these is a genuine paper, not a side quest.
