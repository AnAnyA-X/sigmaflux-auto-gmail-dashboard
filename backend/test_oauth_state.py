import json
import os
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import gmail_service


class OAuthStateValidationTests(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.state_file = Path(self.tmp_dir.name) / "oauth_states.json"
        self.token_file = Path(self.tmp_dir.name) / "token.json"
        self.env_patch = patch.dict(
            os.environ,
            {
                "GOOGLE_OAUTH_STATE_FILE": str(self.state_file),
                "GOOGLE_TOKEN_FILE": str(self.token_file),
            },
        )
        self.env_patch.start()

    def tearDown(self):
        self.env_patch.stop()
        self.tmp_dir.cleanup()

    def test_successful_state_matching_and_pkce_preserved(self):
        _, state = gmail_service.create_oauth_authorization_url()
        self.assertTrue(self.state_file.exists())

        stored = json.loads(self.state_file.read_text(encoding="utf-8"))
        self.assertIn(state, stored)
        expected_verifier = stored[state]["code_verifier"]
        self.assertTrue(expected_verifier)

        mock_creds = MagicMock()
        mock_creds.to_json.return_value = '{"token": "mock"}'
        mock_flow = MagicMock()
        mock_flow.credentials = mock_creds

        with patch.object(
            gmail_service.Flow, "from_client_secrets_file", return_value=mock_flow
        ):
            gmail_service.exchange_code_for_token(code="auth-code-123", state=state)

        self.assertEqual(mock_flow.code_verifier, expected_verifier)
        mock_flow.fetch_token.assert_called_once_with(code="auth-code-123")
        self.assertTrue(self.token_file.exists())

        # Single-use: state must be deleted after consumption
        remaining = json.loads(self.state_file.read_text(encoding="utf-8"))
        self.assertNotIn(state, remaining)

    def test_mismatched_state_rejected(self):
        gmail_service.create_oauth_authorization_url()

        with self.assertRaisesRegex(ValueError, "Invalid or expired OAuth state"):
            gmail_service.exchange_code_for_token(
                code="auth-code-123", state="wrong-state-value"
            )

    def test_expired_state_rejected(self):
        _, state = gmail_service.create_oauth_authorization_url()

        stored = json.loads(self.state_file.read_text(encoding="utf-8"))
        stored[state]["created_at"] = time.time() - (
            gmail_service.STATE_TTL_SECONDS + 60
        )
        self.state_file.write_text(json.dumps(stored), encoding="utf-8")

        with self.assertRaisesRegex(ValueError, "Invalid or expired OAuth state"):
            gmail_service.exchange_code_for_token(code="auth-code-123", state=state)

        remaining = json.loads(self.state_file.read_text(encoding="utf-8"))
        self.assertNotIn(state, remaining)

    def test_missing_pkce_verifier_rejected(self):
        _, state = gmail_service.create_oauth_authorization_url()

        stored = json.loads(self.state_file.read_text(encoding="utf-8"))
        stored[state]["code_verifier"] = None
        self.state_file.write_text(json.dumps(stored), encoding="utf-8")

        with self.assertRaisesRegex(ValueError, "Missing PKCE verifier"):
            gmail_service.exchange_code_for_token(code="auth-code-123", state=state)


if __name__ == "__main__":
    unittest.main()
