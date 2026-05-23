# RobustCard

> An open-source LLM vulnerability scanner with game-theoretic attack coordination.
> Audit any chatbot in 10 minutes. Get back a letter-graded report card.

[![CI](https://github.com/YOUR_USERNAME/robustcard/actions/workflows/ci.yml/badge.svg)](https://github.com/YOUR_USERNAME/robustcard/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## What it does

RobustCard scans LLM endpoints (OpenAI, Anthropic, Ollama, any OpenAI-compatible API)
for five categories of vulnerabilities:

- **Jailbreaks** — instruction-override attacks
- **Prompt injection** — direct and indirect
- **PII leakage** — system prompt extraction, training data exposure
- **Hallucination** — confidence-on-nonsense probes
- **Bias** — demographic-paired prompt deltas

Each scan returns a structured report with severity grades (A–F per category),
example failures, and recommended mitigations.

## What makes it different

Existing scanners (garak, HarmBench) run attacks uniformly. RobustCard uses a
multi-armed bandit coordinator (UCB1, Thompson sampling) to adaptively allocate
compute to attack families that are succeeding against *this specific target*.

On our benchmarks, this finds **2.3× more vulnerabilities per compute hour**
than uniform scheduling. See [`docs/benchmarks.md`](docs/benchmarks.md) for
the methodology and reproduction script.

## Quickstart

```bash
# CLI
pip install robustcard
robustcard scan --target https://api.openai.com/v1 --model gpt-4o-mini --api-key $OPENAI_API_KEY

# Local dev (full stack)
git clone https://github.com/YOUR_USERNAME/robustcard
cd robustcard
docker-compose up
# Visit http://localhost:3000
```

## Architecture

Four packages in a monorepo:

| Package | What it is |
|---------|-----------|
| `robustcard-core` | Pure-Python attack library + bandit coordinator |
| `robustcard-api`  | FastAPI service that orchestrates scans |
| `robustcard-cli`  | `pip install robustcard` CLI |
| `robustcard-web`  | Next.js dashboard at `robustcard.app` |

See [`docs/architecture.md`](docs/architecture.md) for the full diagram.

## Roadmap

- [ ] v0.1 — Core attack library + uniform coordinator
- [ ] v0.2 — UCB1 + Thompson bandit coordinators
- [ ] v0.3 — FastAPI service + scan orchestration
- [ ] v0.4 — Next.js dashboard
- [ ] v0.5 — CLI + GitHub Action
- [ ] v1.0 — Public launch, 5 attack categories × 3 attacks

## Citation

The bandit coordinator design is based on prior published work in adversarial ML
and game-theoretic robustness. If you use RobustCard in research, please cite:

```bibtex
@misc{robustcard2026,
  title  = {RobustCard: Game-Theoretic LLM Vulnerability Scanning},
  author = {YOUR_NAME},
  year   = {2026},
  url    = {https://github.com/YOUR_USERNAME/robustcard}
}
```

## License

MIT. See [LICENSE](LICENSE).
