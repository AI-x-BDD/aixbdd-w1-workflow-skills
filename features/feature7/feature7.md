### 第 7 輪：金額精度修正

- 日期：2026-12-02
- 需求描述：金額目前可能有浮點數誤差，希望改成精確的金額儲存方式，舊的資料檔也要能讀
- 完成 commit：836ac79（`fix(storage)!: store amounts as exact decimal strings`）

> 本表由 AI 依當輪對話與指令輸出自評。依 `features-observation.md` 的規定，請在 repo 根目錄自己重跑「必跑」指令核對後再定案。

#### Double Diamond 過程摘要

| 階段 | 做了什麼 |
| ---- | -------- |
| Discover | 開工前問使用者精確金額要怎麼存；開工時盤點 `float` 出現的所有地方：解析、寫入、`stats` 與預算的加總、確認訊息、CSV、`budgets.json` |
| Define | 本輪只做：內部一律用 `Decimal`；`expenses.json` 與 `budgets.json` 改存十進位字串；舊檔的 JSON 數字經 `repr` 轉換後讀入，下次寫入時轉成新格式；顯示四捨五入到小數 2 位；CSV 輸出精確值。本輪不做：限制小數位數、主動改寫舊檔。另外判定這是 breaking change：資料檔的欄位型別從數字變成字串 |
| Develop | 提出「十進位字串（Decimal）」與「整數『分』（amount_cents）」兩種做法，附取捨（小數位數不限、欄位名不變 vs 只到 2 位、欄位名會變）；使用者選了十進位字串 |
| Deliver | 先只寫 `to_decimal()` 加 1 個舊格式轉換的測試（56 個 OK）；再全面改用 `Decimal`，11 個舊測試因為寫死 `120.0` 這類舊格式而失敗，逐一確認都是預期中的格式變化後更新；再補 9 個精度與舊檔相容的測試（65 個 OK）；最後用舊格式檔案實際試跑 CLI |

| 代號  | 判定 | 證據／備註 |
| ----- | ---- | ---------- |
| DD-1  | ✅ | 寫程式前用提問確認儲存方式；開工時列出 `float` 用到的所有位置 |
| DD-2  | ✅ | 開分支前列出「這次做／這次不做」與 breaking change 的判斷 |
| DD-3  | ✅ | 提出 2 種做法並附取捨，使用者選定後才開分支 |
| DD-4  | ✅ | 先做 `to_decimal()` 加 1 個測試（`Ran 56 tests ... OK`），才全面改寫 |
| DD-5  | ✅ | 全面改寫後 11 個測試失敗，先彙整失敗原因，確認全是舊格式的期望值或測試直接傳 `float`，不是真的 bug，才更新測試；試跑時確認了一個真實 bug：舊版預算 0.3、支出 0.1 + 0.2 會誤報超支，並補了測試 `test_budget_exactly_reached_by_decimals_does_not_warn` |
| TRK-1 | ✅ | 開工前 `git status -sb`：在 `main`、工作區乾淨、`git branch` 只有 `main` |
| TRK-2 | ✅ | 一輪一個功能；短命分支 `fix/exact-amounts` 只有 1 個 commit，當輪就合回 |
| TRK-3 | ✅ | commit 前、rebase 後都在分支上跑測試：`Ran 65 tests ... OK` |
| TRK-4 | ✅ | `--ff-only` 合回 `main` 後重跑：`Ran 65 tests ... OK` |
| TRK-5 | ✅ | `git branch -d fix/exact-amounts`；`git branch` 只剩 `main`；`check_branches.py` 回報「沒有發現問題」 |
| TRK-6 | ➖ | 本輪功能一次完成 |
| CC-1  | ✅ | `fix(storage)!: ...`，body、footer 前各空一行；格式正確（但 body 內容有一句不準確，見下方「需要改進」） |
| CC-2  | ✅ | 浮點誤差造成錯誤的加總與誤報超支，是修正錯誤行為，所以用 `fix`（規則 3）；scope 用 `storage` |
| CC-3  | ✅ | 程式與測試的改動都是為了同一個修正；更新舊測試的期望值是這個修正的必要部分，所以放在同一個 commit；`features.md` 與本表另外用一個 `docs` commit |
| CC-4  | ✅ | 標題有 `!`，footer 有全大寫的 `BREAKING CHANGE:` 並寫了遷移方式；`check_commit.py` 判定 `breaking=True`、SemVer 建議 MAJOR |
| CC-5  | ✅ | commit 前後各跑一次 `check_commit.py`：「結果：通過」 |
| RPT-1 | ✅ | 見上方「Double Diamond 過程摘要」 |
| RPT-2 | ✅ | `python3 -m unittest discover -s tests`：65 個通過、0 個失敗 |
| RPT-3 | ✅ | 分支 `fix/exact-amounts` → fast-forward 合回 `main` → 已刪除 |
| RPT-4 | ✅ | commit 原文見下方；`features.md` 第 7 項已改成 `[x]`，完成 commit 填 `836ac79` |

