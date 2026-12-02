# 規則全文：R1–R29、Breaking the contract、反模式

出處代號（S01–S29）見 sources.md。規則編號 R1–R29 是整理時加的，方便引用。

## 3. 規則

規則編號是本文為了引用方便加的，出處標在每條後面。

### 3.1 trunk 與分支

| # | 規則 | 出處 |
|---|---|---|
| R1 | 只有一條共享開發分支（trunk）。不建立其他長命開發分支。 | S01 |
| R2 | 不弄壞建置。每個 commit push 出去之前，必須能證明它不會讓建置失敗。 | S03 "Committing"；S18 |
| R3 | trunk 隨時可發佈：就算高層突然說「現在就上線」，也能在一小時內從 trunk 上線。 | S03 "Releasability"；S18 "Always Release Ready" |
| R4 | 每個開發者每天多次從 trunk 拉最新變更（Chasing HEAD）。 | S03；S18 |
| R5 | 整個團隊至少每 24 小時把變更 commit 到 trunk 一次（CI 的核心要求）。 | S01 |
| R6 | 短命分支最多存在約兩天（「a couple of days」）；超過兩天就有變成長命分支的風險。等審查的時間也算在內。 | S07；S19 |
| R7 | 一條短命分支只屬於一個開發者（或一對 pair，或一個開發者和他自己的 coding agent）。兩個開發者的 agent 在同一條分支上，就等於兩個開發者。 | S07 |
| R8 | 一個開發者（或 pair）同時只有一條短命分支在進行。用 worktree 開多條時，每條各自遵守兩天規則，各自同步與合回。 | S07 "The risk: one developer, many branches" |
| R9 | 合併方向：只允許「從 trunk 合到短命分支」（追上 HEAD），以及「結案時從短命分支合到 trunk」（之後立刻刪分支）。 | S07 "Merge directionality" |
| R10 | 短命分支合回後要刪除，刪除就是收斂的證明。審查留言要保留，分支不留。 | S03 "Code Reviews"；S19 |
| R11 | 短命分支只用來審查與 CI 驗證，不用來產生或發佈 artifact。 | S01 Caveats |

### 3.2 不可以做的事（Breaking the contract，S07）

以下任何一項都違反了 Trunk-Based Development 的約定：

1. 把還不能單獨上線的半成品合到 trunk
2. 合到別人的短命分支（不管是不是半成品）
3. 合到任何 release branch
4. 第 2 項的變形：直接在開發者的 clone 之間互相拉取
5. 讓其他開發者（或他們的 coding agent）加入你的短命分支（pair 夥伴除外）

### 3.3 發佈與修 bug

| # | 規則 | 出處 |
|---|---|---|
| R12 | release branch 在發佈前幾天才切（just in time），不再開發新功能（Wingerd & Seiwald 的「incompatible policy」）。 | S12 |
| R13 | 正式環境的 bug：先在 trunk 重現、加測試、修好、讓 CI 驗證，再 cherry-pick 到 release branch，並由 release branch 的 CI 再驗證一次。 | S12 "Fix production bugs on Trunk"；S19 |
| R14 | cherry-pick 只能從 trunk 到 release branch，不能反向（怕忘記合回造成下一版回歸）。 | S12；S19 |
| R15 | 不從 trunk 一般合併（或把所有 commit 都 cherry-pick）到 release branch；需要這樣做表示 branch 切錯天了。 | S19 |
| R16 | 不在 release branch 之間互相合併；需要時從 trunk 各自 cherry-pick 到兩條 release branch。 | S19 |
| R17 | release branch 不合回 trunk。不再需要時刪除；在 Git 裡刪除前要先在發佈的 commit 打 tag，以免被 garbage collect。 | S12 "Release branch deletion"；S19 |
| R18 | 不長期保留同一條 release branch 跨好幾個大版本。cherry-pick 應該越來越少，最後歸零，改切新的 release branch。 | S19 "Keeping a single release branch" |
| R19 | 不做 code freeze。發佈前只有少數人處理發佈相關的修正，其他人照常全速 commit 到 trunk，「每天都一樣」。 | S18；S19 |
| R20 | 不做 un-merge（把還沒準備好的 commit 從 trunk 退掉）。還沒準備好的東西本來就不該合進來；分段在 trunk 上開發的功能要藏在 feature flag 後面。 | S19 "Every day not being the same" |

### 3.4 建置、CI 與審查

