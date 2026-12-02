# 執行步驟

出處代號見 sources.md；R 編號見 rules.md。

## 4. 執行步驟

### 4.1 每個開發者的日常循環（S03、S18、S14）

1. **從 trunk clone／checkout**，一天多次 pull／sync（Chasing HEAD）。
2. **挑一個小任務**：幾個小時就能做完、推去審查（S04 "Story size"）。盡量做成跨越所有層的細長垂直切片（thin vertical slice，INVEST）（S18）。
3. **寫程式與測試。**
4. **在本機跑完整建置**：compile → test-compile → unit test → service test → functional test（S14）。
5. **再從 trunk pull 一次**，有衝突就解決，再建置一次。
6. **送出**，依團隊風格：
   - 直接 push 到 trunk（4.2），或
   - push 短命分支並開 PR（4.3），或
   - 送到 patch review 系統。
7. **CI 驗證**，trunk 壞了就照 4.8 處理。
8. 回到第 1 步。commit 要小、要多，每個 commit 都是可以上線的一小步。

### 4.2 直接提交到 trunk（S06）

1. 同步到 HEAD。
2. 做一個小改動。
3. 在本機跑完整建置（跟 CI 一樣的建置）。
4. 再同步一次 HEAD；有變更就再建置一次。
5. push。被拒絕（別人先 push 了）就 rebase 後回到第 3 步。
6. CI 在 HEAD 上建置；壞了就立刻 revert（可能短暫鎖 trunk）。三四個人的小團隊也可以讓人快速修好。

說明：小 commit 串流進 trunk 時，大部分合併是自動完成的「不重疊區塊」合併。但兩個變更可能文字上合得很乾淨、語意上卻互相破壞（例如一個改了函式名，另一個在別處新增呼叫）。這只有建置能抓到，所以 push 前跑完整建置、push 後 CI 立刻跑是不能省的（S06 "Challenges"；S23 "Three-way merge tools"）。

可選：只讓開發者 pull「CI 已標記通過」的 commit。做法可以很簡單：把最後通過的 commit ID 放在某處，用腳本包住 `git pull` 只拉到那個 commit（S06；S18 "Powering through broken builds"）。

### 4.3 短命分支 + PR（S07、S15）

1. 從 trunk 開分支（一開始可以只存在本機）。
2. 開發、本機建置通過、本機 commit。
3. 準備合回前，把 trunk 的最新變更合進分支。可以先 push，被擋了再 pull；或先 speculative pull 再 push（後者在沒有東西要合時不留痕跡）。用 `git stash` → `pull` → `stash pop`，或 `git rebase`，看團隊政策或個人偏好。要不要 squash 也看團隊政策。
4. 開 PR，觸發 CI（最好有 speculative merge）與審查。
5. 審查要優先處理（時效見 R26）。
6. 通過後合回 trunk，**立刻刪除分支**。
7. 開下一條分支做下一個任務。

**避免一個 story 只開一個 PR**（S07 "Pitfalls"）：同一個 story 可以拆成「重構 PR → 合入 → 新功能 PR → 合入 → 再一個重構 PR → 合入」，各用不同的短命分支、合入後各自刪除。

**用 worktree 時**（S07 "Git worktrees"）：
- 適合拿來：審同事的 PR、cherry-pick 到 release branch、讓長時間測試在另一個目錄跑、`git bisect`。
- 每條 worktree 分支各自遵守兩天規則，各自同步、各自合回。不要把一條 worktree 分支合到另一條（違反 rules.md 3.2 的第 2、4 項，就算兩條都是你的）。
- 合回後 `git worktree remove`；用 `git worktree list` 找出被遺忘的。
- 同一台機器上多個 worktree 會搶 port、資料庫、container 名稱、建置快取，所以 Shared Nothing 要做到「同一台機器能並排跑多份應用，只有設定不同」。

### 4.4 Branch by Abstraction（S09）

前提規則：(1) 很多人依賴要被替換的程式碼，不能拖慢他們；(2) 任何 push 到共享 repo 的 commit 都不能影響上線能力。

1. 在要被替換的程式碼外面加一層抽象，讓所有呼叫者改成依賴抽象。可以分多個 commit，每個都不能弄壞建置。
2. 為抽象寫第二套實作（新程式碼），先在 trunk 裡「關閉」，讓別人還不會依賴它。可以分多個 commit，必要時微調抽象。
3. 把開關切到「開」，讓全隊用新實作，commit／push。
4. 移除舊實作。
5. 移除抽象（如果它對單元測試有幫助，也可以留著當 mock 的接縫）。

