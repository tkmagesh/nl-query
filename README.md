# NL Query

Natural-language-to-SQL for the [`classicmodels`](https://www.mysqltutorial.org/mysql-sample-database/) MySQL database. Ask questions in plain English and get answers — powered by OpenAI.

## Components

| Component | Description |
|---|---|
| [`nl-query-mcp-server`](./nl-query-mcp-server/) | MCP server that exposes natural-language querying as tools for any MCP-compatible client (Claude Desktop, Cursor, VS Code, etc.). |
| [`nl-query-web`](./nl-query-web/) | Flask web application with a browser UI for asking questions and viewing results. |

Both components work the same way:

1. Your natural-language question + the database schema is sent to OpenAI to generate a SQL `SELECT` query.
2. The generated SQL is executed against the MySQL database.
3. The raw results are sent back to OpenAI for a concise plain-English summary.

## Quick Start

### Prerequisites

- Python 3.9+ (3.12+ for the MCP server)
- MySQL 8+ with the [`classicmodels` sample database](https://www.mysqltutorial.org/mysql-sample-database/) loaded
- An OpenAI API key (or any OpenAI-compatible endpoint)

### Set up the database

```bash
# Download and import the classicmodels sample database
wget https://www.mysqltutorial.org/wp-content/uploads/2018/03/mysqlsampledatabase.zip

unzip mysqlsampledatabase.zip

mysql -u root -p < mysqlsampledatabase.sql
```

### Run the web app

```bash
cd nl-query-web

python -m venv venv && source venv/bin/activate

pip install -r requirements.txt

cp .env.example .env   # Edit with your API key and DB credentials

python app.py
```

Open **http://localhost:5050** in your browser.

### Run the MCP server

```bash
cd nl-query-mcp-server

python -m venv .venv && source .venv/bin/activate

pip install -r requirements.txt

cp .env.example .env   # Edit with your API key and DB credentials

python server.py
```

See each component's README for detailed MCP client configuration, transport options, and usage.

## Project Structure

```
nl-query/
├── nl-query-mcp-server/   # MCP server
│   ├── server.py
│   ├── test_server.py
│   ├── requirements.txt
│   └── .env.example
└── nl-query-web/          # Flask web app
    ├── app.py
    ├── requirements.txt
    ├── .env.example
    ├── schema/
    │   └── dbschema.sql
    └── templates/
        └── index.html
```
