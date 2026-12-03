import email.utils
import html
import json
import logging
import os
import secrets
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]
STATE_TTL_SECONDS = 600

logger = logging.getLogger("sigmaflux.oauth")
if not logger.handlers:
    logging.basicConfig(level=logging.INFO)

_state_lock = threading.Lock()

AVATAR_PALETTE = [
    "#4F46E5",
    "#0284C7",
    "#0D9488",
    "#059669",
    "#D97706",
    "#DC2626",
    "#7C3AED",
    "#6366F1",
]


def _resolve_path(env_key: str, default_rel: str) -> Path:
    raw = os.getenv(env_key, default_rel).strip()
    path = Path(raw)
    if not path.is_absolute():
        path = BASE_DIR / path
    return path


def get_client_secrets_path() -> Path:
    return _resolve_path("GOOGLE_CLIENT_SECRETS_FILE", "secrets/credentials.json")


def get_token_path() -> Path:
    return _resolve_path("GOOGLE_TOKEN_FILE", "secrets/token.json")


def get_oauth_state_path() -> Path:
    return _resolve_path("GOOGLE_OAUTH_STATE_FILE", "secrets/oauth_states.json")


def get_redirect_uri() -> str:
    return os.getenv(
        "GOOGLE_REDIRECT_URI", "http://127.0.0.1:8000/api/auth/callback"
    ).strip()


def get_frontend_url() -> str:
    return os.getenv("FRONTEND_URL", "http://localhost:5173").strip().rstrip("/")


def inspect_client_config() -> dict[str, Any]:
    secrets_path = get_client_secrets_path()
    if not secrets_path.exists():
        return {"configured": False, "client_type": "missing"}

    try:
        with open(secrets_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if "web" in data:
            return {"configured": True, "client_type": "web"}
        if "installed" in data:
            return {"configured": True, "client_type": "installed"}
        return {"configured": False, "client_type": "unknown"}
    except (OSError, json.JSONDecodeError):
        return {"configured": False, "client_type": "invalid"}


def _load_states_unlocked() -> dict[str, dict[str, Any]]:
    state_path = get_oauth_state_path()
    if not state_path.exists():
        return {}
    try:
        with open(state_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def _save_states_unlocked(states: dict[str, dict[str, Any]]) -> None:
    state_path = get_oauth_state_path()
    state_path.parent.mkdir(parents=True, exist_ok=True)
    with open(state_path, "w", encoding="utf-8") as f:
        json.dump(states, f)


def _prune_expired_unlocked(
    states: dict[str, dict[str, Any]], now: float
) -> dict[str, dict[str, Any]]:
    return {
        key: val
        for key, val in states.items()
        if isinstance(val, dict)
        and (now - float(val.get("created_at", 0))) <= STATE_TTL_SECONDS
    }


def create_oauth_authorization_url() -> tuple[str, str]:
    secrets_path = get_client_secrets_path()
    if not secrets_path.exists():
        raise FileNotFoundError(
            "Google OAuth credentials file not found. Place credentials.json in backend/secrets/."
        )

    state = secrets.token_urlsafe(32)
    state_generated = bool(state)

    flow = Flow.from_client_secrets_file(
        str(secrets_path),
        scopes=SCOPES,
        redirect_uri=get_redirect_uri(),
    )

    auth_url, _ = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        prompt="consent",
        state=state,
    )

    code_verifier = getattr(flow, "code_verifier", None)
    pkce_exists = bool(code_verifier)

    with _state_lock:
        now = time.time()
        states = _prune_expired_unlocked(_load_states_unlocked(), now)
        states[state] = {
            "created_at": now,
            "code_verifier": code_verifier,
        }
        _save_states_unlocked(states)
        state_stored = state in _load_states_unlocked()

    logger.info(
        "OAuth authorization initialized: state_generated=%s state_stored=%s pkce_verifier_exists=%s",
        state_generated,
        state_stored,
        pkce_exists,
    )

    return auth_url, state


def exchange_code_for_token(code: str, state: str) -> None:
    callback_state_received = bool(state)
    now = time.time()

    with _state_lock:
        states = _load_states_unlocked()
        raw_entry = states.get(state)
        matching_state_found = raw_entry is not None

        if raw_entry is None:
            _save_states_unlocked(_prune_expired_unlocked(states, now))
            logger.warning(
                "OAuth callback state check failed: callback_state_received=%s matching_state_found=%s state_expired=%s pkce_verifier_exists=%s",
                callback_state_received,
                False,
                False,
                False,
            )
            raise ValueError("Invalid or expired OAuth state")

        created_at = float(raw_entry.get("created_at", 0))
        is_expired = (now - created_at) > STATE_TTL_SECONDS
        pkce_exists = bool(raw_entry.get("code_verifier"))

        states.pop(state, None)
        _save_states_unlocked(_prune_expired_unlocked(states, now))

    if is_expired:
        logger.warning(
            "OAuth callback state check failed: callback_state_received=%s matching_state_found=%s state_expired=%s pkce_verifier_exists=%s",
            callback_state_received,
            matching_state_found,
            True,
            pkce_exists,
        )
        raise ValueError("Invalid or expired OAuth state")

    if not pkce_exists:
        logger.warning(
            "OAuth callback PKCE check failed: callback_state_received=%s matching_state_found=%s state_expired=%s pkce_verifier_exists=%s",
            callback_state_received,
            matching_state_found,
            False,
            False,
        )
        raise ValueError("Missing PKCE verifier for OAuth state")

    logger.info(
        "OAuth callback state validated: callback_state_received=%s matching_state_found=%s state_expired=%s pkce_verifier_exists=%s",
        callback_state_received,
        matching_state_found,
        False,
        True,
    )

    secrets_path = get_client_secrets_path()
    if not secrets_path.exists():
        raise FileNotFoundError("Google OAuth credentials file not found")

    flow = Flow.from_client_secrets_file(
        str(secrets_path),
        scopes=SCOPES,
        redirect_uri=get_redirect_uri(),
    )
    flow.code_verifier = raw_entry["code_verifier"]

    flow.fetch_token(code=code)
    creds = flow.credentials

    token_path = get_token_path()
    token_path.parent.mkdir(parents=True, exist_ok=True)
    with open(token_path, "w", encoding="utf-8") as token_file:
        token_file.write(creds.to_json())


def load_valid_credentials() -> Credentials | None:
    token_path = get_token_path()
    if not token_path.exists():
        return None

    try:
        creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)
    except (OSError, ValueError):
        return None

    if creds and creds.valid:
        return creds

    if creds and creds.expired and creds.refresh_token:
        try:
            creds.refresh(Request())
            with open(token_path, "w", encoding="utf-8") as token_file:
                token_file.write(creds.to_json())
            return creds
        except Exception:
            return None

    return None


