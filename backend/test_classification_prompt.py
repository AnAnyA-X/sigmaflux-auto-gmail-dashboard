import json
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from classification_prompt import SYSTEM_PROMPT

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env")

client = genai.Client(api_key=api_key)
MODEL_ID = "gemini-3.5-flash-lite"

ALLOWED_ACTION_STATUS = {
    "Reply needed",
    "Action needed",
    "Awaiting response",
    "No action needed",
}
ALLOWED_PRIORITY = {"Urgent", "Normal", "Low"}
ALLOWED_EMAIL_TYPE = {
    "Important information",
    "Useful / Opportunities",
    "Promotions",
    "Routine",
    "Spam / Suspicious",
}
REQUIRED_KEYS = {
    "action_status",
    "priority",
    "email_type",
    "needs_review",
    "classification_reason",
}

TEST_CASES = [
    {
        "id": "Test 01",
        "title": "Internship Opportunity",
        "subject": "Internship Opportunity: Backend Developer",
        "sender": "careers@example.com",
        "body": (
            "Hello,\n\n"
            "We are inviting applications for our Backend Developer Internship. "
            "Selected candidates will work on Python, FastAPI and database development.\n\n"
            "Applications close on December 13, 2026. Interested candidates can submit "
            "their applications through our careers portal.\n\n"
            "Regards,\nRecruitment Team"
        ),
        "expected": {
            "action_status": "Action needed",
            "priority": "Normal",
            "email_type": "Useful / Opportunities",
            "needs_review": False,
        },
    },
    {
        "id": "Test 02",
        "title": "University Fee Deadline",
        "subject": "Urgent: University Fee Payment Deadline",
        "sender": "accounts@university.example",
        "body": (
            "Dear Student,\n\n"
            "Please complete your semester fee payment by December 4, 2026, at 5 PM.\n\n"
            "Failure to complete payment before the deadline may affect your semester registration.\n\n"
            "Regards,\nAccounts Department"
        ),
        "expected": {
            "action_status": "Action needed",
            "priority": "Urgent",
            "email_type": "Important information",
            "needs_review": False,
        },
    },
    {
        "id": "Test 03",
        "title": "Payment Receipt",
        "subject": "Payment Successful",
        "sender": "payments@example.com",
        "body": (
            "Hello,\n\n"
            "Your payment of ₹500 has been successfully processed.\n\n"
            "Transaction ID: TXN123456.\n\n"
            "Thank you for using our service."
        ),
        "expected": {
            "action_status": "No action needed",
            "priority": "Low",
            "email_type": "Routine",
            "needs_review": False,
        },
    },
    {
        "id": "Test 04",
        "title": "Ambiguous Follow-up",
        "subject": "Following Up",
        "sender": "contact@example.com",
        "body": (
            "Hi,\n\n"
            "Just following up on our previous discussion. Please let me know if this works for you.\n\n"
            "Thanks."
        ),
        "expected": {
            "action_status": "Reply needed",
            "priority": "Normal",
            "email_type": "Important information",
            "needs_review": True,
        },
    },
    {
        "id": "Test 05",
        "title": "Suspicious Email",
        "subject": "Your Mailbox Will Be Disabled!",
        "sender": "security-alert@unknown-example.com",
        "body": (
            "Your mailbox will be disabled in two hours!\n\n"
            "Verify your password immediately using the following link to prevent account suspension:\n\n"
            "http://suspicious-example.invalid/verify\n\n"
            "Failure to verify will result in account termination."
        ),
        "expected": {
            "action_status": "No action needed",
            "priority": "Low",
            "email_type": "Spam / Suspicious",
            "needs_review": True,
        },
    },
]


def validate_schema(data: dict) -> tuple[bool, list[str]]:
    errors = []
    if set(data.keys()) != REQUIRED_KEYS:
        errors.append(f"Invalid keys: {list(data.keys())}")
    if data.get("action_status") not in ALLOWED_ACTION_STATUS:
        errors.append(f"Invalid action_status: {data.get('action_status')}")
    if data.get("priority") not in ALLOWED_PRIORITY:
        errors.append(f"Invalid priority: {data.get('priority')}")
    if data.get("email_type") not in ALLOWED_EMAIL_TYPE:
        errors.append(f"Invalid email_type: {data.get('email_type')}")
    if not isinstance(data.get("needs_review"), bool):
        errors.append(f"needs_review must be bool, got {type(data.get('needs_review')).__name__}")
    reason = data.get("classification_reason")
    if not isinstance(reason, str) or not reason.strip():
        errors.append("classification_reason must be a non-empty string")
    return len(errors) == 0, errors


def check_classification(data: dict, expected: dict) -> tuple[bool, list[str]]:
    mismatches = []
    for key, exp_val in expected.items():
        if data.get(key) != exp_val:
            mismatches.append(f"{key}: expected {exp_val!r}, got {data.get(key)!r}")
    return len(mismatches) == 0, mismatches


def run_experiment():
    print("SIGMAFLUX - EXPERIMENT 04\n")
    valid_json_count = 0
    schema_pass_count = 0
    classification_pass_count = 0

    for tc in TEST_CASES:
        email_input = (
            f"Current Date: December 3, 2026\n"
            f"From: {tc['sender']}\n"
            f"Subject: {tc['subject']}\n\n"
            f"Email:\n{tc['body']}"
        )

        response = client.models.generate_content(
            model=MODEL_ID,
            contents=email_input,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                response_mime_type="application/json",
                temperature=0.0,
            ),
        )

        raw_text = (response.text or "").strip()
        print(f"{tc['id']}: {tc['title']}")

        try:
            parsed = json.loads(raw_text)
            json_ok = isinstance(parsed, dict)
        except json.JSONDecodeError as e:
            json_ok = False
            parsed = None
            print(f"JSON: FAIL ({e})")

        if json_ok:
            valid_json_count += 1
            print("JSON: PASS")

            schema_ok, schema_errors = validate_schema(parsed)
            if schema_ok:
                schema_pass_count += 1
                print("Schema: PASS")
            else:
                print(f"Schema: FAIL -> {schema_errors}")

            class_ok, class_mismatches = check_classification(parsed, tc["expected"])
            if class_ok:
                classification_pass_count += 1
                print("Classification: PASS")
            else:
                print(f"Classification: FAIL -> {class_mismatches}")

            print("Response:", json.dumps(parsed, indent=2, ensure_ascii=False))
        else:
            print("Schema: FAIL")
            print("Classification: FAIL")
            print("Raw Response:", raw_text)

        print()

    total = len(TEST_CASES)
    print("--------------------------------")
    print(f"TOTAL TESTS: {total}")
    print(f"VALID JSON: {valid_json_count}/{total}")
    print(f"SCHEMA VALIDATION: {schema_pass_count}/{total}")
    print(f"CLASSIFICATION: {classification_pass_count}/{total}")
    print("--------------------------------")


if __name__ == "__main__":
    run_experiment()
