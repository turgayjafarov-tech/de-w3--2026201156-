import argparse
from pathlib import Path

from sqlalchemy import create_engine, text


def main() -> None:
    parser = argparse.ArgumentParser(description="Yalnız bu tapşırığın lokal DuckDB bazası üçün demo.")
    parser.add_argument("database", type=Path)
    args = parser.parse_args()
    engine = create_engine(f"duckdb:///{args.database.resolve().as_posix()}")
    user_input = "x' OR '1'='1"

    with engine.connect() as connection:
        unsafe_sql = (
            "SELECT branch_name FROM dim_branch "
            f"WHERE branch_name = '{user_input}' ORDER BY branch_name"
        )
        unsafe_rows = connection.exec_driver_sql(unsafe_sql).fetchall()
        safe_rows = connection.execute(
            text("SELECT branch_name FROM dim_branch WHERE branch_name = :branch_name"),
            {"branch_name": user_input},
        ).fetchall()

    print(f"Giriş: {user_input!r}")
    print(f"Sətir birləşdirməsi ilə qaytarılan filiallar ({len(unsafe_rows)}): {unsafe_rows}")
    print(f"Parametrli sorğu ilə qaytarılan sətirlər ({len(safe_rows)}): {safe_rows}")
    engine.dispose()


if __name__ == "__main__":
    main()
