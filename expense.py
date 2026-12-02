"""簡易記帳 CLI。

用法：
    python3 expense.py add <金額> <分類> [--note 備註] [--date YYYY-MM-DD]
    python3 expense.py list [--month YYYY-MM]
    python3 expense.py edit <id> [--amount 金額] [--category 分類] [--note 備註] [--date YYYY-MM-DD]
    python3 expense.py delete <id>
    python3 expense.py stats [--month YYYY-MM]
    python3 expense.py budget set <分類> <金額>
    python3 expense.py budget list
    python3 expense.py export --output <檔名.csv> [--month YYYY-MM]

資料存在本機 JSON 檔，預設為目前目錄的 expenses.json，
可用環境變數 EXPENSE_FILE 指定其他路徑。
金額以十進位字串儲存（例如 "120.50"），舊版存成 JSON 數字的資料檔也能讀。
每月預算存在 budgets.json，可用環境變數 EXPENSE_BUDGET_FILE 指定其他路徑。
"""

import argparse
import csv
import datetime
import decimal
import json
import os
import sys
import unicodedata

DEFAULT_DATA_FILE = "expenses.json"
DEFAULT_BUDGET_FILE = "budgets.json"


def data_file_path():
    return os.environ.get("EXPENSE_FILE", DEFAULT_DATA_FILE)


def to_decimal(value):
    """把檔案裡的金額轉成 Decimal：新格式是字串，舊格式是 JSON 數字（float／int）。"""
    if isinstance(value, float):
        # 用 repr 取最短的十進位表示，避免 Decimal(0.1) 那種二進位展開
        return decimal.Decimal(repr(value))
    return decimal.Decimal(str(value))


def amount_to_str(amount):
    """寫入檔案用的精確字串，不用科學記號（Decimal("1E+2") → "100"）。"""
    return format(amount, "f")


def write_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def budget_file_path():
    return os.environ.get("EXPENSE_BUDGET_FILE", DEFAULT_BUDGET_FILE)


def load_budgets(path):
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return {c: to_decimal(v) for c, v in json.load(f).items()}


def set_budget(path, category, amount):
    category = category.strip()
    if not category:
        raise ValueError("分類不能空白")
    budgets = load_budgets(path)
    budgets[category] = amount
    write_json(path, {c: amount_to_str(v) for c, v in budgets.items()})
    return category


