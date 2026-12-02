import contextlib
import datetime
import io
import json
import os
import tempfile
import unittest
from decimal import Decimal
from unittest import mock

import expense


def rec(id, date, amount, category):
    return {"id": id, "date": date, "amount": Decimal(amount), "category": category, "note": ""}


class BudgetCoreTest(unittest.TestCase):
    def test_warns_only_when_month_total_exceeds_budget(self):
        data = [rec(1, "2026-12-01", "4000", "餐飲"), rec(2, "2026-12-02", "1200", "餐飲"),
                rec(3, "2026-11-30", "9999", "餐飲")]
        self.assertEqual(
            expense.budget_warning(data, {"餐飲": Decimal("5000")}, "餐飲", "2026-12"),
            "提醒：餐飲 2026-12 已花 5200.00，超出預算 5000.00 共 200.00",
        )
        self.assertIsNone(expense.budget_warning(data, {"餐飲": Decimal("5200")}, "餐飲", "2026-12"))
        self.assertIsNone(expense.budget_warning(data, {}, "餐飲", "2026-12"))

    def test_other_categories_do_not_count(self):
        data = [rec(1, "2026-12-01", "4000", "餐飲"), rec(2, "2026-12-02", "4000", "交通")]
        self.assertIsNone(expense.budget_warning(data, {"餐飲": Decimal("5000")}, "餐飲", "2026-12"))


class BudgetCliTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.budget_path = os.path.join(tmp.name, "b.json")
        env = mock.patch.dict(os.environ, {
            "EXPENSE_FILE": os.path.join(tmp.name, "e.json"),
            "EXPENSE_BUDGET_FILE": self.budget_path,
        })
        env.start()
        self.addCleanup(env.stop)

    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = expense.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def test_set_saves_and_overwrites(self):
        code, out, _ = self.run_cli("budget", "set", "餐飲", "5000")
        self.assertEqual(code, 0)
        self.assertIn("已設定 餐飲 每月預算 5000.00", out)
        self.run_cli("budget", "set", "餐飲", "6000")
        self.run_cli("budget", "set", "交通", "1500")
        with open(self.budget_path, encoding="utf-8") as f:
            self.assertEqual(json.load(f), {"餐飲": "6000", "交通": "1500"})

    def test_set_validates(self):
        for args, msg in [(["餐飲", "0"], "金額必須大於 0"), (["餐飲", "x"], "金額必須是數字"),
                          ([" ", "10"], "分類不能空白")]:
            with self.subTest(args=args):
                code, _, err = self.run_cli("budget", "set", *args)
                self.assertEqual(code, 1)
                self.assertIn(msg, err)
        self.assertFalse(os.path.exists(self.budget_path))

    def test_add_over_budget_warns_but_saves(self):
        self.run_cli("budget", "set", "餐飲", "100")
        code, _, err = self.run_cli("add", "60", "餐飲", "--date", "2026-12-01")
        self.assertEqual((code, err), (0, ""))
        code, out, err = self.run_cli("add", "50", "餐飲", "--date", "2026-12-02")
        self.assertEqual(code, 0)
        self.assertIn("已新增支出 #2", out)
        self.assertIn("提醒：餐飲 2026-12 已花 110.00，超出預算 100.00 共 10.00", err)

    def test_exactly_on_budget_does_not_warn(self):
        self.run_cli("budget", "set", "餐飲", "100")
        _, _, err = self.run_cli("add", "100", "餐飲", "--date", "2026-12-01")
        self.assertEqual(err, "")

    def test_budget_is_per_month_of_the_expense(self):
        self.run_cli("budget", "set", "餐飲", "100")
        self.run_cli("add", "90", "餐飲", "--date", "2026-11-30")
        _, _, err = self.run_cli("add", "90", "餐飲", "--date", "2026-12-01")
        self.assertEqual(err, "")

    def test_no_budget_no_warning(self):
        _, _, err = self.run_cli("add", "99999", "餐飲")
        self.assertEqual(err, "")

    def test_list_shows_current_month_usage(self):
        self.run_cli("budget", "set", "餐飲", "100")
        self.run_cli("budget", "set", "交通", "50")
        self.run_cli("add", "130", "餐飲")
        self.run_cli("add", "999", "交通", "--date", "2000-01-01")
        code, out, _ = self.run_cli("budget", "list")
        self.assertEqual(code, 0)
        lines = [l.split() for l in out.strip().splitlines()]
        self.assertEqual(lines[0], [datetime.date.today().strftime("%Y-%m"), "預算使用狀況"])
        self.assertEqual(lines[1], ["分類", "每月預算", "本月已花", "剩餘"])
        self.assertEqual(lines[2], ["交通", "50.00", "0.00", "50.00"])
        self.assertEqual(lines[3], ["餐飲", "100.00", "130.00", "-30.00"])

    def test_list_empty(self):
        _, out, _ = self.run_cli("budget", "list")
        self.assertIn("尚未設定任何預算", out)


if __name__ == "__main__":
    unittest.main()
