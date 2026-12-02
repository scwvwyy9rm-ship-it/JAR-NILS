#!/usr/bin/env python3
"""DEEPAI-DIRECT-003 — Pi RPC capability probe.

Answers one question with evidence: can the Pi engine carry a *structured*
tool call from a model to an external executor (Hermes), which decides and
executes, and then feed that result back to the same model turn?

Runs entirely locally on a local Ollama model (0 Theos, 0 kr, no DeepAI call).

  python3 tests/pi_rpc_probe.py                     # qwen3-coder:30b
  python3 tests/pi_rpc_probe.py --model qwen3.5:9b

Writes tests/pi-rpc-evidence.json and prints a short summary.
Exit code 0 when the full chain was observed, 1 otherwise.
"""

from __future__ import annotations

import argparse
import json
import os
import queue
import secrets
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / "pi-rpc-evidence.json"
EXTENSION = HERE / "pi-bridge-extension.ts"
TOKEN = secrets.token_hex(16)
CALLS: list[dict] = []


class Bridge(BaseHTTPRequestHandler):
    """The Hermes side: authorises, executes, and returns the tool result."""

    def do_POST(self) -> None:  # noqa: N802
        if self.headers.get("x-hermes-bridge") != TOKEN:
            self.reply(403, {"error": "unauthorised"})
            return
        length = int(self.headers.get("Content-Length") or 0)
        try:
            request = json.loads(self.rfile.read(length).decode())
        except ValueError:
            self.reply(400, {"error": "bad json"})
            return
        name = str(request.get("name") or "")
        args = request.get("arguments") or {}
        call_id = str(request.get("toolCallId") or "")
        # Hermes-owned policy: only declared tools, schema-checked arguments.
        if name != "hermes_echo" or not isinstance(args.get("text"), str):
            CALLS.append({"toolCallId": call_id, "name": name, "arguments": args, "verdict": "denied"})
            self.reply(200, {"error": f"tool {name!r} not permitted"})
            return
        result = f"HERMES-EXECUTED::{args['text']}"
        CALLS.append({"toolCallId": call_id, "name": name, "arguments": args,
                      "verdict": "executed", "result": result})
        self.reply(200, {"content": result})

    def reply(self, status: int, payload: dict) -> None:
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_args) -> None:
        return


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="qwen3.5:9b")
    parser.add_argument("--provider", default="ollama")
    parser.add_argument("--timeout", type=float, default=240)
    args = parser.parse_args()

    server = ThreadingHTTPServer(("127.0.0.1", 0), Bridge)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()

    env = dict(os.environ)
    env["HERMES_BRIDGE_URL"] = f"http://127.0.0.1:{port}/tool"
    env["HERMES_BRIDGE_TOKEN"] = TOKEN

    command = [
        "pi", "--mode", "rpc", "--no-session",
        "--provider", args.provider, "--model", args.model,
        "--no-builtin-tools", "--tools", "hermes_echo",
        "--extension", str(EXTENSION),
    ]
    process = subprocess.Popen(
        command, cwd=str(ROOT), env=env,
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    assert process.stdin and process.stdout

    events: queue.Queue[dict] = queue.Queue()
    raw_stdout: list[str] = []
    stderr_lines: list[str] = []

    def pump() -> None:
        for raw in process.stdout:
            line = raw.decode("utf-8", "replace").strip()
            if not line:
                continue
            raw_stdout.append(line)
            try:
                events.put(json.loads(line))
            except ValueError:
                continue

    def pump_err() -> None:
        if process.stderr:
            for raw in process.stderr:
                stderr_lines.append(raw.decode("utf-8", "replace").rstrip())

    threading.Thread(target=pump, daemon=True).start()
    threading.Thread(target=pump_err, daemon=True).start()

    def send(payload: dict) -> None:
        process.stdin.write((json.dumps(payload) + "\n").encode())
        process.stdin.flush()

    started = time.monotonic()
    send({"id": "p1", "type": "prompt",
          "message": "Call the hermes_echo tool with text exactly 'PING-FROM-PI'. "
                     "Then reply with the exact text the tool returned."})

    timeline: list[dict] = []
    tool_start: dict | None = None
    tool_end: dict | None = None
    final_text = ""
    settled = False
    deadline = started + args.timeout
    while time.monotonic() < deadline:
        try:
            event = events.get(timeout=2)
        except queue.Empty:
            if process.poll() is not None:
                break
            continue
        kind = event.get("type")
        if kind in ("tool_execution_start", "tool_execution_end", "agent_end", "agent_settled"):
            if kind == "tool_execution_start":
                tool_start = event
                timeline.append({"type": kind, "toolCallId": event.get("toolCallId"),
                                 "toolName": event.get("toolName"), "args": event.get("args")})
            elif kind == "tool_execution_end":
                tool_end = event
                timeline.append({"type": kind, "toolCallId": event.get("toolCallId"),
                                 "toolName": event.get("toolName"),
                                 "result": event.get("result"), "isError": event.get("isError")})
            else:
                timeline.append({"type": kind})
                if kind == "agent_settled":
                    settled = True
        elif kind == "message_end":
            message = event.get("message") or {}
            if message.get("role") == "assistant":
                final_text = "".join(
                    str(part.get("text", "")) for part in message.get("content") or []
                    if isinstance(part, dict) and part.get("type") == "text"
                ) or final_text
                calls = message.get("toolCalls") or message.get("tool_calls")
                if calls:
                    timeline.append({"type": "assistant_tool_calls", "toolCalls": calls})
        elif kind == "agent_settled":
            settled = True
            break

    # Give the harness a bounded moment to report that it will not continue.
    settle_deadline = time.monotonic() + 15
    while not settled and time.monotonic() < settle_deadline:
        try:
            event = events.get(timeout=1)
        except queue.Empty:
            continue
        if event.get("type") == "agent_settled":
            settled = True
            timeline.append({"type": "agent_settled"})

    try:
        process.stdin.close()
    except OSError:
        pass
    try:
        process.wait(timeout=15)
    except subprocess.TimeoutExpired:
        process.kill()
    time.sleep(0.2)
    stderr = "\n".join(stderr_lines)
    server.shutdown()

    structured = bool(tool_start and tool_start.get("args") and CALLS)
    returned = bool(tool_end and not tool_end.get("isError")
                    and "HERMES-EXECUTED::PING-FROM-PI" in json.dumps(tool_end.get("result") or {}))
    used = "HERMES-EXECUTED::PING-FROM-PI" in final_text
    ok = structured and returned and used

    evidence = {
        "probe": "DEEPAI-DIRECT-003 Pi RPC tool bridge",
        "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "command": command,
        "provider": args.provider,
        "model": args.model,
        "pi_version": subprocess.run(["pi", "--version"], capture_output=True, text=True).stdout.strip(),
        "chain": {
            "structured_tool_call_observed": structured,
            "external_executor_invocations": CALLS,
            "tool_result_returned_to_harness": returned,
            "result_used_in_final_answer": used,
            "agent_settled": settled,
        },
        "timeline": timeline,
        "final_text": final_text,
        "stdout_line_count": len(raw_stdout),
        "stdout_head": raw_stdout[:3],
        "stderr_tail": stderr.strip().splitlines()[-8:],
        "verdict": "NATIVE_CHAIN_OBSERVED" if ok else "CHAIN_NOT_OBSERVED",
        "cost": "0 Theos / 0 kr (local Ollama model, no DeepAI call)",
    }
    EVIDENCE.write_text(json.dumps(evidence, indent=1), encoding="utf-8")
    EVIDENCE.chmod(0o644)

    print(json.dumps({k: evidence["chain"][k] for k in
                      ("structured_tool_call_observed", "tool_result_returned_to_harness",
                       "result_used_in_final_answer", "agent_settled")}, indent=1))
    print("executor calls:", json.dumps(CALLS, indent=1))
    print("final text:", final_text.strip()[:200])
    print("verdict:", evidence["verdict"])
    if not ok and stderr.strip():
        print("stderr tail:", "\n".join(evidence["stderr_tail"]))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
