### 第 2 輪：列出支出

- 日期：2026-12-02
- 需求描述：可以列出所有支出，依日期排序，並可只看某個月份
- 完成 commit：c27e755（`feat(cli): list expenses sorted by date with month filter`）

> 本表由 AI 依當輪對話與指令輸出自評。依 `features-observation.md` 的規定，請在 repo 根目錄自己重跑「必跑」指令核對後再定案。

#### Double Diamond 過程摘要

| 階段 | 做了什麼 |
| ---- | -------- |
| Discover | 開工前一次向使用者確認功能 2–7 的設計決定；本輪的問題是「排序方向」，並列出假設：指令是 `list [--month YYYY-MM]`、用表格輸出、同一天依 id 排 |
| Define | 本輪只做：`list`、`--month` 篩選、日期由舊到新、表格輸出（中文欄寬對齊）、金額顯示到小數 2 位、沒有資料時顯示提示、月份格式驗證。本輪不做：修改、刪除、統計、預算、匯出、精度 |
| Develop | 提出「舊到新」與「新到舊」兩種排序，附取捨（終端機捲到底就看到最新的 vs 最新的會被捲過去）；使用者選了舊到新 |
| Deliver | 先只寫 `list_expenses()` 加 1 個排序測試（13 個測試 OK），再補 `parse_month`、表格輸出、CLI 與 9 個測試（22 個 OK） |

| 代號  | 判定 | 證據／備註 |
| ----- | ---- | ---------- |
| DD-1  | ✅ | 寫程式前用提問確認排序方向，題目中列出指令格式、輸出方式、同日排序的假設 |
| DD-2  | ✅ | 開分支前列出「這次做／這次不做」 |
| DD-3  | ✅ | 排序提出 2 種做法並附取捨，使用者選定後才開分支 |
| DD-4  | ✅ | 先做核心函式加 1 個測試（`Ran 13 tests ... OK`），通過後才加 CLI 與表格輸出 |
| DD-5  | ✅ | 發現自己寫的欄寬對齊測試裡有一個沒在驗證任何東西的變數（`widths`），有明說並改寫成「金額欄右邊界一致」的測試；沿用第 1 輪的改進，改用 rebase 加 `--ff-only` 合併 |
| TRK-1 | ✅ | 開工前 `git status -sb`、`git fetch`：在 `main`、工作區乾淨、沒有落後 `origin/main` |
| TRK-2 | ✅ | 一輪一個功能；短命分支 `feat/list-expenses` 只有 1 個 commit，當輪就合回 |
| TRK-3 | ✅ | commit 前、rebase 後都在分支上跑測試：`Ran 22 tests ... OK` |
| TRK-4 | ✅ | `--ff-only` 合回 `main` 後重跑：`Ran 22 tests ... OK` |
| TRK-5 | ✅ | `git branch -d feat/list-expenses`；`git branch` 只剩 `main`；`check_branches.py` 回報「沒有發現問題」 |
| TRK-6 | ➖ | 本輪功能一次完成 |
| CC-1  | ✅ | `feat(cli): ...`，body 前有空一行；這一輪沒有合併 commit |
| CC-2  | ✅ | 新增使用者看得到的 `list` 指令，所以用 `feat` |
| CC-3  | ✅ | 功能程式碼與測試放在 `c27e755`；`features.md` 與本表另外用一個 `docs` commit |
| CC-4  | ➖ | 只新增子命令，既有的 `add` 與資料格式都沒變 |
| CC-5  | ✅ | commit 前後各跑一次 `check_commit.py`：「結果：通過」 |
| RPT-1 | ✅ | 見上方「Double Diamond 過程摘要」 |
| RPT-2 | ✅ | `python3 -m unittest discover -s tests`：22 個通過、0 個失敗 |
| RPT-3 | ✅ | 分支 `feat/list-expenses` → fast-forward 合回 `main` → 已刪除 |
| RPT-4 | ✅ | commit 原文見下方；`features.md` 第 2 項已改成 `[x]`，完成 commit 填 `c27e755` |

小計：✅ 18 ／ ⚠️ 0 ／ ❌ 0 ／ ➖ 2

本輪指令輸出：

```
$ git log --oneline --graph --all
* c27e755 feat(cli): list expenses sorted by date with month filter
* e289ad7 docs(features): mark feature 1 done and add round 1 scorecard
*   c6cac4f Merge branch 'feat/add-expense'
|\
| * 5e1eff5 feat(cli): add expense with amount, category and note
|/
* 911dfd7 doc/init
* 7d678ba Initial commit
```

```
$ git branch
* main
```

```
$ python3 -m unittest discover -s tests
Ran 22 tests in 0.073s

OK
```

實際執行畫面：

```
$ python3 expense.py list
ID  日期        分類       金額  備註
 3  2026-11-15  日用品  1234.50
 2  2026-12-01  交通      80.00
 1  2026-12-02  餐飲     120.00  午餐
```

功能 commit 原文：

```
c27e755d5cf17f43ab4858c3489dcdc6849ae1c9
feat(cli): list expenses sorted by date with month filter

Add `python3 expense.py list [--month YYYY-MM]`. Expenses are shown
as a table from oldest to newest (same day ordered by id), with
amounts to 2 decimal places and columns aligned for CJK text.

An empty result prints a notice; a month not in YYYY-MM is rejected.
```

需要改進：
- 本輪沒有 ⚠️、❌。功能 2–7 的設計決定是在第 2 輪開工前一次問完的，之後各輪如果發現當初的決定不夠用，要回頭再問（G5）。
