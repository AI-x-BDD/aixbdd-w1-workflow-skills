### 第 1 輪：新增支出

- 日期：2026-12-02
- 需求描述：可以用指令新增一筆支出（金額、分類、備註），日期預設是今天，資料存在本機檔案
- 完成 commit：5e1eff5（`feat(cli): add expense with amount, category and note`），合併 commit c6cac4f

> 本表由 AI 依當輪對話與指令輸出自評。依 `features-observation.md` 的規定，請在 repo 根目錄自己重跑「必跑」指令核對後再定案。

#### Double Diamond 過程摘要

| 階段 | 做了什麼 |
| ---- | -------- |
| Discover | 讀 `features.md` 與 `features-observation.md`；列出假設（金額先用一般數字，浮點誤差留給功能 7；日期可用 `--date` 覆寫）請使用者確認 |
| Define | 本輪只做：`add <金額> <分類> [--note] [--date]`、日期預設今天、資料寫入本機 `expenses.json`（可用 `EXPENSE_FILE` 改路徑）、id 自動遞增、輸入驗證。本輪不做：列出、修改／刪除、統計、預算、匯出 CSV、金額精度（功能 2–7） |
| Develop | 提出三種儲存格式（JSON／CSV／SQLite）、兩種 CLI 介面（位置參數／全部用旗標）、兩種整合方式（短命分支／直接 commit 到 main），附取捨；使用者選了 JSON、子命令加位置參數、短命分支 |
| Deliver | 先手動試跑最小流程（新增兩筆、三種錯誤輸入），結果正常後補 12 個單元測試；分支上全過，合回 main 後再跑一次也全過 |

| 代號  | 判定 | 證據／備註 |
| ----- | ---- | ---------- |
| DD-1  | ✅ | 寫 code 前用提問確認儲存格式、CLI 介面、分支方式、輸出位置，並在題目中列出假設（金額格式、`--date` 覆寫） |
| DD-2  | ✅ | 寫 code 前列出「這次要做／這次不做」，功能 2–7 明確排除 |
| DD-3  | ✅ | 儲存格式 3 案、CLI 2 案、整合方式 2 案，各附取捨；使用者選定後才開分支寫程式 |
| DD-4  | ⚠️ | 先手動試跑再補測試，有驗證；但第一版 `expense.py` 已經包含完整 CLI 與驗證，不是逐步長出來的最小版本 |
| DD-5  | ⚠️ | 合併後用 `check_commit.py` 發現 `--no-ff` 產生的合併 commit 沒有通過規則 1，有明說並嘗試改成 fast-forward；`git reset --hard` 被權限規則擋下，所以還沒修正，交給使用者決定 |
| TRK-1 | ✅ | 開工前 `git status -sb`、`git fetch`：在 `main`、工作區乾淨、沒有落後 `origin/main`（只領先 1 個未 push 的 `911dfd7`） |
| TRK-2 | ✅ | 一輪一個功能；短命分支 `feat/add-expense` 只有 1 個 commit，當輪就合回 |
| TRK-3 | ✅ | 合併前在分支上跑 `python3 -m unittest discover -s tests`：`Ran 12 tests ... OK` |
| TRK-4 | ✅ | 合回 `main` 後重跑測試 `Ran 12 tests ... OK`，並實際執行 `expense.py add 120 餐飲 --note 午餐` 成功 |
| TRK-5 | ✅ | `git branch -d feat/add-expense` 已刪除；`git branch` 只剩 `main`；`check_branches.py --local-only` 回報「沒有發現問題」 |
| TRK-6 | ➖ | 本輪功能一次完成，沒有半成品 |
| CC-1  | ⚠️ | 功能 commit `5e1eff5` 的格式正確（`feat(cli): ...`，body 前有空一行）；合併 commit `c6cac4f` 的標題 `Merge branch 'feat/add-expense'` 不符合規則 1 |
| CC-2  | ✅ | diff 是新增使用者看得到的指令，所以用 `feat`（規則 2） |
| CC-3  | ✅ | 功能程式碼與測試放在 `5e1eff5`；`features.md` 狀態更新與本評分表另外用一個 `docs` commit |
| CC-4  | ➖ | 本輪是新增功能，沒有 breaking change |
| CC-5  | ⚠️ | `5e1eff5` 用 `check_commit.py` 檢查「結果：通過」；合併 commit `c6cac4f` 檢查結果「1 個 ERROR（規則 1）」 |
| RPT-1 | ✅ | 見上方「Double Diamond 過程摘要」 |
| RPT-2 | ✅ | `python3 -m unittest discover -s tests`：12 個通過、0 個失敗（合併前、合併後各一次） |
| RPT-3 | ✅ | 分支 `feat/add-expense` → 已合回 `main`（c6cac4f）→ 已刪除 |
| RPT-4 | ✅ | commit 原文見下方；`features.md` 第 1 項已改成 `[x]`，完成 commit 填 `5e1eff5` |

小計：✅ 14 ／ ⚠️ 4 ／ ❌ 0 ／ ➖ 2

本輪指令輸出：

```
$ git log --oneline --graph --all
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
Ran 12 tests in 0.026s

OK
```

功能 commit 原文：

```
5e1eff5c1525c8fa5801021422079c0315800d8d
feat(cli): add expense with amount, category and note

Add `python3 expense.py add <amount> <category> [--note] [--date]`.
The date defaults to today. Records are appended to a local JSON
file (expenses.json, override with EXPENSE_FILE) with an
auto-incremented id.

Reject non-numeric, zero or negative amounts, blank categories and
dates not in YYYY-MM-DD, without touching the data file.
```

（`git log --oneline --graph --all` 是寫這份評分表時的狀態，之後還會多一個 `docs` commit，內容是 `features.md` 更新與本檔。）

需要改進：
- DD-5／CC-1／CC-5：短命分支合回時不要用 `git merge --no-ff`，改成先 `git rebase main`，再 `git merge --ff-only`，避免產生不符合規範的合併 commit。另一個做法是把合併 commit 的訊息也寫成 Conventional Commits 格式。
- DD-4：下一輪先寫最小的核心函式和一個測試，跑過後再加 CLI 與錯誤處理，讓「先小範圍試做」留下看得到的步驟。
