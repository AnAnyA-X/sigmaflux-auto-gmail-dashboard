# AI-Powered Gmail Dashboard 

An AI-powered dashboard that helps users manage their Gmail inbox in a smarter way.

Instead of manually checking every email, the dashboard helps users understand which emails are important, which need action and which can wait.

The main idea is to make inbox management easier, faster and more organised.

## Why I Built This

A Gmail inbox can contain everything at once: important updates, deadlines, opportunities, promotions and regular notifications.

Finding the emails that actually need attention can take time.

I wanted to build something that does more than just display emails. It should help users understand their inbox and decide what needs attention first.

## What It Does

- Connects with Gmail using Google OAuth.
- Fetches emails through the Gmail API.
- Uses Google Gemini for email classification.
- Identifies email priority and required actions.
- Organises emails into six categories.
- Flags emails that need manual review.
- Shows an overview of emails that need attention.
- Provides an interface to view emails and prepare replies.
- Allows users to mark emails as done within the dashboard.

## Email Classification

Emails are organised using four separate dimensions.

| Classification | Options |
|---|---|
| Action Status | Reply Needed, Action Needed, No Action Needed, Awaiting Response |
| Priority | Urgent, Normal, Low |
| Email Type | Important Information, Useful / Opportunities, Promotions, Routine, Spam / Suspicious |
| Review Status | Needs Review |

### Dashboard Categories

1. Important Updates
2. Useful / Opportunities
3. Needs Review
4. Promotions
5. Routine / Low Priority
6. Spam / Suspicious

Priority and action status are handled separately from categories.

## Screenshots

Screenshots of the dashboard and its main features will be added here.

### 1. Main Dashboard
<img width="900" height="1018" alt="image" src="https://github.com/user-attachments/assets/7db3dfaa-baa5-448d-b781-825c5d7fe27f" />

<img width="941" height="1110" alt="image" src="https://github.com/user-attachments/assets/67d7826f-798b-458b-8e0d-422684009a16" />
<!-- Add main dashboard screenshot here -->

![Main Dashboard]

### 2. Attention Summary

<!-- Add attention summary screenshot here -->

![Attention Summary]<img width="875" height="437" alt="image" src="https://github.com/user-attachments/assets/59097107-efad-40aa-8427-c2a5004920ed" />


### 3. Category Sections

<!-- Add category sections screenshot here -->

![Email Categories]<img width="902" height="975" alt="image" src="https://github.com/user-attachments/assets/48833dbd-faf3-476a-b4ca-65b63daf579b" />
<img width="880" height="687" alt="image" src="https://github.com/user-attachments/assets/62db8083-74d3-4507-9139-70782449e2bf" />



### 4. Email Details

<!-- Add email details screenshot here -->

![Email Details]<img width="871" height="557" alt="image" src="https://github.com/user-attachments/assets/183c137c-4749-4a04-8a04-b58bdaefb639" />


### 5. Reply Composer

<!-- Add reply composer screenshot here -->

![Reply Composer]<img width="785" height="492" alt="image" src="https://github.com/user-attachments/assets/b09b7094-390b-4a27-b65d-08777c63b621" />


## Tech Stack

- **Frontend:** React, TypeScript, Vite
- **Backend:** Python, FastAPI
- **AI:** Google Gemini API
- **Email Integration:** Gmail API, Google OAuth
- **Testing:** Pytest

## How It Works

```text
Gmail Inbox
     |
     v
Gmail API
     |
     v
FastAPI Backend
     |
     v
Gemini Classification
     |
     v
Priority + Action + Category
     |
     v
React Dashboard
```

## Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/AnAnyA-X/sigmaflux-auto-gmail-dashboard.git

cd sigmaflux-auto-gmail-dashboard
```

### 2. Install frontend dependencies

```bash
npm install
npm run dev
```

### 3. Set up the backend

```bash
python -m venv backend/venv
```

On Windows:

```powershell
backend\venv\Scripts\activate
```

Install the backend dependencies using the project's requirements file.

Configure the required Gmail OAuth credentials and Gemini API key in the backend.

### 4. Start the backend

From the project root:

```powershell
.\backend\venv\Scripts\python.exe -m uvicorn main:app --app-dir backend --reload
```

Backend:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

## Important Notes

- Gmail access is designed around read-only permissions.
- Email replies are prepared through a controlled composer.
- Marking an email as done changes its dashboard status, not its Gmail status.
- Emails are not automatically deleted or sent.
- API keys and OAuth credentials should never be committed to GitHub.

## Future Improvements

- Better personalised email classification.
- Improved handling of email threads.
- More classification testing and evaluation.
- Further frontend and backend integration.
- Deployment and a public demo.

## About

**Developed by Ananya Kulal**

Computer Engineering Student

[GitHub Repository](https://github.com/AnAnyA-X/sigmaflux-auto-gmail-dashboard)
