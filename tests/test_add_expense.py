import contextlib
import datetime
import io
import json
import os
import tempfile
import unittest
from unittest import mock

import expense


class AddExpenseTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "expenses.json")
        env = mock.patch.dict(os.environ, {"EXPENSE_FILE": self.path})
        env.start()
        self.addCleanup(env.stop)
        self.addCleanup(self.tmp.cleanup)

    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = expense.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def saved(self):
        with open(self.path, encoding="utf-8") as f:
            return json.load(f)

    def test_add_saves_amount_category_note(self):
        code, out, _ = self.run_cli("add", "120", "餐飲", "--note", "午餐")
        self.assertEqual(code, 0)
        self.assertIn("已新增支出 #1", out)
        [e] = self.saved()
        self.assertEqual(e["amount"], "120")
        self.assertEqual(e["category"], "餐飲")
        self.assertEqual(e["note"], "午餐")

    def test_date_defaults_to_today(self):
        self.run_cli("add", "50", "交通")
        self.assertEqual(self.saved()[0]["date"], datetime.date.today().isoformat())

    def test_date_can_be_given(self):
        self.run_cli("add", "50", "交通", "--date", "2026-11-30")
        self.assertEqual(self.saved()[0]["date"], "2026-11-30")

    def test_note_is_optional(self):
        self.run_cli("add", "50", "交通")
        self.assertEqual(self.saved()[0]["note"], "")

    def test_decimal_amount(self):
        self.run_cli("add", "12.5", "飲料")
        self.assertEqual(self.saved()[0]["amount"], "12.5")

    def test_ids_increment_and_data_is_appended(self):
        self.run_cli("add", "10", "A")
        self.run_cli("add", "20", "B")
        data = self.saved()
        self.assertEqual([e["id"] for e in data], [1, 2])
        self.assertEqual([e["category"] for e in data], ["A", "B"])

    def test_creates_file_when_missing(self):
        self.assertFalse(os.path.exists(self.path))
        self.run_cli("add", "10", "A")
        self.assertTrue(os.path.exists(self.path))

    def test_rejects_non_numeric_amount(self):
        code, _, err = self.run_cli("add", "abc", "餐飲")
        self.assertEqual(code, 1)
        self.assertIn("金額必須是數字", err)
        self.assertFalse(os.path.exists(self.path))

    def test_rejects_zero_or_negative_amount(self):
        for bad in ("0", "-5", "nan", "inf"):
            with self.subTest(amount=bad):
                code, _, err = self.run_cli("add", bad, "餐飲")
                self.assertEqual(code, 1)
                self.assertIn("金額必須大於 0", err)
        self.assertFalse(os.path.exists(self.path))

    def test_rejects_blank_category(self):
        code, _, err = self.run_cli("add", "10", "   ")
        self.assertEqual(code, 1)
        self.assertIn("分類不能空白", err)
        self.assertFalse(os.path.exists(self.path))

    def test_rejects_bad_date(self):
        code, _, err = self.run_cli("add", "10", "A", "--date", "2026/12/01")
        self.assertEqual(code, 1)
        self.assertIn("日期格式", err)
        self.assertFalse(os.path.exists(self.path))

    def test_saved_file_keeps_chinese_readable(self):
        self.run_cli("add", "10", "餐飲")
        with open(self.path, encoding="utf-8") as f:
            self.assertIn("餐飲", f.read())


if __name__ == "__main__":
    unittest.main()
