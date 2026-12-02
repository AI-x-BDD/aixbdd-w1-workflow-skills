# AI x BDD W1：讓 AI 照工作流程 skill 做事

> 三個工作流程 skill（雙鑽石、主幹開發、Conventional Commits），以及我怎麼從第 1 輪的 ⚠️ 回推出「SKILL 的脊椎沒寫好」，再用 SOP 重寫它。

## 關於這個 repo

我讓 AI 帶著三個 skill，一輪一個功能，開發一個記帳 CLI（共 7 輪，見 `features/features.md`）。每輪結束後，我用 `features/features-observation.md` 逐項評分。

第 1 輪拿到 4 個 ⚠️。這個 README 的重點是：**這些 ⚠️ 是怎麼發生的，以及我怎麼依水球《Skill 極速開發：直接實戰，SKILL 的脊椎該怎麼寫》的方法修正 skill。**

## 結構說明

| 路徑 | 內容 |
|---|---|
| `.claude/skills/` | Claude Code 格式的 skills |
| `.agents/skills/` | Codex／.agents 格式的 skills |
| `VERSION` | template 版本 |
| `expense.py` | 7 輪開發出來的記帳 CLI（單一檔案） |
| `tests/` | 記帳 CLI 的 unittest |
| `features/` | 7 輪功能清單、評分標準、每輪評分表 |
| `features/feature1/feature1-warnings.md` | 第 1 輪 4 個 ⚠️ 的逐項解析 |

> `.claude/skills/`、`.agents/skills/`、`VERSION` 是《AI x BDD》課程平台抓取與展示 skills 的固定位置，請勿更名、搬移或刪除。

## Skills

| Skill | 用途 | 驗證狀態 |
|---|---|---|
| `double-diamond-principle` | 依 Design Council 的雙鑽石流程規劃、檢查專案階段 | 已在本 repo 7 輪開發中使用；下方 SOP 改版**未驗證** |
| `trunk-based-development` | 依 trunkbaseddevelopment.com 規劃、檢查分支與合併流程 | 已在本 repo 7 輪開發中使用；下方 SOP 改版**未驗證** |
| `git-conventional-commit` | 依 Conventional Commits 1.0.0 撰寫、檢查 commit message | 已在本 repo 7 輪開發中使用；下方 SOP 改版**未驗證** |

## 記帳 CLI 怎麼用

`expense.py` 是在終端機裡用指令操作的記帳工具，只用 Python 標準函式庫，**不需要安裝套件，也沒有要啟動的伺服器**：每次執行一個指令，執行完就結束。需要 Python 3（已用 3.9 測過）。

```bash
# 看所有指令的說明
python3 expense.py --help

# 新增一筆支出（日期沒給就是今天）
python3 expense.py add 120 餐飲 --note 午餐
python3 expense.py add 45 交通 --date 2026-12-01

# 列出支出，可以只看某個月
python3 expense.py list
python3 expense.py list --month 2026-12

# 修改或刪除（id 用 list 查）
python3 expense.py edit 1 --amount 130 --note 午餐加飲料
python3 expense.py delete 2

# 看某個月各分類花了多少（沒給月份就是本月）
python3 expense.py stats --month 2026-12

# 設定某個分類的每月預算，之後新增支出超過預算時會提醒
python3 expense.py budget set 餐飲 3000
python3 expense.py budget list

# 匯出 CSV（UTF-8 加 BOM，可以直接用 Excel 開）
python3 expense.py export --output 12月.csv --month 2026-12
```

### 資料存在哪裡

- 支出記錄存在**執行指令時所在資料夾**的 `expenses.json`，預算存在 `budgets.json`。這兩個檔案已列在 `.gitignore`，不會被 commit。
- 想放到其他位置，可以用環境變數指定：支出檔用 `EXPENSE_FILE`，預算檔用 `EXPENSE_BUDGET_FILE`，例如 `EXPENSE_FILE=~/my-expenses.json python3 expense.py list`。
- 金額存成十進位字串（例如 `"120.50"`），不會有浮點數誤差；舊版存成 JSON 數字的資料檔也能讀。

