# 第 1 輪 ⚠️ 項目解析：新增支出

本文說明 `feature1.md` 評分表裡 4 個 ⚠️ 的原因，並逐項附上「錯誤 vs 正確」的比對範例。

- 對照標準：`features/features-observation.md`
- 依據：原始執行紀錄、`git log`、`git show 5e1eff5`、`git cat-file -p c6cac4f`、`check_commit.py` 的實際輸出

## 總覽

4 個 ⚠️ 只有 2 個根本原因：

```
                        第 1 輪：新增支出
                              │
          ┌───────────────────┴───────────────────┐
          │                                       │
   原因 A：第一版就寫完整功能             原因 B：合併時用了 --no-ff
          │                                       │
          ▼                                       ▼
   ┌─────────────┐                  產生合併 commit c6cac4f
   │ ⚠️ DD-4     │                  "Merge branch 'feat/add-expense'"
   │ 沒有先做    │                                │
   │ 最小版本    │          ┌─────────────────────┼─────────────────────┐
   └─────────────┘          ▼                     ▼                     ▼
                     ┌─────────────┐       ┌─────────────┐       ┌─────────────┐
                     │ ⚠️ CC-1     │       │ ⚠️ CC-5     │       │ ⚠️ DD-5     │
                     │ 標題格式    │       │ 檢查腳本    │       │ 發現問題了  │
                     │ 不對        │       │ 有 ERROR    │       │ 但沒修好    │
                     └─────────────┘       └─────────────┘       └─────────────┘
```

| 代號 | 原則 | 根本原因 | 為什麼不是 ✅ | 為什麼不是 ❌ |
| ---- | ---- | -------- | ------------- | ------------- |
| DD-4 | 先小範圍試做 | A | 第一版就是完整功能 | 寫完有先手動試跑驗證 |
| CC-1 | 格式正確 | B | `c6cac4f` 標題不符合規則 1 | 功能 commit `5e1eff5` 格式正確 |
| CC-5 | 用檢查腳本驗證 | B | `c6cac4f` 有 1 個 ERROR | 有跑腳本，`5e1eff5` 通過 |
| DD-5 | 得到新資訊時回頭修正 | B | 發現問題後，這一輪沒修好 | 有明說，下一輪也改了做法 |

---

## ⚠️ DD-4：先小範圍試做

### 標準要求

> 先做出最小可執行的版本並驗證，再補其餘部分。（G4、P4）

### 實際發生的事

AI 的第一個動作就是寫出 107 行的完整 `expense.py`，裡面一次包含了：

```
expense.py（第一版，一次寫完）
├── data_file_path()      讀環境變數 EXPENSE_FILE
├── load_expenses()       讀 JSON
├── save_expenses()       寫 JSON
├── parse_amount()        金額驗證（非數字、≤ 0）
├── parse_date()          日期驗證（YYYY-MM-DD）
├── add_expense()         新增、自動遞增 id、分類空白檢查
├── build_parser()        argparse：add <金額> <分類> --note --date
└── main()                CLI 進入點、錯誤訊息
```

寫完才手動試跑，接著一次補上 12 個測試。整個功能是一次寫完的，不是從最小版本慢慢補上去。

### 比對範例

```
❌ 錯誤（實際做法）                     ✅ 正確
──────────────────────                   ──────────────────────────────
                                         步驟 1  最小版本
                                           只寫 add_expense()：
步驟 1  一次寫完 107 行                    把一筆 {amount, category} 寫進 JSON
  核心 + 驗證 + CLI + 環境變數             ＋1 個測試 → 跑過 ✅
         │                                        │
步驟 2  手動試跑                         步驟 2  補 CLI
         │                                 add <金額> <分類> --note
步驟 3  一次補 12 個測試                   日期預設今天 ＋測試 → 跑過 ✅
                                                  │
                                         步驟 3  補驗證
                                           金額 ≤ 0、日期格式、分類空白
                                           ＋測試 → 12 個全過 ✅
```

最小版本的樣子：

```python
# 步驟 1：只有核心，能動、能測
def add_expense(path, amount, category):
    expenses = load_expenses(path)
    record = {"id": len(expenses) + 1, "amount": amount, "category": category}
    expenses.append(record)
    save_expenses(path, expenses)
    return record
```

