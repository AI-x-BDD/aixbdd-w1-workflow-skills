# 範例：官方範例與常見錯誤

出處代號見 sources.md。

### 6.3 revert 範例（S1 FAQ）

```
revert: let us never again speak of the noodle incident

Refs: 676104e, a215868
```

---

## 7. 官方範例（S1 Examples，原文照錄）

**description + breaking change footer**
```
feat: allow provided config object to extend other configs

BREAKING CHANGE: `extends` key in config file is now used for extending other config files
```

**用 `!` 強調 breaking change**
```
feat!: send an email to the customer when a product is shipped
```

**scope + `!`**
```
feat(api)!: send an email to the customer when a product is shipped
```

**`!` 和 BREAKING CHANGE footer 一起用**
```
feat!: drop support for Node 6

BREAKING CHANGE: use JavaScript features not available in Node 6.
```

**沒有 body**
```
docs: correct spelling of CHANGELOG
```

**有 scope**
```
feat(lang): add Polish language
```

**多段 body + 多個 footer**
```
fix: prevent racing of requests

Introduce a request id and a reference to latest request. Dismiss
incoming responses other than from latest request.

Remove timeouts which were used to mitigate the racing issue but are
obsolete now.

Reviewed-by: Z
Refs: #123
```

### 7.1 常見錯誤對照（本文依規則推導，非 S1 原文）

| 錯誤寫法 | 問題 | 依據 | 修正 |
|---|---|---|---|
| `feat:add login` | 冒號後少了空格 | 第 1、5 條 | `feat: add login` |
| `feat (auth): add login` | type 和 scope 之間多了空格 | 第 1、4 條（scope 緊接 type） | `feat(auth): add login` |
| `feat(auth):` | 沒有 description | 第 5 條 | `feat(auth): add login` |
| `feat!(api): ...` | `!` 必須在 `:` 正前方，要放在 scope 後面 | 第 13 條 | `feat(api)!: ...` |
| `breaking change: drop v1 API`（footer） | footer 的 BREAKING CHANGE 必須大寫 | 第 12、15 條 | `BREAKING CHANGE: drop v1 API` |
| `Reviewed by: Z`（footer） | token 有空白 | 第 9 條 | `Reviewed-by: Z` |
| description 下一行直接接 body | 少了空行 | 第 6 條 | 中間空一行 |

---

