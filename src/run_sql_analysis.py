"""Run SQL analysis queries and export each result as a CSV file."""

import logging
import re
import sys
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text

sys.path.append(str(Path(__file__).resolve().parents[1]))
from config.config import EXPORTS_DIR, SQL_DIR, get_database_url, setup_logging


SQL_RESULTS_DIR = EXPORTS_DIR / "sql_results"


def parse_named_queries(sql_text: str) -> list[tuple[str, str]]:
    """Split analysis_queries.sql into named SQL queries."""
    pattern = re.compile(r"-- Query \d+:\s*(?P<name>.+?)\n(?P<sql>.*?);", re.DOTALL)
    return [(match.group("name").strip(), match.group("sql").strip() + ";") for match in pattern.finditer(sql_text)]


def filename_from_query_name(query_name: str) -> str:
    """Create a readable CSV file name from a query title."""
    return re.sub(r"[^a-z0-9]+", "_", query_name.lower()).strip("_") + ".csv"


def main() -> None:
    setup_logging()
    SQL_RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    try:
        engine = create_engine(get_database_url())
        sql_text = (SQL_DIR / "analysis_queries.sql").read_text(encoding="utf-8")
        queries = parse_named_queries(sql_text)

        with engine.connect() as connection:
            for query_name, query_sql in queries:
                result = pd.read_sql(text(query_sql), connection)
                output_file = SQL_RESULTS_DIR / filename_from_query_name(query_name)
                result.to_csv(output_file, index=False)
                print(f"\n{query_name}")
                print(result.to_string(index=False))
                print(f"Saved: {output_file}")

        logging.info("SQL analysis completed with %s exported result files.", len(queries))
    except Exception as error:
        logging.exception("SQL analysis failed.")
        print(f"SQL analysis failed: {error}")


if __name__ == "__main__":
    main()
