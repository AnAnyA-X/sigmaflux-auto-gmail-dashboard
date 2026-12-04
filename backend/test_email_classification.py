import unittest
from unittest.mock import patch

import email_classifier


SAMPLE_EMAIL = {
    "id": "gmail-001",
    "senderName": "Elena Vance",
    "senderEmail": "elena@northstarvc.com",
    "avatarColor": "#4F46E5",
    "subject": "Term Sheet Sign-off Today",
    "snippet": "Please confirm Section 4.2 before 5 PM.",
    "body": [
        "Please confirm Section 4.2 before 5 PM.",
        "(Fetched via Gmail read-only metadata preview. Full body & AI classification pending.)",
    ],
    "timestamp": "Today, 10:42 AM",
    "dateGroup": "today",
    "priority": "normal",
    "actionStatus": "no_action_needed",
    "emailType": "important_information",
    "category": "needs_review",
    "classificationReason": "Unclassified Gmail message — awaiting AI classification.",
    "isUncertain": True,
    "isPriorityInbox": False,
    "isDone": False,
}


class EmailClassifierTests(unittest.TestCase):
    def setUp(self):
        email_classifier.clear_classification_cache()

    def test_mapping_and_sender_snippet_input(self):
        captured_inputs = []

        def fake_classify(payload):
            captured_inputs.append(payload)
            return {
                "action_status": "Reply needed",
                "priority": "Urgent",
                "email_type": "Important information",
                "needs_review": False,
                "classification_reason": "Investor requests sign-off today.",
            }

        with patch.object(email_classifier, "classify_email", side_effect=fake_classify):
            result = email_classifier.classify_emails_batch([dict(SAMPLE_EMAIL)])

        self.assertEqual(len(captured_inputs), 1)
        self.assertEqual(
            captured_inputs[0]["sender"], "Elena Vance <elena@northstarvc.com>"
        )
        self.assertEqual(
            captured_inputs[0]["snippet"], "Please confirm Section 4.2 before 5 PM."
        )
        self.assertEqual(captured_inputs[0]["body"], "")

        item = result[0]
        self.assertEqual(item["id"], "gmail-001")
        self.assertEqual(item["senderName"], "Elena Vance")
        self.assertEqual(item["senderEmail"], "elena@northstarvc.com")
        self.assertEqual(item["actionStatus"], "reply_needed")
        self.assertEqual(item["priority"], "urgent")
        self.assertEqual(item["emailType"], "important_information")
        self.assertEqual(item["category"], "important_updates")
        self.assertEqual(item["classificationReason"], "Investor requests sign-off today.")
        self.assertFalse(item["isUncertain"])
        self.assertTrue(item["isPriorityInbox"])

    def test_needs_review_and_routine_category_mapping(self):
        routine_email = {**SAMPLE_EMAIL, "id": "gmail-002"}
        uncertain_email = {**SAMPLE_EMAIL, "id": "gmail-003"}

        responses = [
            {
                "action_status": "No action needed",
                "priority": "Low",
                "email_type": "Routine",
                "needs_review": False,
                "classification_reason": "Automated receipt.",
            },
            {
                "action_status": "Action needed",
                "priority": "Normal",
                "email_type": "Useful / Opportunities",
                "needs_review": True,
                "classification_reason": "Ambiguous follow-up.",
            },
        ]

        with patch.object(email_classifier, "classify_email", side_effect=responses):
            res = email_classifier.classify_emails_batch([routine_email, uncertain_email])

        self.assertEqual(res[0]["category"], "routine_low_priority")
        self.assertFalse(res[0]["isUncertain"])
        self.assertFalse(res[0]["isPriorityInbox"])

        self.assertEqual(res[1]["category"], "needs_review")
        self.assertEqual(res[1]["emailType"], "useful_opportunities")
        self.assertTrue(res[1]["isUncertain"])
        self.assertTrue(res[1]["isPriorityInbox"])

    def test_cache_prevents_duplicate_gemini_calls(self):
        call_count = 0

        def fake_classify(_payload):
            nonlocal call_count
            call_count += 1
            return {
                "action_status": "Awaiting response",
                "priority": "Normal",
                "email_type": "Important information",
                "needs_review": False,
                "classification_reason": "Waiting on reply.",
            }

        with patch.object(email_classifier, "classify_email", side_effect=fake_classify):
            first = email_classifier.classify_emails_batch([dict(SAMPLE_EMAIL)])
            second = email_classifier.classify_emails_batch([dict(SAMPLE_EMAIL)])

        self.assertEqual(call_count, 1)
        self.assertEqual(first[0]["actionStatus"], "awaiting_response")
        self.assertEqual(second[0]["actionStatus"], "awaiting_response")

        # Mutating snippet invalidates fingerprint and triggers re-classification
        changed = {**SAMPLE_EMAIL, "snippet": "Updated snippet content"}
        with patch.object(email_classifier, "classify_email", side_effect=fake_classify):
            email_classifier.classify_emails_batch([changed])
        self.assertEqual(call_count, 2)

    def test_per_email_failure_falls_back_to_needs_review(self):
        with patch.object(
            email_classifier, "classify_email", side_effect=RuntimeError("API down")
        ):
            res = email_classifier.classify_emails_batch([dict(SAMPLE_EMAIL)])

        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]["category"], "needs_review")
        self.assertTrue(res[0]["isUncertain"])
        self.assertFalse(res[0]["isPriorityInbox"])
        self.assertIn("Needs Review", res[0]["classificationReason"])


if __name__ == "__main__":
    unittest.main()
