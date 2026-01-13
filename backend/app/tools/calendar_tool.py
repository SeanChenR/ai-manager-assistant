import json
import os

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build


class CalendarService:
    """Manage Google Calendar events."""

    def __init__(self):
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
            scopes=["https://www.googleapis.com/auth/calendar"],
        )
        self.service = build("calendar", "v3", credentials=creds)

    def create_event(
        self,
        summary: str,
        start_time: str,
        end_time: str,
        description: str = "",
        attendees_emails: list[str] | None = None,
        file_links: list[dict] | None = None,
    ) -> dict:
        """
        Create a calendar event with optional invitees and attachments.

        Args:
            summary: Event title
            start_time: Start time in ISO format (e.g., "2026-01-09T14:00:00")
            end_time: End time in ISO format (e.g., "2026-01-09T15:00:00")
            description: Event description
            attendees_emails: List of attendee email addresses
            file_links: List of file attachments with format:
                       [{"url": "https://...", "title": "filename"}]

        Returns:
            Dictionary containing event information or error details
        """
        event_body = {
            "summary": summary,
            "description": description,
            "start": {
                "dateTime": start_time,
                "timeZone": "Asia/Taipei",
            },
            "end": {
                "dateTime": end_time,
                "timeZone": "Asia/Taipei",
            },
            "guestsCanModify": False,
        }

        # Add attendees
        if attendees_emails:
            event_body["attendees"] = [
                {"email": email.strip()} for email in attendees_emails
            ]

        # Add attachments
        if file_links:
            attachments_data = []
            for item in file_links:
                attachments_data.append(
                    {
                        "fileUrl": item["url"],
                        "title": item["title"],
                        "mimeType": item.get("mimeType", "application/pdf"),
                    }
                )
            event_body["attachments"] = attachments_data

        try:
            event = (
                self.service.events()
                .insert(
                    calendarId="primary",
                    body=event_body,
                    sendUpdates="all",
                    supportsAttachments=True,
                )
                .execute()
            )
            return {
                "status": 200,
                "message": "Event created successfully",
                "event": {
                    "id": event.get("id"),
                    "summary": event.get("summary"),
                    "htmlLink": event.get("htmlLink"),
                    "start": event.get("start"),
                    "end": event.get("end"),
                },
                "error": None,
            }
        except Exception as e:
            return {
                "status": 500,
                "error": str(e),
            }


# Tool function for Agent
def create_calendar_event(
    summary: str,
    start_time: str,
    end_time: str,
    description: str = "",
    attendees: str = "",
    attachments: str = "",
) -> str:
    """Create a Google Calendar event with optional invitees and attachments.

    Use this tool to create calendar events, invite attendees, and attach files.

    Args:
        summary: The title of the calendar event.
        start_time: The start time in ISO format (e.g., "2026-01-09T14:00:00").
        end_time: The end time in ISO format (e.g., "2026-01-09T15:00:00").
        description: Optional description of the event.
        attendees: Comma-separated email addresses of attendees (e.g., "a@example.com,b@example.com").
        attachments: JSON string of file attachments in format:
                    '[{"url": "https://...", "title": "filename", "mimeType": "application/pdf"}]'

    Returns:
        A JSON string containing the status of the event creation operation.
        Returns status 200 if successful, 500 if there was an error.
    """
    try:
        calendar_service = CalendarService()

        # Parse attendees
        attendees_list = None
        if attendees.strip():
            attendees_list = [email.strip() for email in attendees.split(",")]

        # Parse attachments
        file_links = None
        if attachments.strip():
            try:
                file_links = json.loads(attachments)
            except json.JSONDecodeError:
                return json.dumps(
                    {"status": 400, "error": "Invalid attachments JSON format"},
                    ensure_ascii=False,
                )

        result = calendar_service.create_event(
            summary=summary,
            start_time=start_time,
            end_time=end_time,
            description=description,
            attendees_emails=attendees_list,
            file_links=file_links,
        )
        return json.dumps(result, ensure_ascii=False)
    except Exception as e:
        return json.dumps(
            {"status": 500, "error": f"Failed to initialize calendar service: {e!s}"},
            ensure_ascii=False,
        )
