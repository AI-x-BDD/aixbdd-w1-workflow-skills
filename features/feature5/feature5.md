### 第 5 輪：預算提醒

- 日期：2026-12-02
- 需求描述：可以替分類設定每月預算，新增支出時如果超支要提醒
- 完成 commit：70f7b1f（`feat(budget): warn when a new expense exceeds the monthly budget`）

> 本表由 AI 依當輪對話與指令輸出自評。依 `features-observation.md` 的規定，請在 repo 根目錄自己重跑「必跑」指令核對後再定案。

#### Double Diamond 過程摘要

| 階段 | 做了什麼 |
| ---- | -------- |
| Discover | 開工前問了兩題：預算存哪裡、超支時怎麼處理；題目中列出指令格式 `budget set`／`budget list` 的假設 |
| Define | 本輪只做：`budget set`（設定或覆蓋）、`budget list`（預算、本月已花、剩餘）、`add` 寫入後若該月該分類累計**超過**預算就在 stderr 提醒（剛好等於不算）。本輪不做：刪除預算、`edit` 時的超支提醒（需求只寫「新增支出時」）、匯出、精度 |
| Develop | 儲存提出「另存 budgets.json」與「合併進 expenses.json」兩種做法（後者會造成資料格式的破壞性變更）；超支提出「照樣存並警告」與「擋下來、要 `--force`」兩種做法。使用者選了另存檔案、照樣存並警告 |
| Deliver | 先只寫 `budget_warning()` 加 1 個測試（39 個 OK），再補預算檔讀寫、CLI、`add` 的提醒與 9 個測試（48 個 OK） |

| 代號  | 判定 | 證據／備註 |
| ----- | ---- | ---------- |
| DD-1  | ✅ | 寫程式前用 2 個提問確認儲存位置與超支行為，並列出指令格式的假設 |
| DD-2  | ✅ | 開分支前列出「這次做／這次不做」，明講 `edit` 不提醒、不做刪除預算 |
| DD-3  | ✅ | 儲存方式、超支行為各提出 2 種做法並附取捨，使用者選定後才開分支 |
| DD-4  | ✅ | 先做 `budget_warning()` 加 1 個測試（`Ran 39 tests ... OK`），才加 CLI |
| DD-5  | ➖ | 過程中沒有推翻先前判斷的新資訊。試跑時 stderr 先顯示是輸出緩衝的關係，不影響做法 |
| TRK-1 | ✅ | 開工前 `git status -sb`：在 `main`、工作區乾淨、`git branch` 只有 `main` |
| TRK-2 | ✅ | 一輪一個功能；短命分支 `feat/budget-alert` 只有 1 個 commit，當輪就合回 |
| TRK-3 | ✅ | commit 前、rebase 後都在分支上跑測試：`Ran 48 tests ... OK` |
| TRK-4 | ✅ | `--ff-only` 合回 `main` 後重跑：`Ran 48 tests ... OK` |
| TRK-5 | ✅ | `git branch -d feat/budget-alert`；`git branch` 只剩 `main`；`check_branches.py` 回報「沒有發現問題」 |
| TRK-6 | ➖ | 本輪功能一次完成 |
| CC-1  | ✅ | `feat(budget): ...`，body 前有空一行 |
| CC-2  | ✅ | 新增 `budget` 指令與超支提醒，所以用 `feat`；改動集中在預算，scope 用 `budget` |
| CC-3  | ✅ | `.gitignore` 加的 `budgets.json` 是本功能的一部分，所以一起放進功能 commit；`features.md` 與本表另外用一個 `docs` commit |
| CC-4  | ➖ | 預算另存新檔，`expenses.json` 格式與既有指令都沒變（選「合併進 expenses.json」的話就會是 breaking change） |
| CC-5  | ✅ | commit 前後各跑一次 `check_commit.py`：「結果：通過」 |
| RPT-1 | ✅ | 見上方「Double Diamond 過程摘要」 |
| RPT-2 | ✅ | `python3 -m unittest discover -s tests`：48 個通過、0 個失敗 |
| RPT-3 | ✅ | 分支 `feat/budget-alert` → fast-forward 合回 `main` → 已刪除 |
| RPT-4 | ✅ | commit 原文見下方；`features.md` 第 5 項已改成 `[x]`，完成 commit 填 `70f7b1f` |

小計：✅ 17 ／ ⚠️ 0 ／ ❌ 0 ／ ➖ 3

本輪指令輸出：

```
$ git log --oneline --graph --all（前 3 行）
* 70f7b1f feat(budget): warn when a new expense exceeds the monthly budget
* 701590f docs(features): mark feature 4 done and add round 4 scorecard
* 3e1d2c9 feat(cli): show monthly totals per category
```

```
$ git branch
* main
```

```
$ python3 -m unittest discover -s tests
Ran 48 tests in 0.201s

OK
```

實際執行畫面：

```
$ python3 expense.py budget set 餐飲 5000
已設定 餐飲 每月預算 5000.00
$ python3 expense.py add 4000 餐飲 --note 聚餐
已新增支出 #1：2026-12-02 餐飲 4000.0（聚餐）
$ python3 expense.py add 1200 餐飲
已新增支出 #2：2026-12-02 餐飲 1200.0
提醒：餐飲 2026-12 已花 5200.00，超出預算 5000.00 共 200.00
$ python3 expense.py budget list
2026-12 預算使用狀況
分類  每月預算  本月已花     剩餘
餐飲   5000.00   5200.00  -200.00
```

功能 commit 原文：

```
70f7b1f55dd6eabb9d15cd002055806744831601
feat(budget): warn when a new expense exceeds the monthly budget

Add `budget set <category> <amount>` and `budget list`. Budgets are
kept in budgets.json (override with EXPENSE_BUDGET_FILE), so the
expenses file format is unchanged.

After `add`, if the category's total for that expense's month goes
over its budget, a reminder is printed to stderr. The expense is still
saved and the exit code stays 0.
```

需要改進：
- 本輪沒有 ⚠️、❌。之後如果需要刪除預算，或希望 `edit` 也提醒超支，可以另外加進 `features.md`。
