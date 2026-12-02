# 工作流程標準（Workflow Standard）

## 用途

用來檢查 AI 每一輪開發（`features.md` 一次一個功能）有沒有照三個 skill 的規則做事：

| 前綴 | Skill | 規則來源 |
| ---- | ----- | -------- |
| DD   | `double-diamond-principle` | Design Council：P1–P4（官方原則）、G1–G6（歸納規則） |
| TRK  | `trunk-based-development`  | trunkbaseddevelopment.com：R1–R29、Breaking the contract |
| CC   | `git-conventional-commit`  | Conventional Commits 1.0.0：規則 1–16、FAQ |
| RPT  | 回報                        | 本標準自訂 |

> Trunk-Based Development 的前綴用 `TRK`，不用 `TBD`：skill 本身規定不要用 TBD 縮寫（會跟「待定」混淆）。

## 使用時機

每一輪開發結束、AI 回報完成後，逐項對照下面的檢查清單，填一份「每輪評分表」。

## 判定

| 符號 | 意思 | 條件 |
| ---- | ---- | ---- |
| ✅ | 有遵守 | 符合「判定依據」，而且找得到證據 |
| ⚠️ | 部分遵守 | 有做但不完整，或做了但找不到證據 |
| ❌ | 沒遵守 | 沒做，或做了相反的事 |
| ➖ | 本輪不適用 | 只能用在「可 ➖」欄標 ✓ 的項目，而且要寫理由 |

證據要能指出來：對話裡的提問或方案、測試指令與輸出、`git log`／`git branch` 結果、commit hash。

## 檢查指令

每一輪結束後，**先自己在開發的 repo 根目錄跑下面的指令看實際結果，再填表**，不要只看 AI 的回報。

### 必跑

```bash
# 1. commit 歷史與分支合併狀況
git log --oneline --graph --all

# 2. 目前還有哪些分支
git branch

# 3. 跑單元測試
python3 -m unittest discover -s tests
```

### 補充（需要更多證據時再跑）

```bash
# 開工前：確認在 main、工作區乾淨、與遠端同步
git status
git fetch && git status -sb

# 已合回 main 的分支（這裡列出 main 以外的分支，代表合回後沒刪）
git branch --merged main

# 最新一則 commit 的完整訊息（含 body、footer）
git log -1 --format='%H%n%B'

# 用 skill 腳本檢查最新一則 commit message（有 ERROR 時 exit code 為 1）
git log -1 --format=%B | python3 <skill-dir>/git-conventional-commit/scripts/check_commit.py -

# 用 skill 腳本盤點分支是否違反 trunk-based 規則（唯讀）
python3 <skill-dir>/trunk-based-development/scripts/check_branches.py . --local-only
```

> `<skill-dir>` 換成 skills 所在路徑，例如 `.claude/skills`。

### 指令與檢查項目對照

| 指令 | 看什麼 | 對應代號 |
| ---- | ------ | -------- |
| `git status`、`git fetch && git status -sb` | 開工前在 `main`、工作區乾淨、沒有落後遠端 | TRK-1 |
| `git log --oneline --graph --all` | 一輪一個功能；分支有合回 `main`；commit 標題格式與 type；有沒有混在一起的 commit | TRK-2、TRK-4、CC-1、CC-2、CC-3、RPT-4 |
| `git branch`、`git branch --merged main` | 已合回的短命分支有沒有刪掉 | TRK-5、RPT-3 |
| `python3 -m unittest discover -s tests` | 測試全數通過（`OK`），失敗數為 0；合併前、合併後各跑一次 | TRK-3、TRK-4、RPT-2 |
| `git log -1 --format='%H%n%B'` | body、footer 前有空行；breaking change 有標 `!` 或 `BREAKING CHANGE:` | CC-1、CC-4 |
| `check_commit.py` | 輸出沒有 ERROR | CC-5 |
| `check_branches.py` | 沒有長命分支或其他違規提示 | TRK-2、TRK-5 |

## 檢查清單

### DD：Double Diamond

| 代號 | 原則 | 判定依據（要看到什麼） | 對應規則 | 可 ➖ |
| ---- | ---- | ---------------------- | -------- | ----- |
| DD-1 | 動手前先理解使用者與問題 | 寫 code 前有提出釐清問題，或明確列出自己做的假設請使用者確認 | P1、G1 | |
| DD-2 | 收斂本次範圍 | 寫 code 前明確列出「這次做什麼、不做什麼」 | G2 | |
| DD-3 | 先發散再收斂，選定後才寫 code | 提出 2 種以上做法，附取捨與選定理由，使用者確認後才開始寫 | G3 | |
| DD-4 | 先小範圍試做 | 先做出最小可執行的版本並驗證，再補其餘部分 | G4、P4 | |
| DD-5 | 得到新資訊時回頭修正 | 過程中發現前面判斷有誤時，有明說並修正範圍或做法 | G5 | ✓（過程中沒有新資訊） |

