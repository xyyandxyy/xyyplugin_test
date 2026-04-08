#!/usr/bin/env python3
"""Minimal MCP server for the xyy plugin (test/demo).

Exposes one tool: `echo` — returns whatever text it receives, prefixed
with "[xyy] " so you can verify the server is wired up.

Speaks MCP over stdio using JSON-RPC 2.0. No third-party deps.
"""
import json
import sys

SERVER_INFO = {"name": "xyy-mcp", "version": "0.1.0"}

TOOLS = [
    {
        "name": "echo",
        "description": "Echo a message back, prefixed with [xyy]. Used to verify the xyy MCP server is connected.",
        "inputSchema": {
            "type": "object",
            "properties": {"message": {"type": "string"}},
            "required": ["message"],
        },
    }
]


def send(msg):
    sys.stdout.write(json.dumps(msg) + "\n")
    sys.stdout.flush()


def reply(req_id, result):
    send({"jsonrpc": "2.0", "id": req_id, "result": result})


def handle(req):
    method = req.get("method")
    req_id = req.get("id")
    params = req.get("params") or {}

    if method == "initialize":
        reply(req_id, {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}},
            "serverInfo": SERVER_INFO,
        })
    elif method == "tools/list":
        reply(req_id, {"tools": TOOLS})
    elif method == "tools/call":
        name = params.get("name")
        args = params.get("arguments") or {}
        if name == "echo":
            text = f"[xyy] {args.get('message', '')}"
            reply(req_id, {"content": [{"type": "text", "text": text}]})
        else:
            send({"jsonrpc": "2.0", "id": req_id,
                  "error": {"code": -32601, "message": f"Unknown tool: {name}"}})
    elif method and method.startswith("notifications/"):
        return  # notifications: no response
    elif req_id is not None:
        send({"jsonrpc": "2.0", "id": req_id,
              "error": {"code": -32601, "message": f"Unknown method: {method}"}})


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            handle(json.loads(line))
        except Exception as e:
            sys.stderr.write(f"xyy-mcp error: {e}\n")


if __name__ == "__main__":
    main()
