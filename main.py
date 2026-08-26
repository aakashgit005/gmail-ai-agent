import os
import time
import base64

from google_auth_oauthlib.flow import InstalledAppFlow
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

from database import create_database, save_email

from google import genai


SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]


def authenticate_gmail():

    credentials = None

    if os.path.exists("token.json"):

        credentials = Credentials.from_authorized_user_file(
            "token.json",
            SCOPES
        )

    if not credentials or not credentials.valid:

        if credentials and credentials.expired and credentials.refresh_token:

            credentials.refresh(Request())

        else:

            flow = InstalledAppFlow.from_client_secrets_file(
                "credentials.json",
                SCOPES
            )

            credentials = flow.run_local_server(port=0)

        with open("token.json", "w") as token:

            token.write(credentials.to_json())

    service = build(
        "gmail",
        "v1",
        credentials=credentials
    )

    print("Gmail authentication successful! ✅")
    print("Gmail API is connected successfully! 🚀")

    return service


def get_latest_email(service):

    results = service.users().messages().list(
        userId="me",
        maxResults=1
    ).execute()

    messages = results.get("messages", [])

    if not messages:

        return None

    message_id = messages[0]["id"]

    email = service.users().messages().get(
        userId="me",
        id=message_id,
        format="full"
    ).execute()

    return email


def extract_email_content(email):

    payload = email["payload"]

    headers = payload.get("headers", [])

    sender = ""
    subject = ""

    for header in headers:

        name = header["name"].lower()

        if name == "from":

            sender = header["value"]

        elif name == "subject":

            subject = header["value"]

    def find_text_part(part):

        mime_type = part.get("mimeType", "")

        body_data = part.get("body", {}).get("data")

        if mime_type == "text/plain" and body_data:

            try:

                return base64.urlsafe_b64decode(
                    body_data
                ).decode("utf-8")

            except Exception:

                return ""

        for child in part.get("parts", []):

            result = find_text_part(child)

            if result:

                return result

        return ""

    body = find_text_part(payload)

    return sender, subject, body


def summarize_email(sender, subject, body, gmail_id):

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:

        print("Gemini API key not found.")

        return

    client = genai.Client(api_key=api_key)

    prompt = f"""
You are an intelligent Gmail AI assistant.

Analyze the following email.

Sender:
{sender}

Subject:
{subject}

Email body:
{body}

Your response MUST follow this exact format:

CATEGORY: [choose ONE: JOB / INTERNSHIP, IMPORTANT, PROMOTIONAL, PERSONAL, GENERAL]

PRIORITY: [choose ONE: HIGH, MEDIUM, LOW]

SUMMARY:
• [first important point]
• [second important point]
• [third important point]

ACTION REQUIRED:
[Write what the user needs to do, or write "None"]
"""

    for attempt in range(3):

        try:

            print(
                f"\n🤖 Sending email to Gemini... "
                f"Attempt {attempt + 1}/3"
            )

            response = client.models.generate_content(
                model="gemini-3.7-flash",
                contents=prompt
            )

            result = response.text

            print("\n🤖 AI Email Analysis")
            print("=" * 60)

            print(result)

            category = "GENERAL"

            priority = "MEDIUM"

            summary = result

            action_required = "None"

            lines = result.splitlines()

            current_section = ""

            summary_lines = []

            for line in lines:

                line = line.strip()

                if line.startswith("CATEGORY:"):

                    category = line.replace(
                        "CATEGORY:",
                        ""
                    ).strip()

                elif line.startswith("PRIORITY:"):

                    priority = line.replace(
                        "PRIORITY:",
                        ""
                    ).strip()

                elif line.startswith("SUMMARY:"):

                    current_section = "summary"

                elif line.startswith("ACTION REQUIRED:"):

                    current_section = "action"

                elif current_section == "summary" and line:

                    summary_lines.append(line)

                elif current_section == "action" and line:

                    action_required = line

            if summary_lines:

                summary = "\n".join(summary_lines)

            save_email(
                gmail_id,
                sender,
                subject,
                body,
                category,
                priority,
                summary,
                action_required
            )

            print("\n💾 Email saved to SQLite database! ✅")

            return

        except Exception as e:

            print("\n⚠️ Gemini temporarily unavailable.")

            if attempt < 2:

                print(
                    "⏳ Waiting 10 seconds before retrying..."
                )

                time.sleep(10)

            else:

                print(
                    "❌ Gemini failed after 3 attempts."
                )

                print("Error:", e)


def get_latest_email_id(service):

    results = service.users().messages().list(
        userId="me",
        maxResults=1
    ).execute()

    messages = results.get("messages", [])

    if messages:

        return messages[0]["id"]

    return None


if __name__ == "__main__":

    create_database()

    print("Gmail AI Agent is starting... 🚀")

    service = authenticate_gmail()

    last_email_id = get_latest_email_id(service)

    print("\n👀 Monitoring Gmail for new emails...")

    print("Press Ctrl + C to stop the agent.\n")

    while True:

        try:

            email = get_latest_email(service)

            if email:

                email_id = email["id"]

                if email_id != last_email_id:

                    print("\n📧 NEW EMAIL DETECTED!")

                    print("=" * 60)

                    sender, subject, body = extract_email_content(
                        email
                    )

                    print(f"From: {sender}")

                    print(f"Subject: {subject}")

                    summarize_email(
                        sender,
                        subject,
                        body,
                        email["id"]
                    )

                    last_email_id = email_id

                else:

                    print(
                        "⏳ Waiting for new emails..."
                    )

            time.sleep(10)

        except KeyboardInterrupt:

            print(
                "\n🛑 Gmail AI Agent stopped."
            )

            break

        except Exception as e:

            print("\n⚠️ Error:", e)

            print(
                "Retrying in 30 seconds..."
            )

            time.sleep(30)