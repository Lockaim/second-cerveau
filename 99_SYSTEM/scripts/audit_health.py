#!/usr/bin/env python3
"""Vault health audit: near-duplicate tags, orphan assets, and long notes (> 300 lines)."""

from __future__ import annotations

import argparse
from pathlib import Path

from brain_utils import REPO_ROOT, load_vault_notes, to_posix_rel

LONG_NOTE_THRESHOLD = 300


def levenshtein_distance(a: str, b: str) -> int:
    """Compute Levenshtein edit distance between two strings in pure Python."""
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i, ch_a in enumerate(a, start=1):
        curr = [i]
        for j, ch_b in enumerate(b, start=1):
            cost = 0 if ch_a == ch_b else 1
            curr.append(min(curr[-1] + 1, prev[j] + 1, prev[j - 1] + cost))
        prev = curr
    return prev[-1]


def run_audit(root: Path, max_lines: int = LONG_NOTE_THRESHOLD) -> dict[str, object]:
    """Run structural health checks across the vault and return structured findings."""
    notes, index = load_vault_notes(root)

    # 1. Near-duplicate tags (Levenshtein <= 2, excluding identical strings)
    all_tags: set[str] = set()
    for note in notes:
        if note.rel_path.startswith("99_SYSTEM/templates/"):
            continue
        tags = note.frontmatter.get("tags", [])
        if isinstance(tags, list):
            for tag in tags:
                t_norm = str(tag).strip().lower()
                if t_norm:
                    all_tags.add(t_norm)

    sorted_tags = sorted(all_tags)
    near_duplicate_tags: list[tuple[str, str, int]] = []
    for idx_i, tag_a in enumerate(sorted_tags):
        for tag_b in sorted_tags[idx_i + 1 :]:
            if abs(len(tag_a) - len(tag_b)) > 2:
                continue
            dist = levenshtein_distance(tag_a, tag_b)
            if 1 <= dist <= 2:
                near_duplicate_tags.append((tag_a, tag_b, dist))

    # 2. Orphan assets in 99_SYSTEM/assets/
    referenced_assets: set[Path] = set()
    for note in notes:
        for _, target in note.wikilinks:
            status, matches = index.resolve(target, note.path)
            if status == "ok":
                referenced_assets.add(matches[0].resolve())
            elif status == "ambiguous":
                for m in matches:
                    referenced_assets.add(m.resolve())
        for m in note.body.splitlines():
            for asset_ref in _extract_markdown_asset_refs(m):
                cand = (note.path.parent / asset_ref).resolve()
                if cand.is_file():
                    referenced_assets.add(cand)

    assets_dir = root / "99_SYSTEM" / "assets"
    orphan_assets: list[str] = []
    if assets_dir.is_dir():
        for asset_path in sorted(assets_dir.rglob("*")):
            if not asset_path.is_file() or asset_path.name == "README.md":
                continue
            if asset_path.resolve() not in referenced_assets:
                orphan_assets.append(to_posix_rel(asset_path, root))

    # 3. Long notes (> max_lines)
    long_notes: list[tuple[str, int]] = []
    for note in notes:
        if note.rel_path.startswith("99_SYSTEM/") or note.rel_path.startswith("00_INBOX/"):
            continue
        if note.path.name in ("README.md", "DASHBOARD.md", "HUB_REVISIONS.md"):
            continue
        line_count = len(note.path.read_text(encoding="utf-8").splitlines())
        if line_count > max_lines:
            long_notes.append((note.rel_path, line_count))

    long_notes.sort(key=lambda item: (-item[1], item[0]))

    return {
        "near_duplicate_tags": near_duplicate_tags,
        "orphan_assets": orphan_assets,
        "long_notes": long_notes,
        "total_tags": len(sorted_tags),
    }


def _extract_markdown_asset_refs(line: str) -> list[str]:
    """Extract relative paths from standard Markdown links/images [text](path)."""
    import re

    refs: list[str] = []
    for match in re.finditer(r"!?\[[^\]]*\]\(([^)\s]+)\)", line):
        href = match.group(1).strip()
        if not href.startswith(("http://", "https://", "mailto:", "#")):
            refs.append(href)
    return refs


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit d'hygiène du Second Cerveau.")
    parser.add_argument("--root", type=Path, default=REPO_ROOT, help="Racine du dépôt")
    parser.add_argument("--max-lines", type=int, default=LONG_NOTE_THRESHOLD, help="Seuil de lignes pour atomisation")
    args = parser.parse_args()

    res = run_audit(args.root.resolve(), max_lines=args.max_lines)
    dup_tags = res["near_duplicate_tags"]
    orphans = res["orphan_assets"]
    long_notes = res["long_notes"]

    print(f"=== Audit d'hygiène ({args.root.resolve()}) ===")
    print(f"Tags uniques analysés : {res['total_tags']}")
    print(f"Tags quasi-doublons (Levenshtein <= 2) : {len(dup_tags)}")
    for a, b, d in dup_tags:
        print(f"  - '{a}' <-> '{b}' (distance={d})")
    print(f"Assets orphelins (99_SYSTEM/assets/) : {len(orphans)}")
    for asset in orphans:
        print(f"  - {asset}")
    print(f"Notes > {args.max_lines} lignes (candidates à atomisation) : {len(long_notes)}")
    for rel, cnt in long_notes:
        print(f"  - {rel} ({cnt} lignes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
