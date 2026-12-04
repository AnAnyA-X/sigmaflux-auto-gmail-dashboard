
from classification_service import classify_email


test_email = {
    "subject": "Backend Developer Internship",
    "sender": "Recruitment Team",
    "snippet": "Applications are open. Submit your application by December 13, 2026.",
    "body": "",
}


if __name__ == "__main__":
    print("\nTESTING CLASSIFICATION SERVICE\n")

    try:
        result = classify_email(test_email)

        print("Classification: PASS")

        for key, value in result.items():
            print(f"{key}: {value}")

    except Exception as error:
        print(f"Classification: FAIL - {type(error).__name__}")
        print(str(error))
