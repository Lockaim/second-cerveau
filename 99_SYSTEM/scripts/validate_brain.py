#!/usr/bin/env python3
"""Validate YAML frontmatter, internal [[...]] links, and orphan notes across the vault."""

from __future__ import annotations

import argparse
import math
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

from brain_utils import (
    IGNORED_DIRS,
    REPO_ROOT,
    NoteInfo,
    load_vault_notes,
    parse_frontmatter,
    to_posix_rel,
)
from nutrition_utils import validate_nutrition_notes

AUTO_INDEX_START = "<!-- AUTO-INDEX:START -->"
AUTO_INDEX_END = "<!-- AUTO-INDEX:END -->"
RELATED_START = "<!-- RELATED:START -->"
RELATED_END = "<!-- RELATED:END -->"
RELATED_LOCKED_MARKER = "<!-- RELATED:LOCKED -->"
MANAGED_POLES = ("01_SCOLAIRE", "02_ASSOCIATIF", "03_VIE_PRIVEE")
SPECIAL_EXCLUDED_NAMES = {"README.md", "DASHBOARD.md", "HUB_REVISIONS.md"}
WIKILINK_SPAN_RE = re.compile(r"(!?\[\[)([^\[\]\n]+)(\]\])")
RELATED_BLOCK_RE = re.compile(
    re.escape(RELATED_START) + r".*?" + re.escape(RELATED_END),
    flags=re.DOTALL,
)
FR_STOPWORDS = {
    "a", "ai", "au", "aux", "avec", "ce", "ces", "cet", "cette", "comme", "dans",
    "de", "des", "du", "elle", "elles", "en", "entre", "est", "et", "etre", "il",
    "ils", "je", "la", "le", "les", "leur", "leurs", "lui", "ma", "mais", "me",
    "meme", "mes", "mon", "ne", "nos", "notre", "nous", "on", "ou", "par", "pas",
    "pour", "qu", "que", "quel", "quelle", "quelles", "quels", "qui", "sa", "sans",
    "se", "ses", "si", "son", "sont", "sur", "ta", "te", "tes", "toi", "ton",
    "tout", "tous", "toute", "toutes", "tu", "un", "une", "vos", "votre", "vous",
    "y", "notes", "note", "connexes", "connexions", "revision", "revisions",
    "active", "cours", "fiche", "tp", "projet", "introduction", "resume", "bilan",
}
EN_STOPWORDS = {
    "about", "after", "all", "also", "an", "and", "any", "are", "as", "at", "be",
    "been", "but", "by", "can", "for", "from", "had", "has", "have", "in", "into",
    "is", "it", "its", "more", "no", "not", "of", "on", "or", "other", "out",
    "over", "such", "than", "that", "the", "their", "them", "then", "there",
    "these", "they", "this", "to", "up", "use", "was", "we", "were", "what",
    "when", "which", "who", "will", "with", "you", "your",
}
STOPWORDS = FR_STOPWORDS | EN_STOPWORDS
RELATED_MIN_SCORE = 0.8
RELATED_TOP_K = 3
MATURITY_CALLOUT_RE = re.compile(
    r"\[!(?:theorem|theoreme|definition|algo|piege|argument|important|warning)\]",
    flags=re.IGNORECASE,
)


def to_snake_case_stem(stem: str) -> str:
    """Convert a filename stem into ASCII lowercase snake_case without spaces or accents."""
    norm = unicodedata.normalize("NFKD", stem)
    ascii_only = "".join(ch for ch in norm if not unicodedata.combining(ch))
    slug = re.sub(r"[^a-z0-9]+", "_", ascii_only.lower()).strip("_")
    return slug or "note"


