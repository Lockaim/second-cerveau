#!/usr/bin/env python3
"""Passive alias and title detector generating actionable link suggestions in 00_INBOX/."""

from __future__ import annotations

import argparse
import datetime as dt
import re
from pathlib import Path

from brain_utils import REPO_ROOT, NoteInfo, load_vault_notes

MANAGED_POLES = ("01_SCOLAIRE", "02_ASSOCIATIF", "03_VIE_PRIVEE")
SPECIAL_EXCLUDED = {"README.md", "DASHBOARD.md", "HUB_REVISIONS.md"}


def _mask_non_prose(body: str) -> str:
    """Replace fenced code blocks, inline code, LaTeX math, wikilinks, comments, and headings."""
    lines_out: list[str] = []
    fence_char: str | None = None
    fence_len = 0
    in_display_math = False

    for line in body.splitlines():
        stripped = line.lstrip()
        fence_match = re.match(r"^(`{3,}|~{3,})", stripped)
        if fence_match:
            marker = fence_match.group(1)
            if fence_char is None:
                fence_char = marker[0]
                fence_len = len(marker)
            elif marker[0] == fence_char and len(marker) >= fence_len:
                fence_char = None
                fence_len = 0
            continue
        if fence_char is not None:
            continue

        if stripped.startswith("$$"):
            if not (stripped.endswith("$$") and len(stripped) > 2):
                in_display_math = not in_display_math
            continue
        if in_display_math:
            continue
        if stripped.startswith("#"):
            continue

        cleaned = re.sub(r"<!--.*?-->", " ", line)
        cleaned = re.sub(r"`[^`\n]+`", " ", cleaned)
        cleaned = re.sub(r"\$\$.*?\$\$", " ", cleaned)
        cleaned = re.sub(r"(?<!\\)\$[^$\n]+?(?<!\\)\$", " ", cleaned)
        cleaned = re.sub(r"!?\[\[[^\[\]\n]+\]\]", " ", cleaned)
        lines_out.append(cleaned)

    return "\n".join(lines_out)


def find_link_suggestions(root: Path) -> list[tuple[str, str, str, str]]:
    """Return list of (source_rel, term_matched, target_rel_no_ext, target_title)."""
    notes, _ = load_vault_notes(root)
    targets: list[NoteInfo] = [
        n
        for n in notes
        if any(n.rel_path.startswith(f"{p}/") for p in MANAGED_POLES)
        and n.path.name not in SPECIAL_EXCLUDED
        and "kanban-plugin" not in n.frontmatter
        and not n.yaml_errors
    ]

    # Build (pattern, compiled_regex, target_rel_no_ext, target_title)
    term_entries: list[tuple[str, re.Pattern[str], str, str]] = []
    for t_note in targets:
        title = str(t_note.frontmatter.get("title", "")).strip()
        target_no_ext = t_note.rel_path[:-3]
        candidates: list[str] = []
        if len(title) >= 4:
            candidates.append(title)
        aliases = t_note.frontmatter.get("aliases", [])
        if isinstance(aliases, list):
            for alias in aliases:
                alias_str = str(alias).strip()
                if len(alias_str) >= 3:
                    candidates.append(alias_str)

        for term in candidates:
            pat = re.compile(rf"(?<!\w){re.escape(term)}(?!\w)", flags=re.IGNORECASE)
            term_entries.append((term, pat, target_no_ext, title or t_note.path.stem))

    term_entries.sort(key=lambda item: -len(item[0]))
    suggestions: list[tuple[str, str, str, str]] = []

    for src_note in targets:
        existing_targets = {
            t.split("#", 1)[0].strip() for _, t in src_note.wikilinks
        }
        prose = _mask_non_prose(src_note.body)
        seen_for_src: set[str] = set()

        for term, pat, target_no_ext, target_title in term_entries:
            if target_no_ext == src_note.rel_path[:-3]:
                continue
            if target_no_ext in existing_targets or Path(target_no_ext).name in existing_targets:
                continue
            if target_no_ext in seen_for_src:
                continue
            if pat.search(prose):
                seen_for_src.add(target_no_ext)
                suggestions.append((src_note.rel_path, term, target_no_ext, target_title))

    suggestions.sort(key=lambda x: (x[0], x[2]))
    return suggestions


def write_suggestions_report(root: Path, today: dt.date | None = None) -> tuple[Path, int]:
    """Write actionable suggestions to 00_INBOX/liens_suggeres.md and return (path, count)."""
    if today is None:
        today = dt.date.today()
    suggestions = find_link_suggestions(root)
    out_path = root / "00_INBOX" / "liens_suggeres.md"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    lines = [
        "---",
        'title: "Suggestions de liens internes"',
        "domain: prive",
        "category: systeme",
        "type: suivi",
        "status: inbox",
        "tags: [systeme, maillage, suggestions]",
        f"updated: {today.isoformat()}",
        "---",
        "",
        "# Suggestions de liens internes",
        "",
        f"> Généré automatiquement le `{today.isoformat()}` par `99_SYSTEM/scripts/link_suggester.py`.",
        "",
    ]

    if not suggestions:
        lines.append("*(Aucune suggestion de lien détectée pour le moment.)*")
    else:
        lines.append(f"**{len(suggestions)}** mention(s) potentielle(s) détectée(s) :")
        lines.append("")
        lines.append("| Note source | Terme détecté | Lien suggéré |")
        lines.append("| :--- | :--- | :--- |")
        for src_rel, term, target_no_ext, target_title in suggestions:
            safe_term = term.replace("|", "\\|")
            safe_title = target_title.replace("|", "-")
            lines.append(f"| `{src_rel}` | {safe_term} | `[[{target_no_ext}\\|{safe_title}]]` |")

    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return out_path, len(suggestions)


def main() -> int:
    parser = argparse.ArgumentParser(description="Détecte des mentions de concepts sans lien [[...]].")
    parser.add_argument("--root", type=Path, default=REPO_ROOT, help="Racine du dépôt")
    args = parser.parse_args()
    out_path, count = write_suggestions_report(args.root.resolve())
    print(f"[SUGGEST] {count} suggestion(s) écrite(s) dans {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
