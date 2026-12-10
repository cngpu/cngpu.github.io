#!/usr/bin/env python3
"""Sync generated `data/cards.json` from canonical `cngpu/cngpu-data` (zero third-party deps).

Usage:
  python3 scripts/sync_from_cngpu_data.py                  # fetch latest main from cngpu/cngpu-data
  python3 scripts/sync_from_cngpu_data.py --ref <tag|sha>  # fetch specific ref
  python3 scripts/sync_from_cngpu_data.py --source ../cngpu-data  # sync from local checkout
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import io
import json
import os
from pathlib import Path
import subprocess
import tarfile
import tempfile
import urllib.request

DEFAULT_REPO = "cngpu/cngpu-data"
SITE_ROOT = Path(__file__).resolve().parent.parent


def _resolve_git_sha(path: Path) -> str | None:
    try:
        out = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=path, stderr=subprocess.DEVNULL, text=True).strip()
        return out or None
    except Exception:
        return None


def _resolve_remote_sha(repo: str, ref: str) -> str | None:
    req = urllib.request.Request(
        f"https://api.github.com/repos/{repo}/commits/{ref}",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "cngpu-site-sync"},
    )
    try:
        with urllib.request.urlopen(req, timeout=10.0) as resp:
            return str(json.loads(resp.read().decode("utf-8")).get("sha") or "") or None
    except Exception:
        return None


def _compile_cards(data_root: Path, commit: str) -> dict:
    cards_dir = data_root / "cards"
    index = json.loads((cards_dir / "index.json").read_text(encoding="utf-8"))
    cards = []
    for cid in index["cards"]:
        c = json.loads((cards_dir / f"{cid}.json").read_text(encoding="utf-8"))
        # Strip CLI-only fields (e.g. unlocks_commands) so website cards.json stays strict
        cleaned_projects = []
        for p in c.get("projects", []):
            pc = dict(p)
            pc.pop("unlocks_commands", None)
            cleaned_projects.append(pc)
        c["projects"] = cleaned_projects
        cards.append(c)
    short_sha = commit[:7] if len(commit) >= 7 else commit
    return {
        "$comment": (
            f"Generated from cngpu/cngpu-data@{short_sha} — DO NOT EDIT DIRECTLY. "
            "Submit card/project PRs to https://github.com/cngpu/cngpu-data."
        ),
        "cards": cards,
    }


def _load_source(repo: str, ref: str, source: Path | None) -> tuple[dict, str]:
    if source is not None:
        src = source.resolve()
        commit = _resolve_git_sha(src) or "local"
        return _compile_cards(src, commit), commit

    commit = _resolve_remote_sha(repo, ref) or ref
    url = f"https://codeload.github.com/{repo}/tar.gz/{ref}"
    req = urllib.request.Request(url, headers={"User-Agent": "cngpu-site-sync"})
    with urllib.request.urlopen(req, timeout=30.0) as resp:
        raw = resp.read()
    with tempfile.TemporaryDirectory(prefix="cngpu-site-sync-") as td:
        td_path = Path(td)
        with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as tf:
            for member in tf.getmembers():
                if member.issym() or member.islnk():
                    continue
                target = (td_path / member.name).resolve()
                if not str(target).startswith(str(td_path.resolve()) + os.sep) and target != td_path.resolve():
                    raise ValueError(f"Unsafe tar entry: {member.name}")
                tf.extract(member, td_path)
        roots = [p for p in td_path.iterdir() if p.is_dir() and (p / "cards" / "index.json").is_file()]
        if not roots:
            raise ValueError(f"Archive from {url} missing cards/index.json")
        return _compile_cards(roots[0], commit), commit


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate data/cards.json from cngpu/cngpu-data.")
    ap.add_argument("--repo", default=DEFAULT_REPO)
    ap.add_argument("--ref", default="main")
    ap.add_argument("--source", type=Path, default=None, help="Local cngpu-data checkout path")
    ap.add_argument("--check", action="store_true", help="Exit non-zero if data/cards.json differs from cngpu-data")
    args = ap.parse_args()

    bundle, commit = _load_source(args.repo, args.ref, args.source)
    out_cards = SITE_ROOT / "data" / "cards.json"
    rendered = json.dumps(bundle, indent=2, ensure_ascii=False) + "\n"

    if args.check:
        current = out_cards.read_text(encoding="utf-8") if out_cards.is_file() else ""
        if json.loads(current or "{}").get("cards") != bundle["cards"]:
            print(
                "::error::data/cards.json 与上游 cngpu/cngpu-data 不一致！请勿在 cngpu.github.io 直接手改 data/cards.json，"
                "卡片/项目改动请提交 PR 到 https://github.com/cngpu/cngpu-data（cards/<card-id>.json）。"
            )
            return 1
        print(f"OK: data/cards.json matches {args.repo}@{commit[:7]} ({len(bundle['cards'])} cards).")
        return 0

    current = json.loads(out_cards.read_text(encoding="utf-8")) if out_cards.is_file() else {}
    if current.get("cards") == bundle["cards"]:
        print(f"Up to date: card data unchanged at {args.repo}@{commit[:7]}; nothing written.")
        return 0

    out_cards.write_text(rendered, encoding="utf-8")
    sync_meta = {
        "source_repo": args.repo,
        "ref": args.ref,
        "commit": commit,
        "short_commit": commit[:7] if len(commit) >= 7 else commit,
        "synced_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "card_count": len(bundle["cards"]),
    }
    (SITE_ROOT / "data" / ".cngpu-data-sync.json").write_text(json.dumps(sync_meta, indent=2) + "\n", encoding="utf-8")
    print(f"Synced {out_cards} from {args.repo}@{sync_meta['short_commit']} ({len(bundle['cards'])} cards).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
