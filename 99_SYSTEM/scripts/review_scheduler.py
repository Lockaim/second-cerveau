#!/usr/bin/env python3
"""Deterministic SM-2 spaced-repetition scheduler updating note YAML frontmatter."""

from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from pathlib import Path

from brain_utils import REPO_ROOT, parse_frontmatter


def compute_sm2(prev_stability: float | None, grade: int, today: dt.date) -> tuple[str, float, str]:
    """Compute (last_reviewed, stability_days, next_review) using SM-2 for grade in 1..4."""
    if grade not in (1, 2, 3, 4):
        raise ValueError(f"Note invalide : {grade} (attendu : 1, 2, 3 ou 4)")

    current = prev_stability if (prev_stability is not None and prev_stability > 0) else 0.0
    if grade == 1:
        new_stability = 1.0
    elif grade == 2:
        new_stability = 1.0 if current <= 0 else max(1.0, round(current * 1.2, 2))
    elif grade == 3:
        if current <= 0:
            new_stability = 1.0
        elif current < 6.0:
            new_stability = 6.0
        else:
            new_stability = round(current * 2.5, 2)
    else:  # grade == 4
        if current <= 0:
            new_stability = 4.0
        else:
            new_stability = round(max(6.0, current * 3.0), 2)

    interval_days = max(1, round(new_stability))
    next_date = today + dt.timedelta(days=interval_days)
    return today.isoformat(), new_stability, next_date.isoformat()


def _upsert_frontmatter_fields(raw_text: str, updates: dict[str, str]) -> str:
    """Update or insert scalar YAML keys inside the frontmatter block without altering body."""
    lines = raw_text.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        raise ValueError("Frontmatter YAML manquant en tête de fichier.")

    end_idx: int | None = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() in ("---", "..."):
            end_idx = idx
            break
    if end_idx is None:
        raise ValueError("Délimiteur de fermeture '---' du frontmatter introuvable.")

    fm_lines = lines[1:end_idx]
    seen: set[str] = set()
    new_fm_lines: list[str] = []

    for line in fm_lines:
        matched_key: str | None = None
        for key in updates:
            if re.match(rf"^{re.escape(key)}\s*:", line):
                matched_key = key
                break
        if matched_key is not None:
            new_fm_lines.append(f"{matched_key}: {updates[matched_key]}\n")
            seen.add(matched_key)
        else:
            new_fm_lines.append(line if line.endswith("\n") else line + "\n")

    for key, val in updates.items():
        if key not in seen:
            new_fm_lines.append(f"{key}: {val}\n")

    return "".join([lines[0], *new_fm_lines, *lines[end_idx:]])


def schedule_review(file_path: Path, grade: int, today: dt.date | None = None) -> tuple[str, float, str]:
    """Update last_reviewed, stability, and next_review in file_path using SM-2."""
    if today is None:
        today = dt.date.today()
    if not file_path.is_file():
        raise FileNotFoundError(f"Note introuvable : {file_path}")

    raw = file_path.read_text(encoding="utf-8")
    fm, _, errors = parse_frontmatter(raw)
    if errors:
        raise ValueError(f"Erreurs YAML dans {file_path} : {'; '.join(errors)}")

    prev_stab: float | None = None
    if "stability" in fm:
        try:
            prev_stab = float(fm["stability"])
        except (TypeError, ValueError):
            prev_stab = None

    last_rev, new_stab, next_rev = compute_sm2(prev_stab, grade, today)
    updated = _upsert_frontmatter_fields(
        raw,
        {
            "last_reviewed": last_rev,
            "stability": f"{new_stab:g}",
            "next_review": next_rev,
        },
    )
    file_path.write_text(updated, encoding="utf-8", newline="\n")
    return last_rev, new_stab, next_rev


def main() -> int:
    parser = argparse.ArgumentParser(description="Planifie la prochaine révision d'une note via SM-2.")
    parser.add_argument("--file", required=True, type=Path, help="Chemin de la note Markdown")
    parser.add_argument("--grade", required=True, type=int, choices=[1, 2, 3, 4], help="Note de rappel (1=À revoir, 2=Difficile, 3=Bien, 4=Facile)")
    parser.add_argument("--today", type=str, default=None, help="Date de référence ISO YYYY-MM-DD (tests)")
    args = parser.parse_args()

    target = args.file if args.file.is_absolute() else (REPO_ROOT / args.file)
    ref_date = dt.date.fromisoformat(args.today) if args.today else dt.date.today()

    try:
        last_rev, new_stab, next_rev = schedule_review(target, args.grade, today=ref_date)
    except Exception as exc:
        print(f"ERREUR : {exc}", file=sys.stderr)
        return 1

    print(
        f"[SM-2] {target.name} : grade={args.grade} | "
        f"last_reviewed={last_rev} | stability={new_stab:g}j | next_review={next_rev}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
