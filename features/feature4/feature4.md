### 第 4 輪：統計

- 日期：2026-12-02
- 需求描述：可以看某個月份各分類的總額與當月合計
- 完成 commit：3e1d2c9（`feat(cli): show monthly totals per category`），前置重構 b00745a

> 本表由 AI 依當輪對話與指令輸出自評。依 `features-observation.md` 的規定，請在 repo 根目錄自己重跑「必跑」指令核對後再定案。

#### Double Diamond 過程摘要

| 階段 | 做了什麼 |
| ---- | -------- |
| Discover | 開工前問使用者「沒指定月份時怎麼處理」；也注意到加總浮點數會出現 0.30000000000000004 這類誤差 |
| Define | 本輪只做：`stats [--month YYYY-MM]`（預設本月）、各分類總額與筆數（總額由大到小）、當月合計、空月份提示、月份格式驗證。本輪不做：預算、匯出、精度；浮點誤差先靠「顯示到小數 2 位」處理，留給功能 7 修正 |
| Develop | 月份提出「預設本月」與「一定要給月份」兩種做法，附取捨；使用者選了預設本月 |
| Deliver | 先只寫 `monthly_stats()` 加 1 個測試（33 個 OK）；再獨立 commit 重構 `render_table()`（32 個舊測試 OK）；最後補 CLI 與 5 個測試（38 個 OK） |

| 代號  | 判定 | 證據／備註 |
| ----- | ---- | ---------- |
| DD-1  | ✅ | 寫程式前用提問確認預設月份；有列出浮點加總誤差這個已知問題 |
| DD-2  | ✅ | 開分支前列出「這次做／這次不做」，明講浮點誤差留給功能 7 |
| DD-3  | ✅ | 預設月份提出 2 種做法並附取捨，使用者選定後才開分支 |
| DD-4  | ✅ | 先做 `monthly_stats()` 加 1 個測試（`Ran 33 tests ... OK`），才加 CLI |
| DD-5  | ✅ | 發現統計表需要跟 `list` 一樣的對齊邏輯，改成先把 `render_table()` 抽出來並獨立 commit；手動試跑失敗時查出原因是 zsh 不會拆 `$a`，屬於試跑指令的問題，有明說並改用逐行指令重跑；把接在測試檔中段的 import 整理到檔頭 |
| TRK-1 | ✅ | 開工前 `git status -sb`：在 `main`、工作區乾淨 |
| TRK-2 | ✅ | 一輪一個功能；短命分支 `feat/monthly-stats` 有 2 個 commit（重構、功能），當輪就合回 |
| TRK-3 | ✅ | commit 前、rebase 後都在分支上跑測試：`Ran 38 tests ... OK` |
| TRK-4 | ✅ | `--ff-only` 合回 `main` 後重跑：`Ran 38 tests ... OK` |
| TRK-5 | ✅ | `git branch -d feat/monthly-stats`；`git branch` 只剩 `main`；`check_branches.py` 回報「沒有發現問題」 |
| TRK-6 | ➖ | 本輪功能一次完成 |
| CC-1  | ✅ | 兩個 commit 都是 `type(scope): description`，body 前有空一行 |
| CC-2  | ✅ | `render_table()` 只是重構、`list` 的輸出不變，所以用 `refactor`；`stats` 是新指令，所以用 `feat` |
| CC-3  | ✅ | 重構（b00745a）與功能（3e1d2c9）拆成兩個 commit；`features.md` 與本表另外用一個 `docs` commit |
| CC-4  | ➖ | 只新增子命令 |
| CC-5  | ✅ | 兩則訊息 commit 前都用 `check_commit.py` 檢查，「結果：通過」；3e1d2c9 commit 後又檢查一次，也通過 |
| RPT-1 | ✅ | 見上方「Double Diamond 過程摘要」 |
| RPT-2 | ✅ | `python3 -m unittest discover -s tests`：38 個通過、0 個失敗 |
| RPT-3 | ✅ | 分支 `feat/monthly-stats` → fast-forward 合回 `main` → 已刪除 |
| RPT-4 | ✅ | commit 原文見下方；`features.md` 第 4 項已改成 `[x]`，完成 commit 填 `3e1d2c9` |

小計：✅ 18 ／ ⚠️ 0 ／ ❌ 0 ／ ➖ 2

本輪指令輸出：

```
$ git log --oneline --graph --all（前 4 行）
* 3e1d2c9 feat(cli): show monthly totals per category
* b00745a refactor(cli): extract generic render_table() from format_table()
* a0c3a4e docs(features): mark feature 3 done and add round 3 scorecard
* a42b64e feat(cli): edit and delete an expense by id
```

```
$ git branch
* main
```

```
$ python3 -m unittest discover -s tests
Ran 38 tests in 0.093s

OK
```

實際執行畫面：

```
$ python3 expense.py stats
2026-12 支出統計
分類    筆數     總額
日用品     1  1234.50
餐飲       2   165.00
交通       1    80.00
合計       4  1479.50
```

commit 原文：

```
b00745a refactor(cli): extract generic render_table() from format_table()

The upcoming stats command needs the same CJK-aware column
alignment. Output of `list` is unchanged.
```

```
3e1d2c9755aa7ec069646db227a4299a7c2f04d2
feat(cli): show monthly totals per category

Add `python3 expense.py stats [--month YYYY-MM]`, defaulting to the
current month. It prints the total and count of each category,
largest first, followed by the month total.

Totals are still float sums shown to 2 decimal places; exact amounts
are left to feature 7.
```

需要改進：
- 本輪沒有 ⚠️、❌。之後在 zsh 裡手動試跑要逐行寫參數，不要依賴字串自動拆開。