| # | 規則 | 出處 |
|---|---|---|
| R21 | 開發者本機跑的建置腳本，跟 CI 跑的是同一支。 | S14 "Integration: Human actions" |
| R22 | 不把 CI 當拐杖：push 之前自己確認變更是好的，不要靠「push 到 PR 看 CI 結果」來判斷。 | S05 "The Importance of a Local build"；S17；S19 |
| R23 | 超過三個人（首頁說「超過兩三個開發者」）的團隊需要 CI daemon，監看 trunk 與短命分支。 | S14；S01 |
| R24 | trunk 壞了要大聲、明顯地通知全隊；做法是鎖 trunk 並 revert，或讓 bot 自動 revert。優先 revert，不是在大家等待時 fix forward。 | S03 "A safety net"；S17 |
| R25 | 最好在 commit 進 trunk 之前就有「人的同意（code review）」和「機器的同意（CI）」；進 trunk 後 CI 再跑一次，萬一失敗就自動 revert。 | S14 "CI Pre or Post Commit?" |
| R26 | PR 審查要快：幾分鐘最好，幾十分鐘可以接受，超過一兩個小時就在拖慢 cycle time。審查不能積壓。 | S15 "PRs from colleagues" |
| R27 | 共同擁有程式碼：不能用「只有我可以改這個 package」退件，退件必須有客觀、公開的理由。可以有目錄層級的寫入權限，但所有人都能讀所有檔案。 | S15；S04 "Shared code"；S18 |
| R28 | CI 要涵蓋 feature flag 的合理組合。 | S08 "Continuous Integration pipelines" |
| R29 | 用 AI 寫程式時，審查要由獨立於撰寫 agent 的審查 agent 主導；共同撰寫的 agent 審自己的作品不算審查。 | S15 "AI-led review" |


## 7. 反模式：你做錯了（主要出自 S19）

| 反模式 | 為什麼錯 | 正確做法 |
|---|---|---|
| 只是把某條分支取名叫 trunk | 有 trunk 這個名字不代表在做 Trunk-Based Development；多人共用分支、分支沒在兩天內刪除，就不是。 | 遵守 R1、R6、R7。 |
| 在 release branch 修 bug 再合回 trunk | 忘記合回，下一次從 trunk 切的版本就會回歸。 | 在 trunk 修，cherry-pick 到 release branch（R13、R14）。 |
| 從 trunk 一般合併到 release branch | 表示 branch 切錯天了，可能是業務方硬要趕日期。把切分後所有 commit 都 cherry-pick 過去也一樣。 | 只 cherry-pick 必要的修正（R15）。 |
| 「短命」分支活很多天 | 分歧變大、合回困難。 | 一兩天內經審查與 CI 後合回並刪除。 |
| 多個開發者在同一條短命分支 | 會變得像開發中的 release branch，一點都不短。也有人會從別人的分支拉程式碼而不是從 trunk 拉。 | 一條分支一個人（或 pair、或自己的 agent）。 |
| 發佈前大家放慢、code freeze、un-merge | 表示分支模型沒在運作。 | 每天都一樣；未完成的功能放在 feature flag 後面。 |
| 一條 release branch 用好幾個大版本 | release branch 應該由切分本身帶入程式碼，之後只有越來越少的 cherry-pick。 | 每個版本從 trunk 切新的 release branch。 |
| release branch 之間互相合併 | 合併只應該從 trunk 往 release branch。 | 從 trunk 分別 cherry-pick。 |
| release branch 結束時全部合回 trunk | 本來就不該在 release branch 上修 bug，所以沒有東西需要合回。 | 打 tag 後刪除。 |
| push 到 PR 分支看 CI 才知道建置會不會過 | 把共享 CI 當個人建置，每次 push 都排到隊尾，還讓隊友看到沒準備好的東西。如果大家經常這樣做，代表團隊缺了東西（本機建置太慢或太窄、沒有 TIA、沒有私人資源），不是個人的問題。 | 提供快速本機建置、TIA、leased pre-push capacity。 |
| 一個 story 只能有一個 PR | 錯過「一連串小 commit 流進 trunk」的好處。 | 同一個 story 拆成多個 PR，各自合入（S07 "Pitfalls"）。 |
| 一個人同時開好幾個 worktree 分支 | 每條都在偏離 HEAD，等於「橫向展開」的長命分支。 | 同時只有一條，或每條各自遵守規則並盡快合回（S07）。 |
| feature flag 一直沒清 | 變成技術債；網站引用《#ifdef considered harmful》提醒。 | 發佈後一個月內清理，在 README 寫上「review for delete」日期（S08）。 |
| 人類審查跟不上 AI 產出，就開更多分支、更多 PR | 提高在製品數量，而不是解決審查這個瓶頸。 | AI-led review + 客觀檢查，人在上一層（S15；S25 "Coding agents"）。 |
| 在 trunk 之外，CI 也監看多條長命分支，就說自己有做 CI | Martin Fowler 稱之為「Daemonic Continuous Integration」：有 CI server 不等於在做 CI。 | 單一共享分支 + CI（S14 "Industry CI daemon confusion"）。 |

