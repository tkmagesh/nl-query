import argparse
import os
import re

import pymysql
from dotenv import load_dotenv
from mcp.server import FastMCP
from mcp.server.fastmcp.server import TransportSecuritySettings
from openai import OpenAI

# Load .env from this server's own directory
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

# ── Configuration ──────────────────────────────────────────────────────────

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", 3306)),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "classicmodels"),
}

openAI_client = OpenAI(
    base_url=os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"),
    api_key=os.getenv("OPENAI_API_KEY", "sk-"),
)
MODEL = os.getenv("OPENAI_MODEL", "gpt-4")

# ── Schema loading ──────────────────────────────────────────────────────────


def load_schema():
    """Load the database schema from all .sql files in the schema/ directory."""
    schema_dir = os.path.join(os.path.dirname(__file__), "schema")
    parts = []
    for fname in sorted(os.listdir(schema_dir)):
        if fname.endswith(".sql"):
            with open(os.path.join(schema_dir, fname), "r") as f:
                parts.append(f.read().strip())
    return "\n\n".join(parts).strip()

SYSTEM_PROMPT = """You are a SQL expert. Given a MySQL database schema and a natural language question, generate a MySQL SELECT query that answers the question.

Rules:
- Output ONLY the SQL query, nothing else — no markdown, no explanation, no backticks.
- Use only the tables and columns defined in the schema.
- Use MySQL-compatible syntax.
- If the question cannot be answered with the schema, output: -- NOT_ANSWERABLE: <reason>
- Use LIMIT for large result sets (max 200 rows).
- Use proper JOINs where needed.

Schema:
{SCHEMA_DDL}"""


# ── Helpers ────────────────────────────────────────────────────────────────


def get_db():
    return pymysql.connect(**DB_CONFIG, cursorclass=pymysql.cursors.DictCursor)


def extract_sql(text):
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:sql)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    return text.strip()


# ── MCP Server ─────────────────────────────────────────────────────────────

mcp = FastMCP("nl-query", instructions="Natural-language querying of the classicmodels MySQL database.")

# Disable DNS rebinding protection so ngrok/tunnel hosts work
mcp.settings.transport_security = TransportSecuritySettings(
    enable_dns_rebinding_protection=False,
)


@mcp.tool()
def query_database(natural_language_question: str) -> str:
    """Ask a natural-language question about the classicmodels database and get a plain-English answer.

    Args:
        natural_language_question: The question in plain English, e.g. "How many customers do we have?" or "Which products have the highest quantity in stock?"
    """
    prompt = natural_language_question.strip()
    if not prompt:
        return "Error: Question cannot be empty."

    try:
        # Step 1: Generate SQL
        sql_response = openAI_client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT.format(SCHEMA_DDL=load_schema())},
                {"role": "user", "content": prompt},
            ],
            temperature=0,
        )
        raw_sql = sql_response.choices[0].message.content.strip()
        sql = extract_sql(raw_sql)

        if sql.startswith("-- NOT_ANSWERABLE"):
            reason = sql[len("-- NOT_ANSWERABLE: "):]
            return f"Cannot answer: {reason}"

        # Step 2: Execute SQL
        connection = get_db()
        try:
            with connection.cursor() as cursor:
                cursor.execute(sql)
                rows = cursor.fetchmany(200)
                columns = [desc[0] for desc in cursor.description] if cursor.description else []
        finally:
            connection.close()

        if not rows:
            return "The query returned no results."

        # Step 3: Summarize
        sample_rows = []
        for r in rows[:5]:
            sample_rows.append({k: str(v) if v is not None else "NULL" for k, v in r.items()})

        summary_prompt = f"""The following SQL query was executed against a MySQL database:

{sql}

It returned {len(rows)} row(s) with columns: {', '.join(columns)}.

First {len(sample_rows)} row(s) of data:
{sample_rows}

Summarize the results in plain English. Be concise."""
        summary_response = openAI_client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": summary_prompt}],
            temperature=0,
        )
        answer = summary_response.choices[0].message.content.strip()

        return answer

    except pymysql.Error as e:
        return f"Database error: {e}"
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def get_schema() -> str:
    """Return the database schema (table and column definitions) for reference."""
    return load_schema()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="NL-Query MCP server")
    parser.add_argument(
        "--transport",
        choices=["stdio", "sse", "streamable-http"],
        default=os.getenv("MCP_TRANSPORT", "streamable-http"),
        help="Transport protocol (default: streamable-http)",
    )
    parser.add_argument(
        "--host",
        default=os.getenv("MCP_HOST", "0.0.0.0"),
        help="Host to bind (default: 0.0.0.0)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=int(os.getenv("MCP_PORT", "8931")),
        help="Port to bind (default: 8931)",
    )
    parser.add_argument(
        "--mount-path",
        default=None,
        help="Mount path for SSE transport",
    )
    args = parser.parse_args()

    mcp.settings.host = args.host
    mcp.settings.port = args.port

    try:
        mcp.run(transport=args.transport, mount_path=args.mount_path)
    except KeyboardInterrupt:
        pass
