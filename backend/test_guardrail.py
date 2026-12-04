from unittest.mock import patch
from classification_service import classify_email

baseline = {
    "action_status": "Action needed",
    "priority": "Normal",
    "email_type": "Useful / Opportunities",
    "needs_review": False,
    "classification_reason": "The email requires registration."
}

personalized = {
    "action_status": "No action needed",
    "priority": "Low",
    "email_type": "Promotions",
    "needs_review": False,
    "classification_reason": "The workshop is unrelated to user interests."
}

with patch(
    "classification_service._classify_email_once",
    side_effect=[baseline.copy(), personalized.copy()]
):
    result = classify_email(
        {"subject": "Photography workshop"},
        user_preferences={"interests": ["Python"]}
    )

print("Final action status:", result["action_status"])
print("Final priority:", result["priority"])
print("Final email type:", result["email_type"])
print("Final reason:", result["classification_reason"])

assert result["action_status"] == "Action needed"
assert result["priority"] == "Low"
assert result["email_type"] == "Promotions"

print("\nGUARDRAIL TEST PASSED")