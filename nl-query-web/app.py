import os
import re

import pymysql
from dotenv import load_dotenv
from flask import Flask, render_template, request, jsonify
from openai import OpenAI

load_dotenv()

app = Flask(__name__)

client = OpenAI(
    base_url=os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"),
    api_key=os.getenv("OPENAI_API_KEY", "sk-"),
)
MODEL = os.getenv("OPENAI_MODEL", "gpt-4")

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", 3306)),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "classicmodels"),
}


def get_db():
    """Return a new pymysql connection."""
    return pymysql.connect(
        **DB_CONFIG,
        cursorclass=pymysql.cursors.DictCursor,
    )


def load_schema():
    """Read the database schema from the SQL file and return it as a string."""
    schema_path = os.path.join(
        os.path.dirname(__file__), "schema", "dbschema.sql"
    )
    with open(schema_path) as f:
        return f.read()


SCHEMA_DDL = load_schema()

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


def extract_sql(text):
    """Extract SQL from LLM output, stripping markdown fences if present."""
    text = text.strip()
    # Remove markdown code fences
    if text.startswith("```"):
        text = re.sub(r"^```(?:sql)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    return text.strip()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/query", methods=["POST"])
def query():
    data = request.get_json()
    prompt = data.get("prompt", "").strip()

    if not prompt:
        return jsonify({"error": "Prompt cannot be empty."}), 400

    try:
        # Step 1: Generate SQL from natural language
        sql_response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT.format(SCHEMA_DDL=SCHEMA_DDL)},
                {"role": "user", "content": prompt},
            ],
            temperature=0,
        )
        raw_sql = sql_response.choices[0].message.content.strip()
        sql = extract_sql(raw_sql)

        # Check if the LLM indicated it can't answer
        if sql.startswith("-- NOT_ANSWERABLE"):
            return jsonify({
                "sql": sql,
                "answer": f"I cannot answer that question based on the available database schema. Reason: {sql[len('-- NOT_ANSWERABLE: '):]}",
                "results": [],
            })

        # Step 2: Execute the SQL
        connection = get_db()
        try:
            with connection.cursor() as cursor:
                cursor.execute(sql)
                rows = cursor.fetchmany(200)
                columns = [desc[0] for desc in cursor.description] if cursor.description else []
        finally:
            connection.close()

        # Step 3: Format results as a readable answer
        if not rows:
            answer_text = "The query returned no results."
        else:
            # Build a natural language summary
            sample_rows = []
            for r in rows[:5]:
                sample_rows.append({k: str(v) if v is not None else "NULL" for k, v in r.items()})

            summary_prompt = f"""The following SQL query was executed against a MySQL database:

{sql}

It returned {len(rows)} row(s) with columns: {', '.join(columns)}.

First {len(sample_rows)} row(s) of data:
{sample_rows}

Summarize the results in plain English. Be concise."""
            summary_response = client.chat.completions.create(
                model=MODEL,
                messages=[{"role": "user", "content": summary_prompt}],
                temperature=0,
            )
            answer_text = summary_response.choices[0].message.content.strip()

        return jsonify({
            "sql": sql,
            "answer": answer_text,
            "results": rows[:200],
            "columns": columns,
        })

    except pymysql.Error as e:
        return jsonify({
            "error": f"Database error: {e}",
            "sql": sql if 'sql' in locals() else None,
        }), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=False, host="0.0.0.0", port=5050)
