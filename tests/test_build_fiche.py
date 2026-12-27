"""Tests for build_fiche.py differential SHA-256 manifest and orphan cleanup."""

from __future__ import annotations

import json
from pathlib import Path

import build_fiche


def test_sync_fiches_manifest_and_orphan_cleanup(tmp_path: Path, monkeypatch) -> None:
    tpl = tmp_path / "99_SYSTEM" / "templates" / "tpl_fiche.tex"
    tpl.parent.mkdir(parents=True, exist_ok=True)
    tpl.write_text("%%TITLE%% %%CATEGORY%% %%UPDATED%% %%TAGS%% %%BODY%%", encoding="utf-8")

    note = tmp_path / "01_SCOLAIRE" / "01_Sciences_Fondamentales" / "Maths" / "algebre.md"
    note.parent.mkdir(parents=True, exist_ok=True)
    note.write_text(
        "---\n"
        'title: "Algèbre"\n'
        "domain: scolaire\n"
        "category: maths\n"
        "type: fiche-latex\n"
        "status: en-cours\n"
        "tags: [maths]\n"
        "updated: 2026-12-16\n"
        "---\n\n"
        "# Algèbre\n\nContenu test.\n",
        encoding="utf-8",
    )

    build_dir = tmp_path / "build"
    orphan_pdf = build_dir / "maths" / "ancienne_fiche.pdf"
    orphan_pdf.parent.mkdir(parents=True, exist_ok=True)
    orphan_pdf.write_bytes(b"%PDF-1.4 orphan")

    compile_calls: list[Path] = []

    def fake_compile_tex(tex_path: Path, out_dir: Path, keep_aux: bool = False) -> int:
        compile_calls.append(tex_path)
        (out_dir / f"{tex_path.stem}.pdf").write_bytes(b"%PDF-1.4 fake")
        return 0

    monkeypatch.setattr(build_fiche, "compile_tex", fake_compile_tex)

    rc1 = build_fiche.sync_fiches(tmp_path, build_dir, tpl)
    assert rc1 == 0
    assert len(compile_calls) == 1
    assert not orphan_pdf.exists()

    manifest_path = build_dir / ".fiche_manifest.json"
    assert manifest_path.is_file()
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert "01_SCOLAIRE/01_Sciences_Fondamentales/Maths/algebre.md" in manifest["entries"]

    # Second run with no changes must not recompile
    rc2 = build_fiche.sync_fiches(tmp_path, build_dir, tpl)
    assert rc2 == 0
    assert len(compile_calls) == 1

    # Modifying note triggers recompilation
    note.write_text(note.read_text(encoding="utf-8") + "\nNouveau paragraphe.\n", encoding="utf-8")
    rc3 = build_fiche.sync_fiches(tmp_path, build_dir, tpl)
    assert rc3 == 0
    assert len(compile_calls) == 2
