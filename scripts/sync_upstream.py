#!/usr/bin/env python3
"""Sync merged upstream PRs from GitHub Search API into data/upstream.json and re-render cards."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "upstream.json"
RENDER_SCRIPT = ROOT / "scripts" / "render_cards.py"
USERNAME = "at0rp1d0i-cell"


def fetch_merged_upstream_prs(username: str, token: str | None) -> list[dict]:
    query = urllib.parse.quote(f"type:pr author:{username} is:merged -user:{username}")
    url = f"https://api.github.com/search/issues?q={query}&sort=updated&order=desc&per_page=30"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{username}-profile-sync",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        payload = json.loads(resp.read().decode("utf-8"))

    prs = []
    for item in payload.get("items", []):
        pr_meta = item.get("pull_request") or {}
        merged_at = pr_meta.get("merged_at")
        if not merged_at:
            continue
        repo_url = item.get("repository_url", "")
        parts = repo_url.rstrip("/").split("/")
        repo = "/".join(parts[-2:]) if len(parts) >= 2 else repo_url
        prs.append(
            {
                "repo": repo,
                "number": int(item["number"]),
                "title": str(item["title"]).strip(),
                "merged_at": str(merged_at),
                "url": str(item["html_url"]),
            }
        )

    prs.sort(key=lambda p: p["merged_at"], reverse=True)
    return prs


def main() -> None:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    prs = fetch_merged_upstream_prs(USERNAME, token)
    new_data = {"username": USERNAME, "prs": prs}

    old_data = None
    if DATA_PATH.exists():
        try:
            old_data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            old_data = None

    if old_data != new_data:
        DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
        DATA_PATH.write_text(json.dumps(new_data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Updated {DATA_PATH} with {len(prs)} merged upstream PR(s).")
    else:
        print(f"No upstream PR changes ({len(prs)} merged PR(s)).")

    subprocess.run([sys.executable, str(RENDER_SCRIPT)], check=True)


if __name__ == "__main__":
    main()
