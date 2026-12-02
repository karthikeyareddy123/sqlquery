import os
import re
import sqlite3
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai.errors import ServerError


PROJECT_DIR = Path(__file__).resolve().parent
DB_PATH = PROJECT_DIR / "sales.db"
MODEL_FALLBACKS = (
    "gemini-3.8-flash",
    "gemini-3.6-flash",
    "gemini-3.1-flash-lite",
)
GREEN = "\033[32m"
RED = "\033[31m"
CYAN = "\033[36m"
RESET = "\033[0m"

load_dotenv(PROJECT_DIR / ".env")


def colorize(text: str, color: str) -> str:
    return f"{color}{text}{RESET}"


def get_schema() -> str:
    if not DB_PATH.exists():
        raise FileNotFoundError(f"Database not found: {DB_PATH}. Run create_db.py first.")

    with sqlite3.connect(DB_PATH) as connection:
        tables = connection.execute(
            """
            SELECT sql FROM sqlite_master
            WHERE type = 'table' AND name NOT LIKE 'sqlite_%'
            ORDER BY name
            """
        ).fetchall()
    return "\n\n".join(statement for (statement,) in tables if statement)


def generate_sql(question: str, schema: str | None = None) -> str:
    if schema is None:
        schema = get_schema()

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "your_gemini_api_key_here":
        raise RuntimeError(
            "GEMINI_API_KEY is missing. Add your Gemini API key to the .env file."
        )

    prompt = f"""Convert the question into a SQLite query using this schema:
{schema}

Return only one read-only SELECT statement. Return ONLY SQL, no markdown or explanation.

Question: {question}"""

    client = genai.Client(api_key=api_key)
    last_error = None
    for model in MODEL_FALLBACKS:
        try:
            response = client.models.generate_content(
                model=model,
                contents=prompt,
                config={"temperature": 0},
            )
            break
        except ServerError as error:
            if error.code != 503:
                raise
            last_error = error
            print(f"{model} is busy (503); trying the next Gemini model...")
    else:
        raise RuntimeError(
            "All configured Gemini models are currently unavailable. Please try again later."
        ) from last_error

    if not response.text:
        raise RuntimeError("Gemini returned an empty SQL response.")
    return response.text.strip().removeprefix("```sql").removesuffix("```").strip()


def run_query(sql: str) -> tuple[list[str], list[tuple]]:
    if not re.match(r"^\s*SELECT\b", sql, flags=re.IGNORECASE):
        raise ValueError("Only SELECT queries are allowed.")
    if not DB_PATH.exists():
        raise FileNotFoundError(f"Database not found: {DB_PATH}. Run create_db.py first.")

    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("PRAGMA query_only = ON")
        cursor = connection.execute(sql)
        columns = [description[0] for description in cursor.description]
        return columns, cursor.fetchall()


def format_table(columns: list[str], rows: list[tuple]) -> str:
    values = [[str(value) if value is not None else "NULL" for value in row] for row in rows]
    widths = [
        max([len(column)] + [len(row[index]) for row in values])
        for index, column in enumerate(columns)
    ]
    separator = "+-" + "-+-".join("-" * width for width in widths) + "-+"
    header = "| " + " | ".join(
        column.ljust(widths[index]) for index, column in enumerate(columns)
    ) + " |"
    body = [
        "| " + " | ".join(
            value.ljust(widths[index]) for index, value in enumerate(row)
        ) + " |"
        for row in values
    ]
    return "\n".join([separator, header, separator, *body, separator])


def main() -> None:
    try:
        schema = get_schema()
    except (OSError, sqlite3.Error) as error:
        print(colorize(f"Error: {error}", RED))
        return

    print(colorize("Welcome to the Text-to-SQL console!", CYAN))
    print("Commands: 'schema' to show tables, 'quit' or 'exit' to stop.")
    print(colorize("\nDatabase schema:", CYAN))
    print(schema or "No tables found.")

    while True:
        try:
            question = input("Enter your question: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        command = question.casefold()
        if command in {"quit", "exit"}:
            print("Goodbye!")
            break
        if command == "schema":
            print(colorize(schema or "No tables found.", CYAN))
            continue
        if not question:
            continue

        try:
            sql = generate_sql(question, schema)
            columns, rows = run_query(sql)
            print(colorize(f"SQL: {sql}", GREEN))
            if rows:
                print(colorize(format_table(columns, rows), GREEN))
            else:
                print(colorize("Query succeeded; no rows returned.", GREEN))
        except Exception as error:
            print(colorize(f"Error: {error}", RED))


if __name__ == "__main__":
    main()
