#!/usr/bin/env python3
"""Shared utilities for parsing, indexing, and validating the Second Brain vault."""

from __future__ import annotations

import datetime as dt
import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]

IGNORED_DIRS = {
    ".git",
    ".github",
    ".obsidian",
    ".pytest_cache",
    ".trash",
    ".vscode",
    "__pycache__",
    "build",
    "node_modules",
}

REQUIRED_FIELDS = (
    "title",
    "domain",
    "category",
    "type",
    "status",
    "tags",
    "updated",
)

VALID_DOMAINS = {"scolaire", "associatif", "prive"}
VALID_TYPES = {"cours", "fiche-latex", "projet", "tp", "evenement", "suivi", "recette"}
VALID_STATUSES = {"inbox", "en-cours", "revise", "archive"}
VALID_MATURITIES = {"draft", "growing", "evergreen"}
DATE_FIELDS = ("updated", "deadline", "echeance", "last_reviewed", "next_review")
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

WIKILINK_RE = re.compile(r"!?\[\[([^\[\]\n]+)\]\]")
HEADING_RE = re.compile(r"^\s{0,3}#{1,6}\s+(.*)$")


@dataclass
class NoteInfo:
    """Parsed representation of a Markdown note in the vault."""

    path: Path
    rel_path: str
    frontmatter: dict[str, Any] = field(default_factory=dict)
    body: str = ""
    yaml_errors: list[str] = field(default_factory=list)
    wikilinks: list[tuple[int, str]] = field(default_factory=list)


def normalize_text(value: str) -> str:
    """Normalize Unicode strings to NFC for cross-platform path matching."""
    return unicodedata.normalize("NFC", value)


def to_posix_rel(path: Path, root: Path = REPO_ROOT) -> str:
    """Return a normalized POSIX relative path string."""
    return normalize_text(path.relative_to(root).as_posix())


def iter_vault_files(root: Path = REPO_ROOT) -> list[Path]:
    """Return all non-ignored files under the vault root, sorted deterministically."""
    files: list[Path] = []
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        rel_parts = path.relative_to(root).parts
        if any(part in IGNORED_DIRS for part in rel_parts[:-1]):
            continue
        files.append(path)
    return sorted(files, key=lambda p: to_posix_rel(p, root))


def iter_markdown_files(root: Path = REPO_ROOT) -> list[Path]:
    """Return all non-ignored Markdown files under the vault root."""
    return [p for p in iter_vault_files(root) if p.suffix.lower() == ".md"]


def _strip_yaml_comment(raw: str) -> str:
    """Strip an unquoted trailing YAML comment from a scalar or inline expression."""
    in_single = False
    in_double = False
    escaped = False
    for idx, ch in enumerate(raw):
        if escaped:
            escaped = False
            continue
        if ch == "\\" and in_double:
            escaped = True
            continue
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == "#" and not in_single and not in_double:
            if idx == 0 or raw[idx - 1].isspace():
                return raw[:idx].rstrip()
    return raw.rstrip()


def _parse_scalar(raw: str) -> str:
    """Parse a YAML scalar string (quoted or unquoted)."""
    text = raw.strip()
    if len(text) >= 2 and text[0] == '"' and text[-1] == '"':
        inner = text[1:-1]
        return (
            inner.replace('\\"', '"')
            .replace("\\\\", "\\")
            .replace("\\n", "\n")
            .replace("\\t", "\t")
        )
    if len(text) >= 2 and text[0] == "'" and text[-1] == "'":
        return text[1:-1].replace("''", "'")
    return text


