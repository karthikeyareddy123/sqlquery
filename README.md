# Python Text-to-SQL

A command-line application that turns natural-language questions about sample sales data into SQLite `SELECT` queries using the Google Gemini API, then displays the results in a table.

## Requirements

- Python 3.10 or later
- A Gemini API key

## Setup

Open PowerShell in the project folder and create/activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install the project dependencies:

```powershell
python -m pip install -r requirements.txt
```

Create a `.env` file in the project folder with your key:

```dotenv
GEMINI_API_KEY=your_gemini_api_key
```

Replace the placeholder locally. Do not share or commit your actual key.

## Prepare the sample database

Run the database setup script:

```powershell
python create_db.py
```

This creates `sales.db` with `customers` and `orders` tables and sample rows. It inserts or replaces the seeded rows, so running it again refreshes those sample records.

## Run the application

```powershell
python text_to_sql.py
```

Ask a question when prompted, for example:

```text
How many orders are there?
```

The application displays the generated SQL and query results. Enter `schema` to show the database schema again, or `quit` or `exit` to stop.

## Safety notes

- The application is intended to execute read-only `SELECT` queries. Review generated SQL and results before relying on them.
- Keep `.env` private. The API key should be provided through the `GEMINI_API_KEY` environment variable, not hardcoded in source files.
- The SQLite database is local to this project folder.

## Project files

- `text_to_sql.py` — prompts Gemini for SQL, runs the query against SQLite, and prints results.
- `create_db.py` — creates and seeds the sample sales database.
- `requirements.txt` — lists the external Python packages.
