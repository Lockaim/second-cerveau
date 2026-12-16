#!/usr/bin/env python3
"""Update the <!-- STATS:START --> ... <!-- STATS:END --> block in DASHBOARD.md."""

from __future__ import annotations

import argparse
import datetime as dt
import re
from collections import defaultdict
from pathlib import Path

from brain_utils import REPO_ROOT, load_vault_notes

STATS_START = "<!-- STATS:START -->"
STATS_END = "<!-- STATS:END -->"


def _render_stats_block(root: Path, today: dt.date) -> str:
    """Compute vault statistics and return the delimited STATS Markdown block."""
    notes, _ = load_vault_notes(root)
    content_notes = [
        n
        for n in notes
        if not n.rel_path.startswith("99_SYSTEM/")
        and n.path.name not in ("README.md", "DASHBOARD.md")
    ]

    inbox_count = sum(
        1
        for n in content_notes
        if n.rel_path.startswith("00_INBOX/") or n.frontmatter.get("status") == "inbox"
    )

    deadlines_count = 0
    domain_counts: dict[str, int] = defaultdict(int)
    status_counts: dict[str, int] = defaultdict(int)

    for note in content_notes:
        domain_counts[str(note.frontmatter.get("domain", "inconnu"))] += 1
        status = str(note.frontmatter.get("status", "inconnu"))
        status_counts[status] += 1
        if status != "archive":
            dl = note.frontmatter.get("deadline") or note.frontmatter.get("echeance")
            if isinstance(dl, str) and dl.strip():
                deadlines_count += 1

    lines = [
        STATS_START,
        f"> Statistiques générées automatiquement le `{today.isoformat()}` par `99_SYSTEM/scripts/build_dashboard.py`.",
        "",
        "| Indicateur | Valeur |",
        "| :--- | :--- |",
        f"| Notes de contenu actives | **{len(content_notes)}** |",
        f"| Scolaire / Associatif / Privé | {domain_counts['scolaire']} / {domain_counts['associatif']} / {domain_counts['prive']} |",
        f"| Statuts (`inbox` / `en-cours` / `revise` / `archive`) | {status_counts['inbox']} / {status_counts['en-cours']} / {status_counts['revise']} / {status_counts['archive']} |",
        f"| Captures `00_INBOX/` | **{inbox_count}** |",
        f"| Échéances actives suivies | **{deadlines_count}** |",
        STATS_END,
    ]
    return "\n".join(lines)


def generate_dashboard(root: Path, today: dt.date | None = None) -> Path:
    """Update only the STATS block (and frontmatter updated date) in DASHBOARD.md."""
    if today is None:
        today = dt.date.today()

    dashboard_path = root / "DASHBOARD.md"
    stats_block = _render_stats_block(root, today)

    if not dashboard_path.is_file():
        raise FileNotFoundError(
            f"DASHBOARD.md introuvable à la racine ({dashboard_path})."
        )

    existing = dashboard_path.read_text(encoding="utf-8")
    if STATS_START not in existing or STATS_END not in existing:
        raise ValueError(
            f"Balises {STATS_START} / {STATS_END} introuvables dans {dashboard_path}."
        )

    pattern = re.compile(
        re.escape(STATS_START) + r".*?" + re.escape(STATS_END),
        flags=re.DOTALL,
    )
    updated = pattern.sub(lambda _: stats_block, existing, count=1)
    updated = re.sub(
        r"^(updated:\s*)\d{4}-\d{2}-\d{2}\s*$",
        rf"\g<1>{today.isoformat()}",
        updated,
        count=1,
        flags=re.MULTILINE,
    )

    dashboard_path.write_text(updated, encoding="utf-8", newline="\n")
    return dashboard_path


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Met à jour le bloc STATS de DASHBOARD.md sans écraser les vues Dataview/Tasks."
    )
    parser.add_argument("--root", type=Path, default=REPO_ROOT, help="Racine du dépôt")
    args = parser.parse_args()
    out = generate_dashboard(args.root.resolve())
    print(f"Bloc STATS mis à jour dans : {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
