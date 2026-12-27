#!/usr/bin/env python3
"""Differential Anki (.apkg) exporter for #flashcards, [!definition], and [!theorem] callouts."""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import sys
from pathlib import Path

import genanki

from brain_utils import REPO_ROOT, NoteInfo, load_vault_notes

FLASHCARD_LINE_RE = re.compile(r"^\s*(.+?)\s*::\s*(.+?)\s*$")
CALLOUT_HEADER_RE = re.compile(
    r"^\[!(definition|définition|theorem|theoreme|théorème)\][+-]?\s*(.*)$",
    flags=re.IGNORECASE,
)

MODEL_CSS = """
.card {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  font-size: 16px;
  line-height: 1.5;
  color: #1e293b;
  background-color: #ffffff;
  padding: 16px;
}
.source {
  margin-top: 12px;
  font-size: 12px;
  color: #64748b;
}
"""


def _stable_id(seed: str) -> int:
    """Return a deterministic 31-bit positive integer ID from a string seed."""
    digest = hashlib.sha256(seed.encode("utf-8")).digest()
    return (int.from_bytes(digest[:4], "big") & 0x7FFFFFFF) or 1


def _convert_math_for_anki(text: str) -> str:
    """Convert $...$ / $$...$$ to Anki MathJax \\(...\\) / \\[...\\] while preserving existing delimiters."""
    placeholders: list[tuple[str, str]] = []

    def stash(val: str) -> str:
        key = f"@@MATH{len(placeholders)}@@"
        placeholders.append((key, val))
        return key

    text = re.sub(r"\\\[(.*?)\\\]", lambda m: stash(f"\\[{m.group(1)}\\]"), text, flags=re.DOTALL)
    text = re.sub(r"\\\((.*?)\\\)", lambda m: stash(f"\\({m.group(1)}\\)"), text, flags=re.DOTALL)
    text = re.sub(r"\$\$(.*?)\$\$", lambda m: stash(f"\\[{m.group(1).strip()}\\]"), text, flags=re.DOTALL)
    text = re.sub(
        r"(?<!\\)\$([^$\n]+?)(?<!\\)\$",
        lambda m: stash(f"\\({m.group(1).strip()}\\)"),
        text,
    )

    escaped = html.escape(text).replace("\n", "<br>")
    for key, val in placeholders:
        escaped = escaped.replace(key, html.escape(val))
    return escaped


def extract_cards_from_note(note: NoteInfo) -> list[tuple[str, str, str]]:
    """Extract (front, back, card_type) tuples from #flashcards and theorem/definition callouts."""
    cards: list[tuple[str, str, str]] = []
    lines = note.body.splitlines()
    n = len(lines)
    i = 0
    in_flashcards = False

    while i < n:
        stripped = lines[i].strip()

        if re.match(r"^#flashcards(?:/\S+)?\s*$", stripped, flags=re.IGNORECASE):
            in_flashcards = True
            i += 1
            continue

        if in_flashcards:
            if stripped.startswith("#") or stripped.startswith("<!--"):
                in_flashcards = False
            else:
                m = FLASHCARD_LINE_RE.match(lines[i])
                if m:
                    q, a = m.group(1).strip(), m.group(2).strip()
                    if q and a and not (q == "Question" and a == "Réponse"):
                        cards.append((q, a, "flashcard"))
                i += 1
                continue

        if stripped.startswith(">"):
            quote_lines: list[str] = []
            while i < n and lines[i].strip().startswith(">"):
                quote_lines.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            if quote_lines:
                header_match = CALLOUT_HEADER_RE.match(quote_lines[0].strip())
                if header_match:
                    kind = header_match.group(1).lower()
                    c_title = header_match.group(2).strip() or kind.capitalize()
                    body_text = "\n".join(ql.strip() for ql in quote_lines[1:] if ql.strip())
                    if body_text:
                        note_title = str(note.frontmatter.get("title", note.path.stem))
                        front = f"[{kind.capitalize()}] {c_title} ({note_title})"
                        cards.append((front, body_text, kind))
            continue

        i += 1

    return cards


