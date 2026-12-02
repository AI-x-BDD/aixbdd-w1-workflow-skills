#!/usr/bin/env python3
"""依 Trunk-Based Development 規則盤點一個 git repo 的分支狀況（唯讀，不改任何東西）。

用法：
  python3 check_branches.py [REPO_DIR]
      [--trunk main] [--max-days 2] [--remote origin | --local-only]
      [--release-pattern '^(release|rel|releases)[/_-]']

檢查項目（規則編號見 references/rules.md）：
  R6   短命分支存活超過 --max-days 天（從第一個還沒進 trunk 的 commit 算起）    ERROR
  R7   同一條短命分支上有多位作者（pair 或自己的 agent 可能是合理的，請人工確認） WARN
  R8   同一位作者同時有多條短命分支在進行                                        WARN
  R10  已完全合回 trunk、卻還沒刪除的分支                                        WARN
  3.2  分支裡有「從非 trunk 分支合進來」的 merge commit（Breaking the contract #2/#4） ERROR
  R14  release branch 上有 trunk 沒有對應 commit 的變更（疑似直接在 release branch 修 bug） WARN
  R18  release branch 數量過多或很舊仍有新 commit（僅提示）                       INFO

這支腳本只看 git 歷史，看不到 PR 審查時間、CI 狀態、feature flag，這些要人工判斷。
有 ERROR 時 exit code 為 1。
"""
import argparse
import re
import subprocess
import sys
import time
from collections import defaultdict

DAY = 86400


def git(repo, *args, check=True):
    r = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} 失敗：{r.stderr.strip()}")
    return r.stdout.strip()


def is_ancestor(repo, a, b):
    return subprocess.run(["git", "-C", repo, "merge-base", "--is-ancestor", a, b],
                          capture_output=True).returncode == 0


def detect_trunk(repo, remote, local_only):
    for name in ("main", "master", "trunk"):
        for ref in ([f"refs/heads/{name}"] if local_only else
                    [f"refs/remotes/{remote}/{name}", f"refs/heads/{name}"]):
            if git(repo, "rev-parse", "--verify", "--quiet", ref, check=False):
                return ref
    return None


