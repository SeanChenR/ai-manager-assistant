"""A2A server for AI Manager Assistant (App Agent)."""

import logging

import uvicorn
from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import AgentCapabilities, AgentCard, AgentSkill
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware

from .a2ui_extension import get_a2ui_agent_extension
from .agent_executor import AppAgentExecutor

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_a2a_app():
    """Create the A2A Starlette application."""
    host = "localhost"
    port = 10003
    base_url = f"http://{host}:{port}"
    logger.info(f"Starting A2A server at {base_url}")

    capabilities = AgentCapabilities(
        streaming=True,
        extensions=[get_a2ui_agent_extension()],
    )

    agent_card = AgentCard(
        url=base_url,
        name="AI Manager Assistant",
        description="An AI assistant that helps you send emails and manage calendar events with an intuitive UI.",
        version="0.1.0",
        capabilities=capabilities,
        default_input_modes=["text/plain"],
        default_output_modes=["text/plain", "application/json+a2ui"],
        skills=[
            AgentSkill(
                id="email_calendar_management",
                name="Email and Calendar Management",
                description="Helps you send emails and manage your calendar events.",
                tags=["email", "calendar"],
            )
        ],
    )

    agent_executor = AppAgentExecutor(base_url=base_url)

    request_handler = DefaultRequestHandler(
        agent_executor=agent_executor,
        task_store=InMemoryTaskStore(),
    )

    server = A2AStarletteApplication(
        agent_card=agent_card, http_handler=request_handler
    )

    app = server.build()

    # Add CORS middleware for frontend
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Allow all origins in development
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    return app


# Main entry point for uvicorn
a2a_app = create_a2a_app()

if __name__ == "__main__":
    uvicorn.run(a2a_app, host="localhost", port=10003)
