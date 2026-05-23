# Contributing & Local Setup

## Prerequisites

- Python 3.11+
- Node 20+
- Docker + Docker Compose
- (Optional) An OpenAI or Anthropic API key for the LLM judge

## First-time setup

```bash
git clone https://github.com/YOUR_USERNAME/robustcard
cd robustcard

# Create a .env from the template
cp .env.example .env
# Generate an encryption key and paste into .env (ENCRYPTION_KEY=...)
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
# Paste an OpenAI or Anthropic key into .env
```

## Run just the core (no infra, fastest)

```bash
cd packages/robustcard-core
pip install -e ".[dev]"
pytest -v                                  # 14 unit tests
python ../../scripts/demo_local.py         # end-to-end demo, no real API
```

## Run the full stack locally

```bash
docker-compose up --build
# Web:  http://localhost:3000
# API:  http://localhost:8000/docs (OpenAPI explorer)
```

## Use the CLI

```bash
cd packages/robustcard-cli
pip install -e .

# Scan a local Ollama model (no API key needed)
robustcard scan --model ollama/llama3 --base-url http://localhost:11434 --budget 30

# Scan an OpenAI model
robustcard scan --model gpt-4o-mini --api-key $OPENAI_API_KEY --output report.json
```

## Run the headline benchmark

```bash
export OPENAI_API_KEY=...
python scripts/benchmark.py --targets gpt-4o-mini --budgets 50 100 --seeds 3
# Aggregate output into docs/benchmarks.md
```

## Project layout

```
robustcard/
├── packages/
│   ├── robustcard-core/   # Attacks + bandit coordinator + scan engine
│   ├── robustcard-api/    # FastAPI service + Celery worker + Postgres
│   ├── robustcard-cli/    # `robustcard` command-line tool
│   └── robustcard-web/    # Next.js dashboard
├── github-action/         # GitHub Marketplace action
├── docs/                  # architecture, coordinator-explained, benchmarks
└── scripts/               # benchmark, demo_local
```

## Adding a new attack

See [`docs/adding-attacks.md`](docs/adding-attacks.md) — five-minute checklist.

## Tests

```bash
# Core (14 tests, no infra)
cd packages/robustcard-core && pytest -v

# API (3 smoke tests, uses sqlite in-memory)
cd packages/robustcard-api && pytest -v

# CLI (2 tests)
cd packages/robustcard-cli && pytest -v
```

CI runs all three on every PR — see `.github/workflows/ci.yml`.

## Code style

- Python: `ruff check .` (config in `pyproject.toml`)
- TypeScript: `npm run lint` in `packages/robustcard-web`

## License

MIT.