def list_branches(repo, remote, local_only, trunk_ref):
    patterns = ["refs/heads"] if local_only else ["refs/heads", f"refs/remotes/{remote}"]
    out = git(repo, "for-each-ref", "--format=%(refname)", *patterns)
    refs = []
    seen_short = set()
    trunk_short = trunk_ref.split("/")[-1]
    # 遠端分支優先（代表共享狀態），同名本地分支略過避免重複
    for ref in sorted(out.splitlines(), key=lambda r: (not r.startswith("refs/remotes"), r)):
        if ref.endswith("/HEAD"):
            continue
        short = ref.split("/", 3)[-1] if ref.startswith("refs/remotes/") else ref[len("refs/heads/"):]
        if short == trunk_short or short in seen_short:
            continue
        seen_short.add(short)
        refs.append((ref, short))
    return refs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo", nargs="?", default=".")
    ap.add_argument("--trunk", help="trunk 分支（預設自動找 main/master/trunk）")
    ap.add_argument("--remote", default="origin")
    ap.add_argument("--local-only", action="store_true", help="只看本地分支")
    ap.add_argument("--max-days", type=float, default=2.0, help="短命分支壽命上限（預設 2 天，R6）")
    ap.add_argument("--release-pattern", default=r"^(release|releases|rel)[/_-]",
                    help="辨識 release branch 的 regex（比對去掉 remote 前綴後的名稱）")
    ap.add_argument("--now", type=float, help="測試用：指定現在的 unix 時間")
    a = ap.parse_args()

    repo = a.repo
    try:
        git(repo, "rev-parse", "--git-dir")
    except RuntimeError as e:
        print(f"ERROR 不是 git repo：{e}")
        return 2

    if a.trunk:
        trunk_ref = a.trunk
        if not git(repo, "rev-parse", "--verify", "--quiet", trunk_ref, check=False):
            print(f"ERROR 找不到 trunk：{trunk_ref}")
            return 2
    else:
        trunk_ref = detect_trunk(repo, a.remote, a.local_only)
        if not trunk_ref:
            print("ERROR 找不到 main/master/trunk，請用 --trunk 指定")
            return 2

    now = a.now or time.time()
    rel_re = re.compile(a.release_pattern)
    issues = []  # (level, rule, msg)
    author_branches = defaultdict(list)
    rows = []

    for ref, short in list_branches(repo, a.remote, a.local_only, trunk_ref):
        is_release = bool(rel_re.search(short))
        unmerged = git(repo, "rev-list", "--reverse", "--no-merges",
                       "--format=%H%x09%ct%x09%ae", f"{trunk_ref}..{ref}")
        commits = [l.split("\t") for l in unmerged.splitlines() if "\t" in l]

        if is_release:
            # R14：git cherry 的 "+" 代表 trunk 上沒有等價的 commit
            plus = [l for l in git(repo, "cherry", trunk_ref, ref).splitlines() if l.startswith("+")]
            if plus:
                issues.append(("WARN", "R13/R14",
                               f"{short}: 有 {len(plus)} 個 commit 在 trunk 上找不到等價變更，"
                               "疑似直接在 release branch 修 bug。應該在 trunk 修好再 cherry-pick 過來；"
                               "若是 trunk 上重現不了的例外，記得合回 trunk"))
            last = int(git(repo, "log", "-1", "--format=%ct", ref) or 0)
            rows.append((short, "release", len(commits), (now - last) / DAY, "-"))
            continue

        if not commits:
            issues.append(("WARN", "R10", f"{short}: 已完全合回 trunk 但分支還在，應該刪除"))
            rows.append((short, "merged", 0, 0, "-"))
            continue

        age = (now - int(commits[0][1])) / DAY
        authors = sorted({c[2] for c in commits})
        rows.append((short, "feature", len(commits), age, ", ".join(authors)))

        if age > a.max_days:
            issues.append(("ERROR", "R6",
                           f"{short}: 第一個未合入的 commit 已經 {age:.1f} 天（上限 {a.max_days:g} 天），"
                           "有變成長命分支的風險。盡快拆小合回，或改用 feature flag / Branch by Abstraction"))
        if len(authors) > 1:
            issues.append(("WARN", "R7",
                           f"{short}: 有 {len(authors)} 位作者（{', '.join(authors)}）。"
                           "pair 或同一人的 coding agent 可以接受，否則違反「一條分支一個人」"))
        for au in authors:
            author_branches[au].append(short)

        # 3.2：分支裡的 merge commit，合進來的那一邊不在 trunk 上
        merges = git(repo, "rev-list", "--merges", "--format=%H %P", f"{trunk_ref}..{ref}")
        for line in merges.splitlines():
            if line.startswith("commit "):
                continue
            parts = line.split()
            for p in parts[2:]:
                if not is_ancestor(repo, p, trunk_ref):
                    issues.append(("ERROR", "3.2",
                                   f"{short}: merge commit {parts[0][:10]} 合入了不在 trunk 上的 {p[:10]}"
                                   "（從其他短命分支或 release branch 合併）。只能從 trunk 合進來"))
                    break

    for au, brs in author_branches.items():
        if len(brs) > 1:
            issues.append(("WARN", "R8",
                           f"{au} 同時有 {len(brs)} 條分支在進行：{', '.join(brs)}。"
                           "一次只做一條；用 worktree 時每條都要各自遵守兩天規則並盡快合回"))

    rel_rows = [r for r in rows if r[1] == "release"]
    if len(rel_rows) > 3:
        issues.append(("INFO", "R17/R18",
                       f"有 {len(rel_rows)} 條 release branch。不再發佈的請先打 tag 再刪除"))

    print(f"trunk: {trunk_ref}")
    print(f"{'branch':40} {'kind':8} {'unmerged':>8} {'age(d)':>7}  authors")
    for short, kind, n, age, authors in rows:
        age_s = f"{age:7.1f}" if kind != "merged" else "      -"
        print(f"{short[:40]:40} {kind:8} {n:8d} {age_s}  {authors}")
    print()
    if not issues:
        print("沒有發現問題（腳本看不到 PR 審查時間、CI 狀態與 feature flag，請另外確認）")
    order = {"ERROR": 0, "WARN": 1, "INFO": 2}
    for level, rule, msg in sorted(issues, key=lambda x: order[x[0]]):
        print(f"{level:5} [{rule}] {msg}")
    return 1 if any(l == "ERROR" for l, _, _ in issues) else 0


if __name__ == "__main__":
    sys.exit(main())
