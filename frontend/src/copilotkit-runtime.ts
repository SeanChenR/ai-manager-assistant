/**
 * CopilotKit Runtime for connecting to A2A Agent
 */

import { CopilotRuntime, InMemoryAgentRunner } from "@copilotkit/runtime/v2";
import { A2AAgent } from "@ag-ui/a2a";
import { A2AClient } from "@a2a-js/sdk/client";

// Connect to email-calendar-agent running on port 10003
const a2aClient = new A2AClient("http://localhost:10003");

const agent = new A2AAgent({ a2aClient });

export const runtime = new CopilotRuntime({
  agents: {
    default: agent,
  },
  runner: new InMemoryAgentRunner(),
});