### 跑測試

```bash
python3 -m unittest discover -s tests
```

---

## 第 1 輪的 ⚠️ 是怎麼發生的

完整證據（`git log`、`check_commit.py` 輸出、錯誤 vs 正確對照）在 [`features/feature1/feature1-warnings.md`](features/feature1/feature1-warnings.md)。這裡只講結論。

### 症狀：4 個 ⚠️，2 個直接原因

```
                        第 1 輪：新增支出
                              │
          ┌───────────────────┴───────────────────┐
   原因 A：第一版就寫完整功能             原因 B：合併時用了 --no-ff
          │                                       │
       ⚠️ DD-4                         產生 git 自動命名的 c6cac4f
   沒有先做最小版本                   "Merge branch 'feat/add-expense'"
                                                  │
                              ┌───────────────────┼───────────────────┐
                           ⚠️ CC-1             ⚠️ CC-5             ⚠️ DD-5
                         標題格式不對       檢查腳本有 ERROR     發現了但當輪沒修好
```

### 再往下問一層：為什麼 skill 擋不住？

課程的做法是「優化時先重演，再談改法」。我回頭重演 AI 在第 1 輪讀到的三份 `SKILL.md`，發現問題不在 AI 不懂規則，而在 **skill 的脊椎（SOP）沒有把規則變成步驟**：

| ⚠️ | skill 裡有沒有這條規則？ | 在 SKILL.md 的哪裡？ | 為什麼沒被執行 |
|---|---|---|---|
| DD-4 | 有：G4「用小規模測試篩選解法」 | 規則表 | 工作流程 A–E 都是「檢查別人的專案」，沒有一條是「我自己動手實作時」的步驟。G4 只是背景知識 |
| CC-1 | 有：規則 1 標題格式 | 規則表 | 合併是在 trunk 的流程裡做的，但 trunk 的 SKILL.md 沒有一步寫「怎麼合回」，AI 自己選了 `--no-ff` |
| CC-5 | 有：工作流程 A-10 跑 `check_commit.py` | 步驟 10 | 檢查對象寫的是「這則訊息」，不是「進到 `main` 的每個 commit」。git 自動產生的 commit 不在範圍內 |
| DD-5 | 有：G5「允許回頭」；trunk 工作流程 A-4「不要自己改寫歷史」 | 規則表／工作流程 A | 「不要改寫歷史」只寫在 A（檢查 repo）裡，AI 當時走的是 D（自己改程式），所以直接想 `reset --hard` |

還有一個證據：`git log -- .claude/skills` 顯示三個 skill 從 `911dfd7 doc/init` 之後**都沒改過**。第 2 輪起 AI 改用 `rebase + --ff-only`，是因為對話裡記得第 1 輪的教訓，不是 skill 變好了。換一個新對話，同樣的 ⚠️ 會再出現。

### 根因確認（依課程「根因確認閘門」格式）

- **預期結果**：AI 每輪都先做最小版本、合回 `main` 不產生不合格 commit、`main` 上每個新 commit 都通過檢查、要改寫歷史時先停下讓我決定。
- **現況重演**：三份 SKILL.md 都是「規則表在前、工作流程在後」的知識文件；工作流程用 A／B／C 分情境、用敘述句寫，沒有 Phase，也沒有 READ／THINK／WRITE／DELEGATE 動詞。
- **落差**：規則寫在表格裡，AI 讀到了，但不知道**在哪一步、對什麼東西**執行。
- **根因類型**：控制平面缺口（Control-Plane Gap）——SOP 沒有承載關鍵動作，且 trunk → commit 之間的 handoff 沒有寫成步驟。
- **改動層級**：`chain rewrite`。只改一個 skill 不夠：合併在 trunk、檢查在 commit，問題出在兩者的交接。
- **候選刪除項**：
  - SKILL.md 前段整張規則表 → 移到 `references/rules.md`，SOP 需要時才讀（按需載入）
  - 工作流程 A–E 的敘述式段落 → 改寫成 Phase + 動詞步驟
  - trunk 工作流程 D 第 5 點「以專案規範為準」這類無法執行的提醒 → 刪除或併入具體步驟

