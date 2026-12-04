
from classification_service import classify_email

email = {
    "subject": "Invitation: Weekend photography workshop",
    "sender": "Creative Arts Club",
    "snippet": "Join our weekend photography workshop to learn portrait photography and editing techniques."
}

preferences = {
    "interests": [
        "Python development",
        "Developer communities",
        "Networking"
    ]
}

print("\n--- BASELINE ---")
baseline = classify_email(email)

for key, value in baseline.items():
    print(f"{key}: {value}")

print("\n--- PERSONALIZED ---")
personalized = classify_email(email, user_preferences=preferences)

for key, value in personalized.items():
    print(f"{key}: {value}")

print("\n--- COMPARISON ---")
print("Action status unchanged:", baseline["action_status"] == personalized["action_status"])
print("Email type:", baseline["email_type"], "->", personalized["email_type"])
print("Priority:", baseline["priority"], "->", personalized["priority"])
