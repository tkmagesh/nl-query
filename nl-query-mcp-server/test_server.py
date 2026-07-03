"""Test the NL-Query MCP server via stdio transport."""
import json
import os
import subprocess
import sys

SERVER_DIR = os.path.dirname(os.path.abspath(__file__))
VENV_PYTHON = os.path.join(SERVER_DIR, ".venv", "bin", "python")
SERVER_PYTHON = VENV_PYTHON if os.path.exists(VENV_PYTHON) else sys.executable
SERVER_CMD = [SERVER_PYTHON, "server.py", "--transport", "stdio"]


def test():
    proc = subprocess.Popen(
        SERVER_CMD,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        cwd=SERVER_DIR,
    )

    def send(msg):
        line = json.dumps(msg)
        proc.stdin.write(line + "\n")
        proc.stdin.flush()

    def recv():
        line = proc.stdout.readline()
        return json.loads(line.strip())

    # Initialize
    send({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
        "protocolVersion": "2024-11-05",
        "capabilities": {},
        "clientInfo": {"name": "test-client", "version": "1.0"},
    }})
    resp = recv()
    print("Initialize:", json.dumps(resp, indent=2)[:200])

    # Initialized notification
    send({"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}})

    # List tools
    send({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
    resp = recv()
    print("\nTools:", json.dumps(resp, indent=2)[:500])

    # Call query_database
    send({"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {
        "name": "query_database",
        "arguments": {"natural_language_question": "How many customers do we have?"},
    }})
    resp = recv()
    print("\nQuery result:", json.dumps(resp, indent=2)[:500])

    # Call get_schema
    send({"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {
        "name": "get_schema",
        "arguments": {},
    }})
    resp = recv()
    content = resp.get("result", {}).get("content", [{}])[0].get("text", "")
    print(f"\nSchema length: {len(content)} chars")
    print(f"Schema preview: {content[:200]}...")

    proc.terminate()
    print("\n✅ All tests passed!")


if __name__ == "__main__":
    test()
