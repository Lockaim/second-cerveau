"""Tests for YAML validation, BM25 semantic linking, and Git clean-tree guard."""

from __future__ import annotations

import subprocess
from pathlib import Path

import brain_utils
import validate_brain


def _write_note(path: Path, frontmatter_extra: str, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    content = (
        "---\n"
        f'title: "{path.stem}"\n'
        "domain: scolaire\n"
        "category: maths\n"
        "type: cours\n"
        "status: en-cours\n"
        "tags: [maths, algebre, matrices]\n"
        "updated: 2026-12-16\n"
        f"{frontmatter_extra}"
        "---\n\n"
        f"{body}\n"
    )
    path.write_text(content, encoding="utf-8", newline="\n")


def test_validate_frontmatter_enriched_fields() -> None:
    data = {
        "title": "Test",
        "domain": "scolaire",
        "category": "maths",
        "type": "cours",
        "status": "en-cours",
        "tags": ["maths"],
        "updated": "2026-12-16",
        "prerequisites": ["algebre_lineaire"],
        "aliases": ["Test Alias"],
        "source": "Polycopié S3",
        "code_impl": "src/main.c",
        "maturity": "growing",
        "stability": "6.0",
        "last_reviewed": "2026-12-15",
        "next_review": "2026-12-21",
    }
    assert brain_utils.validate_frontmatter_schema(data) == []

    bad = dict(data, maturity="invalid", stability="-1")
    errs = brain_utils.validate_frontmatter_schema(bad)
    assert len(errs) == 2


def test_bm25_related_links_idempotent_and_locked(tmp_path: Path) -> None:
    pole = tmp_path / "01_SCOLAIRE" / "01_Sciences_Fondamentales" / "Maths"
    _write_note(pole / "README.md", "", "# Maths\n\n[[01_SCOLAIRE/01_Sciences_Fondamentales/Maths/note_a|A]]\n[[01_SCOLAIRE/01_Sciences_Fondamentales/Maths/note_b|B]]\n[[01_SCOLAIRE/01_Sciences_Fondamentales/Maths/note_c|C]]")
    _write_note(pole / "note_a.md", "", "# Note A\n\n## Diagonalisation et valeurs propres\n")
    _write_note(pole / "note_b.md", "", "# Note B\n\n## Diagonalisation et vecteurs propres\n")
    _write_note(
        pole / "note_c.md",
        "",
        "# Note C\n\n## Polynôme caractéristique\n\n<!-- RELATED:LOCKED -->\n",
    )

    changed_first = validate_brain._update_related_links(tmp_path)
    assert changed_first == 2
    assert "<!-- RELATED:START -->" in (pole / "note_a.md").read_text(encoding="utf-8")
    assert "<!-- RELATED:START -->" not in (pole / "note_c.md").read_text(encoding="utf-8")

    # Strict idempotency on second run
    changed_second = validate_brain._update_related_links(tmp_path)
    assert changed_second == 0


def test_fix_git_clean_tree_guard(tmp_path: Path) -> None:
    subprocess.run(["git", "init"], cwd=str(tmp_path), check=True, capture_output=True)
    subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=str(tmp_path), check=True, capture_output=True)
    subprocess.run(["git", "config", "user.name", "Test"], cwd=str(tmp_path), check=True, capture_output=True)

    note = tmp_path / "01_SCOLAIRE" / "note.md"
    _write_note(note, "", "# Note\n\n[[01_SCOLAIRE/README|Index]]\n")
    readme = tmp_path / "01_SCOLAIRE" / "README.md"
    _write_note(readme, "", "# Index\n\n[[01_SCOLAIRE/note|note]]\n")

    subprocess.run(["git", "add", "."], cwd=str(tmp_path), check=True, capture_output=True)
    subprocess.run(["git", "commit", "-m", "init"], cwd=str(tmp_path), check=True, capture_output=True)

    # Dirty tracked file blocks --fix without --force
    note.write_text(note.read_text(encoding="utf-8") + "\nModification locale\n", encoding="utf-8")
    rc_blocked = validate_brain.validate_vault(tmp_path, fix=True, force=False, quiet=True)
    assert rc_blocked == 1

    # --force overrides the clean-tree guard
    rc_forced = validate_brain.validate_vault(tmp_path, fix=True, force=True, quiet=True)
    assert rc_forced == 0