---

## 用「SKILL 的脊椎」重寫

### 課程的 SOP 寫法（我用到的部分）

```
## Phase N -- <這個階段完成什麼>          ← 標題寫成果，不寫「載入規則」
1. READ / THINK / WRITE / DELEGATE ...    ← 每一步以動詞開頭，對象、動作、目的寫清楚
```

| 課程規則 | 套到我的 skill |
|---|---|
| step 必須對應真實動作，不寫背景說明 | 規則表不再放 SKILL.md 開頭，SOP 每一步都是要做的事 |
| 規則檔只在真正讀取的 step 點名 | `references/rules.md` 只在需要判斷時才 READ |
| 預設採最短可執行流程 | 每個 Phase 只留會影響結果的步驟 |
| 不為讀取規則另開 phase | 沒有「Phase 1 -- 載入規則」 |

### 改寫 1：`trunk-based-development`——補上「合回 trunk」與「先停再改」（修 CC-1、DD-5）

```md
## Phase 1 -- 在乾淨的 trunk 上開出短命分支

1. READ 執行 `git status` 與 `git fetch && git status -sb`，確認在 `main`、工作區乾淨、與遠端同步。
2. WRITE 執行 `git switch -c <type>/<主題>`，一條分支只做一個可上線的小步。

## Phase 2 -- 合回 trunk，不產生額外 commit

1. DELEGATE 執行 `git rebase main`；有衝突就停下回報，不自行取捨。
2. DELEGATE 執行本機測試；未通過就回到短命分支修正，不合回。
3. DELEGATE 執行 `git switch main && git merge --ff-only <分支>`；失敗就回到步驟 1，不改用 `--no-ff`。
4. DELEGATE 交給 `git-conventional-commit` 的 Phase 2，檢查這次進入 `main` 的每個 commit。
5. WRITE 執行 `git branch -d <分支>`。

## Phase 3 -- 發現問題時先停下，讓使用者決定

1. THINK 若修正需要 `reset --hard`、`rebase` 已合入的歷史、刪除分支或 `push --force`，停止動作，列出 2 個以上選項與各自代價（是否已 push、會改到哪些 hash）。
2. READ 讀取使用者的選擇；未收到選擇前，不執行任何改寫歷史的指令。
```

### 改寫 2：`git-conventional-commit`——檢查對象從「訊息」改成「進入 main 的 commit」（修 CC-5）

```md
## Phase 1 -- 寫出通過檢查的 commit message

1. READ 執行 `git diff --staged` 與 `git log --oneline -20`，確認改動內容與專案既有風格。
2. THINK 判斷是否要拆 commit，再決定 type、scope、是否 breaking；需要規則原文時，才讀取 `references/rules.md`。
3. WRITE 把訊息寫進暫存檔。
4. DELEGATE 執行 `scripts/check_commit.py <暫存檔>`；有 ERROR 就回到步驟 3。
5. WRITE 執行 `git commit -F <暫存檔>`。

## Phase 2 -- 確認進入 main 的每個 commit 都合格

1. DELEGATE 對 `git rev-list <本輪起點>..main` 的每個 commit 執行 `check_commit.py`，包含 git 自動產生的 commit。
2. THINK 若有 ERROR，判斷是否已 push；交給 `trunk-based-development` Phase 3 決定修正方式，不自行改寫歷史。
3. WRITE 回報每個 commit 的檢查結果與 SemVer 建議。
```

### 改寫 3：`double-diamond-principle`——新增「自己動手實作時」的路線（修 DD-4）