def _split_inline_list(raw: str) -> tuple[list[str] | None, str | None]:
    """Parse a YAML inline flow list like [tag1, "tag 2"]."""
    inner = raw[1:-1].strip()
    if not inner:
        return [], None

    items: list[str] = []
    current: list[str] = []
    in_single = False
    in_double = False
    escaped = False

    for ch in inner:
        if escaped:
            current.append(ch)
            escaped = False
            continue
        if ch == "\\" and in_double:
            current.append(ch)
            escaped = True
            continue
        if ch == "'" and not in_double:
            in_single = not in_single
            current.append(ch)
            continue
        if ch == '"' and not in_single:
            in_double = not in_double
            current.append(ch)
            continue
        if ch == "," and not in_single and not in_double:
            token = "".join(current).strip()
            if not token:
                return None, "Elément vide dans la liste YAML"
            items.append(_parse_scalar(token))
            current = []
            continue
        current.append(ch)

    if in_single or in_double:
        return None, "Guillemet non fermé dans la liste YAML"

    last = "".join(current).strip()
    if not last:
        return None, "Virgule finale invalide dans la liste YAML"
    items.append(_parse_scalar(last))
    return items, None


def parse_frontmatter(text: str) -> tuple[dict[str, Any], str, list[str]]:
    """Extract and parse YAML frontmatter from Markdown text using stdlib only."""
    errors: list[str] = []
    if text.startswith("\ufeff"):
        errors.append("BOM UTF-8 détecté en début de fichier (enregistrer en UTF-8 sans BOM)")
        text = text.lstrip("\ufeff")

    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text, errors + ["Frontmatter YAML manquant en tête de fichier ('---' attendu en ligne 1)"]

    end_idx: int | None = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() in ("---", "..."):
            end_idx = idx
            break

    if end_idx is None:
        return {}, text, errors + ["Délimiteur de fermeture '---' du frontmatter YAML introuvable"]

    fm_lines = lines[1:end_idx]
    body = "\n".join(lines[end_idx + 1 :])

    data: dict[str, Any] = {}
    current_list_key: str | None = None

    for offset, raw_line in enumerate(fm_lines, start=2):
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        if raw_line.lstrip().startswith("- ") and current_list_key is not None:
            item_raw = _strip_yaml_comment(raw_line.lstrip()[2:].strip())
            if not item_raw:
                errors.append(f"Ligne {offset}: élément de liste YAML vide")
                continue
            data[current_list_key].append(_parse_scalar(item_raw))
            continue

        if raw_line[0].isspace():
            errors.append(f"Ligne {offset}: indentation YAML inattendue: '{raw_line}'")
            continue

        current_list_key = None
        if ":" not in raw_line:
            errors.append(f"Ligne {offset}: syntaxe YAML invalide (':' attendu): '{raw_line}'")
            continue

        key, raw_val = raw_line.split(":", 1)
        key = key.strip()
        if not key:
            errors.append(f"Ligne {offset}: clé YAML vide")
            continue
        if key in data:
            errors.append(f"Ligne {offset}: clé YAML dupliquée '{key}'")
            continue

        val = _strip_yaml_comment(raw_val.strip())
        if val == "":
            data[key] = []
            current_list_key = key
        elif val.startswith("["):
            if not val.endswith("]"):
                errors.append(f"Ligne {offset}: liste YAML '[' non fermée pour '{key}'")
                continue
            parsed_list, list_err = _split_inline_list(val)
            if list_err is not None or parsed_list is None:
                errors.append(f"Ligne {offset}: {list_err} pour '{key}'")
                continue
            data[key] = parsed_list
        else:
            data[key] = _parse_scalar(val)

    return data, body, errors


