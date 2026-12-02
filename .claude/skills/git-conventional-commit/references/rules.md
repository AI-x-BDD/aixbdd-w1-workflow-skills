# 規則全文：關鍵字、格式、16 條規範

出處代號（S1、S2…）見 sources.md。

## 1. 關鍵字

| 關鍵字 | 意思 | 出處 |
|---|---|---|
| **type** | commit 的類型，放在最前面，例如 `feat`、`fix`。必填。 | S1 Specification 第 1 條 |
| **scope** | 選填，放在 type 後的括號裡，是描述程式碼某個區塊的名詞，例如 `fix(parser):` | S1 第 4 條 |
| **`!`** | 選填，放在 `:` 正前方，表示這是 breaking change | S1 第 1、13 條 |
| **description** | 冒號加空格之後的一行簡短摘要。必填。 | S1 第 5 條 |
| **body** | 選填，description 之後空一行開始，格式自由，可以有多段 | S1 第 6、7 條 |
| **footer** | 選填，body 之後空一行，一行一個 `token: value` 或 `token #value`，參考 git trailer | S1 第 8–10 條 |
| **token** | footer 的鍵，空白要換成 `-`（例如 `Reviewed-by`）。`BREAKING CHANGE` 是唯一例外 | S1 第 9 條 |
| **BREAKING CHANGE** | 不相容的 API 變更，對應 SemVer MAJOR。必須全大寫 | S1 第 11、12、15 條 |
| **BREAKING-CHANGE** | 在 footer 當 token 用時，跟 `BREAKING CHANGE` 完全等義 | S1 第 16 條 |
| **SemVer** | 語意化版本 MAJOR.MINOR.PATCH | S1 Summary、FAQ；S5 |
| **RFC 2119** | MUST、MUST NOT、REQUIRED、SHALL、SHALL NOT、SHOULD、SHOULD NOT、RECOMMENDED、MAY、OPTIONAL 這些字的定義 | S1 Specification 開頭；S4 |

---

## 3. 格式