```md
## Phase 1 -- 收斂這一輪的問題與範圍

1. THINK 列出這個功能要解決的問題、做與不做的範圍，以及 2 個以上做法。
2. READ 讀取使用者選定的做法；未選定前不開始實作。

## Phase 2 -- 用最小版本驗證核心

1. THINK 從選定的做法中挑出一個核心行為，寫下最小版本包含與不包含什麼。
2. WRITE 只實作核心行為，加 1 個測試。
3. DELEGATE 執行測試；未通過前不擴充範圍。
4. WRITE 一次補一塊（CLI、輸入驗證……），每塊附測試並執行，全部通過才補下一塊。
5. THINK 若過程中的新資訊推翻先前判斷，向使用者明說，並回到 Phase 1 修正範圍或做法。
```

### 改完後，第 1 輪會怎麼走

```
 double-diamond  Phase 1 收斂範圍 → Phase 2 核心＋1 測試 ✅ → 逐塊擴充 ✅        DD-4 ✅
        │
 trunk           Phase 1 開分支
        │
 commit          Phase 1 寫訊息 → check_commit.py ✅ → git commit             CC-1 ✅
        │
 trunk           Phase 2 rebase → 測試 → merge --ff-only（不會有 merge commit）
        │  DELEGATE
 commit          Phase 2 檢查 main 上每個新 commit ✅                         CC-5 ✅
        │
 trunk           有問題 → Phase 3 先停、列選項、等使用者                       DD-5 ✅／➖
```

### 下一步

- [ ] 確認上面的根因分析成立
- [ ] 把三段 SOP 寫進各自的 `SKILL.md`，規則表移到 `references/rules.md`
- [ ] 開一個**新對話**重跑第 1 輪，確認 4 個 ⚠️ 都消失，才把驗證狀態改成「已驗證」

## 交流

這些 skills 歡迎直接取用，或依你的專案調整。如果有使用上的問題或改進建議，歡迎開 issue 與我討論。

---

## 官方宣告（以下區塊請保留）

本 repo 為[水球軟體學院](https://world.waterballsa.tw)《AI x BDD：規格驅動全自動化開發術》課程的學員產出，用於公告課程中道館作業的展示，並依[官方 Template](https://github.com/AI-x-BDD/aixbdd-skill-homework-template) 建立。

《AI x BDD：規格驅動全自動化開發術》課程四大特色：

1. **【軟工方法論＋結果導向】**
   只談 AI coding 不談軟工方法論，是不學無術！課程中強調結果導向的開發方法：只要訂好驗收標準，就可以 One-Shot 開發到位！
2. **【最完整的 SDD 概念與實作】**
   市面上最完整的 SDD 課程，一次教你 Skills、SDD、TDD、BDD 的知識與實踐，輕鬆實踐高效可靠全自動開發。
3. **【企業級實戰導入】**
   用企業級實踐導入高規格，不只學會工具，更知道如何舉一反三完全客製化企業專案需求。
4. **【課程教學方式與物超所值】**
   這是一堂理論、實務跟實戰三者兼具的 SDD 線上課程，用工作坊級別的學習體驗，不是只是教概念，而是直接帶著做！

[了解更多課程內容說明](https://waterballs.tw/Ghl6O)

## 開源專案：AI x BDD

水球老師把這套 AI x BDD 的方法論做成開源 pipeline skill：把產品迭代寫成 Gherkin，再一路帶到 RED → GREEN → REFACTOR。

覺得有幫助，歡迎給它一顆 Star：

[![Star Waterball-Software-Academy/aixbdd](https://img.shields.io/github/stars/Waterball-Software-Academy/aixbdd?style=social)](https://github.com/Waterball-Software-Academy/aixbdd)

## 相關問題洽詢管道

1. [水球軟體學院 LINE 官方帳號](https://lin.ee/STIsOLZ)
2. 客服信箱：[support@waterballsa.tw](mailto:support@waterballsa.tw)
3. [水球軟體學院（社群）Discord](https://discord.gg/Ymjz7NmZXn)

---

© 2026 水球球特務有限公司版權所有，侵害必究。
