
import json
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from gmail_service import fetch_latest_gmail_emails
from classification_prompt import SYSTEM_PROMPT


# Load environment variables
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


def validate_response(data):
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


def run_experiment():
    print("\nEXPERIMENT 05: REAL GMAIL CLASSIFICATION\n")

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("Gemini API key: MISSING")
        return

    client = genai.Client(api_key=api_key)

    try:
        emails = fetch_latest_gmail_emails(max_results=1)

        if not emails:
            print("Email fetch: FAIL - No emails returned")
            return

        email = emails[0]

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
            print("Email fetch: FAIL - No usable email content")
            return

        print("Email fetch: PASS")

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
            print("Gemini response: FAIL - Empty response")
            return

        print("Gemini response: RECEIVED")

        result = json.loads(response.text)
        print("JSON parsing: PASS")

        if not validate_response(result):
            print("Schema validation: FAIL")
            print("RESULT: FAIL")
            return

        print("Schema validation: PASS")
        print("\nClassification:")

        for key, value in result.items():
            print(f"{key}: {value}")

        print("\nRESULT: PASS")

    except json.JSONDecodeError:
        print("JSON parsing: FAIL")
        print("RESULT: FAIL")

    except Exception as error:
        print(f"Experiment error: {type(error).__name__}")
        print("RESULT: FAIL")


if __name__ == "__main__":
    run_experiment()
