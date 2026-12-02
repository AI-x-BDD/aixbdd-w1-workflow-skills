import contextlib
import io
import json
import os
import tempfile
import unittest
from decimal import Decimal
from unittest import mock

import expense


class DeleteCoreTest(unittest.TestCase):
    def test_delete_removes_only_that_record(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "e.json")
            expense.add_expense(path, Decimal("10"), "A")
            expense.add_expense(path, Decimal("20"), "B")
            removed = expense.delete_expense(path, 1)
            self.assertEqual(removed["category"], "A")
            self.assertEqual([e["id"] for e in expense.load_expenses(path)], [2])


class EditDeleteCliTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = os.path.join(tmp.name, "expenses.json")
        env = mock.patch.dict(os.environ, {"EXPENSE_FILE": self.path})
        env.start()
        self.addCleanup(env.stop)
        self.run_cli("add", "120", "餐飲", "--note", "午餐", "--date", "2026-12-02")
        self.run_cli("add", "80", "交通", "--date", "2026-12-01")

    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = expense.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def saved(self):
        with open(self.path, encoding="utf-8") as f:
            return {e["id"]: e for e in json.load(f)}

    def raw(self):
        with open(self.path, encoding="utf-8") as f:
            return f.read()

    def test_edit_only_changes_given_fields(self):
        code, out, _ = self.run_cli("edit", "1", "--amount", "150")
        self.assertEqual(code, 0)
        self.assertIn("已修改支出 #1", out)
        e = self.saved()[1]
        self.assertEqual(e["amount"], "150")
        self.assertEqual((e["category"], e["note"], e["date"]), ("餐飲", "午餐", "2026-12-02"))
        self.assertEqual(self.saved()[2]["amount"], "80")

    def test_edit_all_fields(self):
        self.run_cli("edit", "2", "--amount", "90", "--category", "計程車",
                     "--note", "加班", "--date", "2026-11-30")
        e = self.saved()[2]
        self.assertEqual((e["amount"], e["category"], e["note"], e["date"]),
                         ("90", "計程車", "加班", "2026-11-30"))

    def test_edit_can_clear_note(self):
        self.run_cli("edit", "1", "--note", "")
        self.assertEqual(self.saved()[1]["note"], "")

    def test_edit_requires_a_field(self):
        before = self.raw()
        code, _, err = self.run_cli("edit", "1")
        self.assertEqual(code, 1)
        self.assertIn("至少要指定一個", err)
        self.assertEqual(self.raw(), before)

    def test_edit_validates_like_add(self):
        before = self.raw()
        for args, msg in [(["--amount", "-1"], "金額必須大於 0"),
                          (["--amount", "x"], "金額必須是數字"),
                          (["--category", " "], "分類不能空白"),
                          (["--date", "2026/01/01"], "日期格式")]:
            with self.subTest(args=args):
                code, _, err = self.run_cli("edit", "1", *args)
                self.assertEqual(code, 1)
                self.assertIn(msg, err)
        self.assertEqual(self.raw(), before)

    def test_edit_unknown_id(self):
        before = self.raw()
        code, _, err = self.run_cli("edit", "99", "--amount", "1")
        self.assertEqual(code, 1)
        self.assertIn("找不到 id 為 99", err)
        self.assertEqual(self.raw(), before)

    def test_delete_prints_deleted_record(self):
        code, out, _ = self.run_cli("delete", "1")
        self.assertEqual(code, 0)
        self.assertIn("已刪除支出 #1：2026-12-02 餐飲 120.00（午餐）", out)
        self.assertEqual(list(self.saved()), [2])

    def test_delete_unknown_id(self):
        before = self.raw()
        code, _, err = self.run_cli("delete", "99")
        self.assertEqual(code, 1)
        self.assertIn("找不到 id 為 99", err)
        self.assertEqual(self.raw(), before)

    def test_list_after_delete(self):
        self.run_cli("delete", "2")
        _, out, _ = self.run_cli("list")
        self.assertNotIn("交通", out)
        self.assertIn("餐飲", out)


if __name__ == "__main__":
    unittest.main()
