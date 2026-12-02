#!/usr/bin/env python3
"""依 Conventional Commits 1.0.0 檢查一則 commit message 的結構。

用法：
  python3 check_commit.py MSG_FILE            # 讀檔（可直接當 commit-msg hook 用）
  echo "feat: x" | python3 check_commit.py -   # 讀 stdin
  python3 check_commit.py - --types feat,fix,docs,chore   # 限定團隊允許的 type

輸出每個問題的等級（ERROR 違反規範 MUST；WARN 慣例或可疑）、規則編號與說明，
最後印出解析結果與 SemVer 建議。有 ERROR 時 exit code 為 1。

規則編號對照 https://www.conventionalcommits.org/en/v1.0.0/#specification
"""
import argparse
import re
import sys

HEADER_RE = re.compile(
    r"^(?P<type>[A-Za-z][A-Za-z0-9_-]*)"
    r"(?:\((?P<scope>[^()\r\n]*)\))?"
    r"(?P<bang>!)?"
    r"(?P<sep>:[ ]?)"
    r"(?P<desc>.*)$"
)
# footer：token 不含空白（BREAKING CHANGE 例外），分隔符為 ": " 或 " #"
FOOTER_RE = re.compile(r"^(?P<token>BREAKING CHANGE|[A-Za-z0-9][A-Za-z0-9-]*)(?P<sep>: | #)(?P<value>.*)$")
LOOSE_BREAKING_RE = re.compile(r"^breaking[ -]change\s*:", re.IGNORECASE)
SPACED_TOKEN_RE = re.compile(r"^[A-Za-z][A-Za-z0-9]*(?: [A-Za-z][A-Za-z0-9]*)+: \S")


def strip_git_comments(text):
    # git 預設會移除以 "#" 開頭的行；"#123" 這類 issue 編號通常不在行首
    return "\n".join(l for l in text.splitlines() if not l.startswith("#"))


def check(text, allowed_types=None):
    issues = []  # (level, rule, message)
    lines = text.rstrip("\n").splitlines()
    while lines and not lines[0].strip():
        lines.pop(0)
    if not lines:
        return [("ERROR", "1", "訊息是空的")], None

    header = lines[0]
    m = HEADER_RE.match(header)
    info = {"type": None, "scope": None, "breaking": False, "footers": []}

    if not m:
        if re.match(r"^[A-Za-z][A-Za-z0-9_-]*\s+\(", header):
            issues.append(("ERROR", "1/4", "type 與 (scope) 之間不能有空格"))
        elif re.match(r"^[A-Za-z][A-Za-z0-9_-]*!\(", header):
            issues.append(("ERROR", "13", "`!` 必須放在 `:` 正前方，也就是 scope 之後，例如 feat(api)!:"))
        else:
            issues.append(("ERROR", "1", "標題必須是 <type>[(scope)][!]: <description>"))
        if re.search(r"\S:\S", header):
            issues.append(("ERROR", "1/5", "冒號之後必須接一個空格"))
    else:
        check_header(m, header, issues, info, allowed_types)

    check_rest(lines, issues, info)
    return issues, info


def check_header(m, header, issues, info, allowed_types):
    info.update(type=m["type"], scope=m["scope"], breaking=bool(m["bang"]))
    if m["sep"] != ": ":
        issues.append(("ERROR", "1/5", "type/scope 之後必須是冒號加一個空格"))
    desc = m["desc"]
    if not desc.strip():
        issues.append(("ERROR", "5", "冒號空格之後必須有 description"))
    elif desc.startswith(" "):
        issues.append(("ERROR", "5", "description 必須緊接在「: 」之後，不能有多餘空格"))
    if m["scope"] is not None:
        if not m["scope"].strip():
            issues.append(("ERROR", "4", "括號內的 scope 不能是空的"))
        elif m["scope"] != m["scope"].strip():
            issues.append(("WARN", "4", "scope 前後有空白"))
    if allowed_types and m["type"].lower() not in allowed_types:
        issues.append(("WARN", "14", f"type `{m['type']}` 不在團隊允許清單 {sorted(allowed_types)} 中；依規範的工具會略過它"))
    if m["type"] != m["type"].lower() and m["type"] != m["type"].upper():
        issues.append(("WARN", "15/FAQ", "type 大小寫混用；規範允許任何大小寫，但建議全專案一致（通常小寫）"))
    if len(header) > 100:
        issues.append(("WARN", "-", f"標題長 {len(header)} 字元；規範沒有限制，但 commitlint 預設上限是 100"))



