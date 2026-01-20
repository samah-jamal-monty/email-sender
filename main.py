import os

from fastapi import FastAPI
from loguru import logger
from pydantic import BaseModel

app = FastAPI()
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = os.getenv("SMTP_PORT", 587)
USERNAME = os.getenv("SMTP_USERNAME", "<EMAIL>")
PASSWORD = os.getenv("SMTP_PASSWORD", "<PASSWORD>")


class EmailRequest(BaseModel):
    email_from: str
    email_to: str
    subject: str
    body: str


def send_email(email_from: str, subject: str, html_content: str, recipients: str):
    import smtplib
    from email.utils import formatdate
    from email.mime.multipart import MIMEMultipart

    try:
        # Create message
        msg = MIMEMultipart('mixed')  # Use 'mixed' for attachments
        msg['Subject'] = subject
        msg['From'] = email_from
        msg['To'] = recipients
        msg['Date'] = formatdate(localtime=True)

        with smtplib.SMTP(SMTP_SERVER, int(SMTP_PORT), timeout=10) as server:
            server.starttls()
            server.login(USERNAME, PASSWORD)
            server.send_message(msg)
    except smtplib.SMTPException as e:
        logger.error(f"Failed to send email: {str(e)}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error while sending email: {str(e)}")
        raise


@app.post("/send-email")
async def send_email(request: EmailRequest):
    email_from = request.email_from
    email_to = request.email_to
    subject = request.subject
    body = request.body
    await send_email(email_from=email_from, subject=subject, html_content=body, recipients=email_to)
    return {"message": "Email sent successfully"}
