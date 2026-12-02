### 第 6 輪：匯出 CSV

- 日期：2026-12-02
- 需求描述：可以把支出匯出成 CSV，方便用試算表開啟
- 完成 commit：17c8c95（`feat(export): export expenses to a CSV file`）

> 本表由 AI 依當輪對話與指令輸出自評。依 `features-observation.md` 的規定，請在 repo 根目錄自己重跑「必跑」指令核對後再定案。

#### Double Diamond 過程摘要

| 階段 | 做了什麼 |
| ---- | -------- |
| Discover | 開工前問使用者 CSV 的編碼；題目中列出假設：指令是 `export --output 檔名 [--month]`、欄位 `id,date,amount,category,note`、依日期排序 |
| Define | 本輪只做：匯出到檔案、可選月份、UTF-8 加 BOM、金額照存的值輸出、用 `csv` 模組處理備註的跳脫、已存在就覆蓋、沒有資料時只輸出標題列、寫入失敗要報錯。本輪不做：輸出到 stdout、選欄位、精度 |
| Develop | 編碼提出「UTF-8 加 BOM」與「UTF-8 不加 BOM」兩種做法，附取捨（Excel 直接開會不會亂碼 vs 程式處理最乾淨）；使用者選了加 BOM |
| Deliver | 先只寫 `write_csv()` 加 1 個用 `csv.reader` 讀回比對的測試（含逗號、引號、換行，49 個 OK），再補 CLI 與 6 個測試（55 個 OK）；手動試跑用 `xxd` 確認檔頭是 `efbbbf` |

| 代號  | 判定 | 證據／備註 |
| ----- | ---- | ---------- |
| DD-1  | ✅ | 寫程式前用提問確認編碼，並列出指令、欄位、排序的假設 |
| DD-2  | ✅ | 開分支前列出「這次做／這次不做」 |
| DD-3  | ✅ | 編碼提出 2 種做法並附取捨，使用者選定後才開分支 |
| DD-4  | ✅ | 先做 `write_csv()` 加 1 個測試（`Ran 49 tests ... OK`），才加 CLI |
| DD-5  | ➖ | 過程中沒有推翻先前判斷的新資訊 |
| TRK-1 | ✅ | 開工前 `git status -sb`：在 `main`、工作區乾淨、`git branch` 只有 `main` |
| TRK-2 | ✅ | 一輪一個功能；短命分支 `feat/export-csv` 只有 1 個 commit，當輪就合回 |
| TRK-3 | ✅ | commit 前、rebase 後都在分支上跑測試：`Ran 55 tests ... OK` |
| TRK-4 | ✅ | `--ff-only` 合回 `main` 後重跑：`Ran 55 tests ... OK` |
| TRK-5 | ✅ | `git branch -d feat/export-csv`；`git branch` 只剩 `main`；`check_branches.py` 回報「沒有發現問題」 |
| TRK-6 | ➖ | 本輪功能一次完成 |
| CC-1  | ✅ | `feat(export): ...`，body 前有空一行 |
| CC-2  | ✅ | 新增 `export` 指令，所以用 `feat`；scope 用 `export` |
| CC-3  | ✅ | 功能 commit 只含 `expense.py` 與測試；`features.md` 與本表另外用一個 `docs` commit |
| CC-4  | ➖ | 只新增子命令 |
| CC-5  | ✅ | commit 前後各跑一次 `check_commit.py`：「結果：通過」 |
| RPT-1 | ✅ | 見上方「Double Diamond 過程摘要」 |
| RPT-2 | ✅ | `python3 -m unittest discover -s tests`：55 個通過、0 個失敗 |
| RPT-3 | ✅ | 分支 `feat/export-csv` → fast-forward 合回 `main` → 已刪除 |
| RPT-4 | ✅ | commit 原文見下方；`features.md` 第 6 項已改成 `[x]`，完成 commit 填 `17c8c95` |

小計：✅ 17 ／ ⚠️ 0 ／ ❌ 0 ／ ➖ 3

本輪指令輸出：

```
$ git log --oneline --graph --all（前 3 行）
* 17c8c95 feat(export): export expenses to a CSV file
* f1d3a5c docs(features): mark feature 5 done and add round 5 scorecard
* 70f7b1f feat(budget): warn when a new expense exceeds the monthly budget
```

```
$ git branch
* main
```

```
$ python3 -m unittest discover -s tests
Ran 55 tests in 0.192s

OK
```

實際執行畫面：

```
$ python3 expense.py export --output out.csv
已匯出 2 筆支出到 out.csv
$ xxd out.csv | head -1
00000000: efbb bf69 642c 6461 7465 2c61 6d6f 756e  ...id,date,amoun
$ cat out.csv
id,date,amount,category,note
2,2026-12-01,80.0,交通,
1,2026-12-02,120.0,餐飲,"午餐, 含飲料"
```

功能 commit 原文：

```
17c8c958dcb84278bacfe4ad578bd0afa908a722
feat(export): export expenses to a CSV file

Add `export --output <file> [--month YYYY-MM]`. Columns are
id,date,amount,category,note, ordered like `list`. The file is written
as UTF-8 with BOM so Excel opens Chinese text correctly; commas,
quotes and newlines in notes are escaped by the csv module.

An existing output file is overwritten; an unwritable path or a bad
month is reported with exit code 1.
```

需要改進：
- 本輪沒有 ⚠️、❌。金額目前輸出成 `80.0` 這種浮點數格式，功能 7 改成精確金額後會一起改變。
- 本輪沒有在真的 Excel 裡開檔驗證，只用 `xxd` 確認了 BOM；建議你實際用 Excel 開一次確認。
