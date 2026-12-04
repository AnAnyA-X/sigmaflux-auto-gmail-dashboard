
import json
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from gmail_service import fetch_latest_gmail_emails
from classification_prompt import SYSTEM_PROMPT


load_dotenv()

MODEL = "gemini-3.5-flash-lite"
BATCH_SIZE = 10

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
    print("\nEXPERIMENT 06: BATCH EMAIL CLASSIFICATION\n")

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        print("Gemini API key: MISSING")
        return

    client = genai.Client(api_key=api_key)

    try:
        emails = fetch_latest_gmail_emails(
            max_results=BATCH_SIZE
        )

        if not emails:
            print("Email fetch: FAIL")
            return

        print(f"Email fetch: PASS ({len(emails)} emails)\n")

        passed = 0
        failed = 0

        for index, email in enumerate(emails, start=1):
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

            print(f"Email {index}/{len(emails)}")

            if not subject and not body and not snippet:
                print("Classification: FAIL - No usable content\n")
                failed += 1
                continue

            try:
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
                    print("Classification: FAIL - Empty response\n")
                    failed += 1
                    continue

                result = json.loads(response.text)

                if not validate_response(result):
                    print("Classification: FAIL - Invalid schema\n")
                    failed += 1
                    continue

                print(
                    f"Action: {result['action_status']} | "
                    f"Priority: {result['priority']} | "
                    f"Type: {result['email_type']} | "
                    f"Review: {result['needs_review']}"
                )

                print(
                    f"Reason: {result['classification_reason']}"
                )

                print("Classification: PASS\n")
                passed += 1

            except Exception as error:
                print(
                    f"Classification: FAIL - "
                    f"{type(error).__name__}\n"
                )
                failed += 1

        print("=" * 40)
        print("BATCH EXPERIMENT SUMMARY")
        print("=" * 40)
        print(f"Total emails: {len(emails)}")
        print(f"Passed: {passed}")
        print(f"Failed: {failed}")

        if failed == 0:
            print("\nRESULT: PASS")
        else:
            print("\nRESULT: PARTIAL PASS")

    except Exception as error:
        print(f"Experiment error: {type(error).__name__}")
        print("RESULT: FAIL")


if __name__ == "__main__":
    run_experiment()

