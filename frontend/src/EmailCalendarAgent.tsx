/**
 * Email and Calendar Agent Chat Component
 * Connects to the A2A agent and renders A2UI interfaces
 */

import { CopilotChat, CopilotKitProvider } from "@copilotkit/react-core/v2";
import { createA2UIMessageRenderer } from "@copilotkit/a2ui-renderer";
import { theme } from "./theme";

// Create A2UI renderer with our theme
const A2UIMessageRenderer = createA2UIMessageRenderer({ theme });
const activityRenderers = [A2UIMessageRenderer];

export function EmailCalendarAgent() {
  return (
    <CopilotKitProvider
      runtimeUrl="/api/copilotkit"
      showDevConsole="auto"
      renderActivityMessages={activityRenderers}
    >
      <div className="h-full overflow-auto w-screen" style={{ minHeight: "100dvh" }}>
        <CopilotChat className="h-full" />
      </div>
    </CopilotKitProvider>
  );
}
