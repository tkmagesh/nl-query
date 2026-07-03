# NL Query Web

A natural-language-to-SQL web application built with Flask. Ask questions in plain English and get answers from your MySQL database — the app uses OpenAI's API to generate and execute SQL queries on the fly.

> Part of the [NL Query](../) project. See the [root README](../README.md) for the MCP server and overall setup.

## Prerequisites

- **Python 3.9+**
- **MySQL** database (the app expects the [classicmodels](https://www.mysqltutorial.org/mysql-sample-database.aspx/) sample database by default, but you can point it at any MySQL database)
- **OpenAI API key** (or a compatible endpoint)

## Setup

1. **Clone the repository**

   ```bash
   git clone <repo-url>
   cd nl-query/nl-query-web
   ```

2. **Create a virtual environment and install dependencies**

   ```bash
   python -m venv venv
   source venv/bin/activate    # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Configure environment variables**

   Copy the example env file and fill in your values:

   ```bash
   cp .env.example .env
   ```

   Edit `.env` and set:

   | Variable          | Description                                      |
   |-------------------|--------------------------------------------------|
   | `OPENAI_BASE_URL` | OpenAI-compatible API base URL                   |
   | `OPENAI_API_KEY`  | Your API key                                     |
   | `OPENAI_MODEL`    | Model to use (default: `gpt-4`)                  |
   | `DB_HOST`         | MySQL host (default: `localhost`)                |
   | `DB_PORT`         | MySQL port (default: `3306`)                     |
   | `DB_USER`         | MySQL user                                       |
   | `DB_PASSWORD`     | MySQL password                                   |
   | `DB_NAME`         | Target database name (default: `classicmodels`)  |

4. **Ensure your database schema is defined**

   The app reads `schema/dbschema.sql` to provide table/column context to the LLM. If you are using a different database, replace this file with your own schema DDL.

## Run

```bash
python app.py
```

The app starts on **http://localhost:5050**. Open it in your browser, type a question (e.g. *"Show me the top 5 customers by total order value"*), and it will generate the SQL, execute it, and return a plain-English summary of the results.

## Project Structure

```
nl-query-web/
├── app.py              # Flask application entry point
├── requirements.txt    # Python dependencies
├── .env.example        # Environment variable template
├── schema/
│   └── dbschema.sql    # Database DDL used for LLM context
└── templates/
    └── index.html      # Web UI
```
