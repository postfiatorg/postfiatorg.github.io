#!/usr/bin/env python3
"""Keep the TinyVault guide in step with the tested source files.

1. Regenerates the appendix of the post (everything from "### A.1") from the
   files in static/guides/tiny-vault/.
2. Checks that every lean / rust / toml code block in the body of the post is a
   verbatim run of lines from one of those files (leading indentation ignored).

Usage: python3 scripts/sync_tiny_vault_post.py [--check]
  --check   do not write; exit 1 if the appendix is stale or an excerpt differs
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
POST = ROOT / "content/blog/hands-on-lean-4-tutorial-for-blockchain-engineers.md"
SRC = ROOT / "static/guides/tiny-vault"

APPENDIX = [
    ("TinyVault/Spec.lean", "lean"),
    ("TinyVault/Proofs.lean", "lean"),
    ("Audit.lean", "lean"),
    ("Main.lean", "lean"),
    ("scratch/NaiveAttempt.lean", "lean"),
    ("ci.sh", "bash"),
]
EXCERPT_SOURCES = [
    "TinyVault/Spec.lean", "TinyVault/Proofs.lean", "Audit.lean", "Main.lean",
    "oracle_test.rs", "lakefile.toml", "TinyVault.lean", "scratch/NaiveAttempt.lean",
]
MARK = "### A.1 "


def norm(text: str) -> list[str]:
    return [line.strip() for line in text.strip("\n").split("\n")]


def contains(haystack: list[str], needle: list[str]) -> bool:
    n = len(needle)
    return any(haystack[i:i + n] == needle for i in range(len(haystack) - n + 1))


def main() -> int:
    check = "--check" in sys.argv
    text = POST.read_text()
    body = text[: text.index(MARK)]

    sources = {name: norm((SRC / name).read_text()) for name in EXCERPT_SOURCES}
    bad = 0
    for match in re.finditer(r"```(lean|rust|toml)\n(.*?)```", body, re.S):
        block = norm(match.group(2))
        if not any(contains(src, block) for src in sources.values()):
            bad += 1
            line = body[: match.start()].count("\n") + 1
            print(f"excerpt at line {line} is not verbatim from any source file:", file=sys.stderr)
            print("    " + block[0], file=sys.stderr)
    if bad:
        return 1

    parts = []
    for i, (name, lang) in enumerate(APPENDIX, start=1):
        parts.append(f"### A.{i} `{name}`\n\n```{lang}\n{(SRC / name).read_text().rstrip()}\n```\n")
    new_text = body + "\n".join(parts)
    if new_text != text:
        if check:
            print("appendix is stale; run scripts/sync_tiny_vault_post.py", file=sys.stderr)
            return 1
        POST.write_text(new_text)
        print("appendix regenerated")
    else:
        print("post is in sync with static/guides/tiny-vault")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
