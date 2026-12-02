---
name: trunk-based-development
description: 依 trunkbaseddevelopment.com 官方網站的規則，規劃、檢查、修正團隊的分支與發佈流程（Trunk-Based Development／主幹開發）。使用者問分支策略怎麼選、要不要從 GitFlow 換掉、GitHub Flow 差在哪、PR 或 feature branch 可以開多久、幾個人能共用一條分支、release branch 怎麼切與何時刪、正式環境 bug 要修在哪條分支、cherry-pick 方向、要不要 code freeze、feature flag 怎麼做與清理、大型重構或換框架怎麼不開長命分支（Branch by Abstraction、strangler）、trunk 建置壞了怎麼辦、CI 與 code review 要多快、merge queue、monorepo，或多個 coding agent／worktree 同時改同一個 repo 時，都要使用這個 skill；即使使用者只說「我們的分支好亂」「這條分支要不要合」「hotfix 怎麼做」也適用。
---

# Trunk-Based Development

這個 skill 根據 https://trunkbaseddevelopment.com/ 整理（取得日期 2026-11-27）。核心只有一句：**所有人都在同一條 trunk（`main`）上協作，用一套技巧抵抗開長命分支的壓力，所以不會有合併地獄，也不會弄壞建置。**

為什麼要這麼嚴格：分支會拉開「還沒整合的程式碼」與「可發佈版本」之間的距離。距離越大，合併時越可能弄壞東西、越難合、越晚發現重工或不相容（S03 "Distance"）。下面每條規則都是為了把這個距離壓到最小。

原網站刻意不把它縮寫成「TBD」，回答時也不要用這個縮寫（會跟「待定」混淆）。

## 全部規則（細節與原文出處見 references/rules.md）

### trunk 與分支

| # | 規則 |
|---|---|
| R1 | 只有一條共享開發分支（trunk），不建立其他長命開發分支 |
| R2 | 不弄壞建置：每個 commit push 前都要能證明建置會過 |
| R3 | trunk 隨時可發佈，接到通知後一小時內能上線 |
| R4 | 每天多次從 trunk 拉最新變更（Chasing HEAD） |
| R5 | 至少每 24 小時 commit 到 trunk 一次 |
| R6 | 短命分支最多約兩天（含等審查的時間） |
| R7 | 一條短命分支只屬於一個人（或一對 pair，或一個人和他自己的 coding agent） |
| R8 | 一個人同時只有一條短命分支；用 worktree 開多條時，每條各自遵守 R6 並各自合回 |
| R9 | 合併方向只有兩種：trunk → 短命分支（追上 HEAD），以及結案時短命分支 → trunk |
| R10 | 合回後立刻刪除分支；保留審查留言，不保留分支 |
| R11 | 短命分支只用來審查與 CI，不產生或發佈 artifact |

### Breaking the contract：短命分支絕對不可以

1. 把還不能單獨上線的半成品合到 trunk
2. 合到別人的短命分支
3. 合到任何 release branch
4. 開發者的 clone 之間直接互相拉（第 2 項的變形）
5. 讓別人（或別人的 coding agent）加入你的分支（pair 夥伴除外）

### 發佈與修 bug

| # | 規則 |
|---|---|
| R12 | release branch 發佈前幾天才切（just in time），不再開發新功能 |
| R13 | 正式環境 bug：在 trunk 重現 → 加測試 → 修 → trunk CI 過 → cherry-pick 到 release branch → release CI 再過 |
| R14 | cherry-pick 只能 trunk → release branch，不能反向 |
| R15 | 不從 trunk 一般合併（或全部 cherry-pick）到 release branch；需要這樣做代表 branch 切錯天 |
| R16 | release branch 之間不互相合併；從 trunk 分別 cherry-pick |
| R17 | release branch 不合回 trunk；不用了先在發佈的 commit 打 tag 再刪 |
| R18 | 一條 release branch 不跨好幾個大版本；cherry-pick 應越來越少直到歸零 |
| R19 | 不做 code freeze，每天都一樣；只有少數人處理發佈 |
| R20 | 不做 un-merge；未完成的功能放在 feature flag 後面 |

### 建置、CI 與審查

| # | 規則 |
|---|---|
| R21 | 本機建置腳本跟 CI 是同一支 |
| R22 | 不把 CI 當拐杖：push 前自己在本機（或私人租用的機器）確認是綠的 |
| R23 | 超過三人就要有 CI daemon，監看 trunk 與短命分支 |
| R24 | trunk 壞了要大聲通知，優先 revert（鎖 trunk 或 bot 自動 revert），不在大家等待時 fix forward |
| R25 | 最好進 trunk 前就有人的審查與 CI 的通過；進 trunk 後 CI 再跑一次，失敗就自動 revert |
| R26 | PR 審查：幾分鐘最好，幾十分鐘可接受，超過一兩小時就在拖慢 cycle time |
| R27 | 共同擁有程式碼：退件要有客觀、公開的理由；人人都能讀所有檔案 |
| R28 | CI 要涵蓋 feature flag 的合理組合 |
| R29 | AI 寫的程式由獨立的審查 agent 先審，人在上一層；撰寫的 agent 審自己不算審查 |

## 工作流程

### A. 檢查一個 repo 的分支是否符合規則