def _rewrite_wikilinks_for_renames(
    root: Path,
    renames: list[tuple[str, str, str, str]],
    stem_counts: dict[str, int],
) -> int:
    """Update [[...]] wikilinks across vault Markdown files after note renames."""
    if not renames:
        return 0

    rel_map = {old_rel[:-3]: new_rel[:-3] for old_rel, new_rel, _, _ in renames}
    stem_map = {
        old_stem: new_stem
        for _, _, old_stem, new_stem in renames
        if stem_counts.get(old_stem, 0) == 1
    }

    updated_files = 0
    for md_path in root.rglob("*.md"):
        rel_parts = md_path.relative_to(root).parts
        if any(part in IGNORED_DIRS for part in rel_parts[:-1]):
            continue
        rel_str = to_posix_rel(md_path, root)
        if rel_str.startswith("00_INBOX/") and md_path.name != "README.md":
            continue

        original = md_path.read_text(encoding="utf-8")
        lines = original.splitlines(keepends=True)
        fence_char: str | None = None
        fence_len = 0
        changed = False
        new_lines: list[str] = []

        for line in lines:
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
                new_lines.append(line)
                continue

            if fence_char is not None:
                new_lines.append(line)
                continue

            def _replace(match: re.Match[str]) -> str:
                nonlocal changed
                prefix, inner, suffix = match.group(1), match.group(2), match.group(3)
                escaped_pipe = "\\|" in inner
                norm_inner = inner.replace("\\|", "|")
                if "|" in norm_inner:
                    target_part, alias_part = norm_inner.split("|", 1)
                    sep = "\\|" if escaped_pipe else "|"
                    alias_suffix = f"{sep}{alias_part}"
                else:
                    target_part = norm_inner
                    alias_suffix = ""

                if "#" in target_part:
                    path_part, heading_part = target_part.split("#", 1)
                    heading_suffix = f"#{heading_part}"
                else:
                    path_part = target_part
                    heading_suffix = ""

                clean_target = path_part.strip().replace("\\", "/")
                leading_slash = clean_target.startswith("/")
                lookup = clean_target[1:] if leading_slash else clean_target
                if lookup.endswith(".md"):
                    lookup = lookup[:-3]

                new_target: str | None = None
                if lookup in rel_map:
                    new_target = ("/" if leading_slash else "") + rel_map[lookup]
                elif "/" not in lookup and lookup in stem_map:
                    new_target = stem_map[lookup]

                if new_target is None:
                    return match.group(0)

                changed = True
                return f"{prefix}{new_target}{heading_suffix}{alias_suffix}{suffix}"

            new_lines.append(WIKILINK_SPAN_RE.sub(_replace, line))

        if changed:
            md_path.write_text("".join(new_lines), encoding="utf-8")
            updated_files += 1

    return updated_files


def _rename_non_conforming_notes(root: Path) -> tuple[list[tuple[str, str]], list[str]]:
    """Rename non-snake_case notes under managed poles and update internal links."""
    stem_counts: dict[str, int] = {}
    candidates: list[Path] = []

    for md_path in sorted(root.rglob("*.md")):
        rel_parts = md_path.relative_to(root).parts
        if any(part in IGNORED_DIRS for part in rel_parts[:-1]):
            continue
        stem_counts[md_path.stem] = stem_counts.get(md_path.stem, 0) + 1
        rel_str = to_posix_rel(md_path, root)
        if not any(rel_str.startswith(f"{pole}/") for pole in MANAGED_POLES):
            continue
        if md_path.name in SPECIAL_EXCLUDED_NAMES:
            continue
        candidates.append(md_path)

    renames: list[tuple[str, str, str, str]] = []
    warnings: list[str] = []

    for md_path in candidates:
        slug = to_snake_case_stem(md_path.stem)
        if md_path.stem == slug:
            continue
        target_path = md_path.with_name(f"{slug}.md")
        old_rel = to_posix_rel(md_path, root)
        new_rel = to_posix_rel(target_path, root)
        if target_path.exists():
            warnings.append(
                f"[WARN] Renommage ignoré pour {old_rel} -> {new_rel} (cible déjà existante)"
            )
            continue
        md_path.rename(target_path)
        renames.append((old_rel, new_rel, md_path.stem, slug))

    if renames:
        _rewrite_wikilinks_for_renames(root, renames, stem_counts)

    return [(o, n) for o, n, _, _ in renames], warnings


