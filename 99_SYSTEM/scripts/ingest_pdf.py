#!/usr/bin/env python3
"""Ingest a PDF document into 99_SYSTEM/assets/ and create a skeleton note in 00_INBOX/."""

from __future__ import annotations

import argparse
import datetime as dt
import re
import shutil
import sys
import unicodedata
from pathlib import Path

import pymupdf

from brain_utils import REPO_ROOT


def _slugify(text: str) -> str:
    """Convert text to ASCII lowercase snake_case slug."""
    norm = unicodedata.normalize("NFKD", text)
    ascii_only = "".join(ch for ch in norm if not unicodedata.combining(ch))
    slug = re.sub(r"[^a-z0-9]+", "_", ascii_only.lower()).strip("_")
    return slug or "document"


def _infer_domain_and_category(pole: str) -> tuple[str, str]:
    """Infer valid YAML domain and category from target pole path."""
    norm_pole = pole.replace("\\", "/").strip("/")
    if norm_pole.startswith("01_SCOLAIRE"):
        domain = "scolaire"
    elif norm_pole.startswith("02_ASSOCIATIF"):
        domain = "associatif"
    else:
        domain = "prive"
    leaf = norm_pole.split("/")[-1] if norm_pole else "inbox"
    cat = re.sub(r"^\d+_", "", leaf).lower().replace("_", "-") or "general"
    return domain, cat


def ingest_pdf(
    pdf_path: Path,
    pole: str,
    root: Path = REPO_ROOT,
    today: dt.date | None = None,
) -> tuple[Path, Path]:
    """Move PDF to 99_SYSTEM/assets/ and create an inbox skeleton note with extracted TOC."""
    if today is None:
        today = dt.date.today()
    if not pdf_path.is_file():
        raise FileNotFoundError(f"Fichier PDF introuvable : {pdf_path}")

    slug = _slugify(pdf_path.stem)
    assets_dir = root / "99_SYSTEM" / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    dest_pdf = assets_dir / f"{slug}.pdf"
    if pdf_path.resolve() != dest_pdf.resolve():
        shutil.move(str(pdf_path), str(dest_pdf))

    doc = pymupdf.open(str(dest_pdf))
    try:
        meta_title = (doc.metadata or {}).get("title") or ""
        title = meta_title.strip() or pdf_path.stem.replace("_", " ")
        page_count = doc.page_count
        toc = doc.get_toc()
    finally:
        doc.close()

    domain, category = _infer_domain_and_category(pole)
    inbox_dir = root / "00_INBOX"
    inbox_dir.mkdir(parents=True, exist_ok=True)
    note_path = inbox_dir / f"{slug}.md"

    safe_title = title.replace("\\", "\\\\").replace('"', '\\"')
    lines = [
        "---",
        f'title: "{safe_title}"',
        f"domain: {domain}",
        f"category: {category}",
        "type: cours",
        "status: inbox",
        "tags: [pdf, ingestion, a-trier]",
        f"updated: {today.isoformat()}",
        f'source: "99_SYSTEM/assets/{dest_pdf.name}"',
        "---",
        "",
        f"# {title}",
        "",
        f"> Document PDF ingéré ({page_count} page(s)) — pôle cible : `{pole}`.",
        "",
        f"![[99_SYSTEM/assets/{dest_pdf.name}]]",
        "",
        "## Plan extrait",
        "",
    ]

    if toc:
        for level, heading, page in toc:
            indent = "  " * max(0, level - 1)
            lines.append(f"{indent}- {heading.strip()} (p. {page})")
    else:
        lines.append("- *(Aucune table des matières intégrée dans ce PDF.)*")

    lines.extend(
        [
            "",
            "## Connexions",
            "",
            f"- [[{pole.replace(chr(92), '/').strip('/')}/README|{pole}]]" if pole.strip("/") else "- [[README|Index principal]]",
        ]
    )

    note_path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return dest_pdf, note_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Ingère un PDF dans 99_SYSTEM/assets/ et crée une note dans 00_INBOX/.")
    parser.add_argument("pdf_path", type=Path, help="Chemin du fichier PDF à ingérer")
    parser.add_argument("--pole", required=True, type=str, help="Dossier cible (ex: 01_SCOLAIRE/02_Informatique/Algorithmie)")
    parser.add_argument("--root", type=Path, default=REPO_ROOT, help="Racine du dépôt")
    args = parser.parse_args()

    try:
        dest_pdf, note_path = ingest_pdf(args.pdf_path, args.pole, root=args.root.resolve())
    except Exception as exc:
        print(f"ERREUR : {exc}", file=sys.stderr)
        return 1

    print(f"[INGEST] PDF déplacé : {dest_pdf}")
    print(f"[INGEST] Note squelette créée : {note_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
