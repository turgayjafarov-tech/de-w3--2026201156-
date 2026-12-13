import argparse
import csv
from datetime import date, timedelta
from pathlib import Path

from sqlalchemy import create_engine, text

from gen_w3 import generate_data

BASE_DATE = date(2026, 1, 1)
OPEN_END = date(9999, 12, 31)


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def date_key(value: date) -> int:
    return value.year * 10000 + value.month * 100 + value.day


def build_person_versions(
    people: list[dict[str, str]], changes: list[dict[str, str]], branch_keys: dict[str, int]
) -> tuple[list[dict], dict[int, list[dict]]]:
    changes_by_person: dict[int, list[tuple[date, int, str, str]]] = {}
    for row_number, row in enumerate(changes):
        changes_by_person.setdefault(int(row["person_id"]), []).append(
            (
                date.fromisoformat(row["changed_at"]),
                row_number,
                row["new_branch"],
                row["new_plan"],
            )
        )

    versions: list[dict] = []
    versions_by_person: dict[int, list[dict]] = {}
    for person in people:
        person_id = int(person["person_id"])
        timeline = sorted(changes_by_person.get(person_id, []))
        # If multiple changes for the same day occur, the final source row wins.
        daily_changes: dict[date, tuple[str, str]] = {}
        for changed_at, _, branch, plan in timeline:
            daily_changes[changed_at] = (branch, plan)

        current_branch, current_plan = person["branch"], person["plan"]
        current_from = BASE_DATE
        person_versions: list[dict] = []
        for changed_at, (new_branch, new_plan) in sorted(daily_changes.items()):
            if (new_branch, new_plan) == (current_branch, current_plan):
                continue
            person_versions.append(
                {
                    "person_id": person_id,
                    "name": person["name"],
                    "branch_sk": branch_keys[current_branch],
                    "plan": current_plan,
                    "valid_from": current_from,
                    "valid_to": changed_at,
                    "is_current": False,
                }
            )
            current_branch, current_plan = new_branch, new_plan
            current_from = changed_at
        person_versions.append(
            {
                "person_id": person_id,
                "name": person["name"],
                "branch_sk": branch_keys[current_branch],
                "plan": current_plan,
                "valid_from": current_from,
                "valid_to": OPEN_END,
                "is_current": True,
            }
        )
        versions_by_person[person_id] = person_versions
        versions.extend(person_versions)

    for person_sk, version in enumerate(versions, start=1):
        version["person_sk"] = person_sk
    return versions, versions_by_person


