import contextlib
import io
import os
import tempfile
import unittest
from unittest import mock

import expense


def rec(id, date, amount=10.0, category="A", note=""):
    return {"id": id, "date": date, "amount": amount, "category": category, "note": note}


class ListExpensesCoreTest(unittest.TestCase):
    def test_sorted_by_date_then_id(self):
        data = [rec(1, "2026-12-02"), rec(2, "2026-11-30"), rec(3, "2026-12-02"), rec(4, "2026-12-01")]
        self.assertEqual([e["id"] for e in expense.list_expenses(data)], [2, 4, 1, 3])

    def test_filter_by_month(self):
        data = [rec(1, "2026-12-02"), rec(2, "2026-11-30"), rec(3, "2025-12-15")]
        self.assertEqual([e["id"] for e in expense.list_expenses(data, "2026-12")], [1])

    def test_month_filter_does_not_match_prefix_of_other_fields(self):
        data = [rec(1, "2026-01-05"), rec(2, "2026-10-05")]
        self.assertEqual([e["id"] for e in expense.list_expenses(data, "2026-01")], [1])

    def test_parse_month_rejects_bad_format(self):
        for bad in ("2026/12", "2026-13", "2026-1", "12-2026", "abc"):
            with self.subTest(month=bad):
                with self.assertRaises(ValueError):
                    expense.parse_month(bad)


class ListCliTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = os.path.join(tmp.name, "expenses.json")
        env = mock.patch.dict(os.environ, {"EXPENSE_FILE": self.path})
        env.start()
        self.addCleanup(env.stop)

    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = expense.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def test_list_prints_table_in_date_order(self):
        self.run_cli("add", "120", "餐飲", "--note", "午餐", "--date", "2026-12-02")
        self.run_cli("add", "80", "交通", "--date", "2026-12-01")
        code, out, _ = self.run_cli("list")
        self.assertEqual(code, 0)
        lines = out.strip().splitlines()
        self.assertEqual(lines[0].split(), ["ID", "日期", "分類", "金額", "備註"])
        self.assertEqual(lines[1].split(), ["2", "2026-12-01", "交通", "80.00"])
        self.assertEqual(lines[2].split(), ["1", "2026-12-02", "餐飲", "120.00", "午餐"])

    def test_amount_column_is_right_aligned_with_chinese(self):
        self.run_cli("add", "5", "AB", "--date", "2026-12-01")
        self.run_cli("add", "1234.5", "餐飲", "--date", "2026-12-02")
        _, out, _ = self.run_cli("list")
        lines = out.splitlines()
        ends = [
            expense.display_width(line[: line.index(amount) + len(amount)])
            for line, amount in zip(lines, ["金額", "5.00", "1234.50"])
        ]
        self.assertEqual(len(set(ends)), 1, out)

    def test_list_with_month(self):
        self.run_cli("add", "1", "A", "--date", "2026-11-30")
        self.run_cli("add", "2", "B", "--date", "2026-12-01")
        _, out, _ = self.run_cli("list", "--month", "2026-11")
        self.assertIn("2026-11-30", out)
        self.assertNotIn("2026-12-01", out)

    def test_list_empty(self):
        code, out, _ = self.run_cli("list")
        self.assertEqual(code, 0)
        self.assertIn("沒有支出紀錄", out)

    def test_list_empty_month(self):
        self.run_cli("add", "1", "A", "--date", "2026-11-30")
        _, out, _ = self.run_cli("list", "--month", "2026-10")
        self.assertIn("沒有支出紀錄（2026-10）", out)

    def test_list_bad_month(self):
        code, _, err = self.run_cli("list", "--month", "2026/11")
        self.assertEqual(code, 1)
        self.assertIn("月份格式", err)


if __name__ == "__main__":
    unittest.main()
