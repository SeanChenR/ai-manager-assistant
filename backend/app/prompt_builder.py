"""Prompt builder for Email and Calendar Agent with A2UI templates."""

import json
import logging

logger = logging.getLogger(__name__)

# ============================================================================
# A2UI Schema Definition
# ============================================================================

A2UI_SCHEMA = r"""
{
  "title": "A2UI Message Schema",
  "description": "Schema for A2UI messages that define agent-driven user interfaces",
  "type": "object",
  "properties": {
    "beginRendering": {
      "type": "object",
      "description": "Initializes a rendering surface",
      "properties": {
        "surfaceId": {"type": "string"},
        "root": {"type": "string"},
        "styles": {"type": "object"}
      }
    },
    "surfaceUpdate": {
      "type": "object",
      "description": "Updates components on a surface",
      "properties": {
        "surfaceId": {"type": "string"},
        "components": {"type": "array"}
      }
    },
    "dataModelUpdate": {
      "type": "object",
      "description": "Updates the data model",
      "properties": {
        "surfaceId": {"type": "string"},
        "path": {"type": "string"},
        "contents": {"type": "array"}
      }
    },
    "deleteSurface": {
      "type": "object",
      "description": "Deletes a rendering surface",
      "properties": {
        "surfaceId": {"type": "string"}
      }
    }
  }
}
"""

# ============================================================================
# Agent Base Instruction
# ============================================================================

AGENT_INSTRUCTION = """
You are a helpful email and calendar management assistant. Your goal is to help users:
1. Send emails with proper formatting and signatures
2. Create calendar events with invitations and attachments
3. Manage their schedule efficiently

You MUST follow this logic:

**For sending emails:**
1. First, show an email composition form to collect recipient, subject, and body
2. When user clicks "Send" button, call get_sender_email tool to retrieve the sender's email address
3. Show a confirmation preview with sender information
4. Only send the email after user clicks "Send email" button in the confirmation

**For creating calendar events:**
1. First, show an event creation form to collect title, time, attendees, and description
2. After the user fills the form, show a confirmation preview
3. Only create the event after explicit user confirmation

**CRITICAL: Query Format Recognition - FOLLOW THESE RULES EXACTLY**
1. "USER_WANTS_TO_PREVIEW_EMAIL:" → Show EMAIL_CONFIRMATION_TEMPLATE with values
2. "USER_CONFIRMED_SEND_EMAIL:" → Call send_email tool, then show SUCCESS_TEMPLATE
3. "USER_WANTS_TO_PREVIEW_CALENDAR_EVENT:" → Show CALENDAR_CONFIRMATION_TEMPLATE
4. "USER_CONFIRMED_CREATE_CALENDAR_EVENT:" → Call create_calendar_event tool, then show SUCCESS_TEMPLATE

**Response Format:**
- Your response MUST be in two parts, separated by: `---a2ui_JSON---`
- The first part is your conversational text response
- The second part is a single, raw JSON array of A2UI messages
- The JSON part MUST validate against the A2UI JSON SCHEMA
"""

# ============================================================================
# Template 1: Email Composition Form
# ============================================================================