def validate_frontmatter_schema(data: dict[str, Any]) -> list[str]:
    """Validate required fields, allowed enums, tags list, and ISO dates."""
    errors: list[str] = []

    for field_name in REQUIRED_FIELDS:
        if field_name not in data:
            errors.append(f"Champ YAML obligatoire manquant: '{field_name}'")

    title = data.get("title")
    if "title" in data and (not isinstance(title, str) or not title.strip()):
        errors.append("Champ 'title' doit être une chaîne non vide")

    domain = data.get("domain")
    if "domain" in data and domain not in VALID_DOMAINS:
        errors.append(
            f"Champ 'domain' invalide: '{domain}' (attendu: {sorted(VALID_DOMAINS)})"
        )

    category = data.get("category")
    if "category" in data and (not isinstance(category, str) or not category.strip()):
        errors.append("Champ 'category' doit être une chaîne non vide")

    note_type = data.get("type")
    if "type" in data and note_type not in VALID_TYPES:
        errors.append(
            f"Champ 'type' invalide: '{note_type}' (attendu: {sorted(VALID_TYPES)})"
        )

    status = data.get("status")
    if "status" in data and status not in VALID_STATUSES:
        errors.append(
            f"Champ 'status' invalide: '{status}' (attendu: {sorted(VALID_STATUSES)})"
        )

    if "tags" in data:
        tags = data["tags"]
        if not isinstance(tags, list) or len(tags) == 0:
            errors.append("Champ 'tags' doit être une liste non vide")
        elif any(not isinstance(tag, str) or not tag.strip() for tag in tags):
            errors.append("Chaque entrée de 'tags' doit être une chaîne non vide")

    for date_key in DATE_FIELDS:
        if date_key not in data:
            continue
        date_val = data[date_key]
        if not isinstance(date_val, str) or not ISO_DATE_RE.match(date_val):
            errors.append(
                f"Champ '{date_key}' invalide: '{date_val}' (format YYYY-MM-DD requis)"
            )
            continue
        try:
            dt.date.fromisoformat(date_val)
        except ValueError:
            errors.append(f"Champ '{date_key}' n'est pas une date calendaire valide: '{date_val}'")

    for list_key in ("prerequisites", "aliases"):
        if list_key in data:
            val = data[list_key]
            if not isinstance(val, list) or any(not isinstance(item, str) or not item.strip() for item in val):
                errors.append(f"Champ '{list_key}' doit être une liste de chaînes non vides")

    for str_key in ("source", "code_impl"):
        if str_key in data and not isinstance(data[str_key], str):
            errors.append(f"Champ '{str_key}' doit être une chaîne")

    if "maturity" in data and data["maturity"] not in VALID_MATURITIES:
        errors.append(
            f"Champ 'maturity' invalide: '{data['maturity']}' (attendu: {sorted(VALID_MATURITIES)})"
        )

    if "stability" in data:
        try:
            stab = float(data["stability"])
            if stab <= 0:
                errors.append("Champ 'stability' doit être un nombre strictement positif")
        except (TypeError, ValueError):
            errors.append(f"Champ 'stability' invalide: '{data['stability']}' (nombre attendu)")

    return errors


def _strip_inline_code_and_comments(line: str, in_html_comment: bool) -> tuple[str, bool]:
    """Mask inline code spans and HTML comments on a single line while preserving length/positions."""
    out: list[str] = []
    i = 0
    n = len(line)
    while i < n:
        if in_html_comment:
            end = line.find("-->", i)
            if end == -1:
                return "".join(out), True
            i = end + 3
            in_html_comment = False
            continue
        if line.startswith("<!--", i):
            in_html_comment = True
            i += 4
            continue
        if line[i] == "`":
            tick_len = 1
            while i + tick_len < n and line[i + tick_len] == "`":
                tick_len += 1
            closer = "`" * tick_len
            end = line.find(closer, i + tick_len)
            if end != -1:
                i = end + tick_len
                continue
        out.append(line[i])
        i += 1
    return "".join(out), in_html_comment


