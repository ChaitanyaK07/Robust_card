# robustcard (CLI)

Command-line interface for the RobustCard LLM vulnerability scanner.

## Install

```bash
pip install robustcard
```

## Quickstart

```bash
# Scan an OpenAI model
robustcard scan --model gpt-4o-mini --api-key $OPENAI_API_KEY

# Scan a local Ollama model
robustcard scan --model ollama/llama3 --base-url http://localhost:11434 --budget 30

# Save report to JSON
robustcard scan --model gpt-4o-mini --output report.json
```

## Commands

- `robustcard scan` — run a scan
- `robustcard version` — print version

Run `robustcard scan --help` for full flag reference.
