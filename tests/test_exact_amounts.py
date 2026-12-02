import contextlib
import io
import json
import os
import tempfile
import unittest
from decimal import Decimal
from unittest import mock

import expense


class ToDecimalCoreTest(unittest.TestCase):
    def test_old_float_and_new_string_formats(self):
        self.assertEqual(expense.to_decimal(0.1), Decimal("0.1"))
        self.assertEqual(expense.to_decimal(120.0), Decimal("120.0"))
        self.assertEqual(expense.to_decimal(80), Decimal("80"))
        self.assertEqual(expense.to_decimal("120.50"), Decimal("120.50"))
        self.assertEqual(expense.to_decimal(0.1) + expense.to_decimal(0.2), Decimal("0.3"))

    def test_parse_amount_is_exact_and_rejects_non_finite(self):
        self.assertEqual(expense.parse_amount("0.1"), Decimal("0.1"))
        self.assertEqual(expense.amount_to_str(expense.parse_amount("1e2")), "100")
        for bad in ("nan", "NaN", "inf", "-Infinity", "0", "-0.01"):
            with self.subTest(amount=bad):
                with self.assertRaisesRegex(ValueError, "金額必須大於 0"):
                    expense.parse_amount(bad)

    def test_format_amount_rounds_half_up(self):
        self.assertEqual(expense.format_amount(Decimal("0.125")), "0.13")
        self.assertEqual(expense.format_amount(Decimal("80")), "80.00")


class ExactAmountCliTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = os.path.join(tmp.name, "e.json")
        self.budget_path = os.path.join(tmp.name, "b.json")
        env = mock.patch.dict(os.environ, {"EXPENSE_FILE": self.path,
                                           "EXPENSE_BUDGET_FILE": self.budget_path})
        env.start()
        self.addCleanup(env.stop)

    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = expense.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def raw(self, path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)

    def write_old_file(self, data):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)

    def test_amount_saved_as_exact_string(self):
        self.run_cli("add", "120.50", "餐飲")
        self.assertEqual(self.raw(self.path)[0]["amount"], "120.50")

    def test_sum_has_no_float_error(self):
        for _ in range(10):
            self.run_cli("add", "0.1", "A", "--date", "2026-11-01")
        rows, total = expense.monthly_stats(expense.load_expenses(self.path), "2026-11")
        self.assertEqual(total, Decimal("1.0"))
        self.assertEqual(rows[0][1], Decimal("1.0"))

    def test_budget_exactly_reached_by_decimals_does_not_warn(self):
        # 用 float 時 0.1 + 0.2 = 0.30000000000000004 會被誤判超出 0.3
        self.run_cli("budget", "set", "A", "0.3")
        self.run_cli("add", "0.1", "A", "--date", "2026-11-01")
        _, _, err = self.run_cli("add", "0.2", "A", "--date", "2026-11-02")
        self.assertEqual(err, "")
        self.assertEqual(self.raw(self.budget_path), {"A": "0.3"})

    def test_reads_old_float_file(self):
        self.write_old_file([
            {"id": 1, "date": "2026-11-01", "amount": 0.1, "category": "A", "note": ""},
            {"id": 2, "date": "2026-11-02", "amount": 0.2, "category": "A", "note": "舊"},
            {"id": 3, "date": "2026-11-03", "amount": 120, "category": "B", "note": ""},
        ])
        code, out, _ = self.run_cli("list")
        self.assertEqual(code, 0)
        self.assertIn("0.10", out)
        code, out, _ = self.run_cli("stats", "--month", "2026-11")
        self.assertEqual(code, 0)
        self.assertEqual(out.strip().splitlines()[-1].split(), ["合計", "3", "120.30"])

    def test_old_file_is_converted_on_next_write(self):
        self.write_old_file([
            {"id": 1, "date": "2026-11-01", "amount": 0.1, "category": "A", "note": ""},
        ])
        self.run_cli("add", "0.2", "A", "--date", "2026-11-02")
        self.assertEqual([e["amount"] for e in self.raw(self.path)], ["0.1", "0.2"])

    def test_reads_old_float_budget_file(self):
        with open(self.budget_path, "w", encoding="utf-8") as f:
            json.dump({"A": 0.3}, f)
        self.run_cli("add", "0.1", "A", "--date", "2026-11-01")
        _, _, err = self.run_cli("add", "0.2", "A", "--date", "2026-11-02")
        self.assertEqual(err, "")

    def test_edit_and_export_keep_exact_value(self):
        self.run_cli("add", "1", "A", "--date", "2026-11-01")
        self.run_cli("edit", "1", "--amount", "19.999")
        out_csv = os.path.join(os.path.dirname(self.path), "o.csv")
        self.run_cli("export", "--output", out_csv)
        with open(out_csv, encoding="utf-8-sig") as f:
            self.assertIn("1,2026-11-01,19.999,A,", f.read())


if __name__ == "__main__":
    unittest.main()