1. 跑唯讀的盤點腳本：
   ```bash
   python3 <skill-dir>/scripts/check_branches.py <repo> [--trunk origin/main] [--max-days 2] [--release-pattern '^release/']
   ```
   它會檢查 R6、R7、R8、R10、R14 與 Breaking the contract 第 2／4 項，並列出每條分支的未合入 commit 數、存活天數、作者。先 `git fetch` 才能看到最新的遠端分支。
2. 腳本看不到的部分要人工確認：PR 從開出到合入花了多久（R26）、CI 設定與執行時間、release branch 怎麼產生、有沒有 code freeze、feature flag 有沒有清理。可以看 `.github/workflows`、`.gitlab-ci.yml`、`gh pr list --state merged --json createdAt,mergedAt` 之類的資料。
3. 回報時逐項列出：違反哪條規則、證據（分支名、commit、數字）、建議的修正方式。R7 的多作者和 R14 的 release branch 變更可能是合理的例外（pair、trunk 上重現不了的 bug），要說明並問使用者，不要直接判錯。
4. **不要自己刪分支、revert、改寫歷史**；這些都要使用者明確同意。

### B. 幫團隊選分支風格或導入

1. 先確認前置條件（references/exceptions.md 第 5.1 節）：迭代長度、story 能不能拆到幾小時內完成、本機建置時間、自動化測試、VCS 速度。缺的項目要先補，否則只能做到部分。
2. 依 5.2 節選風格：
   - 少於約 16 人、建置快 → 直接提交 trunk
   - 16 人以上，或規定每個變更要具名的人核准 → 短命分支 + PR + CI
   - 人少但 coding agent 多、commit 頻率高 → 直接提交 trunk + merge／commit queue + AI-led review（安全網要在 commit 量到之前建好）
   - 有 coding agent 時看「同時寫入的人加 agent 數」和尖峰 commit 頻率，不只看人數
3. 依發佈頻率選發佈方式：高頻 → 從 trunk 發佈（S13）；低頻 → just-in-time release branch（S12）。
4. 從 GitFlow 等多分支模型遷移時，參考 references/exceptions.md 2.7 節的比較說明為什麼要換。

### C. 回答「這件事該怎麼做」

依情境讀 references/procedures.md 對應的步驟：

| 使用者的情境 | 步驟 |
|---|---|
| 日常開發循環 | 4.1 |
| 直接 push 到 trunk | 4.2 |
| 開 PR、rebase、squash、worktree | 4.3 |
| 大型重構、換函式庫（同語言） | 4.4 Branch by Abstraction |
| 未完成的功能要先合進去、A/B 測試、runtime 開關 | 4.5 Feature flag |
| 切 release branch、hotfix、patch release、backport | 4.6 |
| 每天多次發佈 | 4.7 |
| trunk 建置壞了 | 4.8 |
| 建置太慢、flaky test、要不要 push 到 PR 看 CI | 4.9 |
| 多個 coding agent 同時工作 | 4.10 |

新舊系統不同語言、不同行程時用 Strangulation，不用 Branch by Abstraction（references/exceptions.md 2.6 節）。

### D. 自己以 coding agent 身分改程式時

1. 開工前同步 trunk；改動要小，一個 commit 是能上線的一小步。
2. push 前跑本機建置與測試（能查 TIA 對照表就只跑受影響的測試），不要靠「push 後看 CI」驗證。
3. 跨越一個 commit 的工作放在 feature flag 或抽象層後面。
4. 不把自己的分支跟其他 agent 或其他人的分支互相合併，只透過 trunk 整合。
5. 使用者的專案有自己的分支規範（CONTRIBUTING.md、分支保護規則）時，以專案規範為準，並指出跟這些規則不同的地方。

## 例外（細節見 references/exceptions.md 第 6 節）

- bug 在 trunk 上真的重現不了 → 可以在 release branch 修再合回 trunk，但要說明回歸風險
- 持續交付團隊 → 不用 release branch，roll forward
- 三四人的小團隊 → 可以直接 commit trunk，可以晚點才架 CI；建置壞了可以快速修好而不一定 revert
- release branch 可以從 HEAD 之前的已知良好 commit 切
- 要長期支援舊 API、讓客戶自己決定升級時間 → Branch by Abstraction 不適用
- 開源專案的外部 PR → 可以慢慢審
- 只能在 push 後跑的檢查 → 放在 PR 或 merge queue 的自動 job，當作進 trunk 的關卡

## 參考檔案（需要時再讀）

| 檔案 | 什麼時候讀 |
|---|---|
| references/rules.md | 需要 R1–R29 的完整說明與出處，或反模式對照表（「你做錯了」） |
| references/procedures.md | 需要逐步操作：日常循環、PR、BbA、feature flag、release branch、建置壞掉、快速建置、coding agent |
| references/exceptions.md | 需要方法論（三種風格、與 GitFlow／GitHub Flow 比較）、適用條件、例外 |
| references/sources.md | 需要原始網址、名詞定義、數字速查（兩天、幾分鐘、24 小時、3 秒等）、歷史 |
| scripts/check_branches.py | 盤點任何 git repo 的分支是否違反規則（唯讀） |

回答時附上規則編號（R1–R29）和出處代號（S01–S29，對照 references/sources.md），讓使用者能回 https://trunkbaseddevelopment.com/ 原頁面核對。網站會更新，引用數字時提醒是 2026-11-27 取得的版本。