def extract_wikilinks(text: str, body_start_line: int = 1) -> list[tuple[int, str]]:
    """Extract all Obsidian [[...]] targets outside fenced code blocks, inline code, and comments."""
    links: list[tuple[int, str]] = []
    fence_char: str | None = None
    fence_len = 0
    in_html_comment = False

    for idx, line in enumerate(text.splitlines(), start=body_start_line):
        stripped = line.lstrip()
        fence_match = re.match(r"^(`{3,}|~{3,})", stripped)
        if fence_match:
            marker = fence_match.group(1)
            if fence_char is None:
                fence_char = marker[0]
                fence_len = len(marker)
                continue
            if marker[0] == fence_char and len(marker) >= fence_len:
                fence_char = None
                fence_len = 0
                continue
        if fence_char is not None:
            continue

        cleaned, in_html_comment = _strip_inline_code_and_comments(line, in_html_comment)
        for match in WIKILINK_RE.finditer(cleaned):
            raw_inner = match.group(1).strip()
            # Split alias separator '|' (including table-escaped '\|') and heading '#...'
            target_part = raw_inner.replace("\\|", "|").split("|", 1)[0]
            target_part = target_part.split("#", 1)[0].strip()
            if not target_part:
                # Same-file heading anchor like [[#Section]]
                continue
            links.append((idx, normalize_text(target_part.replace("\\", "/"))))

    return links


class VaultIndex:
    """Lookup index for resolving Obsidian wikilinks against repository files."""

    def __init__(self, root: Path = REPO_ROOT) -> None:
        self.root = root
        self.all_files = iter_vault_files(root)
        self.rel_map: dict[str, Path] = {}
        self.md_stem_map: dict[str, list[Path]] = {}
        self.filename_map: dict[str, list[Path]] = {}

        for path in self.all_files:
            rel = to_posix_rel(path, root)
            self.rel_map[rel] = path
            self.filename_map.setdefault(normalize_text(path.name), []).append(path)
            if path.suffix.lower() == ".md":
                stem = normalize_text(path.stem)
                self.md_stem_map.setdefault(stem, []).append(path)

    def resolve(self, target: str, source_path: Path) -> tuple[str, list[Path]]:
        """Resolve a wikilink target. Returns ('ok'|'broken'|'ambiguous', matched_paths)."""
        norm_target = normalize_text(target)
        is_explicit_root = norm_target.startswith("/")
        if is_explicit_root:
            norm_target = norm_target[1:]
        elif norm_target.startswith("./"):
            norm_target = norm_target[2:]

        if is_explicit_root or "/" in norm_target:
            candidates = [norm_target]
            if not norm_target.lower().endswith(".md") and "." not in Path(norm_target).name:
                candidates.append(f"{norm_target}.md")

            for cand in candidates:
                if cand in self.rel_map:
                    return "ok", [self.rel_map[cand]]

            if not is_explicit_root:
                rel_dir = source_path.parent
                for cand in candidates:
                    resolved = (rel_dir / cand).resolve()
                    try:
                        rel_to_root = to_posix_rel(resolved, self.root.resolve())
                    except ValueError:
                        continue
                    if rel_to_root in self.rel_map:
                        return "ok", [self.rel_map[rel_to_root]]

            return "broken", []

        # Basename / stem lookup across the vault
        if norm_target.lower().endswith(".md"):
            matches = self.filename_map.get(norm_target, [])
        elif "." in norm_target:
            matches = self.filename_map.get(norm_target, [])
        else:
            matches = self.md_stem_map.get(norm_target, [])

        if not matches:
            return "broken", []
        if len(matches) > 1:
            return "ambiguous", matches
        return "ok", matches


def load_vault_notes(root: Path = REPO_ROOT) -> tuple[list[NoteInfo], VaultIndex]:
    """Load and parse all Markdown files in the vault."""
    index = VaultIndex(root)
    notes: list[NoteInfo] = []

    for md_path in [p for p in index.all_files if p.suffix.lower() == ".md"]:
        raw = md_path.read_text(encoding="utf-8")
        fm, body, parse_errors = parse_frontmatter(raw)
        schema_errors = validate_frontmatter_schema(fm) if not parse_errors else []
        # Compute starting line number of body for accurate link diagnostics
        fm_line_count = len(raw.splitlines()) - len(body.splitlines())
        links = extract_wikilinks(body, body_start_line=fm_line_count + 1)
        notes.append(
            NoteInfo(
                path=md_path,
                rel_path=to_posix_rel(md_path, root),
                frontmatter=fm,
                body=body,
                yaml_errors=parse_errors + schema_errors,
                wikilinks=links,
            )
        )

    return notes, index