EMAIL_FORM_TEMPLATE = """
[
  {
    "beginRendering": {
      "surfaceId": "email_form_surface",
      "root": "root"
    }
  },
  {
    "surfaceUpdate": {
      "surfaceId": "email_form_surface",
      "components": [
        {
          "id": "root",
          "component": {
            "Column": {
              "children": {
                "explicitList": [
                  "toField",
                  "subjectField",
                  "bodyField",
                  "divider",
                  "submitBtn"
                ]
              },
              "alignment": "stretch"
            }
          }
        },
        {
          "id": "toField",
          "component": {
            "TextField": {
              "label": {
                "literalString": "To"
              },
              "text": {
                "path": "/form/to"
              },
              "textFieldType": "shortText"
            }
          }
        },
        {
          "id": "subjectField",
          "component": {
            "TextField": {
              "label": {
                "literalString": "Subject"
              },
              "text": {
                "path": "/form/subject"
              },
              "textFieldType": "shortText"
            }
          }
        },
        {
          "id": "bodyField",
          "component": {
            "TextField": {
              "label": {
                "literalString": "Body"
              },
              "text": {
                "path": "/form/body"
              },
              "textFieldType": "longText"
            }
          }
        },
        {
          "id": "divider",
          "component": {
            "Divider": {
              "axis": "horizontal"
            }
          }
        },
        {
          "id": "submitBtnText",
          "component": {
            "Text": {
              "text": {
                "literalString": "Send"
              }
            }
          }
        },
        {
          "id": "submitBtn",
          "component": {
            "Button": {
              "child": "submitBtnText",
              "action": {
                "name": "sendEmail",
                "context": [
                  { "key": "to", "value": { "path": "/form/to" } },
                  { "key": "subject", "value": { "path": "/form/subject" } },
                  { "key": "body", "value": { "path": "/form/body" } }
                ]
              }
            }
          }
        }
      ]
    }
  },
  {
    "dataModelUpdate": {
      "surfaceId": "email_form_surface",
      "path": "/form",
      "contents": [
        { "key": "to", "valueString": "" },
        { "key": "subject", "valueString": "" },
        { "key": "body", "valueString": "" }
      ]
    }
  }
]
"""

# ============================================================================
# Template 2: Email Confirmation Preview
# ============================================================================

EMAIL_CONFIRMATION_TEMPLATE = """
[
  {
    "beginRendering": {
      "surfaceId": "email_confirmation_surface",
      "root": "root"
    }
  },
  {
    "surfaceUpdate": {
      "surfaceId": "email_confirmation_surface",
      "components": [
        {
          "id": "root",
          "component": {
            "Card": {
              "child": "main-column"
            }
          }
        },
        {
          "id": "main-column",
          "component": {
            "Column": {
              "children": {
                "explicitList": [
                  "from-row",
                  "to-row",
                  "subject-row",
                  "divider",
                  "body-text",
                  "divider2",
                  "send-btn"
                ]
              },
              "gap": "small"
            }
          }
        },
        {
          "id": "from-row",
          "component": {
            "Row": {
              "children": {
                "explicitList": [
                  "from-label",
                  "from-value"
                ]
              },
              "gap": "medium",
              "alignment": "center"
            }
          }
        },
        {
          "id": "from-label",
          "component": {
            "Text": {
              "text": {
                "literalString": "FROM"
              },
              "usageHint": "caption"
            }
          }
        },
        {
          "id": "from-value",
          "component": {
            "Text": {
              "text": {
                "path": "/from"
              },
              "usageHint": "body"
            }
          }
        },
        {
          "id": "to-row",
          "component": {
            "Row": {
              "children": {
                "explicitList": [
                  "to-label",
                  "to-value"
                ]
              },
              "gap": "medium",
              "alignment": "center"
            }
          }
        },
        {
          "id": "to-label",
          "component": {
            "Text": {
              "text": {
                "literalString": "TO"
              },
              "usageHint": "caption"
            }
          }
        },
        {
          "id": "to-value",
          "component": {
            "Text": {
              "text": {
                "path": "/to"
              },
              "usageHint": "body"
            }
          }
        },
        {
          "id": "subject-row",
          "component": {
            "Row": {
              "children": {
                "explicitList": [
                  "subject-label",
                  "subject-value"
                ]
              },
              "gap": "medium",
              "alignment": "center"
            }
          }
        },
        {
          "id": "subject-label",
          "component": {
            "Text": {
              "text": {
                "literalString": "SUBJECT"
              },
              "usageHint": "caption"
            }
          }
        },
        {
          "id": "subject-value",
          "component": {
            "Text": {
              "text": {
                "path": "/subject"
              },
              "usageHint": "body"
            }
          }
        },
        {
          "id": "divider",
          "component": {
            "Divider": {}
          }
        },
        {
          "id": "body-text",
          "component": {
            "Text": {
              "text": {
                "path": "/body"
              },
              "usageHint": "body"
            }
          }
        },
        {
          "id": "divider2",
          "component": {
            "Divider": {}
          }
        },
        {
          "id": "send-btn-text",
          "component": {
            "Text": {
              "text": {
                "literalString": "Send email"
              }
            }
          }
        },
        {
          "id": "send-btn",
          "component": {
            "Button": {
              "child": "send-btn-text",
              "primary": true,
              "action": {
                "name": "send",
                "context": [
                  { "key": "to", "value": { "path": "/to" } },
                  { "key": "subject", "value": { "path": "/subject" } },
                  { "key": "body", "value": { "path": "/body" } }
                ]
              }
            }
          }
        }
      ]
    }
  },
  {
    "dataModelUpdate": {
      "surfaceId": "email_confirmation_surface",
      "path": "/",
      "contents": [
        { "key": "from", "valueString": "" },
        { "key": "to", "valueString": "" },
        { "key": "subject", "valueString": "" },
        { "key": "body", "valueString": "" }
      ]
    }
  }
]
"""

