import os
import base64

from google_auth_oauthlib.flow import InstalledAppFlow
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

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

    return service


def get_latest_email(service):

    results = service.users().messages().list(
        userId="me",
        maxResults=1
    ).execute()

    messages = results.get("messages", [])

    if not messages:
        print("No emails found.")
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

        if header["name"].lower() == "from":
            sender = header["value"]

        elif header["name"].lower() == "subject":
            subject = header["value"]

    body = ""

    if "parts" in payload:

        for part in payload["parts"]:

            if part["mimeType"] == "text/plain":

                data = part["body"].get("data")

                if data:
                    body = base64.urlsafe_b64decode(
                        data
                    ).decode("utf-8")

                    break

    else:

        data = payload["body"].get("data")

        if data:
            body = base64.urlsafe_b64decode(
                data
            ).decode("utf-8")

    return sender, subject, body


def summarize_email(sender, subject, body):

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        print("Gemini API key not found.")
        print("Please set GEMINI_API_KEY in your terminal.")
        return

    client = genai.Client(api_key=api_key)

    prompt = f"""
You are an email assistant.

Summarize the following email in 3-5 simple bullet points.

Sender:
{sender}

Subject:
{subject}

Email:
{body}
"""

    response = client.models.generate_content(
        model="gemini-3.7-flash",
        contents=prompt
    )

    print("\n🤖 AI Summary")
    print("=" * 60)
    print(response.text)


if __name__ == "__main__":

    print("Gmail AI Agent is starting... 🚀")

    service = authenticate_gmail()

    print("Gmail API is connected successfully! 🚀")

    email = get_latest_email(service)

    if email:

        sender, subject, body = extract_email_content(email)

        print("\n📧 Latest Email")
        print("=" * 60)
        print("From:", sender)
        print("Subject:", subject)

        summarize_email(
            sender,
            subject,
            body
        )