def build_anki_packages(root: Path, build_dir: Path | None = None) -> int:
    """Build per-category .apkg decks differentially using build/.anki_manifest.json."""
    if build_dir is None:
        build_dir = root / "build"
    build_dir.mkdir(parents=True, exist_ok=True)

    notes, _ = load_vault_notes(root)
    by_category: dict[str, list[tuple[NoteInfo, list[tuple[str, str, str]]]]] = {}

    for note in notes:
        if note.rel_path.startswith("00_INBOX/") or note.rel_path.startswith("99_SYSTEM/"):
            continue
        if note.path.name in ("README.md", "DASHBOARD.md", "HUB_REVISIONS.md"):
            continue
        if note.yaml_errors:
            continue
        cards = extract_cards_from_note(note)
        if not cards:
            continue
        category = str(note.frontmatter.get("category", "general")).strip().lower() or "general"
        slug_cat = re.sub(r"[^a-z0-9_-]+", "_", category).strip("_") or "general"
        by_category.setdefault(slug_cat, []).append((note, cards))

    manifest_path = build_dir / ".anki_manifest.json"
    old_entries: dict[str, dict[str, str]] = {}
    if manifest_path.is_file():
        try:
            loaded = json.loads(manifest_path.read_text(encoding="utf-8"))
            if isinstance(loaded.get("entries"), dict):
                old_entries = loaded["entries"]
        except (OSError, json.JSONDecodeError):
            old_entries = {}

    model = genanki.Model(
        _stable_id("second-cerveau-anki-model-v1"),
        "Second Cerveau Card",
        fields=[{"name": "Front"}, {"name": "Back"}, {"name": "Source"}],
        templates=[
            {
                "name": "Card 1",
                "qfmt": "{{Front}}<div class='source'>{{Source}}</div>",
                "afmt": "{{FrontSide}}<hr id='answer'>{{Back}}",
            }
        ],
        css=MODEL_CSS,
    )

    new_entries: dict[str, dict[str, str]] = {}
    expected_apkgs: set[Path] = set()
    generated = 0
    up_to_date = 0

    for slug_cat, items in sorted(by_category.items()):
        apkg_path = build_dir / f"anki_{slug_cat}.apkg"
        expected_apkgs.add(apkg_path.resolve())

        payload_items = [
            (note.rel_path, cards) for note, cards in sorted(items, key=lambda x: x[0].rel_path)
        ]
        digest = hashlib.sha256(
            json.dumps(payload_items, ensure_ascii=False, sort_keys=True).encode("utf-8")
        ).hexdigest()

        prev = old_entries.get(slug_cat)
        needs_build = (
            not isinstance(prev, dict)
            or prev.get("hash") != digest
            or not apkg_path.is_file()
        )

        if needs_build:
            deck = genanki.Deck(
                _stable_id(f"second-cerveau-deck-{slug_cat}"),
                f"Second Cerveau::{slug_cat}",
            )
            for note, cards in sorted(items, key=lambda x: x[0].rel_path):
                for front, back, _ in cards:
                    guid = genanki.guid_for(note.rel_path, front)
                    anki_note = genanki.Note(
                        model=model,
                        fields=[
                            _convert_math_for_anki(front),
                            _convert_math_for_anki(back),
                            html.escape(note.rel_path),
                        ],
                        guid=guid,
                    )
                    deck.add_note(anki_note)
            genanki.Package(deck).write_to_file(str(apkg_path))
            generated += 1
        else:
            up_to_date += 1

        new_entries[slug_cat] = {
            "hash": digest,
            "apkg": f"build/{apkg_path.name}",
            "cards": str(sum(len(c) for _, c in items)),
        }

    orphans_removed = 0
    for old_apkg in build_dir.glob("anki_*.apkg"):
        if old_apkg.resolve() not in expected_apkgs:
            old_apkg.unlink()
            orphans_removed += 1

    manifest_path.write_text(
        json.dumps({"version": 1, "entries": new_entries}, indent=2, sort_keys=True, ensure_ascii=False)
        + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(
        f"[ANKI] Paquets : {generated} généré(s), {up_to_date} à jour, "
        f"{orphans_removed} orphelin(s) supprimé(s)."
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Exporte les flashcards et callouts en paquets Anki (.apkg).")
    parser.add_argument("--root", type=Path, default=REPO_ROOT, help="Racine du dépôt")
    parser.add_argument("--build-dir", type=Path, default=None, help="Dossier de sortie build/")
    args = parser.parse_args()
    root = args.root.resolve()
    build_dir = args.build_dir.resolve() if args.build_dir else (root / "build")
    return build_anki_packages(root, build_dir=build_dir)


if __name__ == "__main__":
    raise SystemExit(main())