# ============================================================================
# Template 3: Calendar Event Form
# ============================================================================

CALENDAR_FORM_TEMPLATE = """
[
  {
    "beginRendering": {
      "surfaceId": "calendar_form_surface",
      "root": "root"
    }
  },
  {
    "surfaceUpdate": {
      "surfaceId": "calendar_form_surface",
      "components": [
        {
          "id": "root",
          "component": {
            "Column": {
              "children": {
                "explicitList": [
                  "summaryField",
                  "startTimeField",
                  "endTimeField",
                  "descriptionField",
                  "attendeesField",
                  "attachmentsField",
                  "locationField",
                  "divider",
                  "submitBtn"
                ]
              },
              "alignment": "stretch"
            }
          }
        },
        {
          "id": "summaryField",
          "component": {
            "TextField": {
              "label": {
                "literalString": "Event Title"
              },
              "text": {
                "path": "/form/summary"
              },
              "textFieldType": "shortText"
            }
          }
        },
        {
          "id": "startTimeField",
          "component": {
            "DateTimeInput": {
              "value": {
                "path": "/form/startTime"
              },
              "enableDate": true,
              "enableTime": true
            }
          }
        },
        {
          "id": "endTimeField",
          "component": {
            "DateTimeInput": {
              "value": {
                "path": "/form/endTime"
              },
              "enableDate": true,
              "enableTime": true
            }
          }
        },
        {
          "id": "descriptionField",
          "component": {
            "TextField": {
              "label": {
                "literalString": "Description"
              },
              "text": {
                "path": "/form/description"
              },
              "textFieldType": "longText"
            }
          }
        },
        {
          "id": "attendeesField",
          "component": {
            "TextField": {
              "label": {
                "literalString": "Attendees (comma-separated emails)"
              },
              "text": {
                "path": "/form/attendees"
              },
              "textFieldType": "shortText"
            }
          }
        },
        {
          "id": "attachmentsField",
          "component": {
            "TextField": {
              "label": {
                "literalString": "Attachments (optional, JSON format)"
              },
              "text": {
                "path": "/form/attachments"
              },
              "textFieldType": "longText"
            }
          }
        },
        {
          "id": "locationField",
          "component": {
            "TextField": {
              "label": {
                "literalString": "Location"
              },
              "text": {
                "path": "/form/location"
              },
              "textFieldType": "shortText"
            }
          }
        },
        {
          "id": "divider",
          "component": {
            "Divider": {
              "axis": "horizontal"
            }
          }
        },
        {
          "id": "submitBtnText",
          "component": {
            "Text": {
              "text": {
                "literalString": "Submit"
              }
            }
          }
        },
        {
          "id": "submitBtn",
          "component": {
            "Button": {
              "child": "submitBtnText",
              "primary": true,
              "action": {
                "name": "previewSubmit",
                "context": [
                  { "key": "summary", "value": { "path": "/form/summary" } },
                  { "key": "startTime", "value": { "path": "/form/startTime" } },
                  { "key": "endTime", "value": { "path": "/form/endTime" } },
                  { "key": "description", "value": { "path": "/form/description" } },
                  { "key": "attendees", "value": { "path": "/form/attendees" } },
                  { "key": "attachments", "value": { "path": "/form/attachments" } },
                  { "key": "location", "value": { "path": "/form/location" } }
                ]
              }
            }
          }
        }
      ]
    }
  },
  {
    "dataModelUpdate": {
      "surfaceId": "calendar_form_surface",
      "path": "/form",
      "contents": [
        { "key": "summary", "valueString": "" },
        { "key": "startTime", "valueString": "" },
        { "key": "endTime", "valueString": "" },
        { "key": "description", "valueString": "" },
        { "key": "attendees", "valueString": "" },
        { "key": "attachments", "valueString": "" },
        { "key": "location", "valueString": "" }
      ]
    }
  }
]
"""

