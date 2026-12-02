# 方法論、適用條件與例外

出處代號見 sources.md；R 編號見 rules.md。

## 2. 方法論

### 2.1 一句話定義（S01 "One line summary"）

> 原文：A source-control branching model, where developers collaborate on code in a single branch called 'trunk' and resist any pressure to create other long-lived development branches by employing documented techniques. They therefore avoid merge hell, do not break the build, and live happily ever after.

一種版本控制的分支模型：開發者都在一條叫 trunk 的分支上協作，並用一套有文件記載的技巧，抵抗開其他長命開發分支的壓力。因此能避免合併地獄、不弄壞建置。

### 2.2 核心想法：縮短「距離」（S03）

分支會拉開開發者之間的距離（S03 引 Guerrilla Games 的 Frank Compagner："Branches create distance between developers and we do not want that"）。這裡的距離不是物理距離，而是「還沒進 trunk 的程式碼」與「可部署的整合版本」之間的距離。這種程式碼可能：

- 合進來後弄壞意想不到的地方
- 很難合
- 直到合併才發現有人做了重複的事
- 有不相容或不理想的地方，但不會讓建置失敗，所以沒人發現

具體表現是：合併的是好幾天前的開發、合併很痛苦、壞掉的建置拖慢整個團隊。

### 2.3 在實踐堆疊中的位置（S02 layer cake）

由下往上：

1. **穩固的開發基礎設施**（前置條件）：VCS、能建置與執行應用的開發機；現代多半代表 Infrastructure as Code。本機只需要功能正確，效能不必跟正式環境一樣。
2. **Trunk-Based Development**
3. **Continuous Integration**：跟 Trunk-Based Development 大量重疊。前者著重版本控制流程與個人義務，CI 同時著重「讓機器及早警告」。S14 引 Steve Smith："individuals practice Trunk-Based Development, and teams practice CI"。
4. **Continuous Delivery**：見 S16 與 Jez Humble、Dave Farley 的同名書。
5. **Lean Experiments**：在前面幾層都穩固後才做的持續改善實驗。

### 2.4 三種日常風格（S05）

| 風格 | 適用的活躍提交人數（同一 repo） | 做法 | 主要取捨 |
|---|---|---|---|
| **直接提交到 trunk** | 1–100 | 本機跑完整建置，通過就 push 到 trunk；壞了就立刻 revert | 吞吐量最高；但非常依賴每個人確定不會弄壞建置。建置 10 秒、5 分鐘一個 commit 很好；建置 5 分鐘、10 秒一個 commit 就是地獄。 |
| **短命分支 + PR** | 2–1000 | 開短命分支，PR 經 CI 與審查後合回 trunk 並刪分支 | trunk 幾乎不會壞（原文說機率約 1/1000）；但要說服同事及時審查，容易讓一個 PR 塞太多 commit、讓 story 拖成多天。 |
| **耦合的 patch review 系統** | 2–40,000 | 變更先進 Mondrian／Gerrit 這類系統審查與驗證，再進 trunk | Google 規模。 |

**人數界線（沒有 coding agent 時）**：Git 輕量分支出現前，直接提交主幹的團隊可達 100 人；現在一般是 15 人以下直接提交，16 人以上用短命分支較有效率（S07；S06 也說「大約少於 16 人」）。界線本身有爭議：熟悉 XP 的人可能說 100，只用過 PR 的人可能說 10 甚至 2（S05 "Choosing a style"）。

**有 coding agent 時**：人數不再代表 commit 速率。一個開發者跑好幾個 agent 就等於好幾個提交者。要改看「同時寫入的人加 agent 總數」、尖峰 commit 頻率，以及審查與建置能力跟不跟得上（S05、S07）。

### 2.5 兩種發佈方式（S03 "Where releases happen"）

trunk 團隊**只用**以下其中一種：

- **從 trunk 發佈**（S13）：發佈頻率高的團隊。
- **從 trunk 切 release branch 發佈**（S12）：發佈頻率低的團隊。

### 2.6 讓 trunk 永遠可發佈的技巧

| 情境 | 技巧 | 出處 |
|---|---|---|
| 功能還沒做完但要合進 trunk | Feature flag，預設關閉（ship dark） | S08 |
| 變更要好幾天、會影響很多人（同語言或相容語言，例如 Java → Java、Java → Scala） | Branch by Abstraction | S09 |
| 變更要好幾天，新舊系統不在同一行程（例如 Perl → Elixir） | Strangulation | S10 |
| 業務要調換發佈順序 | Feature flag + 抽象化的可插拔元件 + 為新組合開一條 CI pipeline | S11 |
| 大規模改名、搬目錄 | 先單獨提交改名，再提交其他修改，讓隊友容易吸收 | S18 "Facilitating commits" |

### 2.7 跟其他分支模型的比較（S20）

