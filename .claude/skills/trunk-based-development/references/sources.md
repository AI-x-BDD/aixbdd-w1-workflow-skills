# 資料來源、關鍵字、數字速查、歷史

取得日期：2026-11-27。網站會持續更新，引用數字時請提醒版本日期。原網站刻意不把 Trunk-Based Development 縮寫成 TBD，這裡也照做。

## 資料來源

| 代號 | 頁面 | 網址 | 用到的內容 |
|---|---|---|---|
| S01 | Introduction（首頁） | https://trunkbaseddevelopment.com/ | 一句話定義、Claims、Caveats、歷史 |
| S02 | Context | https://trunkbaseddevelopment.com/context/ | 前置條件與上層實踐（layer cake） |
| S03 | Five-minute overview | https://trunkbaseddevelopment.com/5-min-overview/ | Distance、日常流程、安全網、coding agent |
| S04 | Deciding factors | https://trunkbaseddevelopment.com/deciding-factors/ | 適用條件：迭代、story 大小、建置時間、VCS、commit 頻率 |
| S05 | Styles and Trade-offs | https://trunkbaseddevelopment.com/styles/ | 三種風格與人數範圍、選擇時的取捨 |
| S06 | Committing straight to the trunk | https://trunkbaseddevelopment.com/committing-straight-to-the-trunk/ | 直接提交主幹、AI agent 直接提交 |
| S07 | Short-lived feature branches | https://trunkbaseddevelopment.com/short-lived-feature-branches/ | 短命分支規則、合併方向、worktree、Breaking the contract |
| S08 | Feature flags | https://trunkbaseddevelopment.com/feature-flags/ | 實作、CI 組合、runtime flag、技術債 |
| S09 | Branch by Abstraction | https://trunkbaseddevelopment.com/branch-by-abstraction/ | 長時間變更的步驟與例外 |
| S10 | Application strangulation | https://trunkbaseddevelopment.com/strangulation/ | 跨語言的大型替換 |
| S11 | Concurrent development of consecutive releases | https://trunkbaseddevelopment.com/concurrent-development-of-consecutive-releases/ | 發佈順序調換、避險 |
| S12 | Branch for release | https://trunkbaseddevelopment.com/branch-for-release/ | release branch、cherry-pick 規則、Merge Meister |
| S13 | Release from trunk | https://trunkbaseddevelopment.com/release-from-trunk/ | 直接從主幹發佈 |
| S14 | Continuous Integration | https://trunkbaseddevelopment.com/continuous-integration/ | CI 定義、pre/post commit、high bar |
| S15 | Continuous Code Review | https://trunkbaseddevelopment.com/continuous-review/ | PR 審查時效、AI-led review |
| S16 | Continuous Delivery | https://trunkbaseddevelopment.com/continuous-delivery/ | CD 與 Continuous Deployment |
| S17 | Fast, Green Builds | https://trunkbaseddevelopment.com/fast-green-builds/ | 測試分層、mock、Test Impact Analysis、merge queue |
| S18 | Observed habits | https://trunkbaseddevelopment.com/observed-habits/ | 無 code freeze、Chasing HEAD、Build Cop、Shared Nothing |
| S19 | You're doing it wrong | https://trunkbaseddevelopment.com/youre-doing-it-wrong/ | 反模式清單 |
| S20 | Alternative branching models | https://trunkbaseddevelopment.com/alternative-branching-models/ | GitHub flow、GitFlow、Mainline、Cascade |
| S21 | Monorepos | https://trunkbaseddevelopment.com/monorepos/ | monorepo、directed graph build、diamond dependency |
| S22 | Expanding Contracting Monorepos | https://trunkbaseddevelopment.com/expanding-contracting-monorepos/ | sparse checkout |
| S23 | VCS features | https://trunkbaseddevelopment.com/vcs-features/ | VCS 需要的速度、merge、審查、權限 |
| S24 | VCS choices | https://trunkbaseddevelopment.com/vcs-choices/ | Git、Perforce、Subversion 等的比較 |
| S25 | Game Changers | https://trunkbaseddevelopment.com/game-changers/ | 歷史里程碑（Mondrian、merge queue、coding agents） |
| S26 | Publications | https://trunkbaseddevelopment.com/publications/ | 推薦這個模型的書籍與報告 |
| S27 | Key to branch diagrams | https://trunkbaseddevelopment.com/key/ | 示意圖圖例 |
| S28 | Book | https://trunkbaseddevelopment.com/book/ | 整站的 PDF／EPUB／MOBI 版本 |
| S29 | 網站原始碼 | https://github.com/paul-hammant/tbd | 每頁的 Markdown 原文與修改歷史 |

本文只整理上述頁面的內容。這些頁面連出去的外部文章（Martin Fowler、Continuous Delivery 一書、DORA 報告等）只寫到網站對它們的描述，沒有展開。


## 1. 關鍵字

