# proj.auto

Browser automation via [Browser Use Cloud](https://browser-use.com) (BU Agent API v3).

## Prerequisites

- [pnpm](https://pnpm.io)
- Python 3.11+ (for the FastAPI webhook) — [uv](https://docs.astral.sh/uv/) recommended
- A Browser Use API key from [cloud.browser-use.com → API keys](https://cloud.browser-use.com/settings?tab=api-keys)

## Setup

```bash
pnpm install
cp .env.example .env
# Edit .env and set BROWSER_USE_API_KEY
```

## Run a task

Default prompt visits Hacker News and returns the top story title. Pass your own prompt as arguments:

```bash
pnpm task
pnpm task Open example.com and summarize the page in one sentence.
```

The SDK reads `BROWSER_USE_API_KEY` from the environment (loaded from `.env` via `dotenv`).

## FastAPI + n8n

### Start the API (required before n8n can call it)

The error **“The service refused the connection — perhaps it is offline”** almost always means the FastAPI process is **not running**, or n8n is using **`localhost` from inside Docker** (which is the container itself, not your PC).

1. **Confirm the API is up** (from the same machine where you run uvicorn):

   ```bash
   curl -sSf http://127.0.0.1:8000/health
   ```

   You should see `{"status":"ok"}`. If `curl` fails with “Connection refused”, start the server (next step).

2. **Start the server** (loads `.env` for `BROWSER_USE_API_KEY`):

   ```bash
   uv venv
   uv pip install -r requirements.txt
   chmod +x scripts/run-api.sh
   ./scripts/run-api.sh
   ```

   Or manually:

   ```bash
   set -a && source .env && set +a
   uv run uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
   ```

   Leave this terminal open while n8n runs. Use `--host 0.0.0.0` so other machines or Docker can reach the port.

3. **If n8n runs in Docker** (or on another machine), **`http://localhost:8000` is wrong** from n8n’s point of view. In the HTTP Request node, set the URL to one of:

   - **Docker Desktop (Mac/Windows):** `http://host.docker.internal:8000/agent/run`
   - **Docker on Linux:** `http://172.17.0.1:8000/agent/run` (typical bridge IP), or add `--add-host=host.docker.internal:host-gateway` to the n8n container and use `http://host.docker.internal:8000/agent/run`
   - **n8n on another host:** `http://<this-machine-LAN-IP>:8000/agent/run` (firewall must allow port 8000)

### Endpoints

- `GET /health` — liveness check
- `POST /webhook` — echo-only JSON (for generic tests)
- `POST /agent/run` — runs **Browser Use Cloud** with body `{"content": "post text"}`

Optional shared secret: set `WEBHOOK_SECRET` and send `X-Webhook-Secret` from n8n on both routes.

The workflow in `Daily post via Browser Use.json` reads `/home/softeng/Documents/posts.json`, picks one `{ "content": "..." }` per run (rotates by calendar day modulo list length), then POSTs to the Browser Use API URL you configure in the HTTP Request node.

## Docs

- [Cloud SDK (coding agent quickstart)](https://docs.browser-use.com/cloud/coding-agent-quickstart)
- Full reference: [llms-full.txt](https://docs.browser-use.com/cloud/llms-full.txt)
