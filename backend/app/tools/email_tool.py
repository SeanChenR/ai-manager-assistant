import base64
import json
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build


class EmailService:
    """Send emails using Google API."""

    def __init__(self, sender_email: str | None = None):
        """Initialize EmailService.

        Args:
            sender_email: Optional sender email address. If not provided, will use
                         environment variable SENDER_EMAIL or fetch from Gmail API.
        """
        client_id = os.getenv("GOOGLE_CLIENT_ID")
        client_secret = os.getenv("GOOGLE_CLIENT_SECRET")
        refresh_token = os.getenv("GOOGLE_REFRESH_TOKEN")

        if not all([client_id, client_secret, refresh_token]):
            raise ValueError(
                "Missing required environment variables: GOOGLE_CLIENT_ID, "
                "GOOGLE_CLIENT_SECRET, or GOOGLE_REFRESH_TOKEN"
            )

        creds = Credentials(
            None,
            refresh_token=refresh_token,
            client_id=client_id,
            client_secret=client_secret,
            token_uri="https://oauth2.googleapis.com/token",
            scopes=[
                "https://www.googleapis.com/auth/gmail.send",
                "https://www.googleapis.com/auth/gmail.settings.basic",
            ],
        )
        self.service = build("gmail", "v1", credentials=creds)
        self._signature_cache = None
        self._sender_email_cache = sender_email or os.getenv("SENDER_EMAIL")

    def get_sender_email(self) -> str:
        """Get the sender email address.

        Returns the sender email from cache, environment variable, or Gmail API.
        """
        if self._sender_email_cache:
            return self._sender_email_cache

        try:
            # Get the primary send-as address from Gmail API
            send_as = self.service.users().settings().sendAs().list(userId="me").execute()

            # Find the primary address
            for address in send_as.get("sendAs", []):
                if address.get("isPrimary", False):
                    self._sender_email_cache = address.get("sendAsEmail", "")
                    return self._sender_email_cache

            return ""
        except Exception as e:
            print(f"Warning: Could not retrieve sender email: {e}")
            return ""

    def get_gmail_signature(self) -> str:
        """Retrieve the Gmail signature from user settings."""
        if self._signature_cache is not None:
            return self._signature_cache

        try:
            # Get the primary send-as address (usually the user's email)
            send_as = self.service.users().settings().sendAs().list(userId="me").execute()

            # Find the primary address
            primary_address = None
            for address in send_as.get("sendAs", []):
                if address.get("isPrimary", False):
                    primary_address = address
                    break

            if primary_address and "signature" in primary_address:
                self._signature_cache = primary_address["signature"]
                return self._signature_cache

            return ""
        except Exception as e:
            print(f"Warning: Could not retrieve Gmail signature: {e}")
            return ""

    def create_message(self, to: str, subject: str, body: str) -> dict:
        """Create a MIME message for sending an email with HTML support."""
        # Create multipart message to support both plain text and HTML
        message = MIMEMultipart("alternative")
        message["to"] = to
        message["subject"] = subject

        # Get Gmail signature
        signature = self.get_gmail_signature()

        # Convert plain text body to simple HTML with line breaks
        html_body = body.replace("\n", "<br>")

        # Add signature to both plain text and HTML
        if signature:
            # For plain text: add signature after body
            plain_body_with_sig = f"{body}\n\n{signature}"

            # For HTML: add signature after body
            html_content = f"<html><body>{html_body}<br><br>{signature}</body></html>"
        else:
            plain_body_with_sig = body
            html_content = f"<html><body>{html_body}</body></html>"

        # Attach both plain text and HTML versions
        part1 = MIMEText(plain_body_with_sig, "plain")
        part2 = MIMEText(html_content, "html")
        message.attach(part1)
        message.attach(part2)

        encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")
        return {"raw": encoded_message}

    def send_mail(self, to: str, subject: str, body: str) -> dict:
        """Send an email."""
        try:
            users_resource = self.service.users()
            email_body = self.create_message(to, subject, body)
            users_resource.messages().send(userId="me", body=email_body).execute()

            # Get sender email for response
            sender_email = self.get_sender_email()

            return {
                "status": 200,
                "message": "Email sent successfully",
                "from": sender_email,
                "to": to,
                "subject": subject,
                "error": None,
            }
        except Exception as e:
            return {
                "status": 500,
                "error": str(e),
            }


# Tool functions for Agent
def get_sender_email() -> str:
    """Get the current sender email address.

    Use this tool to retrieve the email address that will be used as the sender
    when sending emails. This is useful for displaying in previews and confirmations.

    Returns:
        A JSON string containing the sender email address.
    """
    try:
        email_service = EmailService()
        sender_email = email_service.get_sender_email()
        return json.dumps({"sender_email": sender_email}, ensure_ascii=False)
    except Exception as e:
        return json.dumps(
            {"error": f"Failed to get sender email: {e!s}"},
            ensure_ascii=False,
        )


def send_email(to: str, subject: str, body: str) -> str:
    """Send an email using Gmail API.

    Use this tool to send emails to specified recipients with a subject and body content.

    Args:
        to: The recipient email address.
        subject: The subject line of the email.
        body: The body content of the email.

    Returns:
        A JSON string containing the status of the email sending operation.
        Returns status 200 if successful, 500 if there was an error.
    """
    try:
        email_service = EmailService()
        result = email_service.send_mail(to, subject, body)
        return json.dumps(result, ensure_ascii=False)
    except Exception as e:
        return json.dumps(
            {"status": 500, "error": f"Failed to initialize email service: {e!s}"},
            ensure_ascii=False,
        )