| 關鍵字 | 意思 | 出處 |
|---|---|---|
| **trunk** | 團隊所有人共同開發的那一條分支。Git 社群自 2020 年起多稱 `main`（之前是 `master`）。名字不重要，重要的是它是唯一的共享開發分支。 | S01；S03 "What it is" |
| **HEAD** | trunk 的最新 commit。「Chasing HEAD」指一天多次從 trunk 拉最新的變更。 | S18 "Chasing HEAD" |
| **Distance（距離）** | 還沒進到 trunk 的程式碼跟 trunk 之間的距離。距離越大，合併時越可能出事、越難合、越晚發現重工或不相容。這個模型的目的就是把距離降到最小。 | S03 "Distance" |
| **long-lived branch（長命分支）** | 會存在好幾天以上、多人共用的開發分支。這個模型要避免的就是它。 | S01；S07 |
| **short-lived feature branch（短命分支）** | 從 trunk 開出、只屬於一個開發者（或一對 pair、或一個開發者和他的 coding agent）、最多存在兩天、合回後立刻刪除的分支。也叫 task branch、topic branch。bug fix 也適用。 | S07 |
| **Pull Request（PR）** | 在 GitHub 等平台上，把短命分支提交審查與 CI 驗證的機制。PR 要在「優先處理的審查」後合入，才算 Trunk-Based Development。 | S07；S15 "PRs from colleagues" |
| **committing straight to the trunk** | 不經 PR，跑完本機完整建置後直接 push 到 trunk。適合小團隊。 | S06 |
| **patch review system** | 把待審變更存在 VCS 之外（資料庫）審查與驗證的系統，例如 Google 的 Mondrian、Gerrit、Rietveld、Phabricator。 | S05 "Coupled Patch Review System" |
| **release branch（發佈分支）** | 在發佈前幾天「just in time」從 trunk 切出、只接受 cherry-pick 的分支；不再開發新功能，不合回 trunk，發佈結束後刪除。 | S12 |
| **release from trunk** | 不切 release branch，直接從 trunk（或 trunk 上的 tag）發佈。高頻發佈團隊用。 | S13 |
| **cherry-pick** | 只挑特定 commit 合到目標分支。這個模型只允許從 trunk cherry-pick 到 release branch，不反向。 | S12 "Cherry-picks from the trunk to branch ONLY" |
| **fix forward / roll forward** | 正式環境出 bug 時，在 trunk 修好再從 trunk 發佈，而不是去改 release branch。 | S01 Caveats；S12 |
| **feature flag（feature toggle）** | 用設定控制某個功能開或關，讓未完成的程式碼可以合進 trunk、甚至上線，但不生效。 | S08 |
| **Branch by Abstraction（BbA）** | 需要好幾天的大型變更，不開分支，而是在 trunk 裡先加一層抽象、做第二套實作、切換、再移除舊實作與抽象。 | S09 |
| **Strangulation（絞殺模式）** | 新舊系統是不同語言或不同行程時，用路由（例如 Apache）把流量逐步導到新系統，最後拔掉舊系統。 | S10 |
| **Continuous Integration（CI）** | 原意是「每個開發者至少每 24 小時把變更整合進同一條共享分支，並驗證」。現在常被誤用為「有一台 CI server 在跑」。 | S01；S14 |
| **CI daemon / build server** | 監看 trunk（與短命分支）並自動建置測試的服務，是安全網，不是開發者本機建置的替代品。 | S14；S17 |
| **Continuous Delivery（CD）** | 在 CI 之上，自動把通過的建置部署到 QA／UAT 環境。 | S16 |
| **Continuous Deployment** | CD 延伸到正式環境，可能每個 commit 都上線。 | S16 |
| **release ready（隨時可發佈）** | trunk 任何時候都能在一小時內上線。 | S03；S18 "Always Release Ready" |
| **code freeze** | 發佈前凍結程式碼。這個模型不做 code freeze。 | S18 "No Code Freeze" |
| **race to push** | Git 要求 push 前先 pull；commit 頻率高時，建置跑完前 trunk 又前進了，一直推不上去。 | S04 "Peak commit frequency" |
| **merge queue / commit queue** | 把要進 trunk 的變更排隊，逐一 rebase 到最新 HEAD、建置、通過才合入。解決 race to push。GitHub 於 2023 年 7 月正式推出；GitLab 叫 merge trains。 | S04；S17；S25 "Merge queues go mainstream" |
| **speculative merge** | CI 先在建置機上模擬「如果合進 trunk」的結果並建置，結果不推回 repo，只回報能不能合、會不會壞。 | S25 "TravisCI's per-commit speculative mergeability analysis" |
| **Build Cop** | 負責處理 trunk 建置壞掉的人（或 bot）：必要時鎖 trunk、找出壞掉的 commit、revert。 | S18 "Build Cop" |
| **Merge Meister** | 負責把 trunk 的修正 cherry-pick 到 release branch 的人（或一對 pair），通常輪值、兼職。 | S12 "Merge Meister role" |
| **Shared Nothing / microcosm** | 開發者本機可以獨立啟動整個應用並跑完所有測試，不連出網路；外部相依用 service virtualization（wire mock）替代。 | S18 "Shared Nothing" |
| **Test Impact Analysis（TIA）** | 用 coverage 建立「測試 ↔ 原始檔」對照表，commit 前只跑受影響的測試，完整測試交給 CI。 | S17 "Test Impact Analysis" |
| **directed graph build system** | Bazel、Buck、Nx 這類知道整個原始碼相依圖的建置系統，只建置與測試受影響的部分，並共享遠端快取。 | S17；S21 |
| **leased pre-push capacity** | 開發者私人租用的雲端或機房運算資源，用來在 push 前跑完整 CI 矩陣（不同 OS、瀏覽器等），用同一支建置腳本加參數觸發。 | S17 "Leased pre-push capacity" |
| **monorepo** | 把公司所有應用、服務、函式庫放在同一條 trunk，原子性一起提交；內部相依用原始碼而非版本號。 | S21 |
| **sparse checkout / expanding-contracting monorepo** | 只 checkout monorepo 裡目前需要的部分，可以隨時擴大或縮小。 | S22 |
| **AI-led review** | 由一個獨立於撰寫者的審查 agent 先審每個變更，人類在上一層審意圖、抽查、仲裁、改進審查規則。 | S15 "AI-led review" |
| **concurrent writers** | 同時寫入 trunk 的人加 coding agent 的總數。有 coding agent 後，用來取代「人數」判斷要用哪種風格。 | S05；S07 |