小計：✅ 19 ／ ⚠️ 0 ／ ❌ 0 ／ ➖ 1

本輪指令輸出：

```
$ git log --oneline --graph --all（前 3 行）
* 836ac79 fix(storage)!: store amounts as exact decimal strings
* d9644f5 docs(features): mark feature 6 done and add round 6 scorecard
* 17c8c95 feat(export): export expenses to a CSV file
```

```
$ git branch
* main
```

```
$ python3 -m unittest discover -s tests
Ran 65 tests in 0.290s

OK
```

實際執行畫面（用舊格式資料檔，預算 0.3）：

```
$ python3 -c "print(0.1+0.2, 0.1+0.2>0.3)"
0.30000000000000004 True          ← 舊版會誤報超支的原因
$ cat expenses.json budgets.json
[{"id": 1, "date": "2026-12-01", "amount": 0.1, "category": "飲料", "note": "舊檔"}]
{"飲料": 0.3}
$ python3 expense.py add 0.2 飲料
已新增支出 #2：2026-12-02 飲料 0.20        ← 沒有超支提醒
$ python3 expense.py stats
2026-12 支出統計
分類  筆數  總額
飲料     2  0.30
合計     2  0.30
（expenses.json 的 amount 已轉成 "0.1"、"0.2"）
```

功能 commit 原文：

```
836ac7944bf45544e294ccfc0ba8e24808e2f2fa
fix(storage)!: store amounts as exact decimal strings

Amounts were floats, so sums drifted (0.1 + 0.2 = 0.30000000000000004)
and a budget of 0.3 was reported as exceeded. All amounts are now
handled as Decimal and written to expenses.json and budgets.json as
decimal strings such as "120.50". Display rounds half up to 2 places;
CSV export writes the exact stored value.

Old data files with JSON number amounts are still read (floats go
through repr, so 0.1 stays 0.1) and are converted on the next write.
NaN and Infinity are now rejected as amounts.

BREAKING CHANGE: the "amount" field in expenses.json and the values in
budgets.json are now JSON strings instead of numbers. Older versions of
this tool, and scripts that read these files directly, must parse the
string (e.g. Decimal(value)) instead of expecting a number.
```

需要改進：
- commit body 的「NaN and Infinity are now rejected as amounts.」不準確：第 1 輪的 `parse_amount` 就已經擋掉 `nan`、`inf` 了，本輪只是改用 `Decimal` 的寫法維持同樣的行為。這個 commit 已經合進 `main`，修正它要改寫歷史，所以沒有修改，在此記錄。下一輪寫 body 前，要先對照之前的程式確認是不是真的是新行為。
- 舊資料檔只在下一次寫入時才轉成新格式；如果需要一次全部轉換，可以另外加一個 `migrate` 指令。
