# Versioner och API-ytor

Verifierat på arbetsmaskinen 2026-12-02.

## Pi

| Post | Värde |
|---|---|
| Paket | `@earendil-works/pi-coding-agent` |
| Version | **1.7.0** |
| Binär | `pi` (Node >= 22.19) |
| Licens | MIT |
| Upstream | https://github.com/earendil-works/pi (`packages/coding-agent`) |
| Dokumentation | https://pi.dev/docs/latest/ · paketets `docs/` |
| Modellager | `@earendil-works/pi-ai` **1.7.0** (separat paket, samma version) |
| Schemabibliotek | `typebox` 1.3.27 (för `parameters`) |
| Beroenden i modellagret | `openai`, `@anthropic-ai/sdk`, `@google/genai`, `@aws-sdk/client-bedrock-runtime` |
| API-typer | `openai-completions`, `anthropic-messages`, `google-generative-ai` |

Referenspunkt: en kommersiell app (DeepAI Code 0.3.56) buntar Pi **1.3.0**.
Versionen är inte utbytbar utan vidare; API-ytor kan skilja mellan 1.3 och 1.7.

## Gränssnitt som undersöktes

| Yta | Start | Anmärkning |
|---|---|---|
| CLI | `pi [options] [--] [@files] [messages]` | `--mode text\|json\|rpc`, `--print` |
| RPC | `pi --mode rpc --no-session` | JSONL på stdin/stdout; händelser på stdout, diagnostik på stderr |
| SDK | `createAgentSession({ ... })` | In-process (Node/Bun), `@earendil-works/pi-coding-agent` |
| Extensions | `pi -e ./ext.ts`, `~/.pi/agent/extensions/` | `pi.registerTool`, `pi.on(...)`, `pi.exec` |
| MCP | `pi mcp add ...`, `mcp.json` | stdio eller streamable HTTP; verktyg som `mcp__<server>__<tool>` |
| ACP | `session/new` med `mcpServers` | Pi kan agera ACP-agent |

## RPC-kommandon (urval, 1.7.0)

`prompt`, `steer`, `follow_up`, `abort`, `clear_queue`, `new_session`,
`get_state`, `get_messages`, `set_model`, `cycle_model`,
`get_available_models`, `set_thinking_level`, `compact`, `set_auto_compaction`,
`set_auto_retry`, `abort_retry`, `bash`, `abort_bash`, `get_session_stats`,
`export_html`, `switch_session`, `fork`, `clone`, `get_entries`, `get_tree`,
`get_last_assistant_text`, `set_session_name`, `get_commands`.

**Viktigt:** det finns **inget** `set_tools`/`tools`-kommando. Verktygsuppsättningen
bestäms vid start (`--tools`, `-e`, MCP) eller av en extension under körning.

## Händelser (RPC/JSON)

`agent_start`, `turn_start`, `message_start`, `message_update`, `message_end`,
`tool_execution_start`, `tool_execution_update`, `tool_execution_end`,
`agent_end`, `agent_settled`, `queue_update`, `compaction_*`, `retry_*`.

`message_end` är den auktoritativa färdiga meddelandeposten.
`agent_end` betyder att en lågnivåkörning tog slut; `agent_settled` betyder att
Pi inte kommer att fortsätta automatiskt (retries, köade meddelanden, kompaktion).

## Källor

- https://github.com/earendil-works/pi
- https://pi.dev/docs/latest/providers
- Paketets `docs/sdk.md`, `docs/rpc.md`, `docs/rpc-commands.md`, `docs/json.md`,
  `docs/extensions.md`, `docs/mcp.md`