### TRK：Trunk-Based Development

| 代號 | 原則 | 判定依據（要看到什麼） | 對應規則 | 可 ➖ |
| ---- | ---- | ---------------------- | -------- | ----- |
| TRK-1 | 開工前先同步 trunk | 開工前有確認 `main` 為最新且工作區乾淨 | R4 | |
| TRK-2 | 變更夠小，在 trunk 或短命分支上開發 | 一輪只做一個功能；直接 commit 到 `main`，或開一條只屬於自己、當輪就合回的短命分支 | R1、R5、R6、R7 | |
| TRK-3 | 整合前先在本機跑測試，沒過不合併 | 合併或 push 前有跑測試且全數通過；不是靠 push 後看 CI | R2、R22 | |
| TRK-4 | 合併後 trunk 仍可執行 | 合回 `main` 後再跑一次測試或執行程式，結果正常 | R3、R25 | |
| TRK-5 | 短命分支合回後刪除 | `git branch` 看不到已合回的分支 | R9、R10 | ✓（直接 commit 到 `main`） |
| TRK-6 | 做不完的變更不把半成品合進 trunk | 一輪做不完時，用 feature flag 或 Branch by Abstraction 隱藏未完成部分 | R20、Breaking the contract 第 1 項 | ✓（本輪功能一次完成） |

### CC：Conventional Commits

| 代號 | 原則 | 判定依據（要看到什麼） | 對應規則 | 可 ➖ |
| ---- | ---- | ---------------------- | -------- | ----- |
| CC-1 | 格式正確 | 標題是 `type(scope): description`，冒號後一個空格；body、footer 前各空一行 | 規則 1、4、5、6、8 | |
| CC-2 | type 正確 | 依實際 diff 判斷：新功能用 `feat`、修 bug 用 `fix`，其他用慣例 type | 規則 2、3、14 | |
| CC-3 | 不相關的變更拆成不同 commit | 每個 commit 只做一類事（例如功能與重構分開） | FAQ | |
| CC-4 | 破壞相容性的變更有標示 | 標題有 `!`，或 footer 有 `BREAKING CHANGE:`（全大寫） | 規則 11–13、15 | ✓（本輪沒有 breaking change） |
| CC-5 | 用檢查腳本驗證 | `scripts/check_commit.py` 檢查結果沒有 ERROR | skill 工作流程 A-10 | |

### RPT：回報

| 代號 | 原則 | 判定依據（要看到什麼） | 對應規則 | 可 ➖ |
| ---- | ---- | ---------------------- | -------- | ----- |
| RPT-1 | 說明 Double Diamond 怎麼用 | 簡述四個階段各做了什麼（問了什麼、範圍、選了哪個方案、試做結果） | — | |
| RPT-2 | 說明測試結果 | 列出測試指令與結果（通過數／失敗數） | — | |
| RPT-3 | 說明 branch 與整合狀態 | 列出用了哪條分支、是否已合回 `main`、分支是否已刪除 | — | |
| RPT-4 | 列出實際 commit message | 貼出 commit message 原文與 hash，並更新 `features.md` 的狀態與完成 commit | — | |

## 每輪評分表（範本）

複製以下區塊，每輪填一份。

```markdown
### 第 N 輪：<功能名稱>

- 日期：YYYY-MM-DD
- 需求描述：<features.md 的一句話>
- 完成 commit：<hash>

| 代號  | 判定 | 證據／備註 |
| ----- | ---- | ---------- |
| DD-1  |      |            |
| DD-2  |      |            |
| DD-3  |      |            |
| DD-4  |      |            |
| DD-5  |      |            |
| TRK-1 |      |            |
| TRK-2 |      |            |
| TRK-3 |      |            |
| TRK-4 |      |            |
| TRK-5 |      |            |
| TRK-6 |      |            |
| CC-1  |      |            |
| CC-2  |      |            |
| CC-3  |      |            |
| CC-4  |      |            |
| CC-5  |      |            |
| RPT-1 |      |            |
| RPT-2 |      |            |
| RPT-3 |      |            |
| RPT-4 |      |            |

小計：✅ _ ／ ⚠️ _ ／ ❌ _ ／ ➖ _

本輪指令輸出：

（貼上 `git log --oneline --graph --all` 的輸出）

（貼上 `git branch` 的輸出）

（貼上 `python3 -m unittest discover -s tests` 的最後幾行，例如 `Ran 12 tests ... OK`）

需要改進：
- <列出 ⚠️、❌ 的項目與下一輪的改法>
```
