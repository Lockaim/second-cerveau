#!/usr/bin/env python3
"""Update STATS in DASHBOARD.md and the Mermaid prerequisites graph in HUB_REVISIONS.md."""

from __future__ import annotations

import argparse
import datetime as dt
import re
from collections import defaultdict
from pathlib import Path

from audit_health import run_audit
from brain_utils import REPO_ROOT, load_vault_notes, to_posix_rel
from link_suggester import find_link_suggestions
from validate_brain import compute_note_maturity

STATS_START = "<!-- STATS:START -->"
STATS_END = "<!-- STATS:END -->"
PREREQ_START = "<!-- PREREQ-GRAPH:START -->"
PREREQ_END = "<!-- PREREQ-GRAPH:END -->"


def _render_stats_block(root: Path, today: dt.date) -> str:
    """Compute vault statistics, maturity, SM-2 due count, and health audit summary."""
    notes, index = load_vault_notes(root)
    content_notes = [
        n
        for n in notes
        if not n.rel_path.startswith("99_SYSTEM/")
        and n.path.name not in ("README.md", "DASHBOARD.md", "HUB_REVISIONS.md")
    ]

    incoming: dict[str, int] = defaultdict(int)
    for note in notes:
        for _, target in note.wikilinks:
            status, matches = index.resolve(target, note.path)
            if status == "ok":
                resolved_rel = to_posix_rel(matches[0], root)
                if resolved_rel != note.rel_path and note.rel_path != "DASHBOARD.md":
                    incoming[resolved_rel] += 1

    inbox_count = sum(
        1
        for n in content_notes
        if n.rel_path.startswith("00_INBOX/") or n.frontmatter.get("status") == "inbox"
    )

    deadlines_count = 0
    due_reviews = 0
    domain_counts: dict[str, int] = defaultdict(int)
    status_counts: dict[str, int] = defaultdict(int)
    maturity_counts: dict[str, int] = defaultdict(int)
    today_iso = today.isoformat()

    for note in content_notes:
        domain_counts[str(note.frontmatter.get("domain", "inconnu"))] += 1
        status = str(note.frontmatter.get("status", "inconnu"))
        status_counts[status] += 1
        if status != "archive":
            dl = note.frontmatter.get("deadline") or note.frontmatter.get("echeance")
            if isinstance(dl, str) and dl.strip():
                deadlines_count += 1
        next_rev = note.frontmatter.get("next_review")
        if isinstance(next_rev, str) and next_rev.strip() and next_rev.strip() <= today_iso:
            due_reviews += 1
        maturity_counts[compute_note_maturity(note, incoming.get(note.rel_path, 0))] += 1

    audit = run_audit(root)
    suggested_count = len(find_link_suggestions(root))

    nutrition_row: list[str] = []
    if (root / "03_VIE_PRIVEE" / "Sport_Nutrition" / "profil_nutrition.md").is_file():
        from nutrition_utils import RECIPES_DIR_REL, compute_needs, load_nutrition_profile

        cfg = load_nutrition_profile(root)
        needs = compute_needs(cfg["profile"])
        rec_dir = root / RECIPES_DIR_REL
        rec_count = sum(1 for p in rec_dir.glob("*.md") if p.name != "README.md") if rec_dir.is_dir() else 0
        if needs:
            nutrition_row.append(
                f"| Nutrition (cible / recettes) | **{round(needs['target'])} kcal** ({round(needs['p'])} g P) · {rec_count} recettes |"
            )

    lines = [
        STATS_START,
        f"> Statistiques générées automatiquement le `{today_iso}` par `99_SYSTEM/scripts/build_dashboard.py`.",
        "",
        "| Indicateur | Valeur |",
        "| :--- | :--- |",
        f"| Notes de contenu actives | **{len(content_notes)}** |",
        f"| Scolaire / Associatif / Privé | {domain_counts['scolaire']} / {domain_counts['associatif']} / {domain_counts['prive']} |",
        f"| Statuts (`inbox` / `en-cours` / `revise` / `archive`) | {status_counts['inbox']} / {status_counts['en-cours']} / {status_counts['revise']} / {status_counts['archive']} |",
        f"| Maturité (`draft` / `growing` / `evergreen`) | {maturity_counts['draft']} / {maturity_counts['growing']} / {maturity_counts['evergreen']} |",
        f"| Fiches dues aujourd'hui (SM-2) | **{due_reviews}** |",
        f"| Captures `00_INBOX/` | **{inbox_count}** |",
        f"| Échéances actives suivies | **{deadlines_count}** |",
        f"| Liens suggérés en attente | **{suggested_count}** |",
        f"| Audit hygiène (tags proches / assets orphelins / notes > 300L) | {len(audit['near_duplicate_tags'])} / {len(audit['orphan_assets'])} / {len(audit['long_notes'])} |",
        *nutrition_row,
        STATS_END,
    ]
    return "\n".join(lines)


