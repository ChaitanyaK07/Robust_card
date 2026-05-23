# RobustCard GitHub Action

Audit your LLM endpoint on every pull request. Fail the build if high-severity
vulnerabilities are found.

## Usage

```yaml
name: LLM Security Check
on: [pull_request]

jobs:
  audit:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: YOUR_USERNAME/robustcard-action@v1
        with:
          model: gpt-4o-mini
          api-key: ${{ secrets.OPENAI_API_KEY }}
          budget: 100
          fail-on: high
```

## Inputs

| Input | Required | Default | Description |
|-------|----------|---------|-------------|
| `model` | yes | — | LiteLLM model string |
| `api-key` | yes | — | API key for the target |
| `base-url` | no | — | Custom base URL (Ollama, vLLM, etc.) |
| `budget` | no | 50 | Total attacks to run |
| `coordinator` | no | ucb1 | uniform or ucb1 |
| `fail-on` | no | high | low / medium / high / none |
