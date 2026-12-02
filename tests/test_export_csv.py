import contextlib
import csv
import io
import os
import tempfile
import unittest
from decimal import Decimal
from unittest import mock

import expense


def rec(id, date, amount, category, note=""):
    return {"id": id, "date": date, "amount": amount, "category": category, "note": note}


class ExportCoreTest(unittest.TestCase):
    def test_round_trips_through_csv_reader(self):
        data = [rec(1, "2026-12-01", Decimal("120.50"), "餐飲", '午餐, 含"飲料"\n第二行')]
        buf = io.StringIO(newline="")
        expense.write_csv(data, buf)
        rows = list(csv.reader(io.StringIO(buf.getvalue(), newline="")))
        self.assertEqual(rows, [["id", "date", "amount", "category", "note"],
                                ["1", "2026-12-01", "120.50", "餐飲", '午餐, 含"飲料"\n第二行']])


class ExportCliTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = tmp.name
        self.out = os.path.join(tmp.name, "out.csv")
        env = mock.patch.dict(os.environ, {"EXPENSE_FILE": os.path.join(tmp.name, "e.json")})
        env.start()
        self.addCleanup(env.stop)

    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = expense.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def read_rows(self):
        with open(self.out, encoding="utf-8-sig", newline="") as f:
            return list(csv.reader(f))

    def test_export_sorted_with_bom(self):
        self.run_cli("add", "120", "餐飲", "--note", "午餐", "--date", "2026-12-02")
        self.run_cli("add", "80", "交通", "--date", "2026-12-01")
        code, out, _ = self.run_cli("export", "--output", self.out)
        self.assertEqual(code, 0)
        self.assertIn("已匯出 2 筆支出", out)
        with open(self.out, "rb") as f:
            self.assertTrue(f.read().startswith(b"\xef\xbb\xbf"))
        self.assertEqual(self.read_rows(), [
            ["id", "date", "amount", "category", "note"],
            ["2", "2026-12-01", "80", "交通", ""],
            ["1", "2026-12-02", "120", "餐飲", "午餐"],
        ])

    def test_export_month(self):
        self.run_cli("add", "1", "A", "--date", "2026-11-30")
        self.run_cli("add", "2", "B", "--date", "2026-12-01")
        self.run_cli("export", "--output", self.out, "--month", "2026-12")
        self.assertEqual([r[0] for r in self.read_rows()], ["id", "2"])

    def test_export_empty_writes_header_only(self):
        code, out, _ = self.run_cli("export", "--output", self.out)
        self.assertEqual(code, 0)
        self.assertIn("已匯出 0 筆支出", out)
        self.assertEqual(self.read_rows(), [["id", "date", "amount", "category", "note"]])

    def test_export_overwrites_existing_file(self):
        with open(self.out, "w") as f:
            f.write("old content\n")
        self.run_cli("export", "--output", self.out)
        self.assertNotIn(["old content"], self.read_rows())

    def test_export_bad_month(self):
        code, _, err = self.run_cli("export", "--output", self.out, "--month", "2026-1")
        self.assertEqual(code, 1)
        self.assertIn("月份格式", err)
        self.assertFalse(os.path.exists(self.out))

    def test_export_unwritable_path(self):
        bad = os.path.join(self.dir, "no-such-dir", "out.csv")
        code, _, err = self.run_cli("export", "--output", bad)
        self.assertEqual(code, 1)
        self.assertIn("無法寫入", err)


if __name__ == "__main__":
    unittest.main()