| 模型 | 跟 Trunk-Based Development 的關係 | 理由 |
|---|---|---|
| **GitHub flow** | 很接近，前提是 PR 有被優先審查 | 唯一差別是 GitHub flow 從分支發佈、再合回 main；有「發佈了但沒合回」或「缺了 trunk 上前一版內容」的回歸風險。這個模型改成合回 trunk 後再從 trunk 發佈。原文：「放好幾天沒審的 PR，就是換了名字的長命分支」。 |
| **GitFlow** | 不相容 | 多組開發者同時在多條長命分支上工作，無法做 feature flag 與 BbA 帶來的發佈順序避險。 |
| **多條 trunk 放同一 repo** | 不建議 | 若各模組同步發佈，不如一條 trunk 加多個模組，搭配遞迴或 directed graph 建置系統。 |
| **Mainline**（ClearCase 時代） | 完全相反，不要用 | 每個專案一條分支，完成後大規模合回 mainline，合併次數與難度隨並行專案增加；幾乎從不 cherry-pick；不是隨時可發佈。 |
| **Cascade** | 不相容，不要用 | 每個發佈一條分支，每天從上游合下來；上游一點小變動會在下游變成合不了的災難。 |

S20 建議一個檢驗：讓 CI 對**每條分支**做逐 commit 建置與 speculative merge。如果全部都是綠的，你才真的隨時可發佈；但大多數用多分支模型的團隊會看到一片紅。


## 5. 適用條件

### 5.1 前置條件（S02、S04）

| 條件 | 說明 | 出處 |
|---|---|---|
| 開發基礎設施 | 有 VCS，開發機能建置並執行應用（功能正確即可）。 | S02 |
| 短迭代 | 四週以上、而且每週節奏不同的迭代，或瀑布式開發，做不到。可以遵循部分原則、用 CI，但到不了 CD。建議改用 XP 之類的短迭代方法。 | S04 "Iteration length"、"Waterfall" |
| 小 story | 開始到推去審查只要幾小時；超過兩天就會有開共用分支的壓力。全隊要盡力拆小（INVEST）。 | S04 "Story size" |
| 快速建置 | 幾分鐘的建置維持高節奏；30 分鐘以上會讓每人每天只剩幾個 commit。 | S04 "Build times"；S17 |
| 自動化測試 | 要能隨時上線，建置裡必須有一套自動化測試。 | S18 "Always Release Ready" |
| 快速的 VCS | 已是最新時 pull 少於 3 秒；trunk 領先你時不超過 15 秒。舊版 ClearCase、PVCS Dimensions 要 30–45 分鐘，完全不可能。 | S04 "VCS Technology Choice" |
| 原子性 commit | CVS 之後的 VCS 都有，所以幾乎任何 VCS 都可以；差別在生產力與治理。 | S23 |
| 共同程式碼擁有權 | 要允許開發者改自己沒碰過的區塊，配合標準、CI 與快速審查。 | S18 "Common code ownership"；S04 "Shared code" |
| 資料庫 schema 變更 | 要有辦法把表結構變更與既有資料遷移納入版本控制（參考《Refactoring Databases》與《Continuous Delivery》）。 | S04 "Database migrations" |

### 5.2 怎麼選風格（S05、S06、S07）

要看的不只是人數：

- 建置系統是不是每個 commit 都要建置全部（Bazel 不用）
- VCS 有沒有 push／pull 瓶頸，你是不是已經碰到了
- 建置時間中位數相對於 commit 頻率
- 建置自動化多常跟不上 commit／PR
- 開發者能不能不把自動建置當拐杖
- 用後續 commit 改進是不是可行
- 開發者能不能把重構 commit 跟功能 commit 分開、做「baby commits」
- 團隊能不能接受「push 到 trunk 之後才收到審查意見」
- 每個開發者同時跑幾個 coding agent（也就是實際有幾個提交者）
- 審查是人主導，還是 AI 主導、人在第二層；審查跟不跟得上 commit 頻率
- 有沒有 merge／commit queue

快速判斷：

| 情況 | 建議 | 出處 |
|---|---|---|
| 少於 16 人、彼此清楚在做什麼、建置快 | 直接提交 trunk | S06；S07 |
| 16 人以上（沒有 agent） | 短命分支 + PR + CI | S07 |
| 企業規定每個變更要有具名的人核准（職責分離） | 保留 PR 或 patch review，不論團隊大小 | S05；S07 |
| AI-native 新創：人少、agent 多、沒有治理要求 | 直接提交 trunk + commit queue + AI-led review，前提是測試和建置跟得上；安全網要在 commit 量到來之前就建好 | S06；S07；S05 |
| 發佈頻率高（每天多次） | 從 trunk 發佈，不切 release branch | S13；S12 |
| 發佈頻率低（例如每月） | just-in-time 切 release branch | S12 |