實例：ThoughtWorks 的 Go CI 把 ORM 從 iBatis 換成 Hibernate 就是照這個流程（S09 "Software example"）。

附帶好處：遷移可以隨時暫停、之後再繼續（建置會一直保護那份還沒完成的實作）；中途放棄的成本只比刪掉一條長命分支高一點（S09 "Secondary benefits"）。

### 4.5 Feature flag（S08）

1. 為功能設計一個抽象（例如 `PurchasingCompleting`），新舊行為是兩個實作。
2. 在程式最早的啟動點依 flag 決定用哪個實作（命令列參數、設定檔、DI 容器）。**盡量避免在程式各處寫 if/else。**
3. 選 flag 類型：
   - 啟動時 flag：啟動參數或設定。
   - Runtime flag：不重啟就能切換（例如合作夥伴服務掛了時由維運切掉）。狀態要持久化，重啟後不能回到預設；多節點叢集要放在 Consul、etcd 之類的地方。
   - Build flag：建置時決定，沒帶 flag 建置就完全沒有該功能。
4. CI 在單元測試之後，依每個有意義的 flag 組合展開（fan-out），或為每個組合平行跑整條 pipeline。
5. 可以用 runtime flag 做 A/B 測試或 beta 給特定群組。
6. **清理**：flag 確定不再切換後，移除 flag 和它控制的程式碼。爭取發佈後一個月內清理；可以在 README 記下每個 flag 的「review for delete」日期。
   為什麼要主動排清理（S08 "Tech Debt - pitfall"）：flag 會被遺忘。應用帶著 flag 照常運作，業務只在乎新需求，沒有人會主動要求清，flag 就這樣累積成技術債。唯一的保護是連被關掉的程式碼也有單元測試。Brad Appleton 也提醒，flag 沒有如預期短命時，就會重演《#ifdef considered harmful》（1992）描述的問題。

### 4.6 切 release branch 與修 bug（S12）

1. 發佈前幾天才從 trunk 切 release branch。切點不一定是 HEAD：可以挑一個已知良好的較早 commit，把不想放進這版的東西留在後面。或者改用 feature flag 把未完成的功能關掉，從 HEAD 切。
2. 開發者照常全速 commit 到 trunk，不放慢、不凍結。開發者整體不 commit 到 release branch。
3. 在 release branch 上做發佈前的強化（hardening），但不是全隊的工作。
4. 為 release branch 複製一條跟 trunk 一樣的 CI pipeline。
5. 發現 bug：在 trunk 重現 → 加測試 → 修 → trunk CI 通過 → 由 Merge Meister cherry-pick 到 release branch → release branch CI 通過 → 發 patch release。
6. Merge Meister 在 cherry-pick 前檢查規則（例如哪位業務代表核可），並在 wiki 或 ticket 系統留下稽核紀錄。可以每天輪值。
7. 如果 trunk 上有 cherry-pick 跳過的 commit，QA 可以在 release branch 上再測一次。
8. 不再需要時，先在發佈的 commit 打 tag，再刪 release branch（不合回 trunk）。

**用 tag 取代 branch**：直接在 trunk 打版本 tag（例如 `v1.1.1`）發佈；等到真的要修 bug 時，再從那個 tag「回溯」建立分支。任何現代 VCS 都可以從過去的任一 revision 開分支，效果跟當時就開一樣（S12 "Tag instead of branch"；S13）。

真實案例：Go 語言的 backport 流程。修正先進 master 並關閉原 issue，要 backport 的人另開子 issue，經 release manager 或 code owner 核准後才 cherry-pick，只回補最近兩條 release branch，預設答案是「不」（例外：安全修正、沒有替代方案的嚴重問題、文件修正）（S12 "The Go project's backport process"）。

### 4.7 從 trunk 發佈（S13）

1. 版本號通常用 commit 編號或日期時間，而不是 1.2.3 這種格式。
2. 每個 commit 都可以發佈，發佈前後不放慢。
3. 正式環境 bug 當成功能，在 trunk 上盡快修好後再從 trunk 發佈（roll forward）。
4. 每天發佈一次或更少的團隊，也可以在需要時回溯開分支，把修正 cherry-pick 過去再發佈。

### 4.8 trunk 建置壞掉時（S06、S17、S18）

1. CI 盡快、明顯地通知全隊（例如電視上的紅綠燈牆，通知信可點進去）。
2. 最好的做法：bot 自動 revert 壞掉的 commit，通知作者在自己機器上安靜地修（Google 就是這樣做的，S06）。
3. 沒有 bot 時，由 Build Cop：鎖 trunk → bisect 找出壞掉的 commit → revert → 重跑 CI → 綠了再解鎖。
4. 其他開發者這段時間只 pull 到最後一個綠的 commit，等 trunk 修好再往前。
5. CI 最好每個 commit 各建置一次，不要把多個 commit 混在一個建置裡。

