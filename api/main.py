"""
FastAPI webhook for n8n + Browser Use Cloud (BU Agent API v3).

- POST /webhook — echo only (generic)
- POST /agent/run — runs a Browser Use task (use this from n8n for posting)
"""
import os

from dotenv import load_dotenv
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

load_dotenv()

from browser_use_sdk.v3 import AsyncBrowserUse  # noqa: E402

app = FastAPI(title="n8n webhook", version="0.2.0")


def _check_secret(x_webhook_secret: str | None) -> None:
    expected = os.environ.get("WEBHOOK_SECRET")
    if not expected:
        return
    if x_webhook_secret != expected:
        raise HTTPException(status_code=401, detail="Invalid webhook secret")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/webhook")
async def n8n_webhook(
    request: Request,
    x_webhook_secret: str | None = Header(default=None, alias="X-Webhook-Secret"),
) -> JSONResponse:
    """
    Accept any JSON from n8n (object, array, or null). Empty body becomes null.

    Optional: set env WEBHOOK_SECRET and send the same value in header X-Webhook-Secret.
    """
    _check_secret(x_webhook_secret)

    try:
        raw = await request.json()
    except Exception:
        raw = None

    return JSONResponse(
        status_code=200,
        content={
            "ok": True,
            "received": raw,
        },
    )


class AgentRunBody(BaseModel):
    """Body for n8n HTTP Request → JSON."""

    content: str = Field(..., min_length=1, description="Post text to publish via the browser agent")
    task: str | None = Field(
        default=None,
        description="Optional full instruction; if omitted, a default X compose flow is used",
    )


@app.post("/agent/run")
async def agent_run(
    body: AgentRunBody,
    x_webhook_secret: str | None = Header(default=None, alias="X-Webhook-Secret"),
) -> JSONResponse:
    """
    Run Browser Use with post text from n8n. Requires BROWSER_USE_API_KEY.

    n8n should POST JSON: { \"content\": \"your post text\" }
    """
    _check_secret(x_webhook_secret)

    if not os.environ.get("BROWSER_USE_API_KEY"):
        raise HTTPException(
            status_code=503,
            detail="BROWSER_USE_API_KEY is not set on the API server",
        )

    if body.task:
        instruction = body.task
    else:
        instruction = (
            "Go to the X (Twitter) post composer (https://x.com/compose/post). "
            "Wait until the compose box is ready. Type the following text exactly as the post body, "
            "then publish the post (click the Post button). "
            f"Post text:\n{body.content}"
        )

    client = AsyncBrowserUse()
    try:
        result = await client.run(instruction)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e
    finally:
        await client.close()

    status = result.status
    status_str = getattr(status, "value", str(status))

    return JSONResponse(
        status_code=200,
        content={
            "ok": True,
            "output": result.output,
            "session_id": str(result.id),
            "status": status_str,
            "live_url": result.live_url,
            "total_cost_usd": result.total_cost_usd,
        },
    )
