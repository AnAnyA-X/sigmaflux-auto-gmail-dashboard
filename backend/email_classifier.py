from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import logging
import threading
from typing import Any

from classification_service import classify_email, get_gemini_client

logger = logging.getLogger("sigmaflux.classifier")

ACTION_STATUS_MAP: dict[str, str] = {
    "Reply needed": "reply_needed",
    "Action needed": "action_needed",
    "Awaiting response": "awaiting_response",
    "No action needed": "no_action_needed",
}

PRIORITY_MAP: dict[str, str] = {
    "Urgent": "urgent",
    "Normal": "normal",
    "Low": "low",
}

EMAIL_TYPE_MAP: dict[str, str] = {
    "Important information": "important_information",
    "Useful / Opportunities": "useful_opportunities",
    "Promotions": "promotions",
    "Routine": "routine",
    "Spam / Suspicious": "spam_suspicious",
}

CATEGORY_FROM_TYPE_MAP: dict[str, str] = {
    "important_information": "important_updates",
    "useful_opportunities": "useful_opportunities",
    "promotions": "promotions",
    "routine": "routine_low_priority",
    "spam_suspicious": "spam_suspicious",
}

_cache_lock = threading.Lock()
_classification_cache: dict[str, dict[str, Any]] = {}


def clear_classification_cache() -> None:
    with _cache_lock:
        _classification_cache.clear()


def _content_fingerprint(email: dict[str, Any]) -> str:
    payload = {
        "senderName": email.get("senderName", ""),
        "senderEmail": email.get("senderEmail", ""),
        "subject": email.get("subject", ""),
        "snippet": email.get("snippet", ""),
    }
    encoded = json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _map_classification(result: dict[str, Any]) -> dict[str, Any]:
    action_status = ACTION_STATUS_MAP[result["action_status"]]
    priority = PRIORITY_MAP[result["priority"]]
    email_type = EMAIL_TYPE_MAP[result["email_type"]]
    is_uncertain = bool(result["needs_review"])
    category = "needs_review" if is_uncertain else CATEGORY_FROM_TYPE_MAP[email_type]
    is_priority_inbox = email_type != "spam_suspicious" and (
        priority == "urgent" or action_status in ("reply_needed", "action_needed")
    )

    return {
        "priority": priority,
        "actionStatus": action_status,
        "emailType": email_type,
        "category": category,
        "classificationReason": result["classification_reason"].strip(),
        "isUncertain": is_uncertain,
        "isPriorityInbox": is_priority_inbox,
    }


def _fallback_classification() -> dict[str, Any]:
    return {
        "priority": "normal",
        "actionStatus": "no_action_needed",
        "emailType": "important_information",
        "category": "needs_review",
        "classificationReason": "Classification unavailable — kept in Needs Review.",
        "isUncertain": True,
        "isPriorityInbox": False,
    }


def classify_and_merge_email(email: dict[str, Any]) -> dict[str, Any]:
    msg_id = str(email.get("id", ""))
    fingerprint = _content_fingerprint(email)

    with _cache_lock:
        cached = _classification_cache.get(msg_id)
        if cached is not None and cached["fingerprint"] == fingerprint:
            return {**email, **cached["fields"]}

    sender_name = email.get("senderName", "")
    sender_email = email.get("senderEmail", "")
    if sender_name and sender_email:
        sender_str = f"{sender_name} <{sender_email}>"
    else:
        sender_str = sender_name or sender_email or ""

    classification_input = {
        "subject": email.get("subject", ""),
        "sender": sender_str,
        "snippet": email.get("snippet", ""),
        "body": "",
    }

    try:
        raw_result = classify_email(classification_input)
        mapped_fields = _map_classification(raw_result)
        with _cache_lock:
            _classification_cache[msg_id] = {
                "fingerprint": fingerprint,
                "fields": mapped_fields,
            }
        return {**email, **mapped_fields}
    except Exception as exc:
        logger.warning(
            "Email classification failed for id=%s error_type=%s",
            msg_id,
            type(exc).__name__,
        )
        return {**email, **_fallback_classification()}


def classify_emails_batch(emails: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if not emails:
        return []
    try:
        get_gemini_client()
    except Exception:
        pass
    with ThreadPoolExecutor(max_workers=8) as executor:
        return list(executor.map(classify_and_merge_email, emails))