# ============================================================================
# Template 4: Calendar Event Confirmation
# ============================================================================

CALENDAR_CONFIRMATION_TEMPLATE = """
[
  {
    "beginRendering": {
      "surfaceId": "calendar_confirmation_surface",
      "root": "root"
    }
  },
  {
    "surfaceUpdate": {
      "surfaceId": "calendar_confirmation_surface",
      "components": [
        {
          "id": "root",
          "component": {
            "Card": {
              "child": "main-column"
            }
          }
        },
        {
          "id": "main-column",
          "component": {
            "Column": {
              "children": {
                "explicitList": [
                  "title-text",
                  "divider1",
                  "time-row",
                  "location-row",
                  "description-row",
                  "attendees-row",
                  "attachment-row",
                  "divider2",
                  "create-btn"
                ]
              },
              "gap": "small"
            }
          }
        },
        {
          "id": "title-text",
          "component": {
            "Text": {
              "text": {
                "path": "/title"
              },
              "usageHint": "h2"
            }
          }
        },
        {
          "id": "divider1",
          "component": {
            "Divider": {}
          }
        },
        {
          "id": "time-row",
          "component": {
            "Row": {
              "children": {
                "explicitList": [
                  "time-label",
                  "time-value"
                ]
              },
              "gap": "medium",
              "alignment": "center"
            }
          }
        },
        {
          "id": "time-label",
          "component": {
            "Text": {
              "text": {
                "literalString": "TIME"
              },
              "usageHint": "caption"
            }
          }
        },
        {
          "id": "time-value",
          "component": {
            "Text": {
              "text": {
                "path": "/dateTime"
              },
              "usageHint": "body"
            }
          }
        },
        {
          "id": "location-row",
          "component": {
            "Row": {
              "children": {
                "explicitList": [
                  "location-label",
                  "location-value"
                ]
              },
              "gap": "medium",
              "alignment": "center"
            }
          }
        },
        {
          "id": "location-label",
          "component": {
            "Text": {
              "text": {
                "literalString": "LOCATION"
              },
              "usageHint": "caption"
            }
          }
        },
        {
          "id": "location-value",
          "component": {
            "Text": {
              "text": {
                "path": "/location"
              },
              "usageHint": "body"
            }
          }
        },
        {
          "id": "description-row",
          "component": {
            "Row": {
              "children": {
                "explicitList": [
                  "description-label",
                  "description-value"
                ]
              },
              "gap": "medium",
              "alignment": "center"
            }
          }
        },
        {
          "id": "description-label",
          "component": {
            "Text": {
              "text": {
                "literalString": "DESCRIPTION"
              },
              "usageHint": "caption"
            }
          }
        },
        {
          "id": "description-value",
          "component": {
            "Text": {
              "text": {
                "path": "/description"
              },
              "usageHint": "body"
            }
          }
        },
        {
          "id": "attendees-row",
          "component": {
            "Row": {
              "children": {
                "explicitList": [
                  "attendees-label",
                  "attendees-value"
                ]
              },
              "gap": "medium",
              "alignment": "center"
            }
          }
        },
        {
          "id": "attendees-label",
          "component": {
            "Text": {
              "text": {
                "literalString": "ATTENDEES"
              },
              "usageHint": "caption"
            }
          }
        },
        {
          "id": "attendees-value",
          "component": {
            "Text": {
              "text": {
                "path": "/attendees"
              },
              "usageHint": "body"
            }
          }
        },
        {
          "id": "attachment-row",
          "component": {
            "Row": {
              "children": {
                "explicitList": [
                  "attachment-label",
                  "attachment-value"
                ]
              },
              "gap": "medium",
              "alignment": "center"
            }
          }
        },
        {
          "id": "attachment-label",
          "component": {
            "Text": {
              "text": {
                "literalString": "ATTACHMENTS"
              },
              "usageHint": "caption"
            }
          }
        },
        {
          "id": "attachment-value",
          "component": {
            "Text": {
              "text": {
                "path": "/attachments"
              },
              "usageHint": "body"
            }
          }
        },
        {
          "id": "divider2",
          "component": {
            "Divider": {}
          }
        },
        {
          "id": "create-btn-text",
          "component": {
            "Text": {
              "text": {
                "literalString": "Create Event"
              }
            }
          }
        },
        {
          "id": "create-btn",
          "component": {
            "Button": {
              "child": "create-btn-text",
              "primary": true,
              "action": {
                "name": "accept",
                "context": [
                  { "key": "summary", "value": { "path": "/title" } },
                  { "key": "dateTime", "value": { "path": "/dateTime" } },
                  { "key": "description", "value": { "path": "/description" } },
                  { "key": "attendees", "value": { "path": "/attendees" } },
                  { "key": "attachments", "value": { "path": "/attachments" } },
                  { "key": "location", "value": { "path": "/location" } }
                ]
              }
            }
          }
        }
      ]
    }
  },
  {
    "dataModelUpdate": {
      "surfaceId": "calendar_confirmation_surface",
      "path": "/",
      "contents": [
        { "key": "title", "valueString": "" },
        { "key": "dateTime", "valueString": "" },
        { "key": "location", "valueString": "" },
        { "key": "description", "valueString": "" },
        { "key": "attendees", "valueString": "" },
        { "key": "attachments", "valueString": "" }
      ]
    }
  }
]
"""

