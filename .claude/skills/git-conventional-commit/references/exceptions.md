# 適用條件、例外與版本差異

出處代號見 sources.md。

## 2. 方法論

### 2.1 核心概念

Conventional Commits 是建立在 commit message 上的一套輕量約定。它用一組簡單規則讓 commit 歷史變得明確，好讓自動化工具能建立在它上面。它跟 SemVer 互相配合：commit message 寫明這次是新功能、修 bug 還是 breaking change。（S1 Summary）

這套規範是受 Angular Commit Guidelines 啟發、大量以它為基礎寫成的。（S2）

### 2.2 為什麼要用（S1 "Why Use Conventional Commits"）

1. 自動產生 CHANGELOG。
2. 依據合併進來的 commit 類型，自動決定 SemVer 要升哪一位。
3. 向隊友、大眾和其他利害關係人說明變更的性質。
4. 觸發建置與發佈流程。
5. commit 歷史結構化，別人比較容易探索，也比較容易參與貢獻。

### 2.3 跟 SemVer 的對應（S1 Summary、FAQ "How does this relate to SemVer?"）

| commit 內容 | SemVer 升級 |
|---|---|
| `fix` | PATCH |
| `feat` | MINOR |
| 含 BREAKING CHANGE（footer 或 `!`），**不論 type** | MAJOR |
| 其他 type（`docs`、`chore`…），沒有 breaking change | 規範沒有定義任何隱含影響 |

---

## 6. 適用條件與例外

### 6.1 適用條件

- 任何使用 git 的專案都可以採用。最大的收益來自想自動產 CHANGELOG、自動算版號、自動觸發發佈的專案（S1 Why）。
- 專案有發佈版本並遵循 SemVer 時，fix／feat／BREAKING CHANGE 才能直接對應到版號（S1 Summary）。

### 6.2 例外與特殊情況（大多出自 S1 FAQ）

| 情況 | 官方建議 | 出處 |
|---|---|---|
| **初期開發、還沒發佈** | 就當作已經發佈。通常已經有人在用你的軟體（就算只是隊友），他們會想知道修了什麼、壞了什麼。 | FAQ "initial development phase" |
| **type 大小寫** | 大寫小寫都可以，但要一致。工具不得區分大小寫，只有 `BREAKING CHANGE` 必須大寫。 | FAQ "uppercase or lowercase"；第 15 條 |
| **一個改動同時符合多種 type** | 盡量回頭拆成多個 commit。 | FAQ "more than one of the commit types" |
| **用錯 type，但是規範內的 type**（例如該用 `feat` 卻用了 `fix`） | 合併或發佈之前，用 `git rebase -i` 改歷史。發佈之後怎麼清理，要看你用的工具與流程。 | FAQ "accidentally use the wrong commit type" |
| **用了規範外的 type**（例如把 `feat` 打成 `feet`） | 最壞情況也不是世界末日，只是依規範運作的工具會漏掉那個 commit。 | 同上 |
| **不是所有貢獻者都會用** | 不需要每個人都會。用 squash 合併流程時，維護者可以在合併時整理 commit message，偶爾貢獻的人不用多做事。常見做法是讓 git 平台把 PR 自動 squash，並讓維護者填寫正確的合併訊息。 | FAQ "Do all my contributors need to use..." |
| **revert commit** | 規範刻意不定義 revert 行為，留給工具作者用 type 和 footer 自行處理。建議做法之一：用 `revert` type，加一個 footer 列出被還原的 commit SHA。 | FAQ "revert commits" |
| **自己擴充這份規範** | 建議用 SemVer 發佈你的擴充版本，官方也鼓勵大家擴充。 | FAQ "How should I version my extensions..." |
| **擔心拖慢開發速度** | 它阻止的是「沒有組織的快」，長期來說能讓多專案、多貢獻者走得更快。 | FAQ "Doesn't this discourage rapid development..." |
| **擔心 type 限制住思考** | 它鼓勵多做某些類型的 commit（例如 fix）；此外團隊可以自訂 type，也可以隨時間調整。 | FAQ "Might Conventional Commits lead developers to limit..." |
| **非 feat/fix 的 type 帶有 breaking change** | BREAKING CHANGE 可以出現在任何 type 的 commit，一樣對應 MAJOR。 | Summary；FAQ SemVer |

## 8. 版本差異：1.0.0-beta.4 → 1.0.0（比對 S3 與 S1）

如果看到舊文件或舊工具的寫法跟本文不同，可能是因為依據舊版：

| 項目 | beta.4 | 1.0.0 |
|---|---|---|
| footer | 單一 footer，每行一筆 meta 資訊 | 可多個 footer，每個是 `token: value` 或 `token #value` |
| BREAKING CHANGE 位置 | body 開頭或 footer 某行開頭 | 只能在前綴（`!`）或 footer |
| `!` | 只是加強提醒，**仍必須**另外寫 `BREAKING CHANGE:` | 用了 `!` 就**可以省略** `BREAKING CHANGE:` footer |
| `BREAKING-CHANGE` | 沒有 | 與 `BREAKING CHANGE` 同義 |
| 建議的額外 type | 有建議 `improvement` | 移除；並加入 `build:`、`ci:` 到範例清單 |

---

