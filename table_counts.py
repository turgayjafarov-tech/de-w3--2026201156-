from pathlib import Path

from sqlalchemy import create_engine


DATABASE = Path(__file__).with_name("kitabxana_2026201156.duckdb")
TABLES = (
    "dim_date",
    "dim_branch",
    "dim_item",
    "dim_person",
    "stg_person_change",
    "fact_event",
)


def main() -> None:
    engine = create_engine(f"duckdb:///{DATABASE.as_posix()}")
    try:
        with engine.connect() as connection:
            for table in TABLES:
                count = connection.exec_driver_sql(f"SELECT COUNT(*) FROM {table}").scalar_one()
                print(f"{table}: {count} rows")
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