def main() -> None:
    parser = argparse.ArgumentParser(description="CSV fayllarını DuckDB ulduz sxeminə yükləyir.")
    parser.add_argument("student_id", type=int)
    parser.add_argument("--output-dir", type=Path, default=Path("data"))
    parser.add_argument("--database", type=Path)
    args = parser.parse_args()

    domain, branches, paths = generate_data(args.student_id, args.output_dir)
    database = args.database or Path(f"{domain}_{args.student_id}.duckdb")
    database.parent.mkdir(parents=True, exist_ok=True)
    engine = create_engine(f"duckdb:///{database.resolve().as_posix()}")

    people = read_csv(paths["people"])
    items = read_csv(paths["items"])
    events = read_csv(paths["events"])
    changes = read_csv(paths["changes"])
    branch_keys = {name: key for key, name in enumerate(sorted(branches), start=1)}
    versions, versions_by_person = build_person_versions(people, changes, branch_keys)

    with engine.begin() as connection:
        for table in (
            "fact_event",
            "stg_person_change",
            "dim_person",
            "dim_item",
            "dim_branch",
            "dim_date",
        ):
            connection.exec_driver_sql(f"DROP TABLE IF EXISTS {table}")
        schema_path = Path(__file__).with_name("schema.sql")
        for statement in schema_path.read_text(encoding="utf-8").split(";"):
            if statement.strip():
                connection.exec_driver_sql(statement)

        connection.execute(
            text("INSERT INTO dim_branch (branch_sk, branch_name) VALUES (:branch_sk, :branch_name)"),
            [{"branch_sk": key, "branch_name": name} for name, key in branch_keys.items()],
        )
        connection.execute(
            text(
                "INSERT INTO stg_person_change "
                "(source_change_id, person_id, new_branch_sk, new_plan, changed_at) "
                "VALUES (:source_change_id, :person_id, :new_branch_sk, :new_plan, :changed_at)"
            ),
            [
                {
                    "source_change_id": source_change_id,
                    "person_id": int(row["person_id"]),
                    "new_branch_sk": branch_keys[row["new_branch"]],
                    "new_plan": row["new_plan"],
                    "changed_at": date.fromisoformat(row["changed_at"]),
                }
                for source_change_id, row in enumerate(changes, start=1)
            ],
        )
        item_keys = {int(row["item_id"]): index for index, row in enumerate(items, start=1)}
        connection.execute(
            text(
                "INSERT INTO dim_item (item_sk, source_item_id, title, category, price) "
                "VALUES (:item_sk, :source_item_id, :title, :category, :price)"
            ),
            [
                {
                    "item_sk": item_keys[int(row["item_id"])],
                    "source_item_id": int(row["item_id"]),
                    "title": row["title"],
                    "category": row["category"],
                    "price": float(row["price"]),
                }
                for row in items
            ],
        )

        connection.execute(
            text(
                "INSERT INTO dim_person "
                "(person_sk, person_id, name, branch_sk, plan, valid_from, valid_to, is_current) "
                "VALUES (:person_sk, :person_id, :name, :branch_sk, :plan, "
                ":valid_from, :valid_to, :is_current)"
            ),
            versions,
        )

        event_dates = [date.fromisoformat(row["event_date"]) for row in events]
        first_date, last_date = min(event_dates), max(event_dates)
        dates: list[date] = []
        current_date = first_date
        while current_date <= last_date:
            dates.append(current_date)
            current_date += timedelta(days=1)
        connection.execute(
            text(
                "INSERT INTO dim_date "
                "(date_sk, full_date, year_num, month_num, day_num, quarter_num, month_start) "
                "VALUES (:date_sk, :full_date, :year_num, :month_num, :day_num, "
                ":quarter_num, :month_start)"
            ),
            [
                {
                    "date_sk": date_key(value),
                    "full_date": value,
                    "year_num": value.year,
                    "month_num": value.month,
                    "day_num": value.day,
                    "quarter_num": (value.month - 1) // 3 + 1,
                    "month_start": value.replace(day=1),
                }
                for value in dates
            ],
        )

        person_version_keys = {
            person_id: sorted(person_rows, key=lambda version: version["valid_from"])
            for person_id, person_rows in versions_by_person.items()
        }
        fact_rows = []
        for row in events:
            event_date = date.fromisoformat(row["event_date"])
            person_versions = person_version_keys[int(row["person_id"])]
            person_version = next(
                version
                for version in person_versions
                if version["valid_from"] <= event_date < version["valid_to"]
            )
            item_id = int(row["item_id"])
            item = items[item_id - 1]
            fact_rows.append(
                {
                    "event_id": int(row["event_id"]),
                    "date_sk": date_key(event_date),
                    "person_sk": person_version["person_sk"],
                    "item_sk": item_keys[item_id],
                    "event_branch_sk": branch_keys[row["branch"]],
                    "quantity": int(row["quantity"]),
                    "unit_price": float(item["price"]),
                }
            )
        connection.execute(
            text(
                "INSERT INTO fact_event "
                "(event_id, date_sk, person_sk, item_sk, event_branch_sk, quantity, unit_price) "
                "VALUES (:event_id, :date_sk, :person_sk, :item_sk, :event_branch_sk, "
                ":quantity, :unit_price)"
            ),
            fact_rows,
        )

        counts = {
            table: connection.exec_driver_sql(f"SELECT COUNT(*) FROM {table}").scalar_one()
            for table in (
                "dim_date",
                "dim_branch",
                "dim_item",
                "dim_person",
                "stg_person_change",
                "fact_event",
            )
        }

    print(f"Domen: {domain}; ID: {args.student_id}; filiallar: {', '.join(sorted(branches))}")
    print(f"Database: {database}")
    for table, count in counts.items():
        print(f"{table}: {count}")
    engine.dispose()


if __name__ == "__main__":
    main()