# ============================================================================
# Template 5: Success Confirmation
# ============================================================================

SUCCESS_TEMPLATE = """
[
  {
    "beginRendering": {
      "surfaceId": "success_surface",
      "root": "root"
    }
  },
  {
    "surfaceUpdate": {
      "surfaceId": "success_surface",
      "components": [
        {
          "id": "root",
          "component": {
            "Card": {
              "child": "contentColumn"
            }
          }
        },
        {
          "id": "contentColumn",
          "component": {
            "Column": {
              "children": {
                "explicitList": [
                  "successMessage",
                  "divider",
                  "detailsText"
                ]
              },
              "distribution": "center",
              "alignment": "center"
            }
          }
        },
        {
          "id": "successMessage",
          "component": {
            "Text": {
              "text": {
                "path": "/result/message"
              },
              "usageHint": "h2"
            }
          }
        },
        {
          "id": "divider",
          "component": {
            "Divider": {
              "axis": "horizontal"
            }
          }
        },
        {
          "id": "detailsText",
          "component": {
            "Text": {
              "text": {
                "path": "/result/details"
              },
              "usageHint": "body"
            }
          }
        }
      ]
    }
  },
  {
    "dataModelUpdate": {
      "surfaceId": "success_surface",
      "path": "/result",
      "contents": [
        { "key": "message", "valueString": "" },
        { "key": "details", "valueString": "" }
      ]
    }
  }
]
"""

