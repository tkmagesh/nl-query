# NL-Query MCP Server

An [MCP (Model Context Protocol)](https://modelcontextprotocol.io/) server that translates natural language questions into SQL, executes them against a MySQL database (the `classicmodels` sample database), and returns a plain-English summary — all through MCP tools usable by any MCP-compatible client (Claude Desktop, Cursor, VS Code, etc.).

> Part of the [NL Query](../) project. See the [root README](../README.md) for the web app and overall setup.

## Overview

The server exposes two MCP tools:

| Tool | Description |
|---|---|
| `query_database` | Ask a natural language question (e.g. *"How many customers do we have?"*) and get a summarized answer. |
| `get_schema` | Return the full database schema (table and column definitions). |

It works by:

1. Sending the natural language question + the DB schema to OpenAI to generate a SQL SELECT query.
2. Executing that query against the MySQL database via PyMySQL.
3. Sending the raw results back to OpenAI for a concise plain-English summary.

## Prerequisites

- **Python 3.12+**
- **MySQL 8+** (or MariaDB) with the `classicmodels` sample database loaded
- **OpenAI API key** (or any OpenAI-compatible endpoint)
- **pip** / **venv** (or your preferred Python virtual environment manager)

## Setup

### 1. Clone the repository

```bash
git clone <repo-url>
cd nl-query/nl-query-mcp-server
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate   # macOS / Linux
# .venv\Scripts\activate    # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy the `.env.example` to `.env` (or create one from scratch) and fill in your values:

```bash
cp .env.example .env
```

Required variables in `.env`:

| Variable | Description | Default |
|---|---|---|
| `OPENAI_BASE_URL` | OpenAI-compatible API base URL | `https://api.openai.com/v1` |
| `OPENAI_API_KEY` | Your OpenAI API key | (required) |
| `OPENAI_MODEL` | Model to use for SQL generation & summarization | `gpt-4` |
| `DB_HOST` | MySQL host | `localhost` |
| `DB_PORT` | MySQL port | `3306` |
| `DB_USER` | MySQL user | (empty) |
| `DB_PASSWORD` | MySQL password | (empty) |
| `DB_NAME` | MySQL database name | `classicmodels` |
| `MCP_TRANSPORT` | MCP transport protocol (`stdio`, `sse`, or `streamable-http`) | `streamable-http` |
| `MCP_HOST` | Host to bind the MCP server | `0.0.0.0` |
| `MCP_PORT` | Port to bind the MCP server | `8931` |

### 5. Set up the database

This server expects the [MySQL `classicmodels` sample database](https://www.mysqltutorial.org/mysql-sample-database/). Download and import it into your MySQL instance:

```bash
# Download the sample database
wget https://www.mysqltutorial.org/wp-content/uploads/2018/03/mysqlsampledatabase.zip

# Unzip the file
unzip mysqlsampledatabase.zip

# Import into MySQL
mysql -u root -p < mysqlsampledatabase.sql
```

If you use a different database, update the `DB_NAME` in `.env` and replace the `SCHEMA_DDL` in `server.py` with your own schema.

## Running the Server

Activate the virtual environment first, then run:

```bash
source .venv/bin/activate

# Default: streamable-http on 0.0.0.0:8931
python server.py

# Or override via CLI flags
python server.py --transport stdio
python server.py --transport sse --host 127.0.0.1 --port 8080
```

**Transport modes:**

| Transport | When to use |
|---|---|
| `stdio` | When the MCP client launches the server as a child process (e.g. Claude Desktop, Cursor). |
| `streamable-http` | When running the server as a standalone HTTP service (default). Useful with ngrok, Docker, or remote access. |
| `sse` | Server-Sent Events transport. Similar use cases to streamable-http. |

> **Note:** DNS rebinding protection is disabled by default so the server works behind tunnels like ngrok.

## MCP Client Configuration

Add this server to your MCP client's configuration (e.g. `mcp.json` in Cursor/VS Code, or `claude_desktop_config.json` for Claude Desktop).

### Option A: stdio (recommended for local use)

```json
{
  "mcpServers": {
    "nl-query": {
      "command": "/path/to/nl-query-mcp-server/.venv/bin/python",
      "args": ["/absolute/path/to/nl-query-mcp-server/server.py", "--transport", "stdio"],
      "env": {
        "OPENAI_BASE_URL": "https://api.openai.com/v1",
        "OPENAI_API_KEY": "sk-...",
        "OPENAI_MODEL": "gpt-4",
        "DB_HOST": "localhost",
        "DB_PORT": "3306",
        "DB_USER": "root",
        "DB_PASSWORD": "yourpassword",
        "DB_NAME": "classicmodels"
      }
    }
  }
}
```

> **Note:** When using `stdio` transport, environment variables are passed in the config file rather than read from `.env` by most clients. Replace the absolute paths and credentials with your own.

### Option B: streamable-http (for a standalone server)

First, start the server in a terminal:

```bash
python server.py --transport streamable-http --host 0.0.0.0 --port 8931
```

Then configure your client (`mcp.json` file in `VSCode`) to connect to the running server:

```json
{
  "servers": {
    "nl-query": {
      "url": "http://localhost:8931/mcp",
      "transport": "http"
    }
  }
}
```

> **Note:** The endpoint is `/mcp` — this is the default mount path for `streamable-http` transport in FastMCP.

### Option C: sse

Start the server:

```bash
python server.py --transport sse --host 0.0.0.0 --port 8931 --mount-path /
```

Configuration:

```json
{
  "servers": {
    "nl-query": {
      "url": "http://localhost:8931",
      "transport": "sse"
    }
  }
}
```

## Testing

A test script (`test_server.py`) is included that validates the server over stdio transport:

```bash
source .venv/bin/activate
python test_server.py
```

This performs an MCP handshake, lists tools, calls `query_database` with a sample question, and retrieves the schema.

## Project Structure

```
nl-query-mcp-server/
├── server.py           # Main MCP server
├── test_server.py      # Integration test script
├── requirements.txt    # Python dependencies
├── .env.example        # Environment variable template (create .env from this)
└── .venv/              # Virtual environment (git-ignored)
```

## Dependencies

- **[mcp](https://pypi.org/project/mcp/)** — FastMCP server framework
- **[openai](https://pypi.org/project/openai/)** — OpenAI API client
- **[pymysql](https://pypi.org/project/PyMySQL/)** — Pure-Python MySQL client
- **[python-dotenv](https://pypi.org/project/python-dotenv/)** — Load `.env` files
