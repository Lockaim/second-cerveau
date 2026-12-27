"""Tests for SM-2 scheduler, Anki exporter, link suggester, health audit, and PDF ingestion."""

from __future__ import annotations

import datetime as dt
from pathlib import Path

import pymupdf

import audit_health
import build_anki
import ingest_pdf
import link_suggester
import review_scheduler
from brain_utils import parse_frontmatter


def test_sm2_scheduler_updates_only_review_fields(tmp_path: Path) -> None:
    note = tmp_path / "cours.md"
    note.write_text(
        "---\n"
        'title: "Graphes"\n'
        "domain: scolaire\n"
        "category: algorithmie\n"
        "type: cours\n"
        "status: en-cours\n"
        "tags: [algo]\n"
        "updated: 2026-12-16\n"
        "---\n\n"
        "# Graphes\n\nContenu préservé.\n",
        encoding="utf-8",
    )

    d0 = dt.date(2026, 12, 16)
    last_r, stab, next_r = review_scheduler.schedule_review(note, grade=3, today=d0)
    assert last_r == "2026-12-16"
    assert stab == 1.0
    assert next_r == "2026-12-17"

    _, stab2, next_r2 = review_scheduler.schedule_review(note, grade=3, today=dt.date(2026, 12, 17))
    assert stab2 == 6.0
    assert next_r2 == "2026-12-23"

    fm, body, errs = parse_frontmatter(note.read_text(encoding="utf-8"))
    assert errs == []
    assert fm["title"] == "Graphes"
    assert "Contenu préservé." in body


def test_build_anki_differential(tmp_path: Path) -> None:
    note = tmp_path / "01_SCOLAIRE" / "02_Informatique" / "Algorithmie" / "tas.md"
    note.parent.mkdir(parents=True, exist_ok=True)
    note.write_text(
        "---\n"
        'title: "Tas binaires"\n'
        "domain: scolaire\n"
        "category: algorithmie\n"
        "type: cours\n"
        "status: revise\n"
        "tags: [algo]\n"
        "updated: 2026-12-16\n"
        "---\n\n"
        "> [!definition] Tas min\n"
        "> Arbre binaire presque complet où $A[i] \\le A[2i]$.\n\n"
        "## Révision active\n"
        "#flashcards\n"
        "Complexité insertion :: $O(\\log n)$\n",
        encoding="utf-8",
    )

    build_dir = tmp_path / "build"
    rc = build_anki.build_anki_packages(tmp_path, build_dir=build_dir)
    assert rc == 0
    assert (build_dir / "anki_algorithmie.apkg").is_file()
    assert (build_dir / ".anki_manifest.json").is_file()


def test_link_suggester_and_audit_health(tmp_path: Path) -> None:
    folder = tmp_path / "01_SCOLAIRE" / "01_Sciences_Fondamentales" / "Maths"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "algebre.md").write_text(
        "---\n"
        'title: "Réduction des endomorphismes"\n'
        "domain: scolaire\n"
        "category: maths\n"
        "type: cours\n"
        "status: revise\n"
        "tags: [algebre, diagonalisation]\n"
        "aliases: [polynôme caractéristique]\n"
        "updated: 2026-12-16\n"
        "---\n\n"
        "# Réduction\n",
        encoding="utf-8",
    )
    (folder / "analyse.md").write_text(
        "---\n"
        'title: "Analyse spectrale"\n'
        "domain: scolaire\n"
        "category: maths\n"
        "type: cours\n"
        "status: en-cours\n"
        "tags: [algebre, diagonalisations]\n"
        "updated: 2026-12-16\n"
        "---\n\n"
        "# Analyse\n\nOn utilise ici le polynôme caractéristique sans lien.\n",
        encoding="utf-8",
    )
    orphan_asset = tmp_path / "99_SYSTEM" / "assets" / "unused.pdf"
    orphan_asset.parent.mkdir(parents=True, exist_ok=True)
    orphan_asset.write_bytes(b"%PDF-1.4")

    suggestions = link_suggester.find_link_suggestions(tmp_path)
    assert len(suggestions) == 1
    assert suggestions[0][1].lower() == "polynôme caractéristique"

    audit = audit_health.run_audit(tmp_path)
    assert len(audit["near_duplicate_tags"]) == 1
    assert "99_SYSTEM/assets/unused.pdf" in audit["orphan_assets"]


def test_ingest_pdf_creates_inbox_note(tmp_path: Path) -> None:
    src_pdf = tmp_path / "Cours Graphes S3.pdf"
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text((72, 72), "Cours Graphes S3")
    doc.set_toc([[1, "Introduction", 1]])
    doc.save(str(src_pdf))
    doc.close()

    dest_pdf, note_path = ingest_pdf.ingest_pdf(
        src_pdf,
        pole="01_SCOLAIRE/02_Informatique/Algorithmie",
        root=tmp_path,
        today=dt.date(2026, 12, 16),
    )
    assert dest_pdf.is_file()
    assert not src_pdf.exists()
    assert note_path.is_file()
    text = note_path.read_text(encoding="utf-8")
    assert "![[99_SYSTEM/assets/cours_graphes_s3.pdf]]" in text
    assert "- Introduction (p. 1)" in text
