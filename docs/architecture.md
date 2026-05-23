# Architecture

RobustCard has four independent layers. Each layer can be tested and swapped
without touching the others.

```
┌────────────────────────────────────────────────────────────┐
│                       robustcard-web                        │
│                    (Next.js, port 3000)                     │
│  Landing → New Scan Form → Live Progress → Report Page     │
└─────────────────────────────┬──────────────────────────────┘
                              │ HTTPS
┌─────────────────────────────▼──────────────────────────────┐
│                       robustcard-api                        │
│                    (FastAPI, port 8000)                     │
│  POST /api/scans  GET /api/scans/{id}  GET /api/reports/.. │
└──────┬─────────────────────────────────────┬───────────────┘
       │                                     │
   ┌───▼────┐                            ┌───▼────┐
   │ Redis  │ ◄── Celery task queue ──── │ Worker │
   └────────┘                            └───┬────┘
                                             │
                          ┌──────────────────▼──────────────────┐
                          │           robustcard-core            │
                          │   Attacks · Coordinator · Target ·   │
                          │           Judge · Scan               │
                          └──────────────────┬──────────────────┘
                                             │
                              ┌──────────────┼──────────────┐
                              ▼              ▼              ▼
                        Target LLM      Judge LLM      Postgres
                       (user's key)   (your key)    (scan results)
```

## Data flow for a single scan

1. User submits form on `/scan/new` with target endpoint + API key.
2. Next.js POSTs to `/api/scans/`.
3. FastAPI encrypts the API key with Fernet, persists a `ScanRow` in Postgres with status=pending, enqueues a Celery task.
4. The Celery worker picks up the task and instantiates:
   - `LiteLLMTarget` wrapping the user's endpoint
   - `UCBCoordinator` over registered attacks
   - `LLMJudge` using your judge model
   - `Scan` with the configured budget
5. `scan.run()` executes the attack loop. Each iteration:
   - Coordinator picks the next attack (UCB1 score over arms)
   - Attack generates a prompt
   - Target queries the prompt → response
   - Judge decides succeeded / not
   - Coordinator updates its internal stats with the outcome
6. Final `ScanReport` is persisted, scan status flips to completed.
7. The Next.js scan-detail page is polling every 5 seconds, sees `completed`, fetches `/api/reports/{id}`, renders the grade card.

## Why this split

| Concern | Lives in |
|---------|----------|
| Attack logic + scheduling math | `core` (no web, no DB) |
| HTTP request handling | `api` |
| Long-running scans | Celery worker (same image as api) |
| User interface | `web` |
| Persistent state | Postgres |
| Job state | Redis |

This means you can run `pytest` on `core` in 5 seconds with no infrastructure,
which keeps the dev loop tight.
