
from unittest.mock import patch

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "running"
    assert response.json()["project"] == "Sigmaflux"


def test_mock_emails_endpoint():
    response = client.get("/api/emails?source=mock")

    assert response.status_code == 200

    data = response.json()

    assert data["source"] == "mock_data"
    assert isinstance(data["emails"], list)
    assert data["total"] == len(data["emails"])


def test_disconnected_gmail_fallback():
    with patch("main.get_auth_status", return_value={"connected": False}):
        response = client.get("/api/emails")

    assert response.status_code == 200

    data = response.json()

    assert data["source"] == "mock_data"
    assert data["total"] == len(data["emails"])

def test_gmail_api_error_handling():
    with patch("main.get_auth_status", return_value={"connected": True}), \
         patch("main.fetch_latest_gmail_emails", side_effect=RuntimeError("Gmail service unavailable")):

        response = client.get("/api/emails")

    assert response.status_code == 502
    assert response.json()["detail"] == "Gmail service unavailable"

if __name__ == "__main__":
    test_health_endpoint()
    print("PASS: Health endpoint")

    test_mock_emails_endpoint()
    print("PASS: Mock emails endpoint")

    test_disconnected_gmail_fallback()
    print("PASS: Disconnected Gmail fallback")
    
    test_gmail_api_error_handling()
    print("PASS: Gmail API error handling")

    print("\nAPI RELIABILITY TESTS PASSED")