def load_expenses(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        expenses = json.load(f)
    for e in expenses:
        e["amount"] = to_decimal(e["amount"])
    return expenses


def save_expenses(path, expenses):
    write_json(path, [dict(e, amount=amount_to_str(e["amount"])) for e in expenses])


def parse_amount(text):
    try:
        amount = decimal.Decimal(text.strip())
    except decimal.InvalidOperation:
        raise ValueError("金額必須是數字：{}".format(text))
    if not amount.is_finite() or amount <= 0:
        raise ValueError("金額必須大於 0：{}".format(text))
    return amount


def parse_date(text):
    try:
        return datetime.date.fromisoformat(text)
    except ValueError:
        raise ValueError("日期格式必須是 YYYY-MM-DD：{}".format(text))


def add_expense(path, amount, category, note="", date=None):
    """新增一筆支出並寫入檔案，回傳新增的那筆資料。"""
    category = category.strip()
    if not category:
        raise ValueError("分類不能空白")
    if date is None:
        date = datetime.date.today()

    expenses = load_expenses(path)
    next_id = max((e["id"] for e in expenses), default=0) + 1
    expense = {
        "id": next_id,
        "date": date.isoformat(),
        "amount": amount,
        "category": category,
        "note": note,
    }
    expenses.append(expense)
    save_expenses(path, expenses)
    return expense


def find_index(expenses, expense_id):
    for i, e in enumerate(expenses):
        if e["id"] == expense_id:
            return i
    raise ValueError("找不到 id 為 {} 的支出".format(expense_id))


def delete_expense(path, expense_id):
    """刪除一筆支出並寫回檔案，回傳被刪除的那筆資料。"""
    expenses = load_expenses(path)
    removed = expenses.pop(find_index(expenses, expense_id))
    save_expenses(path, expenses)
    return removed


def edit_expense(path, expense_id, amount=None, category=None, note=None, date=None):
    """只修改有給的欄位並寫回檔案，回傳修改後的那筆資料。"""
    if amount is None and category is None and note is None and date is None:
        raise ValueError("至少要指定一個要修改的欄位（--amount、--category、--note、--date）")
    expenses = load_expenses(path)
    target = expenses[find_index(expenses, expense_id)]
    if category is not None:
        category = category.strip()
        if not category:
            raise ValueError("分類不能空白")
        target["category"] = category
    if amount is not None:
        target["amount"] = amount
    if note is not None:
        target["note"] = note
    if date is not None:
        target["date"] = date.isoformat()
    save_expenses(path, expenses)
    return target


def parse_month(text):
    try:
        datetime.datetime.strptime(text, "%Y-%m")
    except ValueError:
        raise ValueError("月份格式必須是 YYYY-MM：{}".format(text))
    if len(text) != 7:
        raise ValueError("月份格式必須是 YYYY-MM：{}".format(text))
    return text


def list_expenses(expenses, month=None):
    """依日期由舊到新（同一天依 id）排序，可只取某個月份（YYYY-MM）。"""
    if month is not None:
        expenses = [e for e in expenses if e["date"].startswith(month + "-")]
    return sorted(expenses, key=lambda e: (e["date"], e["id"]))


def monthly_stats(expenses, month):
    """回傳 (各分類 [(分類, 總額, 筆數)]（總額由大到小）, 當月合計)。"""
    totals, counts = {}, {}
    for e in list_expenses(expenses, month):
        totals[e["category"]] = totals.get(e["category"], decimal.Decimal(0)) + e["amount"]
        counts[e["category"]] = counts.get(e["category"], 0) + 1
    rows = sorted(totals, key=lambda c: (-totals[c], c))
    return [(c, totals[c], counts[c]) for c in rows], sum(totals.values(), decimal.Decimal(0))


def category_spent(expenses, category, month):
    return sum(
        (e["amount"] for e in list_expenses(expenses, month) if e["category"] == category),
        decimal.Decimal(0),
    )


def budget_warning(expenses, budgets, category, month):
    """該分類當月累計超過預算時回傳提醒文字，否則回傳 None。"""
    if category not in budgets:
        return None
    spent = category_spent(expenses, category, month)
    budget = budgets[category]
    if spent <= budget:
        return None
    return "提醒：{} {} 已花 {}，超出預算 {} 共 {}".format(
        category, month, format_amount(spent), format_amount(budget),
        format_amount(spent - budget),
    )


CSV_FIELDS = ["id", "date", "amount", "category", "note"]


def write_csv(expenses, f):
    """把支出依序寫成 CSV（f 要用 newline="" 開啟）。"""
    writer = csv.writer(f)
    writer.writerow(CSV_FIELDS)
    for e in expenses:
        writer.writerow([amount_to_str(e[k]) if k == "amount" else e[k] for k in CSV_FIELDS])


def display_width(text):
    return sum(2 if unicodedata.east_asian_width(c) in ("W", "F") else 1 for c in text)


def pad(text, width, right=False):
    space = " " * (width - display_width(text))
    return space + text if right else text + space


def format_amount(amount):
    """顯示用：四捨五入到小數 2 位。"""
    return amount_to_str(amount.quantize(decimal.Decimal("0.01"), rounding=decimal.ROUND_HALF_UP))


def render_table(headers, rows, right):
    """把字串表格排成對齊的文字；right[i] 為 True 的欄位靠右。"""
    widths = [max(display_width(r[i]) for r in [headers] + rows) for i in range(len(headers))]
    lines = []
    for r in [headers] + rows:
        cells = [pad(c, widths[i], right[i]) for i, c in enumerate(r)]
        lines.append("  ".join(cells).rstrip())
    return "\n".join(lines)


def format_table(expenses):
    rows = [
        [str(e["id"]), e["date"], e["category"], format_amount(e["amount"]), e["note"]]
        for e in expenses
    ]
    return render_table(
        ["ID", "日期", "分類", "金額", "備註"], rows, [True, False, False, True, False]
    )


def format_stats(rows, total):
    table = [[c, str(n), format_amount(t)] for c, t, n in rows]
    table.append(["合計", str(sum(n for _, _, n in rows)), format_amount(total)])
    return render_table(["分類", "筆數", "總額"], table, [False, True, True])


def format_budgets(expenses, budgets, month):
    rows = []
    for c in sorted(budgets):
        spent = category_spent(expenses, c, month)
        rows.append([c, format_amount(budgets[c]), format_amount(spent),
                     format_amount(budgets[c] - spent)])
    return render_table(["分類", "每月預算", "本月已花", "剩餘"], rows, [False, True, True, True])


def describe(expense):
    """一筆支出的一行摘要，例如「#1：2026-12-02 餐飲 120.00（午餐）」。"""
    note = "（{}）".format(expense["note"]) if expense["note"] else ""
    return "#{}：{} {} {}{}".format(
        expense["id"], expense["date"], expense["category"], format_amount(expense["amount"]), note
    )


def build_parser():
    parser = argparse.ArgumentParser(prog="expense.py", description="簡易記帳 CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="新增一筆支出")
    add.add_argument("amount", help="金額，必須大於 0")
    add.add_argument("category", help="分類，例如 餐飲、交通")
    add.add_argument("--note", default="", help="備註")
    add.add_argument("--date", help="日期 YYYY-MM-DD，預設為今天")

    lst = sub.add_parser("list", help="列出支出（依日期由舊到新）")
    lst.add_argument("--month", help="只列出某個月份 YYYY-MM")

    edit = sub.add_parser("edit", help="修改一筆支出（只改有給的欄位）")
    edit.add_argument("id", type=int, help="支出的 id（見 list）")
    edit.add_argument("--amount", help="新的金額")
    edit.add_argument("--category", help="新的分類")
    edit.add_argument("--note", help="新的備註（給空字串可清除）")
    edit.add_argument("--date", help="新的日期 YYYY-MM-DD")

    delete = sub.add_parser("delete", help="刪除一筆支出")
    delete.add_argument("id", type=int, help="支出的 id（見 list）")

    stats = sub.add_parser("stats", help="某個月份各分類的總額與當月合計")
    stats.add_argument("--month", help="月份 YYYY-MM，預設為本月")

    budget = sub.add_parser("budget", help="設定或查看分類的每月預算")
    budget_sub = budget.add_subparsers(dest="budget_command", required=True)
    bset = budget_sub.add_parser("set", help="設定某分類的每月預算（已設定則覆蓋）")
    bset.add_argument("category", help="分類")
    bset.add_argument("amount", help="每月預算，必須大於 0")
    budget_sub.add_parser("list", help="列出各分類的預算與本月使用狀況")

    export = sub.add_parser("export", help="匯出成 CSV（UTF-8 加 BOM，可用 Excel 直接開啟）")
    export.add_argument("--output", required=True, help="輸出的 CSV 檔名（已存在會覆蓋）")
    export.add_argument("--month", help="只匯出某個月份 YYYY-MM")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.command == "add":
        try:
            amount = parse_amount(args.amount)
            date = parse_date(args.date) if args.date else None
            expense = add_expense(data_file_path(), amount, args.category, args.note, date)
        except ValueError as e:
            print("錯誤：{}".format(e), file=sys.stderr)
            return 1
        print("已新增支出 " + describe(expense))
        warning = budget_warning(
            load_expenses(data_file_path()), load_budgets(budget_file_path()),
            expense["category"], expense["date"][:7],
        )
        if warning:
            print(warning, file=sys.stderr)
    elif args.command == "list":
        try:
            month = parse_month(args.month) if args.month else None
        except ValueError as e:
            print("錯誤：{}".format(e), file=sys.stderr)
            return 1
        expenses = list_expenses(load_expenses(data_file_path()), month)
        if not expenses:
            print("沒有支出紀錄" + ("（{}）".format(month) if month else ""))
        else:
            print(format_table(expenses))
    elif args.command == "edit":
        try:
            expense = edit_expense(
                data_file_path(),
                args.id,
                amount=parse_amount(args.amount) if args.amount is not None else None,
                category=args.category,
                note=args.note,
                date=parse_date(args.date) if args.date is not None else None,
            )
        except ValueError as e:
            print("錯誤：{}".format(e), file=sys.stderr)
            return 1
        print("已修改支出 " + describe(expense))
    elif args.command == "delete":
        try:
            expense = delete_expense(data_file_path(), args.id)
        except ValueError as e:
            print("錯誤：{}".format(e), file=sys.stderr)
            return 1
        print("已刪除支出 " + describe(expense))
    elif args.command == "stats":
        try:
            month = parse_month(args.month) if args.month else datetime.date.today().strftime("%Y-%m")
        except ValueError as e:
            print("錯誤：{}".format(e), file=sys.stderr)
            return 1
        rows, total = monthly_stats(load_expenses(data_file_path()), month)
        if not rows:
            print("{} 沒有支出紀錄".format(month))
        else:
            print("{} 支出統計".format(month))
            print(format_stats(rows, total))
    elif args.command == "budget" and args.budget_command == "set":
        try:
            amount = parse_amount(args.amount)
            category = set_budget(budget_file_path(), args.category, amount)
        except ValueError as e:
            print("錯誤：{}".format(e), file=sys.stderr)
            return 1
        print("已設定 {} 每月預算 {}".format(category, format_amount(amount)))
    elif args.command == "budget" and args.budget_command == "list":
        budgets = load_budgets(budget_file_path())
        if not budgets:
            print("尚未設定任何預算")
        else:
            month = datetime.date.today().strftime("%Y-%m")
            print("{} 預算使用狀況".format(month))
            print(format_budgets(load_expenses(data_file_path()), budgets, month))
    elif args.command == "export":
        try:
            month = parse_month(args.month) if args.month else None
        except ValueError as e:
            print("錯誤：{}".format(e), file=sys.stderr)
            return 1
        expenses = list_expenses(load_expenses(data_file_path()), month)
        try:
            with open(args.output, "w", encoding="utf-8-sig", newline="") as f:
                write_csv(expenses, f)
        except OSError as e:
            print("錯誤：無法寫入 {}：{}".format(args.output, e.strerror), file=sys.stderr)
            return 1
        print("已匯出 {} 筆支出到 {}".format(len(expenses), args.output))
    return 0


if __name__ == "__main__":
    sys.exit(main())