### 5.3 規模與 VCS（S04、S21、S23、S24）

- Git／Mercurial 的歷史建議不超過 1GB（不含 Git-LFS）。超過可以封存舊 repo 另起新 repo、用 `--shallow-since`、或用 partial clone（S04 "Repo size?"）。
- 大量二進位檔：Perforce 可處理 TB 級；Git 要用 Git-LFS（S04 "Binaries in the Repo?"）。
- commit 頻率極高時，Git 的「push 前先 pull」是序列化瓶頸，用 merge queue 解決（S04 "Peak commit frequency"）。
- 參考數據：Google 約 35,000 名開發者與 QA 自動化人員在同一條 monorepo trunk，平均每 30 秒一個 commit（S01；S14）；網站引用 Anthropic 的說法，暗示他們的 monorepo 約每 3 秒一個 commit（S05）。

### 5.4 monorepo（S21、S22）

- monorepo 是 Trunk-Based Development 的一種特定實作，不是必要條件。
- 適合：能強制全 repo 統一的目錄結構（做不到就不要考慮 monorepo）、願意讓所有團隊同步升級第三方相依。
- 搭配 directed graph 建置系統與 sparse checkout，讓每個開發者只 checkout、只建置自己需要的部分。
- 如果改用多 repo：切分不要比「部署節奏不同的應用與服務」更細（S21 "If you decide you do multiple repos"）。
- Conway's Law：如果組織結構讓 monorepo 不合適，微服務可能是方向（S04）。

---

## 6. 例外與特殊情況

| 情況 | 官方說法 | 出處 |
|---|---|---|
| **bug 在 trunk 上真的重現不了** | 可以在 release branch 重現、修好、再合回 trunk，但要知道這帶來了回歸風險。原文說這種情況「真的很少見」。 | S12；S19 |
| **持續交付（CD）團隊** | 不用 release branch，出問題就 roll forward：在 trunk 修、從 trunk 發佈。 | S12 "CD teams do not do release branches" |
| **非常小的團隊** | 可以直接 commit 到 trunk；可以晚一點才架 CI server（靠每個人本機跑建置）。三四人的團隊建置壞了，可以允許有人快速修好，而不一定要 revert。 | S01；S06；S18 "Running the build locally" |
| **release branch 的切點** | 不一定要從 HEAD 切，可以挑較早的已知良好 commit；被排除但後來需要的 commit 一樣用 cherry-pick 從 trunk 帶過去。 | S12 "Branching from before HEAD" |
| **兩條 release branch 同時存在** | 可以短期並存，但要從 trunk 分別 cherry-pick 到兩條，不在 release branch 之間合併。 | S19 |
| **Branch by Abstraction 不適用** | 要長期支援舊 API 與舊版本、讓客戶（或獨立的 client app）自己決定何時升級時，BbA 不適用。 | S09 "Not a panacea" |
| **新舊系統不同語言、不同行程** | 用 Strangulation 取代 BbA。 | S10 |
| **抽象層要不要移除** | BbA 最後一步是移除抽象，但如果它能當單元測試的 mock 接縫，可以留著。 | S09 |
| **開源專案收到的 PR** | 不請自來的外部 PR 可以慢慢審，甚至不收；這不算「持續」，但開源多半是志願工作。 | S15 "Open Source contributions via PRs" |
| **pair programming** | 有些團隊把 pair programming 當作已審查。網站也說：共同撰寫的 coding agent 不等於 pair 夥伴，它審自己的作品不算審查。 | S03；S15 |
| **只能在 push 後跑的檢查** | 放在 PR 或 merge queue 的自動 job，每次 push 立即執行，當作進 trunk 的關卡；這跟「push 好幾次看看過了沒」不同。 | S17 |
| **monorepo 與同步部署** | monorepo 只決定「發佈什麼」（下次部署會帶到新相依），不決定「什麼時候發佈」；不必因為相依升級就同步部署。 | S21 "Lock-step deployments?" |
| **CI 批次建置** | 小團隊 CI 一次驗證兩三個 commit 問題不大（通常改的是不同區塊，容易分辨誰弄壞的）；大團隊應該每個 commit 各建置一次。 | S14 "CI service builds per commit or batching?" |
| **Continuous Deployment** | 可能每個 commit 都上線正式環境（Netflix、Etsy、GitHub），但客戶可能因此損失金錢的應用比較少這樣做。 | S16 |
| **Google 也有少數開發分支** | Google 說開發用分支「極少見」，release branch 用 cherry-pick；網站調侃 Google 應該多用 BbA。 | S12 "Google's Rachel Potvin on Cherry picks" |
| **同時開發好幾個連續的版本** | 最好是「一個版本出貨後才開始下一個」（consecutive development of consecutive releases）。真的要並行時，feature flag、抽象化元件與 CI pipeline 讓你能低成本調換順序。 | S11 |