def _update_prereq_graph(root: Path) -> bool:
    """Update the Mermaid prerequisites graph in 01_SCOLAIRE/HUB_REVISIONS.md if present."""
    hub_path = root / "01_SCOLAIRE" / "HUB_REVISIONS.md"
    if not hub_path.is_file():
        return False
    existing = hub_path.read_text(encoding="utf-8")
    if PREREQ_START not in existing or PREREQ_END not in existing:
        return False

    notes, index = load_vault_notes(root)
    edges: list[tuple[str, str, str, str]] = []
    for note in notes:
        if not note.rel_path.startswith("01_SCOLAIRE/"):
            continue
        prereqs = note.frontmatter.get("prerequisites", [])
        if not isinstance(prereqs, list):
            continue
        dst_id = re.sub(r"[^a-zA-Z0-9_]", "_", note.path.stem)
        dst_label = str(note.frontmatter.get("title", note.path.stem)).replace('"', "'")
        for p_item in prereqs:
            clean = str(p_item).strip().strip("[]")
            if not clean:
                continue
            status, matches = index.resolve(clean, note.path)
            if status == "ok":
                src_path = matches[0]
                src_id = re.sub(r"[^a-zA-Z0-9_]", "_", src_path.stem)
                src_label = src_path.stem.replace('"', "'")
                edges.append((src_id, src_label, dst_id, dst_label))

    mermaid_lines = [PREREQ_START, "```mermaid", "flowchart LR"]
    if edges:
        seen_nodes: set[str] = set()
        for src_id, src_label, dst_id, dst_label in sorted(set(edges)):
            if src_id not in seen_nodes:
                mermaid_lines.append(f'  {src_id}["{src_label}"]')
                seen_nodes.add(src_id)
            if dst_id not in seen_nodes:
                mermaid_lines.append(f'  {dst_id}["{dst_label}"]')
                seen_nodes.add(dst_id)
            mermaid_lines.append(f"  {src_id} --> {dst_id}")
    else:
        mermaid_lines.append('  info["Aucun prérequis YAML déclaré pour le moment"]')
    mermaid_lines.extend(["```", PREREQ_END])

    block = "\n".join(mermaid_lines)
    pattern = re.compile(re.escape(PREREQ_START) + r".*?" + re.escape(PREREQ_END), flags=re.DOTALL)
    updated = pattern.sub(lambda _: block, existing, count=1)
    if updated != existing:
        hub_path.write_text(updated, encoding="utf-8", newline="\n")
        return True
    return False


def generate_dashboard(root: Path, today: dt.date | None = None) -> Path:
    """Update STATS in DASHBOARD.md and the prerequisites graph in HUB_REVISIONS.md."""
    if today is None:
        today = dt.date.today()

    dashboard_path = root / "DASHBOARD.md"
    stats_block = _render_stats_block(root, today)

    if not dashboard_path.is_file():
        raise FileNotFoundError(f"DASHBOARD.md introuvable à la racine ({dashboard_path}).")

    existing = dashboard_path.read_text(encoding="utf-8")
    if STATS_START not in existing or STATS_END not in existing:
        raise ValueError(f"Balises {STATS_START} / {STATS_END} introuvables dans {dashboard_path}.")

    pattern = re.compile(re.escape(STATS_START) + r".*?" + re.escape(STATS_END), flags=re.DOTALL)
    updated = pattern.sub(lambda _: stats_block, existing, count=1)
    updated = re.sub(
        r"^(updated:\s*)\d{4}-\d{2}-\d{2}\s*$",
        rf"\g<1>{today.isoformat()}",
        updated,
        count=1,
        flags=re.MULTILINE,
    )

    dashboard_path.write_text(updated, encoding="utf-8", newline="\n")
    _update_prereq_graph(root)
    return dashboard_path


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Met à jour le bloc STATS de DASHBOARD.md et le graphe des prérequis de HUB_REVISIONS.md."
    )
    parser.add_argument("--root", type=Path, default=REPO_ROOT, help="Racine du dépôt")
    args = parser.parse_args()
    out = generate_dashboard(args.root.resolve())
    print(f"Bloc STATS mis à jour dans : {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