### 4.9 讓建置又快又綠（S17）

1. **測試分層**：compile 和純單元測試（不用 thread、socket、檔案 IO）放最前面；整合測試盡量少，能改成純單元測試就改；component test、service test 是整合測試的子類別；push 前只跑 smoke 層，完整測試在 CI 跑；效能、soak、安全掃描放到後面的 pipeline 階段或排程。
2. **mock 與 service virtualization**：內部各層用 mock，外部相依用 wire mock（網站列出 Mountebank、WireMock、Mockoon CLI、Hoverfly、Stoplight Prism、Microcks、Mock Service Worker）。
3. **Test Impact Analysis**：
   1. 在 CI 用 coverage 跑整套測試，記錄每個測試碰到哪些原始檔。
   2. 存成對照表（通常每晚或每 N 個 commit 重建）。
   3. 改動時查表，只跑受影響的測試，再 commit／push。
   4. 完整測試仍在 commit 後由 CI 跑（會抓到新測試與表裡還沒有的新耦合）。
   
   適合「寬而淺」的商業應用；不適合「窄而深」的編譯器、直譯器、VM（幾乎所有測試都經過同一個核心）。
4. **directed graph 建置系統與遠端快取**（Bazel、Buck、Nx）：只建置與測試受影響的部分，共享別人已經編譯好的產物。網站認為這比 TIA 更好。
5. **平行化與分片**：controller／agent 架構的 CI、彈性雲端資源、把測試切成多片同時跑。
6. **flaky test 要快速修好或隔離**，讓「紅燈」只代表真的有問題。
7. **push 前的私人資源**：需要完整 CI 矩陣時，用同一支建置腳本加參數（例如 `--remote`、`--matrix`）丟到私人租用的機器跑；真的只能在 push 後跑的檢查，放在 PR 或 merge queue 的自動 job 裡當作進 trunk 的關卡。
8. **在 trunk 之前驗證**：逐 commit 的 speculative merge CI、merge queue、以及自動 revert 當最後防線。

### 4.10 有 coding agent 時（S03、S06、S07、S15、S17、S25）

原則不變，規模變大。一個開發者可能同時跑好幾個 agent，每個 agent 的工作目錄都是一份在偏離 trunk 的拷貝，所以距離會倍增。

1. **每個 agent 的分支就是它還沒 push 的 commit**：只存在本機、活幾分鐘，不需要推到共享 repo。循環照 XP：同步 HEAD → 小改動 → 本機建置測試 → 再同步 → push；被拒就 rebase 重試（S06）。
2. **agent 之間不互相合併**，都只透過 trunk 整合、從 trunk 拿別人的成果（S06 "Trunk is the only place things meet"）。
3. **加 merge／commit queue**：agent push 頻率遠高於人，race to push 會贏不了。由 queue 這個 bot 把變更 rebase 到最新 HEAD、建置（常會投機性、批次地建置）、合入或退回；它是唯一能 commit 到 trunk 的角色（S06）。
4. **agent 之間要溝通**：「我要改這個介面」「等等，我改名改到一半」，相當於過去「我現在要 check in，其他人先別動」的儀式（S06）。
5. **跨越一個 commit 以上的工作都放在 BbA 或 feature flag 後面**，每次 push 都能上線（S06）。
6. **story 還是要以人能理解的大小為單位**，但一個 story 應該拆成多個小 commit。人審 story 的意圖，AI-led review 和建置驗證每個 commit（S04 "Story size"）。
7. **不要回到「迷你瀑布」**：不要把一大份規格一次丟給 agent、全部生成完才整合與審查；規格要拆成小的、分別整合的增量（S04 "Waterfall"）。
8. **AI-led review**：審查 agent 要跟撰寫 agent 分開（不同 session、自己的指示，可以是不同模型），每個變更都審，同時 CI 跑 lint、靜態分析、測試、coverage。人在上一層：審意圖與決策、抽查、仲裁、有東西漏網時改進審查 agent 與檢查規則（S15）。
9. **agent 寫的測試要驗證**：一個從沒失敗過的測試證明不了任何事。用 mutation testing，或檢查新測試在前一個 commit 上會失敗（S17 "Tests are never green incorrectly"）。
10. **給 agent TIA 對照表和私人建置資源**，避免它陷入「push → 看 CI → 再 push」的迴圈（S17）。
11. **安全網更重要**：每個 commit 一次建置、自動 bisect、快速 revert；Build Cop 也很適合交給 agent（S06）。