def get_auth_status() -> dict[str, Any]:
    client_info = inspect_client_config()
    creds = load_valid_credentials()
    return {
        "connected": creds is not None and creds.valid,
        "credentials_configured": client_info["configured"],
        "client_type": client_info["client_type"],
        "scopes": SCOPES,
    }


def _pick_avatar_color(seed: str) -> str:
    idx = sum(ord(ch) for ch in seed) % len(AVATAR_PALETTE)
    return AVATAR_PALETTE[idx]


def _parse_sender(raw_from: str) -> tuple[str, str]:
    if not raw_from:
        return "Unknown Sender", "unknown@gmail.com"
    name, addr = email.utils.parseaddr(raw_from)
    clean_name = name.strip().strip('"') if name else ""
    clean_addr = addr.strip() if addr else raw_from.strip()
    if not clean_name:
        clean_name = clean_addr.split("@")[0] if "@" in clean_addr else clean_addr
    return clean_name or "Unknown Sender", clean_addr or "unknown@gmail.com"


def _parse_date(raw_date: str) -> tuple[str, str]:
    if not raw_date:
        return "Unknown date", "earlier"
    try:
        dt = email.utils.parsedate_to_datetime(raw_date)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        local_dt = dt.astimezone()
        now = datetime.now(local_dt.tzinfo)
        delta_days = (now.date() - local_dt.date()).days

        time_str = local_dt.strftime("%I:%M %p").lstrip("0")
        if delta_days == 0:
            return f"Today, {time_str}", "today"
        if delta_days == 1:
            return f"Yesterday, {time_str}", "yesterday"
        if 1 < delta_days <= 7:
            return f"{delta_days} days ago", "this_week"
        return local_dt.strftime("%b %d, %Y"), "earlier"
    except (TypeError, ValueError):
        return raw_date[:24], "earlier"


def fetch_latest_gmail_emails(max_results: int = 50) -> list[dict[str, Any]]:
    creds = load_valid_credentials()
    if creds is None:
        raise PermissionError("Gmail account is not connected")

    try:
        service = build("gmail", "v1", credentials=creds, cache_discovery=False)
        result = (
            service.users()
            .messages()
            .list(userId="me", maxResults=max_results)
            .execute()
        )
        messages = result.get("messages", [])

        normalized: list[dict[str, Any]] = []
        for msg in messages:
            msg_id = msg.get("id")
            if not msg_id:
                continue

            details = (
                service.users()
                .messages()
                .get(
                    userId="me",
                    id=msg_id,
                    format="metadata",
                    metadataHeaders=["From", "Subject", "Date"],
                )
                .execute()
            )

            headers_list = details.get("payload", {}).get("headers", [])
            headers = {
                h.get("name", "").lower(): h.get("value", "")
                for h in headers_list
                if isinstance(h, dict)
            }

            sender_name, sender_email = _parse_sender(headers.get("from", ""))
            subject = headers.get("subject", "").strip() or "(No subject)"
            timestamp, date_group = _parse_date(headers.get("date", ""))
            snippet = html.unescape(details.get("snippet", "") or "").strip()

            normalized.append(
                {
                    "id": msg_id,
                    "senderName": sender_name,
                    "senderEmail": sender_email,
                    "avatarColor": _pick_avatar_color(sender_email),
                    "subject": subject,
                    "snippet": snippet or "No message preview available.",
                    "body": [
                        snippet or "No message preview available.",
                        "(Fetched via Gmail read-only metadata preview. Full body & AI classification pending.)",
                    ],
                    "timestamp": timestamp,
                    "dateGroup": date_group,
                    "priority": "normal",
                    "actionStatus": "no_action_needed",
                    "emailType": "important_information",
                    "category": "needs_review",
                    "classificationReason": "Unclassified Gmail message — awaiting AI classification.",
                    "isUncertain": True,
                    "isPriorityInbox": False,
                    "isDone": False,
                }
            )

        return normalized
    except HttpError as exc:
        raise RuntimeError(f"Gmail API error: {exc.resp.status}") from exc