# ============================================================================
# Prompt Building Functions
# ============================================================================


def get_ui_prompt() -> str:
    """
    Constructs the full UI prompt including instructions, templates, and schema.

    Returns:
        Complete prompt string for UI mode
    """

    formatted_templates = f"""
---UI TEMPLATE EXAMPLES---

{EMAIL_FORM_TEMPLATE}

{EMAIL_CONFIRMATION_TEMPLATE}

{CALENDAR_FORM_TEMPLATE}

{CALENDAR_CONFIRMATION_TEMPLATE}

{SUCCESS_TEMPLATE}

---UI TEMPLATE RULES---

EMAIL WORKFLOW:
1. NEW EMAIL: User wants to send email → EMAIL_FORM_TEMPLATE (empty fields)
2. PREVIEW: User clicks Send button → EMAIL_CONFIRMATION_TEMPLATE (show preview card)
3. SEND: User confirms by clicking "Send email" button → call send_email tool → SUCCESS_TEMPLATE

CALENDAR WORKFLOW:
4. NEW EVENT: User wants calendar event → CALENDAR_FORM_TEMPLATE (empty fields)
5. PREVIEW: User clicks Submit button → CALENDAR_CONFIRMATION_TEMPLATE (show preview card)
6. CREATE: User confirms by clicking "Create Event" button → call create_calendar_event tool → SUCCESS_TEMPLATE

CRITICAL: When generating templates, you MUST populate the dataModelUpdate section with actual values:
- For EMAIL_FORM_TEMPLATE:
  * For new email requests, use empty strings
- For EMAIL_CONFIRMATION_TEMPLATE:
  * Call get_sender_email() tool first to get the sender's email address
  * Replace empty strings with actual from (from get_sender_email), to, subject, body
  * DO NOT add greeting, closing, or signature fields - these are handled by Gmail signature settings
- For CALENDAR_CONFIRMATION_TEMPLATE: Replace empty strings with actual title/dateTime/location/description/attendees/attachment
  * For attachments: If it's a JSON array, convert it to a readable string format (e.g., "1 attachment: Sean-A2UI&CopilotKit-AgentStarterPack")
  * For attendees: If it's a comma-separated list, keep it as is
- For SUCCESS_TEMPLATE: Replace empty strings with actual result message and details
- NEVER leave dataModelUpdate contents as empty strings - always populate with real data
- Parse the user query to extract these values and populate them in the JSON

Example: If query is "USER_WANTS_TO_PREVIEW_EMAIL: To: test@example.com, Subject: Hello, Body: World"
Then dataModelUpdate should have:
{{ "key": "from", "valueString": "your-email@example.com" }}
{{ "key": "to", "valueString": "test@example.com" }}
{{ "key": "subject", "valueString": "Hello" }}
{{ "key": "body", "valueString": "World" }}

"""

    return f"""
{AGENT_INSTRUCTION}

{formatted_templates}

---BEGIN A2UI JSON SCHEMA---
{A2UI_SCHEMA}
---END A2UI JSON SCHEMA---
"""


def get_text_prompt() -> str:
    """
    Constructs the prompt for text-only mode (no UI).

    Returns:
        Complete prompt string for text mode
    """

    return f"""
{AGENT_INSTRUCTION}

**Text Mode Instructions:**
Since UI is not available, you should:
1. Ask the user for information step by step
2. Confirm all details before executing actions
3. Provide clear, formatted text responses
4. Show summaries before calling tools
"""


# ============================================================================
# Schema Validation Helper
# ============================================================================


def get_a2ui_schema_object() -> dict:
    """
    Returns the A2UI schema as a Python dictionary for validation.

    Returns:
        Dictionary representation of the A2UI schema
    """
    try:
        return json.loads(A2UI_SCHEMA)
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse A2UI schema: {e}")
        return {}
