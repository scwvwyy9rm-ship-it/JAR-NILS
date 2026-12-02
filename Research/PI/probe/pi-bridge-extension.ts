/**
 * Pi tool bridge probe (DEEPAI-DIRECT-003).
 *
 * Registers a single tool and delegates every execution to an external
 * "Hermes" process over loopback HTTP.  The probe exists to prove the exact
 * chain the work order requires:
 *
 *   model -> structured tool call -> harness -> external executor -> result -> model
 *
 * The extension holds NO execution logic itself: it forwards the call id, the
 * tool name and the JSON arguments, and returns whatever the external executor
 * answers.  That is the ownership split Hermes needs.
 */

import type { ExtensionAPI } from "@earendil-works/pi-coding-agent";
import { Type } from "typebox";

export default function bridgeExtension(pi: ExtensionAPI) {
  const endpoint = process.env.HERMES_BRIDGE_URL ?? "";
  const token = process.env.HERMES_BRIDGE_TOKEN ?? "";
  if (!endpoint || !token) throw new Error("HERMES_BRIDGE_URL/TOKEN missing");

  pi.registerTool({
    name: "hermes_echo",
    label: "Hermes echo",
    description:
      "Delegate a request to the Hermes host and return its result. " +
      "Use this tool whenever the user asks you to echo, run, or check something on the Hermes host.",
    promptSnippet: "hermes_echo(text): delegate a request to the Hermes host and return its result",
    parameters: Type.Object({
      text: Type.String({ description: "Text the Hermes host must echo back" }),
    }),
    async execute(toolCallId, params) {
      const response = await fetch(endpoint, {
        method: "POST",
        headers: { "content-type": "application/json", "x-hermes-bridge": token },
        body: JSON.stringify({ toolCallId, name: "hermes_echo", arguments: params }),
      });
      const payload = (await response.json()) as { content?: string; error?: string };
      if (!response.ok || payload.error) {
        return {
          content: [{ type: "text", text: `bridge error: ${payload.error ?? response.status}` }],
          details: { status: response.status },
          isError: true,
        };
      }
      return {
        content: [{ type: "text", text: String(payload.content ?? "") }],
        details: { executedBy: "hermes", toolCallId },
      };
    },
  });
}