## 8. 數字速查

| 項目 | 數字 | 出處 |
|---|---|---|
| 每人 commit 到 trunk 的最低頻率 | 至少每 24 小時一次 | S01 |
| 短命分支壽命 | 最多約兩天（含等待審查） | S07；S19 |
| 從開始到推去審查 | 最好幾個小時 | S04 |
| PR 審查時間 | 幾分鐘最好；幾十分鐘可接受；超過一兩小時有傷害 | S15 |
| 上線準備時間 | 一小時內 | S03 |
| 本機完整建置 | 約 1 分鐘算快；10 分鐘以上算慢 | S06；S17 |
| 建置時間對 commit 數的影響 | 幾分鐘：高節奏；30 分鐘以上：每天只剩幾個 commit | S04；S17 |
| VCS pull 速度 | 已最新時少於 3 秒；落後時不超過 15 秒 | S04 |
| Git repo 歷史大小 | 建議不超過 1GB（不含 LFS） | S04 |
| 需要 CI daemon 的團隊人數 | 超過三人 | S14 |
| 直接提交 trunk 的人數（無 agent） | 現在約 15 人以下；過去可達 100 人 | S06；S07 |
| 各風格適用的提交人數 | 直接提交 1–100；短命分支 2–1000；patch review 2–40,000 | S05 |
| Facebook 審查前 CI 的 SLA | 進入審查佇列後 10 分鐘內完成 | S23 |
| Google 測試比例 | small：medium：large = 70：20：10 | S25 |
| feature flag 清理期限 | 發佈後約一個月 | S08 |

---

## 9. 相關歷史（S01、S25）

- Trunk-Based Development 不是新東西：80 年代就有人採用，90 年代中期成為一種較少人知道但被選用的模型。
- 1996 年 Kent Beck 在 C3 專案實行 XP 與 CI；2000 年 Martin Fowler 發表 CI 文章；2001 年 CruiseControl 問世。
- 2005 年 Git 的輕量分支；2006 年 Google 公開 Mondrian（pre-commit 審查）；2007 年 Branch by Abstraction 得名（Stacy Curl）；2008 年 GitHub 推出 Pull Request。
- 2010 年《Continuous Delivery》出版；2012 年 Travis CI 推出 PR 的 speculative merge 建置。
- 2016 年 Google 公開 monorepo trunk 的做法。
- 2018–2022 年 Git 加入 partial clone、sparse checkout、Scalar（Git 2.38 起內建）。
- 2023 年 GitHub merge queue 正式推出（前身是 Graydon Hoare 2013 年的 Bors，「not rocket science rule」）。
- 2024 年起 coding agent 出現；網站的看法是：規模一大，coding agent 只能用 Trunk-Based Development，因為多個 agent 在多條長命分支上，合併工作的成長速度會超過任何人或 AI 能處理的速度。

推薦這個模型的出版品（S26）：《Software Configuration Management Patterns》（2003）、《Continuous Integration》（2007）、《Continuous Delivery》（2010）、《Lean Enterprise》（2015）、《Build Quality In》（2015）、《DevOps Handbook》（2016）、《Measuring Continuous Delivery》（2017），以及 2015–2017 年的 State of DevOps Report。

