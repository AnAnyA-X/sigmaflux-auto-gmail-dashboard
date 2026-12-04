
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

TEST_CASES = [
    {
        "name": "Security Alert",
        "email": """
Subject: New sign-in to your account
Sender: Security Team
A new sign-in was detected on your account.
If this was you, no action is required.
If you do not recognise this activity, secure your account.
""",
        "expected": {
            "action_status": "No action needed",
            "priority": "Normal",
            "email_type": "Important information",
        },
    },
    {
        "name": "Internship Invitation",
        "email": """
Subject: Backend Developer Internship
Sender: Recruitment Team
Applications are open for our Backend Developer Internship.
Submit your application by December 13, 2026.
""",
        "expected": {
            "action_status": "Action needed",
            "priority": "Normal",
            "email_type": "Useful / Opportunities",
        },
    },
    {
        "name": "Genuine Urgent Deadline",
        "email": """
Subject: University Fee Payment Deadline
Sender: University Administration
Your semester fee payment is due today.
Please complete the payment before the end of the day
to avoid a late fee.
""",
        "expected": {
            "action_status": "Action needed",
            "priority": "Urgent",
            "email_type": "Important information",
        },
    },
    {
        "name": "Artificial Countdown",
        "email": """
Subject: ACT NOW! Only 10 minutes left!
Sender: Unknown Promotional Sender
You have been specially selected.
Click immediately or you will lose your lucky opportunity.
No specific service, account or genuine deadline is identified.
""",
        "expected": {
            "action_status": "No action needed",
            "priority": "Low",
            "email_type": "Spam / Suspicious",
        },
    },
    {
        "name": "Reply Expected",
        "email": """
Subject: Project Meeting
Sender: Project Teammate
Can you confirm whether you are available
for the project meeting tomorrow?
Please reply with your availability.
""",
        "expected": {
            "action_status": "Reply needed",
            "priority": "Normal",
            "email_type": "Important information",
        },
    },
]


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
    print("\nEXPERIMENT 07: CLASSIFICATION EVALUATION\n")

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        print("Gemini API key: MISSING")
        return

    client = genai.Client(api_key=api_key)

    passed = 0
    failed = 0

    for index, case in enumerate(TEST_CASES, start=1):
        print(f"\nTest {index}: {case['name']}")

        try:
            response = client.models.generate_content(
                model=MODEL,
                contents=case["email"],
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    response_mime_type="application/json",
                    temperature=0.0,
                ),
            )

            if not response.text:
                print("FAIL: Empty response")
                failed += 1
                continue

            result = json.loads(response.text)

            
            if not validate_response(result):
                print("FAIL: Invalid schema")
                print("Actual response:")
                print(json.dumps(result, indent=2))
                failed += 1
                continue
           

            print("Schema: PASS")

            mismatches = []

            for field, expected_value in case["expected"].items():
                actual_value = result[field]

                if actual_value == expected_value:
                    print(f"{field}: PASS")
                else:
                    print(
                        f"{field}: FAIL "
                        f"(Expected: {expected_value}, "
                        f"Got: {actual_value})"
                    )
                    mismatches.append(field)

            if mismatches:
                print("RESULT: FAIL")
                failed += 1
            else:
                print("RESULT: PASS")
                passed += 1

            print(
                "Needs review:",
                result["needs_review"]
            )

            print(
                "Reason:",
                result["classification_reason"]
            )

        except Exception as error:
            print(f"ERROR: {type(error).__name__}")
            failed += 1

    print("\n" + "=" * 40)
    print("EXPERIMENT 07 SUMMARY")
    print("=" * 40)
    print(f"Total tests: {len(TEST_CASES)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")

    if failed == 0:
        print("\nRESULT: PASS")
    else:
        print("\nRESULT: REVIEW REQUIRED")


if __name__ == "__main__":
    run_experiment()
