
import json
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from classification_prompt import SYSTEM_PROMPT


load_dotenv()

MODEL = "gemini-3.5-flash-lite"

REQUIRED_KEYS = {
    "action_status",
    "priority",
    "email_type",
    "needs_review",
    "classification_reason",
}

ALLOWED_VALUES = {
    "action_status": {
        "Reply needed",
        "Action needed",
        "Awaiting response",
        "No action needed",
    },
    "priority": {"Urgent", "Normal", "Low"},
    "email_type": {
        "Important information",
        "Useful / Opportunities",
        "Promotions",
        "Routine",
        "Spam / Suspicious",
    },
}

_client = None


def get_gemini_client():
    global _client

    if _client is None:
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise RuntimeError("GEMINI_API_KEY is missing")

        _client = genai.Client(api_key=api_key)

    return _client


def validate_classification(data):
    if not isinstance(data, dict):
        return False

    if set(data.keys()) != REQUIRED_KEYS:
        return False

    for field, allowed in ALLOWED_VALUES.items():
        if data[field] not in allowed:
            return False

    if not isinstance(data["needs_review"], bool):
        return False

    if not isinstance(data["classification_reason"], str):
        return False

    if not data["classification_reason"].strip():
        return False

    return True


def classify_email(email):
    subject = email.get("subject", "")
    sender = email.get("sender", email.get("from", ""))
    snippet = email.get("snippet", "")
    body = email.get("body", "")

    if isinstance(body, list):
        body = "\n".join(str(part) for part in body)

    email_content = f"""
Subject: {subject}
Sender: {sender}
Email content: {body or snippet}
"""

    if not subject and not body and not snippet:
        raise ValueError("Email has no usable content")

    client = get_gemini_client()

    response = client.models.generate_content(
        model=MODEL,
        contents=email_content,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            response_mime_type="application/json",
            temperature=0.0,
        ),
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response")

    try:
        result = json.loads(response.text)
    except json.JSONDecodeError as error:
        raise ValueError("Gemini returned invalid JSON") from error

    if not validate_classification(result):
        raise ValueError("Gemini returned an invalid classification schema")

    return result
