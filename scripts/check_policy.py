#!/usr/bin/env python3
"""Sprawdza, że `ck` wczytuje org.json bez błędów: projekt testowy z `extends: ./org.json` i `ck config`.
Woła go CI (każdy push i PR) i workflow `release` przed tagiem. Kod 1, gdy polityka ma błędy."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        subprocess.run(["git", "init", "-q", str(work)], check=True)
        shutil.copy(ROOT / "org.json", work / "org.json")
        (work / "adlc.config.json").write_text('{"extends": "./org.json"}', encoding="utf-8")
        r = subprocess.run(["ck", "config", "--json"], cwd=work, capture_output=True, text=True, encoding="utf-8")
        try:
            data = json.loads(r.stdout)
        except ValueError:
            print(f"✗ ck config nie dał JSON: {r.stderr.strip()[-300:]}")
            return 1
        issues = [i for i in data["issues"] if i["layer"].startswith("organizacja") or i["key"] == "extends"]
        for i in issues:
            print(f"✗ {i['key']} ({i['layer']}): {i['message']}")
        if not data.get("org"):
            print("✗ ck nie wczytał polityki")
            return 1
        subprocess.run(["ck", "config"], cwd=work)
        return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
