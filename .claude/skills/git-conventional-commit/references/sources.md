# 資料來源與工具

## 資料來源

| 代號 | 頁面 | 網址 | 用到的內容 |
|---|---|---|---|
| S1 | 規範 v1.0.0（主要依據） | https://www.conventionalcommits.org/en/v1.0.0/ | Summary、Examples、Specification、Why、FAQ |
| S2 | About 頁 | https://www.conventionalcommits.org/en/about/ | 起源、工具清單、採用專案 |
| S3 | 規範 v1.0.0-beta.4（前一版） | https://www.conventionalcommits.org/en/v1.0.0-beta.4/ | 只用來比對版本差異 |
| S4 | RFC 2119（S1 引用） | https://www.ietf.org/rfc/rfc2119.txt | MUST／SHOULD／MAY 的定義 |
| S5 | SemVer（S1 引用） | http://semver.org/#summary | MAJOR／MINOR／PATCH |
| S6 | @commitlint/config-conventional（S1 引用） | https://github.com/conventional-changelog/commitlint/tree/master/%40commitlint/config-conventional | feat、fix 以外的常見 type 來源 |
| S7 | Angular Commit Guidelines（S2 引用） | https://github.com/angular/angular/blob/22b96b9/CONTRIBUTING.md#-commit-message-guidelines | 本規範的前身 |
| S8 | git trailer 格式（S1 引用） | https://git-scm.com/docs/git-interpret-trailers | footer 格式的參考對象 |

規範本身採 CC BY 3.0 授權（S1 頁尾）。S4–S8 是 S1、S2 連出去的外部頁面，本文只寫到 S1 對它們的描述，沒有展開它們的內容。

---

## 9. 工具（S2 "Tooling for Conventional Commits" 節錄）

S2 列了 40 多個工具，這裡只列較常見的，完整清單看原頁：

| 用途 | 工具 |
|---|---|
| 檢查 commit 格式（lint） | commitlint、gitlint、conform、commitsar、Conventional Commits Linter |
| 互動式產生 commit message | commitizen/cz-cli（Node.js）、commitizen-tools/commitizen（Python）、cz-git |
| 自動版號 + CHANGELOG | semantic-release、python-semantic-release、standard-version、Cocogitto、git-cliff、Versio |
| 解析 commit | conventional-changelog、parse-commit-message、go-conventionalcommits |
| 編輯器外掛 | VSCode Conventional Commits、JetBrains 的 Conventional Commit / Git Commit Template |

S2 列出的採用專案包含 electron、yargs、istanbuljs、Jenkins X、freeCodeCamp、Uno Platform 等。

---

