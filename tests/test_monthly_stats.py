import contextlib
import datetime
import io
import os
import tempfile
import unittest
from decimal import Decimal
from unittest import mock

import expense


def rec(id, date, amount, category):
    return {"id": id, "date": date, "amount": Decimal(amount), "category": category, "note": ""}


class MonthlyStatsCoreTest(unittest.TestCase):
    def test_totals_per_category_and_month_total(self):
        data = [rec(1, "2026-12-01", "100", "餐飲"), rec(2, "2026-12-02", "50", "交通"),
                rec(3, "2026-12-03", "30", "餐飲"), rec(4, "2026-11-30", "999", "餐飲")]
        rows, total = expense.monthly_stats(data, "2026-12")
        self.assertEqual(rows, [("餐飲", Decimal("130"), 2), ("交通", Decimal("50"), 1)])
        self.assertEqual(total, Decimal("180"))


class StatsCliTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        env = mock.patch.dict(os.environ, {"EXPENSE_FILE": os.path.join(tmp.name, "e.json")})
        env.start()
        self.addCleanup(env.stop)

    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = expense.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def test_stats_for_given_month(self):
        self.run_cli("add", "100", "餐飲", "--date", "2026-11-01")
        self.run_cli("add", "50", "交通", "--date", "2026-11-02")
        self.run_cli("add", "30", "餐飲", "--date", "2026-11-03")
        self.run_cli("add", "999", "餐飲", "--date", "2026-12-01")
        code, out, _ = self.run_cli("stats", "--month", "2026-11")
        self.assertEqual(code, 0)
        lines = [l.split() for l in out.strip().splitlines()]
        self.assertEqual(lines[0], ["2026-11", "支出統計"])
        self.assertEqual(lines[1], ["分類", "筆數", "總額"])
        self.assertEqual(lines[2], ["餐飲", "2", "130.00"])
        self.assertEqual(lines[3], ["交通", "1", "50.00"])
        self.assertEqual(lines[4], ["合計", "3", "180.00"])

    def test_stats_defaults_to_current_month(self):
        today = datetime.date.today()
        self.run_cli("add", "40", "餐飲")
        self.run_cli("add", "70", "交通", "--date", "2000-01-01")
        _, out, _ = self.run_cli("stats")
        self.assertIn(today.strftime("%Y-%m") + " 支出統計", out)
        self.assertIn("40.00", out)
        self.assertNotIn("70.00", out)

    def test_stats_sum_is_exact(self):
        self.run_cli("add", "0.1", "A", "--date", "2026-11-01")
        self.run_cli("add", "0.2", "A", "--date", "2026-11-02")
        _, out, _ = self.run_cli("stats", "--month", "2026-11")
        self.assertIn("0.30", out)

    def test_stats_empty_month(self):
        code, out, _ = self.run_cli("stats", "--month", "2026-10")
        self.assertEqual(code, 0)
        self.assertIn("2026-10 沒有支出紀錄", out)

    def test_stats_bad_month(self):
        code, _, err = self.run_cli("stats", "--month", "202611")
        self.assertEqual(code, 1)
        self.assertIn("月份格式", err)


if __name__ == "__main__":
    unittest.main()
