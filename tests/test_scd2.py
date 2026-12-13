import unittest
from datetime import date

from load_data import OPEN_END, build_person_versions


class BuildPersonVersionsTests(unittest.TestCase):
    def test_collapses_same_day_changes_and_preserves_history(self):
        people = [
            {
                "person_id": "7",
                "name": "oxucu_7",
                "branch": "Nərimanov",
                "plan": "standart",
            }
        ]
        changes = [
            {
                "person_id": "7",
                "new_branch": "Səbail",
                "new_plan": "premium",
                "changed_at": "2026-06-01",
            },
            {
                "person_id": "7",
                "new_branch": "Yasamal",
                "new_plan": "premium",
                "changed_at": "2026-06-01",
            },
            {
                "person_id": "7",
                "new_branch": "Yasamal",
                "new_plan": "premium",
                "changed_at": "2026-07-01",
            },
        ]

        versions, by_person = build_person_versions(
            people,
            changes,
            {"Nərimanov": 1, "Səbail": 2, "Yasamal": 3},
        )

        self.assertEqual(len(versions), 2)
        self.assertEqual(
            [(row["valid_from"], row["valid_to"]) for row in by_person[7]],
            [(date(2026, 1, 1), date(2026, 6, 1)), (date(2026, 6, 1), OPEN_END)],
        )
        self.assertEqual(by_person[7][1]["branch_sk"], 3)
        self.assertTrue(by_person[7][1]["is_current"])
        self.assertFalse(by_person[7][0]["is_current"])


if __name__ == "__main__":
    unittest.main()
