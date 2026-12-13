import argparse
from pathlib import Path

from sqlalchemy import create_engine


def explain(connection, label: str, query: str) -> None:
    print(f"\n--- {label} ---")
    for row in connection.exec_driver_sql(f"EXPLAIN ANALYZE {query}"):
        print(row[1])


def main() -> None:
    parser = argparse.ArgumentParser(description="Anti-join sorğusunu indeksdən əvvəl və sonra ölçür.")
    parser.add_argument("database", type=Path)
    args = parser.parse_args()
    engine = create_engine(f"duckdb:///{args.database.resolve().as_posix()}")
    query = Path(__file__).with_name("queries").joinpath("07_slow_query_explain.sql")
    query_sql = query.read_text(encoding="utf-8").strip().rstrip(";")

    with engine.begin() as connection:
        connection.exec_driver_sql("DROP INDEX IF EXISTS idx_fact_event_item")
        explain(connection, "İndeksdən əvvəl", query_sql)
        connection.exec_driver_sql("CREATE INDEX idx_fact_event_item ON fact_event(item_sk)")
        explain(connection, "İndeksdən sonra", query_sql)

    engine.dispose()


if __name__ == "__main__":
    main()
