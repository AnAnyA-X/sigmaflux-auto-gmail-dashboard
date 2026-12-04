import json
from pathlib import Path
from urllib.parse import urlencode

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse

from email_classifier import classify_emails_batch
from gmail_service import (
    create_oauth_authorization_url,
    exchange_code_for_token,
    fetch_latest_gmail_emails,
    get_auth_status,
    get_frontend_url,
    logger,
)

app = FastAPI(title="Sigmaflux API")

BASE_DIR = Path(__file__).resolve().parent
EMAILS_FILE = BASE_DIR / "data" / "mock_emails.json"

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _load_mock_emails() -> list[dict]:
    try:
        with open(EMAILS_FILE, "r", encoding="utf-8") as file:
            emails = json.load(file)
        if not isinstance(emails, list):
            raise HTTPException(
                status_code=500, detail="Email data must be a JSON array"
            )
        return emails
    except FileNotFoundError:
        raise HTTPException(
            status_code=503, detail="Email dataset is not ready yet"
        )
    except json.JSONDecodeError:
        raise HTTPException(
            status_code=500, detail="Email dataset contains invalid JSON"
        )


@app.get("/api/health")
def health_check():
    return {"status": "running", "project": "Sigmaflux"}


@app.get("/api/auth/status")
def auth_status():
    return get_auth_status()


@app.get("/api/auth/google")
def auth_google(mode: str = Query(default="redirect")):
    try:
        auth_url, _ = create_oauth_authorization_url()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc))

    if mode == "json":
        return {"auth_url": auth_url}
    return RedirectResponse(url=auth_url, status_code=302)


@app.get("/api/auth/callback")
def auth_callback(
    code: str | None = None,
    state: str | None = None,
    error: str | None = None,
):
    frontend_url = get_frontend_url()

    logger.info(
        "OAuth callback received: callback_state_received=%s callback_code_received=%s callback_error_received=%s",
        bool(state),
        bool(code),
        bool(error),
    )

    if error:
        params = urlencode({"auth": "error", "reason": error})
        return RedirectResponse(url=f"{frontend_url}/?{params}", status_code=302)

    if not code or not state:
        raise HTTPException(
            status_code=400, detail="Missing required OAuth code or state"
        )

    try:
        exchange_code_for_token(code=code, state=state)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except Exception:
        params = urlencode({"auth": "error", "reason": "token_exchange_failed"})
        return RedirectResponse(url=f"{frontend_url}/?{params}", status_code=302)

    return RedirectResponse(url=f"{frontend_url}/?auth=success", status_code=302)


@app.get("/api/emails")
def get_emails(source: str = Query(default="auto")):
    if source == "mock":
        emails = _load_mock_emails()
        return {"emails": emails, "total": len(emails), "source": "mock_data"}

    status = get_auth_status()
    if status["connected"]:
        try:
            emails = fetch_latest_gmail_emails(max_results=50)
            classified_emails = classify_emails_batch(emails)
            return {
                "emails": classified_emails,
                "total": len(classified_emails),
                "source": "gmail_api",
            }
        except PermissionError:
            pass
        except RuntimeError as exc:
            raise HTTPException(status_code=502, detail=str(exc))

    emails = _load_mock_emails()
    return {"emails": emails, "total": len(emails), "source": "mock_data"}