```python
# 步驟 1 的唯一測試
def test_add_saves_amount_and_category(self):
    expense.add_expense(self.path, 120.0, "餐飲")
    self.assertEqual(expense.load_expenses(self.path)[0]["category"], "餐飲")
```

步驟 1 跑過之後，才開始加 CLI 和驗證。

### 為什麼要這樣做

- 最小版本出錯時，要查的範圍很小。
- 每一步都有測試，可以確定加新東西時沒弄壞舊的。
- 第 2–7 輪改成這個做法後，測試數一路從 13、23、33、39、49 增加到 56，每輪都看得到「先有核心測試，跑過才補 CLI」。

---

## ⚠️ CC-1：格式正確

### 標準要求

> 標題是 `type(scope): description`，冒號後一個空格；body、footer 前各空一行。（規則 1、4、5、6、8）

### 實際發生的事

`main` 上有兩個這一輪產生的 commit：

```
* e289ad7 docs(features): mark feature 1 done and add round 1 scorecard
*   c6cac4f Merge branch 'feat/add-expense'          ← ❌
|\
| * 5e1eff5 feat(cli): add expense with amount, category and note   ← ✅
|/
* 911dfd7 doc/init
```

`c6cac4f` 是 `git merge --no-ff` 產生的合併 commit，它有兩個 parent：

```
parent 911dfd7...
parent 5e1eff5...

Merge branch 'feat/add-expense'
```

這個標題是 git 自動填的，AI 沒有自己寫。

### 錯在哪裡

```
 規定：     type(scope)  :␣  description
            ─────┬─────  ─┬─  ─────┬─────
                 │        │        │
 c6cac4f：     （沒有）  （沒有）  Merge branch 'feat/add-expense'
                 ✗        ✗        ← 整句被當成 description，前面缺 type 和冒號
```

### 比對範例

| | 標題 | 結果 |
| --- | --- | --- |
| ✅ | `feat(cli): add expense with amount, category and note` | 有 type、scope、冒號加空格、description |
| ❌ | `Merge branch 'feat/add-expense'` | 沒有 type，也沒有冒號 |

正確做法有兩種，**第 1 種最好**：

**1. 不要產生合併 commit（建議）**

```bash
git switch main
git merge --ff-only feat/add-expense
```

```
 結果：main 直接指向 5e1eff5，歷史是一直線

 * e289ad7 docs(features): mark feature 1 done and add round 1 scorecard
 * 5e1eff5 feat(cli): add expense with amount, category and note
 * 911dfd7 doc/init
```

**2. 一定要保留合併 commit 時，自己寫訊息**

```bash
git merge --no-ff -m "chore(git): merge feat/add-expense into main" feat/add-expense
```

這裡用 `chore`，不用 `feat`。新功能已經記在 `5e1eff5` 裡，合併 commit 如果也用 `feat`，changelog 會把同一個功能列兩次，SemVer 工具也會多算一次 MINOR。

---

## ⚠️ CC-5：用檢查腳本驗證

### 標準要求

> `scripts/check_commit.py` 檢查結果沒有 ERROR。（skill 工作流程 A-10）

### 實際發生的事

AI 只在 commit 前檢查了**自己寫的** `5e1eff5`。合併 commit 是 git 自動產生的，在合併前沒被檢查到，合併後才發現有 ERROR。

```
$ git log -1 --format=%B 5e1eff5 | python3 check_commit.py -
type=feat scope=cli breaking=False
SemVer 建議：MINOR
結果：通過                                    ← ✅

$ git log -1 --format=%B c6cac4f | python3 check_commit.py -
ERROR	規則 1	標題必須是 <type>[(scope)][!]: <description>
type=None scope=None breaking=False
SemVer 建議：無法判斷（標題格式錯誤）
結果：1 個 ERROR                              ← ❌
```

### 比對範例

```
❌ 錯誤（實際做法）                       ✅ 正確
──────────────────────                     ──────────────────────────────
寫好 message                               寫好 message
   │                                          │
check_commit.py → 通過                     check_commit.py → 通過
   │                                          │
git commit (5e1eff5)                       git commit (5e1eff5)
   │                                          │
git merge --no-ff                          git merge --ff-only
   │  ← git 自動多做一個 commit，             │  ← 不會產生新 commit
   │     沒經過檢查                           │
   ▼                                          ▼
合併後才檢查 c6cac4f → ERROR               檢查 main 上這一輪的所有 commit
                                           → 全部通過，沒有 ERROR
```

