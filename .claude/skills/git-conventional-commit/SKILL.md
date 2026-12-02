---
name: git-conventional-commit
description: 依 Conventional Commits 1.0.0 官方規範撰寫、檢查、修正 git commit message，並判斷 SemVer 版號該升哪一位。使用者要 commit、寫 commit message、「幫我 commit」「這次改動訊息怎麼寫」、檢查或修正 commit 格式、問該用 feat 還是 fix、怎麼標 breaking change、改動要不要拆 commit、revert commit 怎麼寫、下一版版號是多少、squash 合併訊息怎麼寫，或提到 conventional commits、commitlint、commitizen、semantic-release、自動 changelog 時，都要使用這個 skill，即使使用者沒有明講「conventional」。
---

# Conventional Commits 1.0.0

這個 skill 根據官方規範 https://www.conventionalcommits.org/en/v1.0.0/ 整理。它讓 commit 歷史能被工具解析，用來自動產生 CHANGELOG、自動決定版號、觸發發佈。所以格式錯一個空格，工具就會漏掉那個 commit；這是要嚴格照規則寫的原因。

## 格式

```
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

## 必記規則（完整 16 條原文見 references/rules.md）

| 要點 | 規則 |
|---|---|
| 標題是 `type` → 選填 `(scope)` → 選填 `!` → `: `（冒號 + 一個空格）→ description | 1、4、5、13 |
| 新功能**必須**用 `feat`；修 bug **必須**用 `fix` | 2、3 |
| scope 是描述程式碼區塊的名詞，緊接在 type 後，用圓括號 | 4 |
| body、footer 各自前面都要空一行 | 6、8 |
| footer 是 `token: value` 或 `token #value`；token 的空白換成 `-`（`Reviewed-by`） | 8、9 |
| breaking change 只能用兩種方式標：標題的 `!`（放在 `:` 正前方），或 footer `BREAKING CHANGE: 說明`。寫在 body 裡不算 | 11–13 |
| `BREAKING CHANGE` 必須全大寫；`BREAKING-CHANGE` 與它同義 | 15、16 |
| 用了 `!` 可以省略 footer，這時 description 要說清楚破壞了什麼 | 13 |
| 其他大小寫工具不得區分，但專案內要一致 | 15、FAQ |

**規範 vs. 慣例：** 規範只定義 `feat`、`fix`。`build`、`chore`、`ci`、`docs`、`style`、`refactor`、`perf`、`test`、`revert` 是社群慣例（@commitlint/config-conventional，源自 Angular），規範沒有定義它們的意思，也沒有版號效果。專案有自己的設定時以專案為準。

## SemVer 對應

| commit | 版號 |
|---|---|
| 任何 type 帶 `!` 或 `BREAKING CHANGE` footer | MAJOR |
| `feat` | MINOR |
| `fix` | PATCH |
| 其他 type | 規範未定義（看發版工具設定，多數工具不升版） |

一組 commit 要算下一版時，取其中最高的一級。

## 工作流程

### A. 幫使用者寫 commit message

1. **讀實際改動**：`git diff --staged`（沒 staged 就看 `git status` 和 `git diff`，並問使用者要 commit 哪些）。不要只憑使用者一句話猜 type，因為 type 決定版號，猜錯會發錯版。
2. **看專案設定**：找 `commitlint.config.*`、`.commitlintrc*`、`package.json` 的 `commitlint` 欄位、`.czrc`、`.cz.toml`、`cz.json`。有的話依它的 type 清單、scope 清單、長度限制寫；也參考 `git log --oneline -20` 的既有風格（大小寫、語言、常用 scope）。
3. **一個 commit 只做一類事**：改動同時是新功能又是修 bug 又是重構時，建議拆成多個 commit，並說明怎麼拆（哪些檔案或 hunk 分到哪一個）。這是 FAQ 的官方建議。拆不開時，選對使用者影響最大的 type（breaking > feat > fix > 其他）。
4. **選 type**：新增使用者看得到的功能 → `feat`；修正錯誤行為 → `fix`；其他依慣例。
5. **選 scope**（選填）：改動集中在一個模組時用名詞，例如 `parser`、`api`、`auth`。
6. **判斷 breaking change**：既有呼叫者、設定檔、API、CLI 參數、環境變數不改就會壞 → breaking。用 `!`，必要時加 `BREAKING CHANGE:` footer 寫遷移方式。
7. **寫 description**：一行，說「做了什麼」，不用句號結尾。語言跟大小寫依專案既有風格。
8. **需要時寫 body**：空一行後說明為什麼改、怎麼改、有什麼取捨。
9. **需要時寫 footer**：空一行後放 `Refs: #123`、`Closes #45`、`Reviewed-by: Name`、`BREAKING CHANGE: ...`。
10. **驗證**：把訊息存成暫存檔後跑檢查腳本：
    ```bash
    python3 <skill-dir>/scripts/check_commit.py /path/to/msg.txt [--types feat,fix,docs,...]
    ```
    有 ERROR 就修正後再跑。
11. **交給使用者**：先給訊息讓使用者確認。使用者明確要你 commit 時，用 `git commit -F <file>`，避免多行訊息在 shell 引號裡出錯。

### B. 檢查或修正既有的 commit message

1. 跑 `scripts/check_commit.py`，再人工確認腳本無法判斷的語意問題：type 選得對不對、是不是漏標 breaking change、是不是混了多種改動。
2. 逐項列出問題，每項附**規則編號**和**修正後的寫法**，讓使用者能回原文核對。
3. 最後給一份完整的修正版訊息。
4. 已經 commit 但還沒推送或合併：可以 `git commit --amend` 或 `git rebase -i` 修正。已經發佈：FAQ 說清理方式取決於工具與流程，不要擅自改寫已推送的歷史，先問使用者。

### C. 回答版號或流程問題

- 版號：依上面的 SemVer 表，逐筆說明每個 commit 的影響，再給結論。
- 例外情況（初期開發、用錯 type、不是每個人都會用、revert、擴充規範）：讀 references/exceptions.md 回答。

## 範例

```
feat(lang): add Polish language
```
```
feat(api)!: send an email to the customer when a product is shipped
```
```
fix: prevent racing of requests

Introduce a request id and a reference to latest request. Dismiss
incoming responses other than from latest request.

Reviewed-by: Z
Refs: #123
```
```
revert: let us never again speak of the noodle incident

Refs: 676104e, a215868
```

更多官方範例與常見錯誤對照：references/examples.md。

## 參考檔案（需要時再讀）

| 檔案 | 什麼時候讀 |
|---|---|
| references/rules.md | 需要 16 條規則英文原文、關鍵字定義、慣例 type 說明 |
| references/examples.md | 需要官方範例全文或常見錯誤對照 |
| references/exceptions.md | 遇到例外情況（初期開發、用錯 type、revert、squash 流程），或使用者引用舊版（beta）寫法 |
| references/sources.md | 使用者要原始出處網址，或問有哪些工具（commitlint、semantic-release 等） |
| scripts/check_commit.py | 驗證任何一則 commit message；也可以裝成 git `commit-msg` hook |

回答時附上規則編號或規範章節名（例如「規則 13」「FAQ: How does Conventional Commits handle revert commits?」），讓使用者能回 https://www.conventionalcommits.org/en/v1.0.0/ 核對。
