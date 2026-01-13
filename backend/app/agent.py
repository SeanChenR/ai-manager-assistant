import json
import logging
import os
from collections.abc import AsyncIterable
from pathlib import Path
from typing import Any

import jsonschema
from dotenv import load_dotenv
from google.adk.agents.llm_agent import LlmAgent
from google.adk.apps.app import App
from google.adk.artifacts.in_memory_artifact_service import InMemoryArtifactService
from google.adk.memory.in_memory_memory_service import InMemoryMemoryService
from google.adk.models import Gemini
from google.adk.runners import Runner
from google.adk.sessions.in_memory_session_service import InMemorySessionService
from google.genai import types

from .prompt_builder import get_a2ui_schema_object, get_text_prompt, get_ui_prompt
from .tools import create_calendar_event, get_sender_email, send_email

logger = logging.getLogger(__name__)

# Load environment variables from .env file
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(dotenv_path=env_path)


class AppAgent:
    """Agent management with A2UI support, wrapping ADK Agent."""

    def __init__(self, use_ui: bool = False):
        """
        Initialize the App Agent.

        Args:
            use_ui: Whether to use UI mode (A2UI) or text mode
        """
        self.use_ui = use_ui
        self._agent = self._build_agent(use_ui)
        self._runner = Runner(
            app_name=self._agent.name,
            agent=self._agent,
            artifact_service=InMemoryArtifactService(),
            session_service=InMemorySessionService(),
            memory_service=InMemoryMemoryService(),
        )

        if use_ui:
            self.a2ui_schema_object = get_a2ui_schema_object()
            logger.info("--- AppAgent initialized in UI mode ---")
        else:
            self.a2ui_schema_object = None
            logger.info("--- AppAgent initialized in TEXT mode ---")

    def _build_agent(self, use_ui: bool) -> LlmAgent:
        """Build the LLM agent with appropriate configuration."""
        # Use Vertex AI Gemini (no API key needed)
        model_name = os.getenv("GEMINI_MODEL", "gemini-3-flash-preview")

        instruction = get_ui_prompt() if use_ui else get_text_prompt()

        return LlmAgent(
            model=Gemini(model=model_name),
            name="app_agent",
            description="An agent that helps send emails and manage calendar events.",
            instruction=instruction,
            tools=[send_email, get_sender_email, create_calendar_event],
        )

    async def stream(
        self, query: str, session_id: str
    ) -> AsyncIterable[dict[str, Any]]:
        """
        Stream responses from the agent.
        """
        logger.info(f"--- AppAgent.stream() called with query: {query[:100]}... ---")

        # Get or create session
        session = await self._runner.session_service.get_session(
            app_name=self._agent.name,
            user_id="user",
            session_id=session_id,
        )
        if session is None:
            logger.info(f"--- Creating new session: {session_id} ---")
            session = await self._runner.session_service.create_session(
                app_name=self._agent.name,
                user_id="user",
                session_id=session_id,
            )
        else:
            logger.info(f"--- Using existing session: {session_id} ---")

        max_retries = 1
        attempt = 0
        current_query_text = query

        while attempt <= max_retries:
            attempt += 1
            logger.info(f"--- Attempt {attempt} of {max_retries + 1} ---")

            # Create message content as ADK expects
            current_message = types.Content(
                role="user", parts=[types.Part.from_text(text=current_query_text)]
            )

            final_response_content = ""
            # Correct ADK API usage
            async for event in self._runner.run_async(
                user_id="user",
                session_id=session.id,
                new_message=current_message,
            ):
                if event.is_final_response():
                    final_response_content = "\n".join(
                        [p.text for p in event.content.parts if p.text]
                    )
                    break

            is_valid = True
            if self.use_ui:
                try:
                    if "---a2ui_JSON---" not in final_response_content:
                        raise ValueError(
                            "Response missing '---a2ui_JSON---' delimiter."
                        )

                    _, json_string = final_response_content.split("---a2ui_JSON---", 1)
                    import re

                    json_string_cleaned = re.sub(
                        r"^```json\s*|\s*```$",
                        "",
                        json_string.strip(),
                        flags=re.MULTILINE,
                    ).strip()
                    parsed_json_data = json.loads(json_string_cleaned)

                    if isinstance(parsed_json_data, list):
                        for msg in parsed_json_data:
                            jsonschema.validate(
                                instance=msg, schema=self.a2ui_schema_object
                            )
                    else:
                        jsonschema.validate(
                            instance=parsed_json_data, schema=self.a2ui_schema_object
                        )

                except Exception as e:
                    logger.warning(f"--- A2UI validation failed: {e} ---")
                    is_valid = False
                    error_message = f"Validation failed: {e}."

            if is_valid:
                yield {"is_task_complete": True, "content": final_response_content}
                return
            elif attempt <= max_retries:
                current_query_text = (
                    f"Your previous response was invalid. {error_message} "
                    f"Please retry the original request: '{query}'"
                )
            else:
                yield {
                    "is_task_complete": True,
                    "content": "I'm sorry, I'm having trouble generating the interface.",
                }


# Keep compatibility with other parts of the system if needed
root_agent = AppAgent(use_ui=False)._agent
app = App(root_agent=root_agent, name="app")
