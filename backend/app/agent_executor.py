import json
import logging
from typing import Any

from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.server.tasks.task_updater import TaskUpdater
from a2a.types import DataPart, Part, TaskState, TextPart

from .a2ui_extension import create_a2ui_part, try_activate_a2ui_extension
from .agent import AppAgent

logger = logging.getLogger(__name__)


class AppAgentExecutor(AgentExecutor):
    """Executes the App Agent with A2UI support."""

    def __init__(self, base_url: str):
        """
        Initialize the executor.

        Args:
            base_url: Base URL for the agent server
        """
        self.ui_agent = AppAgent(use_ui=True)
        self.text_agent = AppAgent(use_ui=False)
        logger.info("--- AppAgentExecutor initialized ---")

    async def execute(
        self,
        context: RequestContext,
        event_queue: EventQueue,
    ) -> None:
        """
        Execute the agent based on the request context.

        Args:
            context: The request context
            event_queue: Queue for sending events
        """
        logger.info(
            f"--- Client requested extensions: {context.requested_extensions} ---"
        )

        # Check if A2UI extension is requested
        use_ui = try_activate_a2ui_extension(context)
        agent = self.ui_agent if use_ui else self.text_agent

        logger.info(
            f"--- AGENT_EXECUTOR: A2UI extension is {'active' if use_ui else 'not active'}. "
            f"Using {'UI' if use_ui else 'text'} agent. ---"
        )

        # Parse the incoming message
        query = ""
        action = None
        action_context = {}

        if context.message and context.message.parts:
            logger.info(
                f"--- AGENT_EXECUTOR: Processing {len(context.message.parts)} message parts ---"
            )
            for i, part in enumerate(context.message.parts):
                if isinstance(part.root, DataPart):
                    data = part.root.data
                    # Try to parse A2UI action in different formats
                    if "userAction" in data:
                        # Format 1: { userAction: { name/actionName: "...", context: {...} } }
                        logger.info(f"  Part {i}: Found A2UI UI ClientEvent payload (format 1).")
                        ui_event_part = data["userAction"]
                        # Try both 'name' and 'actionName' fields
                        action = ui_event_part.get("name") or ui_event_part.get("actionName")
                        action_context = ui_event_part.get("context", {})
                        logger.info(
                            f"    Action: {action}, Context keys: {list(action_context.keys())}"
                        )
                        logger.info(f"    Action context values: {action_context}")
                    elif "name" in data and "context" in data:
                        # Format 2: { name: "...", context: {...} }
                        logger.info(f"  Part {i}: Found A2UI UI ClientEvent payload (format 2).")
                        action = data.get("name")
                        action_context = data.get("context", {})
                        logger.info(
                            f"    Action: {action}, Context keys: {list(action_context.keys())}"
                        )
                    else:
                        logger.info(f"  Part {i}: DataPart (data: {data})")
                elif isinstance(part.root, TextPart):
                    query = part.root.text
                    logger.info(f"  Part {i}: TextPart (text: {query[:100]}...)")

        # Build query based on action type
        # Template action names from A2UI Composer
        if action == "sendEmail" or action == "previewEmail":
            # User filled email form and clicked send/preview (EMAIL_FORM_TEMPLATE)
            to = action_context.get("to", "")
            subject = action_context.get("subject", "")
            body = action_context.get("body", "")
            logger.info(f"--- Email preview requested: to={to}, subject={subject}, body={body[:50]}... ---")
            query = (
                f"USER_WANTS_TO_PREVIEW_EMAIL: "
                f"To: {to}, Subject: {subject}, Body: {body}"
            )

        elif action == "send":
            # User confirmed and wants to send email (EMAIL_CONFIRMATION_TEMPLATE)
            to = action_context.get("to", "")
            subject = action_context.get("subject", "")
            body = action_context.get("body", "")
            query = (
                f"USER_CONFIRMED_SEND_EMAIL: To: {to}, Subject: {subject}, Body: {body}"
            )
            logger.info("--- Email send confirmed ---")

        elif action == "previewSubmit":
            # User filled calendar form and clicked preview (CALENDAR_FORM_TEMPLATE)
            summary = action_context.get("summary", "")
            start_time = action_context.get("startTime", "")
            end_time = action_context.get("endTime", "")
            description = action_context.get("description", "")
            attendees = action_context.get("attendees", "")
            attachments = action_context.get("attachments", "")
            location = action_context.get("location", "")
            query = (
                f"USER_WANTS_TO_PREVIEW_CALENDAR_EVENT: "
                f"Summary: {summary}, Start: {start_time}, End: {end_time}, "
                f"Location: {location}, Description: {description}, Attendees: {attendees}, "
                f"Attachments: {attachments}"
            )
            logger.info("--- Calendar event preview requested ---")

        elif action == "accept":
            # User confirmed and wants to create event (CALENDAR_CONFIRMATION_TEMPLATE)
            summary = action_context.get("summary", "")
            start_time = action_context.get("startTime", "")
            end_time = action_context.get("endTime", "")
            description = action_context.get("description", "")
            attendees = action_context.get("attendees", "")
            attachments = action_context.get("attachments", "")
            location = action_context.get("location", "")
            query = (
                f"USER_CONFIRMED_CREATE_CALENDAR_EVENT: "
                f"Summary: {summary}, Start: {start_time}, End: {end_time}, "
                f"Location: {location}, Description: {description}, Attendees: {attendees}, "
                f"Attachments: {attachments}"
            )
            logger.info("--- Calendar event creation confirmed ---")

        elif action == "discard":
            # User wants to go back and edit the email
            to = action_context.get("to", "")
            subject = action_context.get("subject", "")
            body = action_context.get("body", "")
            query = (
                f"USER_WANTS_TO_EDIT_EMAIL: "
                f"To: {to}, Subject: {subject}, Body: {body}"
            )
            logger.info(f"--- User wants to edit email: to={to}, subject={subject} ---")

        elif action == "decline":
            # User wants to cancel calendar event
            query = "USER_WANTS_TO_CANCEL"
            logger.info("--- User wants to decline/cancel ---")

        # If no action, use the text query directly
        if not query:
            query = "How can I help you with email or calendar management?"

        logger.info(f"--- Final query to agent: {query[:200]}... ---")

        # Create TaskUpdater
        updater = TaskUpdater(
            event_queue=event_queue,
            task_id=context.task_id,
            context_id=context.context_id,
        )

        await updater.start_work()

        # Stream response from agent
        final_content = ""
        async for item in agent.stream(query=query, session_id=context.context_id):
            if item.get("is_task_complete"):
                final_content = item["content"]
                break

        # Determine final state
        # If send or accept was confirmed, task is completed
        final_state = (
            TaskState.completed
            if action in ["send", "accept"]
            else TaskState.input_required
        )

        # Format response parts
        final_parts = []

        if use_ui and "---a2ui_JSON---" in final_content:
            # Split text and JSON
            text_content, json_string = final_content.split("---a2ui_JSON---", 1)

            # Add text part
            if text_content.strip():
                final_parts.append(Part(root=TextPart(text=text_content.strip())))

            # Add A2UI parts
            if json_string.strip():
                try:
                    import re

                    json_string_cleaned = re.sub(
                        r"^```json\s*|\s*```$",
                        "",
                        json_string.strip(),
                        flags=re.MULTILINE,
                    ).strip()
                    json_data = json.loads(json_string_cleaned)

                    if isinstance(json_data, list):
                        logger.info(
                            f"Found {len(json_data)} A2UI messages. Creating individual DataParts."
                        )
                        for message in json_data:
                            final_parts.append(create_a2ui_part(message))
                    else:
                        logger.info(
                            "Received a single JSON object. Creating a DataPart."
                        )
                        final_parts.append(create_a2ui_part(json_data))

                except json.JSONDecodeError as e:
                    logger.error(f"Failed to parse A2UI JSON: {e}")
                    final_parts.append(Part(root=TextPart(text=json_string)))
        else:
            # Text-only response
            final_parts.append(Part(root=TextPart(text=final_content.strip())))

        # Send final response
        await updater.update_status(
            final_state,
            updater.new_agent_message(final_parts),
        )

        logger.info(f"--- Task finished with state: {final_state} ---")

        logger.info(f"--- Task finished with state: {final_state} ---")

    async def cancel(
        self, request: RequestContext, event_queue: EventQueue
    ) -> Any | None:
        """
        Cancel a running task.

        Args:
            request: The request context
            event_queue: Queue for sending events

        Returns:
            None
        """
        logger.info("--- Cancel requested (not implemented) ---")
        return None
