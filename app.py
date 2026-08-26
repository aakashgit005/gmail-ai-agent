from flask import Flask, render_template, request
from database import get_all_emails

app = Flask(__name__)


@app.route("/")
def dashboard():

    category = request.args.get("category")
    priority = request.args.get("priority")

    emails = get_all_emails()

    if category:
        emails = [
            email for email in emails
            if email[5] == category
        ]

    if priority:
        emails = [
            email for email in emails
            if email[6] == priority
        ]

    return render_template(
        "dashboard.html",
        emails=emails
    )


@app.route("/email/<gmail_id>")
def email_detail(gmail_id):

    emails = get_all_emails()

    for email in emails:

        if email[1] == gmail_id:

            return render_template(
                "email.html",
                email=email
            )

    return "Email not found", 404


if __name__ == "__main__":

    print("🌐 Gmail AI Web Dashboard starting...")

    app.run(
        debug=True
    )