def check_rest(lines, issues, info):
    rest = lines[1:]
    if rest and rest[0].strip():
        issues.append(("ERROR", "6", "description 之後必須空一行才能接 body 或 footer"))

    # 切段落
    paragraphs, cur = [], []
    for l in rest:
        if l.strip():
            cur.append(l)
        elif cur:
            paragraphs.append(cur)
            cur = []
    if cur:
        paragraphs.append(cur)

    footer_par = None
    if paragraphs and FOOTER_RE.match(paragraphs[-1][0]):
        footer_par = paragraphs[-1]
        body_pars = paragraphs[:-1]
    else:
        body_pars = paragraphs

    if footer_par:
        current = None
        for l in footer_par:
            fm = FOOTER_RE.match(l)
            if fm:
                current = {"token": fm["token"], "value": fm["value"]}
                info["footers"].append(current)
                if fm["token"] == "BREAKING CHANGE" or fm["token"] == "BREAKING-CHANGE":
                    info["breaking"] = True
                    if not fm["value"].strip():
                        issues.append(("ERROR", "12", "BREAKING CHANGE: 之後必須有說明"))
                    if fm["sep"] != ": ":
                        issues.append(("ERROR", "12", "BREAKING CHANGE 之後必須是冒號加空格"))
                elif fm["token"].lower() in ("breaking-change",):
                    issues.append(("ERROR", "15", "BREAKING-CHANGE 必須全大寫"))
            elif LOOSE_BREAKING_RE.match(l):
                issues.append(("ERROR", "12/15", f"`{l.split(':')[0]}` 必須寫成大寫的 BREAKING CHANGE"))
            else:
                current["value"] += "\n" + l  # 規則 10：值可以跨行
    for par in body_pars:
        for l in par:
            if LOOSE_BREAKING_RE.match(l):
                if l.startswith("BREAKING CHANGE") or l.startswith("BREAKING-CHANGE"):
                    issues.append(("ERROR", "11", "BREAKING CHANGE 寫在 body 裡不算數；必須放在最後一段 footer，或在標題用 `!`"))
                else:
                    issues.append(("ERROR", "11/12", f"`{l.split(':')[0]}` 不被承認：BREAKING CHANGE 必須大寫且放在 footer"))
            elif SPACED_TOKEN_RE.match(l) and par is body_pars[-1]:
                issues.append(("WARN", "9", f"`{l.split(':')[0]}` 看起來像 footer，但 token 含空白，會被當成 body；請改用 `-`（例如 Reviewed-by）"))

    return issues, info


def semver_hint(info):
    if info["breaking"]:
        return "MAJOR"
    if not info["type"]:
        return "無法判斷（標題格式錯誤）"
    t = info["type"].lower()
    return {"feat": "MINOR", "fix": "PATCH"}.get(t, "無（規範未定義；看發版工具設定）")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", help="commit message 檔案路徑，或 - 代表 stdin")
    ap.add_argument("--types", help="以逗號分隔的允許 type 清單")
    ap.add_argument("--keep-comments", action="store_true", help="不要移除以 # 開頭的行")
    a = ap.parse_args()

    text = sys.stdin.read() if a.file == "-" else open(a.file, encoding="utf-8").read()
    if not a.keep_comments:
        text = strip_git_comments(text)
    allowed = {t.strip().lower() for t in a.types.split(",")} if a.types else None

    issues, info = check(text, allowed)
    for level, rule, msg in issues:
        print(f"{level}\t規則 {rule}\t{msg}")
    if info:
        print("---")
        print(f"type={info['type']} scope={info['scope']} breaking={info['breaking']}")
        for f in info["footers"]:
            print(f"footer: {f['token']} -> {f['value'][:60]!r}")
        print(f"SemVer 建議：{semver_hint(info)}")
    errors = sum(1 for i in issues if i[0] == "ERROR")
    print("結果：" + ("通過" if not errors else f"{errors} 個 ERROR"))
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