```
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

出處：S1 Summary。

---

## 4. 規則（S1 Specification 全 16 條）

原文照錄，中文是本文的翻譯。

| # | 原文 | 中文 |
|---|---|---|
| 1 | Commits MUST be prefixed with a type, which consists of a noun, `feat`, `fix`, etc., followed by the OPTIONAL scope, OPTIONAL `!`, and REQUIRED terminal colon and space. | commit 必須以 type 開頭，後面依序是選填的 scope、選填的 `!`，以及必填的冒號加空格。 |
| 2 | The type `feat` MUST be used when a commit adds a new feature to your application or library. | 新增功能時必須用 `feat`。 |
| 3 | The type `fix` MUST be used when a commit represents a bug fix for your application. | 修 bug 時必須用 `fix`。 |
| 4 | A scope MAY be provided after a type. A scope MUST consist of a noun describing a section of the codebase surrounded by parenthesis, e.g., `fix(parser):` | type 後可以加 scope；scope 必須是描述程式碼區塊的名詞，用括號包起來。 |
| 5 | A description MUST immediately follow the colon and space after the type/scope prefix. The description is a short summary of the code changes, e.g., *fix: array parsing issue when multiple spaces were contained in string*. | description 必須緊接在冒號加空格之後，是改動的簡短摘要。 |
| 6 | A longer commit body MAY be provided after the short description, providing additional contextual information about the code changes. The body MUST begin one blank line after the description. | 可以加較長的 body 補充背景；body 必須在 description 之後空一行開始。 |
| 7 | A commit body is free-form and MAY consist of any number of newline separated paragraphs. | body 格式自由，可以有任意多段。 |
| 8 | One or more footers MAY be provided one blank line after the body. Each footer MUST consist of a word token, followed by either a `:<space>` or `<space>#` separator, followed by a string value (this is inspired by the git trailer convention). | body 之後空一行，可以加一個或多個 footer；每個 footer 必須是「token + `: ` 或 ` #` + 值」。 |
| 9 | A footer's token MUST use `-` in place of whitespace characters, e.g., `Acked-by` (this helps differentiate the footer section from a multi-paragraph body). An exception is made for `BREAKING CHANGE`, which MAY also be used as a token. | footer 的 token 必須用 `-` 取代空白（這樣才分得出 footer 跟多段 body）；`BREAKING CHANGE` 是例外，可以帶空白。 |
| 10 | A footer's value MAY contain spaces and newlines, and parsing MUST terminate when the next valid footer token/separator pair is observed. | footer 的值可以有空白和換行；解析時遇到下一組合法的 token + 分隔符就必須結束這一個 footer。 |
| 11 | Breaking changes MUST be indicated in the type/scope prefix of a commit, or as an entry in the footer. | breaking change 必須標在 type/scope 前綴，或寫成一個 footer。 |
| 12 | If included as a footer, a breaking change MUST consist of the uppercase text BREAKING CHANGE, followed by a colon, space, and description, e.g., *BREAKING CHANGE: environment variables now take precedence over config files*. | 寫成 footer 時，必須是大寫 `BREAKING CHANGE` + 冒號 + 空格 + 說明。 |
| 13 | If included in the type/scope prefix, breaking changes MUST be indicated by a `!` immediately before the `:`. If `!` is used, `BREAKING CHANGE:` MAY be omitted from the footer section, and the commit description SHALL be used to describe the breaking change. | 標在前綴時，必須在 `:` 正前方加 `!`。用了 `!` 就可以省略 `BREAKING CHANGE:` footer，這時 description 就用來說明 breaking change。 |
| 14 | Types other than `feat` and `fix` MAY be used in your commit messages, e.g., *docs: update ref docs*. | 可以使用 `feat`、`fix` 以外的 type。 |
| 15 | The units of information that make up Conventional Commits MUST NOT be treated as case-sensitive by implementors, with the exception of BREAKING CHANGE which MUST be uppercase. | 實作工具不得區分大小寫，只有 `BREAKING CHANGE` 必須大寫。 |
| 16 | BREAKING-CHANGE MUST be synonymous with BREAKING CHANGE, when used as a token in a footer. | 在 footer 當 token 時，`BREAKING-CHANGE` 必須等同於 `BREAKING CHANGE`。 |

### 4.1 規範強制的 vs. 社群慣例

這一點最容易混淆，所以分開列：

- **規範強制**：只有 `feat` 和 `fix` 這兩個 type 有定義（第 2、3 條），也只有它們和 BREAKING CHANGE 跟 SemVer 有對應。
- **社群慣例**：S1 Summary 提到 `@commitlint/config-conventional`（以 Angular 慣例為基礎）建議 `build:`、`chore:`、`ci:`、`docs:`、`style:`、`refactor:`、`perf:`、`test:` 等。規範原文寫明：這些額外的 type「不是 Conventional Commits 規範強制的，在 SemVer 上也沒有隱含效果（除非帶有 BREAKING CHANGE）」。
- S1 只列出這些 type 名稱，**沒有定義每個 type 的意思**。下表的「常見用途」是一般慣例的理解，不是 S1 原文；團隊要以自己的 commitlint 設定（S6）為準。

| type | 常見用途（慣例，非 S1 定義） |
|---|---|
| `build` | 建置系統、相依套件 |
| `chore` | 雜務，不影響原始碼與測試 |
| `ci` | CI 設定與腳本 |
| `docs` | 只改文件 |
| `style` | 不影響語意的格式調整（空白、分號等） |
| `refactor` | 不修 bug 也不加功能的重構 |
| `perf` | 改善效能 |
| `test` | 新增或修正測試 |
| `revert` | 還原先前的 commit（S1 FAQ 有提到，見第 6 節） |

---