def _build_auto_index_block(folder: Path, root: Path) -> str:
    """Build the Markdown link list for a folder's AUTO-INDEX block."""
    entries: list[str] = []

    subdirs = sorted(
        (d for d in folder.iterdir() if d.is_dir() and d.name not in IGNORED_DIRS and (d / "README.md").is_file()),
        key=lambda d: d.name.lower(),
    )
    for subdir in subdirs:
        sub_readme = subdir / "README.md"
        rel_no_ext = to_posix_rel(sub_readme, root)[:-3]
        entries.append(f"- [[{rel_no_ext}|{subdir.name}]]")

    notes = sorted(
        (f for f in folder.iterdir() if f.is_file() and f.suffix.lower() == ".md" and f.name != "README.md"),
        key=lambda f: f.name.lower(),
    )
    for note_path in notes:
        raw = note_path.read_text(encoding="utf-8")
        fm, _, _ = parse_frontmatter(raw)
        title = str(fm.get("title", note_path.stem)).replace("|", "-")
        rel_no_ext = to_posix_rel(note_path, root)[:-3]
        entries.append(f"- [[{rel_no_ext}|{title}]]")

    if not entries:
        entries.append("*(Aucune note dans ce dossier pour le moment.)*")

    return f"{AUTO_INDEX_START}\n" + "\n".join(entries) + f"\n{AUTO_INDEX_END}"


def _update_auto_indexes(root: Path) -> int:
    """Update AUTO-INDEX blocks in all pole/subfolder README.md files."""
    updated_count = 0
    pattern = re.compile(
        re.escape(AUTO_INDEX_START) + r".*?" + re.escape(AUTO_INDEX_END),
        flags=re.DOTALL,
    )

    for pole in MANAGED_POLES:
        pole_dir = root / pole
        if not pole_dir.is_dir():
            continue
        for readme_path in sorted(pole_dir.rglob("README.md")):
            rel_parts = readme_path.relative_to(root).parts
            if any(part in IGNORED_DIRS for part in rel_parts[:-1]):
                continue
            original = readme_path.read_text(encoding="utf-8")
            block = _build_auto_index_block(readme_path.parent, root)

            if AUTO_INDEX_START in original and AUTO_INDEX_END in original:
                updated = pattern.sub(lambda _: block, original, count=1)
            else:
                insertion = f"\n{block}\n"
                anchor = re.search(r"^##\s+(?:Vue dynamique|Connexions)\b", original, flags=re.MULTILINE)
                if anchor:
                    idx = anchor.start()
                    updated = original[:idx].rstrip() + "\n\n" + block + "\n\n" + original[idx:]
                else:
                    updated = original.rstrip() + "\n" + insertion

            if updated != original:
                readme_path.write_text(updated, encoding="utf-8", newline="\n")
                updated_count += 1

    return updated_count


def _tokenize_keywords(text: str) -> list[str]:
    """Normalize text to ASCII lowercase tokens without accents or FR/EN stopwords."""
    norm = unicodedata.normalize("NFKD", text)
    ascii_only = "".join(ch for ch in norm if not unicodedata.combining(ch)).lower()
    raw_tokens = re.findall(r"[a-z0-9]+", ascii_only)
    return [tok for tok in raw_tokens if len(tok) >= 2 and tok not in STOPWORDS]


def _extract_h1_h2_headings(body: str) -> list[str]:
    """Extract H1 and H2 heading text outside fenced code blocks and RELATED blocks."""
    cleaned = RELATED_BLOCK_RE.sub("", body)
    headings: list[str] = []
    fence_char: str | None = None
    fence_len = 0

    for line in cleaned.splitlines():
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

        h_match = re.match(r"^#{1,2}\s+(.+)$", stripped)
        if h_match:
            headings.append(h_match.group(1).strip())

    return headings


def _build_note_tf(frontmatter: dict[str, object], body: str) -> dict[str, float]:
    """Build a weighted term-frequency map from tags, category, title, and H1/H2."""
    tf: dict[str, float] = {}

    def add_tokens(tokens: list[str], weight: float) -> None:
        for tok in tokens:
            tf[tok] = tf.get(tok, 0.0) + weight

    tags = frontmatter.get("tags", [])
    if isinstance(tags, list):
        for tag in tags:
            add_tokens(_tokenize_keywords(str(tag)), 3.0)

    add_tokens(_tokenize_keywords(str(frontmatter.get("category", ""))), 2.0)
    add_tokens(_tokenize_keywords(str(frontmatter.get("title", ""))), 2.0)

    for heading in _extract_h1_h2_headings(body):
        add_tokens(_tokenize_keywords(heading), 1.0)

    return tf


