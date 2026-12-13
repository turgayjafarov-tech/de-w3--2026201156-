import argparse
from pathlib import Path

from sqlalchemy import create_engine, text


def main() -> None:
    parser = argparse.ArgumentParser(description="Analitik sorğuları işə salır və ilk sətirləri göstərir.")
    parser.add_argument("database", type=Path)
    args = parser.parse_args()
    engine = create_engine(f"duckdb:///{args.database.resolve().as_posix()}")

    with engine.connect() as connection:
        for path in sorted(Path("queries").glob("*.sql")):
            if path.name == "07_slow_query_explain.sql":
                continue
            result = connection.execute(text(path.read_text(encoding="utf-8")))
            print(f"\n{path}")
            print(result.keys())
            for row in result.fetchmany(5):
                print(tuple(row))

    engine.dispose()


if __name__ == "__main__":
    main()
