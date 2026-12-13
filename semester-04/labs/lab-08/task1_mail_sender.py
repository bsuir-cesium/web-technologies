import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import mysql.connector

DB_CONFIG = {
    "host": os.environ["MYSQL_HOST"],
    "port": int(os.environ["MYSQL_PORT"]),
    "user": os.environ["MYSQL_USER"],
    "password": os.environ["MYSQL_PASSWORD"],
    "database": os.environ["MYSQL_DATABASE"],
}

SMTP_CONFIG = {
    "host": os.environ["SMTP_HOST"],
    "port": int(os.environ["SMTP_PORT"]),
    "user": os.environ["SMTP_USER"],
    "password": os.environ["SMTP_PASSWORD"],
    "from_email": os.environ["SMTP_FROM_EMAIL"],
}


def get_emails() -> list[str]:
    conn = mysql.connector.connect(**DB_CONFIG)
    cur = conn.cursor()
    cur.execute("SELECT email FROM subscribers WHERE is_active = 1")
    emails = [row[0] for row in cur.fetchall()]
    cur.close()
    conn.close()
    return emails


def send_email(to_email: str, subject: str, body: str, server):
    msg = MIMEMultipart()
    msg["From"] = SMTP_CONFIG["from_email"]
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain", "utf-8"))
    server.sendmail(SMTP_CONFIG["from_email"], to_email, msg.as_string())


def main():
    emails = get_emails()
    if not emails:
        print("No emails to send.")
        return

    server = smtplib.SMTP(SMTP_CONFIG["host"], SMTP_CONFIG["port"])
    server.starttls()
    server.login(SMTP_CONFIG["user"], SMTP_CONFIG["password"])

    sent = 0
    for email in emails:
        try:
            send_email(email, "Mail subject", "Mail body", server)
            sent += 1
        except Exception as exc:
            print(f"Send error for {email}: {exc}")

    server.quit()
    print(f"Sent: {sent}/{len(emails)}")


if __name__ == "__main__":
    main()
