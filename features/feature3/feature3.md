### 第 3 輪：修改與刪除

- 日期：2026-12-02
- 需求描述：可以修改或刪除某一筆支出
- 完成 commit：a42b64e（`feat(cli): edit and delete an expense by id`），前置重構 577cc2f

> 本表由 AI 依當輪對話與指令輸出自評。依 `features-observation.md` 的規定，請在 repo 根目錄自己重跑「必跑」指令核對後再定案。

#### Double Diamond 過程摘要

| 階段 | 做了什麼 |
| ---- | -------- |
| Discover | 開工前問使用者「刪除前要不要確認」，題目中列出假設：`edit <id>` 只改有給的欄位；另外發現 id 用「最大 id + 1」產生，刪掉最大的那筆後 id 會被重複使用 |
| Define | 本輪只做：`edit`（只改有給的欄位、驗證規則同 `add`、沒給欄位就報錯）、`delete`（直接刪、印出被刪的內容）、id 不存在要報錯且不動資料檔。本輪不做：統計、預算、匯出、精度；id 重複使用的問題本輪不改，原因見 DD-5 |
| Develop | 刪除提出「直接刪除並印出內容」與「要加 `--yes` 才刪」兩種做法，附取捨；使用者選了直接刪除 |
| Deliver | 先只寫 `delete_expense()` 加 1 個測試（23 個 OK）；再獨立 commit 重構 `describe()`（22 個舊測試 OK）；最後補 `edit_expense()`、CLI 與 9 個測試（32 個 OK） |

| 代號  | 判定 | 證據／備註 |
| ----- | ---- | ---------- |
| DD-1  | ✅ | 寫程式前用提問確認刪除行為，題目中列出 `edit` 只改有給欄位的假設 |
| DD-2  | ✅ | 開分支前列出「這次做／這次不做」 |
| DD-3  | ✅ | 刪除提出 2 種做法並附取捨，使用者選定後才開分支 |
| DD-4  | ✅ | 先做 `delete_expense()` 加 1 個測試（`Ran 23 tests ... OK`），才加 `edit` 與 CLI |
| DD-5  | ✅ | 開工時發現刪除後 id 可能被重複使用，有明說；評估後判斷修正它要改資料格式、會牽動功能 6、7，所以本輪不改，記成已知限制（見下方「需要改進」）。開發中發現 `delete` 要印的摘要跟 `add` 重複，改成先抽出 `describe()` 並獨立 commit |
| TRK-1 | ✅ | 開工前 `git status -sb`：在 `main`、工作區乾淨，`git branch` 只有 `main` |
| TRK-2 | ✅ | 一輪一個功能；短命分支 `feat/edit-delete-expense` 有 2 個 commit（重構、功能），當輪就合回 |
| TRK-3 | ✅ | commit 前、rebase 後都在分支上跑測試：`Ran 32 tests ... OK` |
| TRK-4 | ✅ | `--ff-only` 合回 `main` 後重跑：`Ran 32 tests ... OK` |
| TRK-5 | ✅ | `git branch -d feat/edit-delete-expense`；`git branch` 只剩 `main`；`check_branches.py` 回報「沒有發現問題」 |
| TRK-6 | ➖ | 本輪功能一次完成 |
| CC-1  | ✅ | 兩個 commit 都是 `type(scope): description`，body 前有空一行 |
| CC-2  | ✅ | `describe()` 只是搬移程式碼、`add` 的輸出不變，所以用 `refactor`；`edit`、`delete` 是新指令，所以用 `feat` |
| CC-3  | ✅ | 重構（577cc2f）與功能（a42b64e）拆成兩個 commit；`features.md` 與本表另外用一個 `docs` commit |
| CC-4  | ➖ | 只新增子命令，既有指令與資料格式都沒變 |
| CC-5  | ✅ | 兩則訊息 commit 前都用 `check_commit.py` 檢查，「結果：通過」；a42b64e commit 後又檢查一次，也通過 |
| RPT-1 | ✅ | 見上方「Double Diamond 過程摘要」 |
| RPT-2 | ✅ | `python3 -m unittest discover -s tests`：32 個通過、0 個失敗 |
| RPT-3 | ✅ | 分支 `feat/edit-delete-expense` → fast-forward 合回 `main` → 已刪除 |
| RPT-4 | ✅ | commit 原文見下方；`features.md` 第 3 項已改成 `[x]`，完成 commit 填 `a42b64e` |

小計：✅ 18 ／ ⚠️ 0 ／ ❌ 0 ／ ➖ 2

本輪指令輸出：

```
$ git log --oneline --graph --all（前 5 行）
* a42b64e feat(cli): edit and delete an expense by id
* 577cc2f refactor(cli): extract one-line expense summary into describe()
* af18c23 docs(features): mark feature 2 done and add round 2 scorecard
* c27e755 feat(cli): list expenses sorted by date with month filter
* e289ad7 docs(features): mark feature 1 done and add round 1 scorecard
```

```
$ git branch
* main
```

```
$ python3 -m unittest discover -s tests
Ran 32 tests in 0.072s

OK
```

實際執行畫面：

```
$ python3 expense.py edit 1 --amount 150 --note 晚餐
已修改支出 #1：2026-12-02 餐飲 150.0（晚餐）
$ python3 expense.py delete 2
已刪除支出 #2：2026-12-02 交通 80.0
$ python3 expense.py delete 2
錯誤：找不到 id 為 2 的支出
```

commit 原文：

```
577cc2f refactor(cli): extract one-line expense summary into describe()

The add command and the upcoming edit/delete commands print the same
summary of a record. Output of `add` is unchanged.
```

```
a42b64e1b2806eb62cf88b2ba244d3fdaf5d2d36
feat(cli): edit and delete an expense by id

Add `edit <id> [--amount] [--category] [--note] [--date]`, which only
changes the given fields and validates them like `add`, and
`delete <id>`, which removes the record and prints what was deleted.

An unknown id, or `edit` without any field, is rejected without
touching the data file.
```

需要改進：
- 已知限制：刪除 id 最大的那一筆之後，下一筆新增的支出會重複用到同一個 id。要修正就得在資料檔另外記錄下一個 id，屬於資料格式的變更。建議另開一個功能處理，需要的話寫進 `features.md`。
