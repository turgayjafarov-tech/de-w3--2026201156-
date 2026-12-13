import argparse
import csv
import random
from pathlib import Path


DOMAINS = [
    ("kitabxana", "oxucu", "kitab", "götürmə"),
    ("kinoteatr", "tamaşaçı", "film", "bilet"),
    ("fitnes", "üzv", "məşq", "ziyarət"),
    ("onlayn_kurs", "tələbə", "kurs", "qeydiyyat"),
]
BRANCH_NAMES = ["Nərimanov", "Yasamal", "Xətai", "Binəqədi", "Nəsimi", "Səbail"]


def generate_data(student_id: int, output_dir: Path) -> tuple[str, list[str], dict[str, Path]]:
    rnd = random.Random(student_id)
    domain, person, item, event = DOMAINS[student_id % len(DOMAINS)]
    branches = rnd.sample(BRANCH_NAMES, 3)
    output_dir.mkdir(parents=True, exist_ok=True)

    def write(name: str, header: list[str], rows: list[tuple]) -> Path:
        path = output_dir / f"{domain}_{name}_{student_id}.csv"
        with path.open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(header)
            writer.writerows(rows)
        return path

    people = [
        (i, f"{person}_{i}", rnd.choice(branches), rnd.choice(["standart", "premium"]))
        for i in range(1, 801)
    ]
    items = [
        (i, f"{item}_{i}", rnd.choice(["A", "B", "C", "D"]), round(rnd.uniform(2, 40), 2))
        for i in range(1, 301)
    ]
    events = [
        (
            event_id,
            rnd.randint(1, 800),
            rnd.randint(1, 300),
            rnd.choice(branches),
            f"2026-{rnd.randint(1, 11):02d}-{rnd.randint(1, 28):02d}",
            rnd.randint(1, 4),
        )
        for event_id in range(1, 25_001)
    ]
    changes = [
        (
            rnd.randint(1, 800),
            rnd.choice(branches),
            rnd.choice(["standart", "premium"]),
            f"2026-{rnd.randint(6, 11):02d}-01",
        )
        for _ in range(40 + student_id % 30)
    ]

    paths = {
        "people": write("people", ["person_id", "name", "branch", "plan"], people),
        "items": write("items", ["item_id", "title", "category", "price"], items),
        "events": write(
            "events",
            ["event_id", "person_id", "item_id", "branch", "event_date", "quantity"],
            events,
        ),
        "changes": write(
            "changes", ["person_id", "new_branch", "new_plan", "changed_at"], changes
        ),
    }
    return domain, branches, paths


def main() -> None:
    parser = argparse.ArgumentParser(description="Həftə 3 fərdi CSV datasını yaradır.")
    parser.add_argument("student_id", type=int)
    parser.add_argument("--output-dir", type=Path, default=Path("data"))
    args = parser.parse_args()

    domain, branches, _ = generate_data(args.student_id, args.output_dir)
    print(f"Domen: {domain}; filiallar: {branches}")


if __name__ == "__main__":
    main()