def _bm25_similarity(
    query_tf: dict[str, float],
    doc_tf: dict[str, float],
    idf: dict[str, float],
    avg_dl: float,
    k1: float = 1.5,
    b: float = 0.75,
) -> float:
    """Compute BM25 relevance score between query_tf and doc_tf."""
    if not query_tf or not doc_tf or avg_dl <= 0.0:
        return 0.0
    doc_len = sum(doc_tf.values())
    score = 0.0
    for term, q_weight in query_tf.items():
        tf_val = doc_tf.get(term, 0.0)
        if tf_val <= 0.0:
            continue
        term_idf = idf.get(term, 0.0)
        denom = tf_val + k1 * (1.0 - b + b * (doc_len / avg_dl))
        score += term_idf * ((tf_val * (k1 + 1.0)) / denom) * (1.0 + math.log1p(q_weight))
    return score


def _extract_pinned_related_lines(original: str) -> list[tuple[str, str]]:
    """Return [(target_no_ext, full_line)] for human-validated '[validé]' links in RELATED block."""
    match = RELATED_BLOCK_RE.search(original)
    if not match:
        return []
    pinned: list[tuple[str, str]] = []
    for line in match.group(0).splitlines():
        stripped = line.strip()
        if "[validé]" in stripped or "[valide]" in stripped.lower():
            wl = WIKILINK_SPAN_RE.search(stripped)
            if wl:
                target = wl.group(2).split("|", 1)[0].split("#", 1)[0].strip()
                pinned.append((target, stripped))
    return pinned


def _update_related_links(root: Path) -> int:
    """Compute and update deterministic BM25 <!-- RELATED:START/END --> blocks for content notes."""
    notes, _ = load_vault_notes(root)
    eligible = [
        n
        for n in notes
        if any(n.rel_path.startswith(f"{pole}/") for pole in MANAGED_POLES)
        and n.path.name not in SPECIAL_EXCLUDED_NAMES
        and "kanban-plugin" not in n.frontmatter
        and "%% kanban:settings" not in n.body
    ]

    if not eligible:
        return 0

    tfs = {n.rel_path: _build_note_tf(n.frontmatter, n.body) for n in eligible}
    n_docs = len(eligible)
    df: dict[str, int] = {}
    total_len = 0.0
    for tf in tfs.values():
        total_len += sum(tf.values())
        for term in tf:
            df[term] = df.get(term, 0) + 1
    avg_dl = total_len / n_docs if n_docs else 1.0
    idf = {
        term: math.log(1.0 + (n_docs - freq + 0.5) / (freq + 0.5))
        for term, freq in df.items()
    }

    updated_count = 0
    for note in eligible:
        original = note.path.read_text(encoding="utf-8")
        if RELATED_LOCKED_MARKER in original:
            continue

        pinned = _extract_pinned_related_lines(original)
        pinned_targets = {target for target, _ in pinned}
        note_cat = str(note.frontmatter.get("category", "")).strip().lower()
        tf_self = tfs[note.rel_path]

        scored: list[tuple[float, str, str]] = []
        for other in eligible:
            if other.rel_path == note.rel_path:
                continue
            target_no_ext = other.rel_path[:-3]
            if target_no_ext in pinned_targets:
                continue
            score = _bm25_similarity(tf_self, tfs[other.rel_path], idf, avg_dl)
            other_cat = str(other.frontmatter.get("category", "")).strip().lower()
            if note_cat and note_cat == other_cat:
                score *= 1.25
            if score >= RELATED_MIN_SCORE:
                other_title = str(other.frontmatter.get("title", other.path.stem)).replace("|", "-")
                scored.append((score, other.rel_path, other_title))

        scored.sort(key=lambda item: (-item[0], item[1]))
        remaining_slots = max(0, RELATED_TOP_K - len(pinned))
        top_matches = scored[:remaining_slots]

        link_lines = [line for _, line in pinned] + [
            f"- [[{rel[:-3]}|{title}]]" for _, rel, title in top_matches
        ]

        if link_lines:
            block = f"{RELATED_START}\n## Notes connexes\n" + "\n".join(link_lines) + f"\n{RELATED_END}"
            if RELATED_START in original and RELATED_END in original:
                updated = RELATED_BLOCK_RE.sub(lambda _: block, original, count=1)
            else:
                updated = original.rstrip() + "\n\n" + block + "\n"
        else:
            if RELATED_START in original and RELATED_END in original:
                updated = RELATED_BLOCK_RE.sub("", original, count=1).rstrip() + "\n"
            else:
                updated = original

        if updated != original:
            note.path.write_text(updated, encoding="utf-8", newline="\n")
            updated_count += 1

    return updated_count