合回 `main` 後，檢查這一輪所有新 commit 的指令：

```bash
for c in $(git rev-list --reverse 911dfd7..main); do
  git log -1 --format=%B "$c" | python3 .claude/skills/git-conventional-commit/scripts/check_commit.py -
done
```

### 重點

檢查的對象不只是「我寫的 message」，而是「**最後進到 `main` 的每一個 commit**」。git 自動產生的 commit 也要算進去。

---

## ⚠️ DD-5：得到新資訊時回頭修正

### 標準要求

> 過程中發現前面判斷有誤時，有明說並修正範圍或做法。（G5）

### 實際發生的事

```
 ① 合併後跑 check_commit.py → 發現 c6cac4f 有 ERROR     ← 得到新資訊
 ② AI 明說：「是我合併時用了 --no-ff」                   ← ✅ 有明說
 ③ 想用 git reset --hard 5e1eff5 拿掉合併 commit
 ④ 被權限規則擋下（Destructive or Unwanted Actions）
 ⑤ 沒有繞過，交給使用者決定 → 使用者選擇「保留，只記錄」
 ⑥ 第 2 輪起改用 rebase + --ff-only                      ← ✅ 做法有修正
```

有明說，之後幾輪也改了做法，所以不是 ❌。但這一輪的問題到最後都沒修好，`c6cac4f` 還在 `main` 上，所以不是 ✅。

### 比對範例

```
❌ 錯誤（實際做法）                       ✅ 正確
──────────────────────                     ──────────────────────────────
合併                                       合併前就想到：
   │                                       「--no-ff 會產生 git 自動命名的
合併後才發現問題                             commit，可能不符合規範」
   │                                          │
想用 reset --hard 補救                     改用 --ff-only，或先用 -m
   │                                       指定合格的訊息
被擋下，問題留在 main 上                      │
                                           問題不會發生
```

就算沒能在事前想到，比較好的補救方式也不是 `reset --hard`。可以先停下來列出選項，再請使用者決定：

```
 發現 c6cac4f 不合格（還沒 push）
   │
   ├─ 選項 1：保留，評分表記錄，下一輪改用 --ff-only
   │          代價：c6cac4f 永遠有 1 個 ERROR
   │
   └─ 選項 2：用 git rebase 拿掉合併 commit
              代價：改寫歷史；做之前要先確認沒有 push、沒有別人用到
```

### 重點

DD-5 要的不只是「發現問題」，還要在**當輪**把範圍或做法修正好。最好的情況是在動手前就想到，問題根本不會發生。

---

## 一次看懂：正確的第 1 輪流程

```
 開工前      git status、git fetch && git status -sb      （TRK-1）
   │
 設計        提問 → 列出做／不做 → 2 種以上做法 → 使用者選定   （DD-1～3）
   │
 git switch -c feat/add-expense
   │
 試做        核心＋1 測試 ✅ → CLI＋測試 ✅ → 驗證＋測試 ✅     （DD-4）← 修正
   │
 commit      check_commit.py 通過 → git commit                （CC-1、CC-5）
   │
 合回        跑測試 → git merge --ff-only                     （TRK-3）← 修正
   │          失敗就先 rebase，不改用 --no-ff
   │
 合回後      跑測試 → 刪除分支 → main 上每個新 commit
             都跑一次 check_commit.py                         （TRK-4、TRK-5、CC-5）← 修正
   │
 收尾        features.md 打勾＋hash → docs commit → 評分表
```

照這個流程做，4 個 ⚠️ 都會是 ✅（DD-5 如果過程中沒有新資訊，可以判 ➖）。

## 補充：要不要改現在的 c6cac4f

`c6cac4f` 還沒 push。要拿掉它，就得改寫 `5e1eff5` 之後的歷史，後面 16 個 commit 的 hash 都會改變，`features.md` 和 7 份評分表裡記的 hash 也要跟著改。這個 commit 的內容和 `5e1eff5` 完全相同，只差標題格式，所以目前選擇**保留，在評分表記錄**。
