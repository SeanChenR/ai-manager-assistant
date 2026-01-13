import { serve } from "bun";
import { createCopilotEndpoint } from "@copilotkit/runtime/v2";
import { runtime } from "./copilotkit-runtime";
import index from "./index.html";

// Create CopilotKit endpoint
const copilotApp = createCopilotEndpoint({
  runtime,
  basePath: "/api/copilotkit",
});

const server = serve({
  // Increase timeout for LLM agent responses (default is 10 seconds)
  idleTimeout: 120, // 120 seconds = 2 minutes

  routes: {
    // CopilotKit API routes (must come before catch-all)
    "/api/copilotkit/*": async (req) => {
      return copilotApp.fetch(req);
    },

    "/api/hello": {
      async GET(req) {
        return Response.json({
          message: "Hello, world!",
          method: "GET",
        });
      },
      async PUT(req) {
        return Response.json({
          message: "Hello, world!",
          method: "PUT",
        });
      },
    },

    "/api/hello/:name": async (req) => {
      const name = req.params.name;
      return Response.json({
        message: `Hello, ${name}!`,
      });
    },

    // Serve index.html for all unmatched routes (must be last)
    "/*": index,
  },

  development: process.env.NODE_ENV !== "production" && {
    // Enable browser hot reloading in development
    hmr: true,

    // Echo console logs from the browser to the server
    console: true,
  },
});

console.log(`🚀 Server running at ${server.url}`);