def compute_note_maturity(note: NoteInfo, incoming_count: int) -> str:
    """Compute objective note maturity ('draft' | 'growing' | 'evergreen')."""
    clean_body = RELATED_BLOCK_RE.sub("", note.body)
    non_empty_lines = sum(1 for ln in clean_body.splitlines() if ln.strip())
    total_links = len(note.wikilinks) + incoming_count
    has_active_structure = (
        "#flashcards" in clean_body.lower()
        or bool(MATURITY_CALLOUT_RE.search(clean_body))
    )
    if non_empty_lines >= 45 and total_links >= 3 and has_active_structure:
        return "evergreen"
    if non_empty_lines >= 15 and total_links >= 1:
        return "growing"
    return "draft"


def _check_clean_git_tree(root: Path) -> list[str]:
    """Return list of dirty tracked files (excluding build/) if inside a Git repo."""
    if not (root / ".git").exists():
        return []
    try:
        proc = subprocess.run(
            ["git", "status", "--porcelain", "--untracked-files=no"],
            cwd=str(root),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except OSError:
        return []
    if proc.returncode != 0:
        return []
    dirty: list[str] = []
    for line in proc.stdout.splitlines():
        if not line.strip():
            continue
        path_part = line[3:].strip()
        if path_part.startswith("build/") or path_part == "build":
            continue
        dirty.append(line)
    return dirty


def fix_vault(root: Path, quiet: bool = False) -> list[str]:
    """Run automated non-destructive vault maintenance (--fix)."""
    renames, warnings = _rename_non_conforming_notes(root)
    indexed = _update_auto_indexes(root)
    related = _update_related_links(root)
    if not quiet:
        for old_rel, new_rel in renames:
            print(f"[FIX] Renommé : {old_rel} -> {new_rel}")
        if indexed:
            print(f"[FIX] Index README.md mis à jour : {indexed} fichier(s)")
        if related:
            print(f"[FIX] Notes connexes mises à jour : {related} fichier(s)")
    return warnings


def validate_vault(
    root: Path,
    strict_inbox: bool = False,
    fix: bool = False,
    force: bool = False,
    quiet: bool = False,
) -> int:
    """Validate all Markdown notes and return 0 if clean, 1 on any anomaly."""
    if fix and not force:
        dirty = _check_clean_git_tree(root)
        if dirty:
            print(
                "ERREUR : L'arbre Git contient des fichiers suivis modifiés non commités. "
                "Commitez vos changements ou passez --force pour exécuter --fix.",
                file=sys.stderr,
            )
            for item in dirty[:10]:
                print(f"  {item}", file=sys.stderr)
            return 1

    fix_warnings = fix_vault(root, quiet=quiet) if fix else []

    notes, index = load_vault_notes(root)
    errors: list[str] = []
    warnings: list[str] = list(fix_warnings)
    infos: list[str] = []
    incoming: dict[str, set[str]] = {note.rel_path: set() for note in notes}
    total_links = 0

    for note in notes:
        is_inbox_draft = note.rel_path.startswith("00_INBOX/") and note.path.name != "README.md"
        is_template = note.rel_path.startswith("99_SYSTEM/templates/")

        if is_inbox_draft:
            for err in note.yaml_errors:
                warnings.append(f"[WARN] {note.rel_path}: {err}")
            if note.frontmatter and note.frontmatter.get("status") != "inbox":
                warnings.append(
                    f"[WARN] {note.rel_path}: fichier dans 00_INBOX avec status='{note.frontmatter.get('status')}'"
                )
        elif not is_template:
            for err in note.yaml_errors:
                errors.append(f"[YAML] {note.rel_path}: {err}")

        for line_no, target in note.wikilinks:
            total_links += 1
            status, matches = index.resolve(target, note.path)
            if status == "broken":
                if is_inbox_draft:
                    warnings.append(
                        f"[WARN] {note.rel_path}:{line_no}: lien cassé [[{target}]] dans 00_INBOX"
                    )
                else:
                    errors.append(
                        f"[LINK] {note.rel_path}:{line_no}: lien cassé [[{target}]] (cible introuvable)"
                    )
            elif status == "ambiguous":
                cand_list = ", ".join(to_posix_rel(m, root) for m in matches)
                errors.append(
                    f"[LINK] {note.rel_path}:{line_no}: lien ambigu [[{target}]] -> préciser le chemin ({cand_list})"
                )
            else:
                resolved_rel = to_posix_rel(matches[0], root)
                if resolved_rel in incoming and resolved_rel != note.rel_path and note.rel_path != "DASHBOARD.md":
                    incoming[resolved_rel].add(note.rel_path)

    for note in notes:
        if note.rel_path in ("README.md", "DASHBOARD.md"):
            continue
        is_inbox_draft = note.rel_path.startswith("00_INBOX/") and note.path.name != "README.md"
        if not incoming[note.rel_path]:
            if is_inbox_draft and not strict_inbox:
                infos.append(f"[INFO] {note.rel_path}: capture inbox en attente de triage")
            else:
                errors.append(
                    f"[ORPHAN] {note.rel_path}: note orpheline (aucun lien entrant [[...]] depuis une autre note)"
                )

    errors.extend(validate_nutrition_notes(root, notes))

    maturity_counts = {"draft": 0, "growing": 0, "evergreen": 0}
    for note in notes:
        if (
            any(note.rel_path.startswith(f"{pole}/") for pole in MANAGED_POLES)
            and note.path.name not in SPECIAL_EXCLUDED_NAMES
            and "kanban-plugin" not in note.frontmatter
        ):
            m = compute_note_maturity(note, len(incoming[note.rel_path]))
            maturity_counts[m] += 1

    if not quiet or errors:
        print(f"=== Validation Second Cerveau ({root}) ===")
        print(
            f"Fichiers .md scannés : {len(notes)} | Liens [[...]] vérifiés : {total_links} | "
            f"Maturité (draft/growing/evergreen) : "
            f"{maturity_counts['draft']}/{maturity_counts['growing']}/{maturity_counts['evergreen']}"
        )
        for warn in warnings:
            print(warn)
        for info in infos:
            print(info)
        for err in errors:
            print(err, file=sys.stderr)

    if errors:
        print(f"ÉCHEC : {len(errors)} anomalie(s) détectée(s).", file=sys.stderr)
        return 1

    if not quiet:
        print(f"OK : 0 anomalie bloquante ({len(warnings)} avertissement(s) inbox).")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Valide le Second Cerveau (YAML, liens, orphelins).")
    parser.add_argument("--root", type=Path, default=REPO_ROOT, help="Racine du dépôt")
    parser.add_argument(
        "--strict",
        "--strict-inbox",
        dest="strict_inbox",
        action="store_true",
        help="Traiter également les notes sans lien entrant dans 00_INBOX comme erreurs",
    )
    parser.add_argument(
        "--fix",
        action="store_true",
        help="Renommer les notes en snake_case et mettre à jour les blocs AUTO-INDEX et RELATED",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Autoriser --fix même si des fichiers suivis par Git sont modifiés",
    )
    parser.add_argument("--quiet", action="store_true", help="N'afficher que les erreurs")
    args = parser.parse_args()
    return validate_vault(
        args.root.resolve(),
        strict_inbox=args.strict_inbox,
        fix=args.fix,
        force=args.force,
        quiet=args.quiet,
    )


if __name__ == "__main__":
    raise SystemExit(main())
