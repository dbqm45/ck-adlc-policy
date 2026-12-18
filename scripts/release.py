#!/usr/bin/env python3
"""Wersja polityki z historii gita (tylko biblioteka standardowa).

  python scripts/release.py next     # następna wersja vX.Y.Z albo nic, gdy org.json się nie zmienił
  python scripts/release.py notes    # notatki wydania: commity zmieniające org.json od ostatniego tagu

Wydanie liczy się tylko z commitów, które zmieniły org.json (README i CI nie zmieniają polityki):
- `!` po typie albo `BREAKING CHANGE` w treści → nowa wersja główna (zawężenie granic, projekty przechodzą świadomie);
- `feat` → wersja pomocnicza; każdy inny typ → poprawka.
Pierwsze wydanie to v1.0.0. Tag `vX` (główna wersja) przesuwa workflow `release`.
"""

from __future__ import annotations

import re
import subprocess
import sys

POLICY = "org.json"
TAG = re.compile(r"^v(\d+)\.(\d+)\.(\d+)$")
BREAKING = re.compile(r"^\w+(\([^)]*\))?!:|^BREAKING[ -]CHANGE:", re.M)
FEAT = re.compile(r"^feat(\([^)]*\))?!?:")
SEP = "\x1e"


def git(*args: str) -> str:
    return subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", check=True).stdout


def last_tag() -> tuple[str | None, tuple[int, int, int]]:
    versions = [(tuple(map(int, m.groups())), t) for t in git("tag", "-l", "v*").split() if (m := TAG.match(t))]
    if not versions:
        return None, (0, 0, 0)
    v, t = max(versions)
    return t, v


def commits(since: str | None) -> list[str]:
    rng = [f"{since}..HEAD"] if since else ["HEAD"]
    out = git("log", f"--format=%B{SEP}", *rng, "--", POLICY)
    return [c.strip() for c in out.split(SEP) if c.strip()]


def next_version() -> str | None:
    tag, (major, minor, patch) = last_tag()
    msgs = commits(tag)
    if not msgs:
        return None
    if tag is None:
        return "v1.0.0"
    if any(BREAKING.search(m) for m in msgs):
        return f"v{major + 1}.0.0"
    if any(FEAT.match(m) for m in msgs):
        return f"v{major}.{minor + 1}.0"
    return f"v{major}.{minor}.{patch + 1}"


def notes() -> str:
    tag, (old_major, _m, _p) = last_tag()
    new = next_version() or "v1.0.0"
    major = int(new[1:].split(".")[0])
    lines = [f"- {m.splitlines()[0]}" for m in commits(tag)]
    head = "Zmiany polityki" + (f" od {tag}" if tag else "")
    if tag and major > old_major:
        tail = (f"Nowa wersja główna: projekty z `@v{old_major}` jej nie dostaną. Przejście to zmiana `extends` na "
                f"`@v{major}` w projekcie, potem `ck update` (różnice do review).")
    else:
        tail = f"Projekty z `@v{major}` dostaną je przy `ck update` (z różnicami do review)."
    return f"{head}:\n\n" + "\n".join(lines) + f"\n\n{tail}\n"


def main(argv: list[str]) -> int:
    if argv[1:] == ["next"]:
        v = next_version()
        if v:
            print(v)
        return 0
    if argv[1:] == ["notes"]:
        print(notes(), end="")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
