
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



def _classify_email_once(email, user_preferences=None):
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

    # Add personalization instructions only when preferences exist.
    if user_preferences:
        personalization_context = f"""
USER PREFERENCES:
{json.dumps(user_preferences, ensure_ascii=False)}

PERSONALIZATION RULES:
- Use the user's interests to assess personal relevance.
- Personal relevance may influence email_type and priority.
- Determine action_status ONLY from what the email actually asks or expects.
- Never change action_status merely because an email matches an interest.
- Do not treat keyword matches alone as proof of importance.
- Do not let user preferences override evidence of spam or suspicious content.
"""
        email_content += "\n" + personalization_context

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



def classify_email(email, user_preferences=None):
    if not user_preferences:
        return _classify_email_once(email)

    baseline = _classify_email_once(email)
    personalized = _classify_email_once(email, user_preferences)

    original_personalized_status = personalized["action_status"]

    personalized["action_status"] = baseline["action_status"]

    if original_personalized_status != baseline["action_status"]:
        personalized["classification_reason"] = (
            f"{personalized['classification_reason']} "
            f"Final action status follows the email's actual request, "
            f"not the user's personal interests."
        )

    return personalized