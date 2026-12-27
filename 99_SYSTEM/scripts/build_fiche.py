#!/usr/bin/env python3
"""Convert a Markdown STEM note to LaTeX using tpl_fiche.tex and compile to PDF."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

from brain_utils import REPO_ROOT, iter_markdown_files, parse_frontmatter, to_posix_rel

DEFAULT_TEMPLATE = REPO_ROOT / "99_SYSTEM" / "templates" / "tpl_fiche.tex"

LATEX_ESCAPES = {
    "\\": r"\textbackslash{}",
    "&": r"\&",
    "%": r"\%",
    "$": r"\$",
    "#": r"\#",
    "_": r"\_",
    "{": r"\{",
    "}": r"\}",
    "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
    "→": r"$\rightarrow$",
    "←": r"$\leftarrow$",
    "↔": r"$\leftrightarrow$",
    "⇒": r"$\Rightarrow$",
    "≈": r"$\approx$",
    "≤": r"$\le$",
    "≥": r"$\ge$",
    "≠": r"$\neq$",
    "×": r"$\times$",
    "÷": r"$\div$",
    "±": r"$\pm$",
    "·": r"$\cdot$",
    "§": r"\S{}",
    "…": r"\ldots{}",
    "—": r"---",
    "–": r"--",
    "’": r"'",
    "‘": r"`",
    "²": r"$^2$",
    "³": r"$^3$",
}

VERBATIM_ASCII_MAP = str.maketrans(
    {
        "→": "->",
        "←": "<-",
        "↔": "<->",
        "⇒": "=>",
        "≈": "~=",
        "≤": "<=",
        "≥": ">=",
        "≠": "!=",
        "×": "x",
        "÷": "/",
        "±": "+/-",
        "·": "*",
        "—": "--",
        "–": "-",
        "’": "'",
        "‘": "'",
        "…": "...",
        "§": "S",
        "²": "^2",
        "³": "^3",
    }
)

RELATED_BLOCK_RE = re.compile(
    r"<!--\s*RELATED:START\s*-->.*?<!--\s*RELATED:END\s*-->",
    flags=re.DOTALL,
)
SPECIAL_EXCLUDED_NAMES = {"README.md", "DASHBOARD.md", "HUB_REVISIONS.md"}

OVERFULL_RE = re.compile(r"Overfull \\[hv]box .*")
ERROR_RE = re.compile(r"^! .*|Emergency stop|Fatal error", re.MULTILINE)


def escape_latex(text: str) -> str:
    """Escape plain text for LaTeX outside math/code contexts."""
    return "".join(LATEX_ESCAPES.get(ch, ch) for ch in text)


def _protect_spans(text: str) -> tuple[str, list[tuple[str, str]]]:
    """Replace inline code, wikilinks, and math spans with safe tokens before escaping."""
    tokens: list[tuple[str, str]] = []

    def add_token(latex_snippet: str) -> str:
        key = f"@@TOK{len(tokens)}@@"
        tokens.append((key, latex_snippet))
        return key

    # 1. Wikilinks [[path|label]] -> italicized label
    def repl_wiki(match: re.Match[str]) -> str:
        inner = match.group(1)
        parts = re.split(r"(?<!\\)\|", inner, maxsplit=1)
        label = parts[1] if len(parts) == 2 else parts[0].split("/")[-1]
        label = label.replace("\\|", "|").strip()
        return add_token(r"\textit{" + escape_latex(label) + "}")

    text = re.sub(r"!?\[\[([^\[\]\n]+)\]\]", repl_wiki, text)

    # 2. Inline code `...` -> \texttt{...}
    def repl_code(match: re.Match[str]) -> str:
        code = escape_latex(match.group(1))
        code = code.replace("=", r"=\allowbreak{}").replace(r"\_", r"\_\allowbreak{}")
        return add_token(r"\texttt{" + code + "}")

    text = re.sub(r"`([^`\n]+)`", repl_code, text)

    # 3. Display math $$...$$ and \[...\]
    def repl_disp_dollar(match: re.Match[str]) -> str:
        return add_token(f"\\[{match.group(1).strip()}\\]")

    text = re.sub(r"\$\$(.*?)\$\$", repl_disp_dollar, text, flags=re.DOTALL)
    text = re.sub(r"\\\[(.*?)\\\]", lambda m: add_token(f"\\[{m.group(1).strip()}\\]"), text, flags=re.DOTALL)

    # 4. Inline math $...$ and \(...\)
    text = re.sub(r"(?<!\\)\$([^$\n]+?)(?<!\\)\$", lambda m: add_token(f"${m.group(1)}$"), text)
    text = re.sub(r"\\\((.*?)\\\)", lambda m: add_token(f"\\({m.group(1)}\\)"), text)

    return text, tokens


def _restore_tokens(text: str, tokens: list[tuple[str, str]]) -> str:
    """Restore protected LaTeX tokens after escaping and formatting."""
    for key, val in tokens:
        text = text.replace(key, val)
    return text


def format_inline(text: str) -> str:
    """Convert inline Markdown formatting (bold, italic, math, links) to LaTeX."""
    protected, tokens = _protect_spans(text)

    # Protect bold/italic markers before escaping plain text
    bold_tokens: list[tuple[str, str]] = []

    def repl_bold(match: re.Match[str]) -> str:
        key = f"@@BLD{len(bold_tokens)}@@"
        bold_tokens.append((key, r"\textbf{" + escape_latex(match.group(1)) + "}"))
        return key

    protected = re.sub(r"\*\*(.+?)\*\*", repl_bold, protected)

    ital_tokens: list[tuple[str, str]] = []

    def repl_ital(match: re.Match[str]) -> str:
        key = f"@@ITL{len(ital_tokens)}@@"
        ital_tokens.append((key, r"\textit{" + escape_latex(match.group(1)) + "}"))
        return key

    protected = re.sub(r"(?<!\*)\*([^*\n]+?)\*(?!\*)", repl_ital, protected)

    escaped = escape_latex(protected)
    for key, val in ital_tokens:
        escaped = escaped.replace(key, val)
    for key, val in bold_tokens:
        escaped = escaped.replace(key, val)
    return _restore_tokens(escaped, tokens)


def _split_table_row(line: str) -> list[str]:
    """Split a Markdown table row into stripped cell values."""
    row = line.strip().strip("|")
    cells = re.split(r"(?<!\\)\|", row)
    return [c.replace("\\|", "|").strip() for c in cells]


def _render_table(table_lines: list[str]) -> str:
    """Render a Markdown table cleanly with proportional p{...} widths to prevent Overfull hbox."""
    rows = [_split_table_row(ln) for ln in table_lines]
    if len(rows) < 2:
        return "\n".join(format_inline(ln) for ln in table_lines)

    header = rows[0]
    body_rows = rows[2:] if all(re.match(r"^:?-{2,}:?$", c) for c in rows[1]) else rows[1:]
    ncols = len(header)

    # Reserve column separation space so sum of p{...} fits strictly inside \linewidth
    total_width = max(0.75, 0.96 - 0.03 * ncols)
    col_widths = [round(total_width / ncols, 3) for _ in range(ncols)]
    if ncols == 3:
        col_widths = [0.24, 0.40, 0.25]
    elif ncols == 2:
        col_widths = [0.36, 0.56]

    size_cmd = r"\scriptsize" if ncols >= 5 else r"\small"
    col_spec = " ".join(f">{{\\raggedright\\arraybackslash}}p{{{w}\\linewidth}}" for w in col_widths)
    out = [
        r"\begin{center}",
        size_cmd,
        rf"\begin{{tabular}}{{{col_spec}}}",
        r"\toprule",
        " & ".join(r"\textbf{" + format_inline(c) + "}" for c in header) + r" \\",
        r"\midrule",
    ]
    for row in body_rows:
        padded = (row + [""] * ncols)[:ncols]
        out.append(" & ".join(format_inline(c) for c in padded) + r" \\")
    out.extend([r"\bottomrule", r"\end{tabular}", r"\end{center}"])
    return "\n".join(out)


def markdown_to_latex_body(body: str, title: str) -> str:
    """Convert Markdown STEM body into clean LaTeX body text."""
    cleaned_body = RELATED_BLOCK_RE.sub("", body)
    lines = cleaned_body.splitlines()
    out: list[str] = []
    i = 0
    n = len(lines)
    skipped_top_h1 = False

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            out.append("")
            i += 1
            continue

        if stripped == "---":
            out.append(r"\par\noindent\textcolor{RuleGray}{\rule{\linewidth}{0.4pt}}\par")
            i += 1
            continue

        # Strip Connexions section from printable PDF fiche
        if re.match(r"^##\s+Connexions\b", stripped):
            break

        # Skip Révision active / flashcards section from printable PDF fiche
        if re.match(r"^##\s+R[ée]vision active\b", stripped, flags=re.IGNORECASE):
            i += 1
            while i < n and not re.match(r"^##\s+", lines[i].strip()):
                i += 1
            continue

        # Skip standalone #flashcards tags
        if re.match(r"^#flashcards(?:/\S+)?\s*$", stripped, flags=re.IGNORECASE):
            i += 1
            continue

        # Skip initial H1 matching document title
        if stripped.startswith("# ") and not skipped_top_h1:
            h1_text = stripped[2:].strip()
            skipped_top_h1 = True
            if h1_text.lower() == title.lower():
                i += 1
                continue

        # Headings
        if stripped.startswith("#### "):
            out.append(r"\paragraph{" + format_inline(stripped[5:].strip()) + "}")
            i += 1
            continue
        if stripped.startswith("### "):
            out.append(r"\subsection*{" + format_inline(stripped[4:].strip()) + "}")
            i += 1
            continue
        if stripped.startswith("## "):
            out.append(r"\section*{" + format_inline(stripped[3:].strip()) + "}")
            i += 1
            continue
        if stripped.startswith("# "):
            out.append(r"\section*{" + format_inline(stripped[2:].strip()) + "}")
            i += 1
            continue

        # Multi-line display math $$ ... $$
        if stripped.startswith("$$"):
            math_lines = [line]
            if not (stripped.endswith("$$") and len(stripped) > 2):
                i += 1
                while i < n:
                    math_lines.append(lines[i])
                    if lines[i].strip().endswith("$$"):
                        break
                    i += 1
            raw_math = "\n".join(math_lines).strip()
            inner = raw_math[2:-2].strip()
            out.append(f"\\[\n{inner}\n\\]")
            i += 1
            continue

        # Fenced code block
        if stripped.startswith("```"):
            code_lines: list[str] = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i].translate(VERBATIM_ASCII_MAP))
                i += 1
            out.append(r"{\footnotesize\begin{verbatim}")
            out.extend(code_lines)
            out.append(r"\end{verbatim}}")
            i += 1
            continue

        # Markdown table
        if stripped.startswith("|") and i + 1 < n and lines[i + 1].strip().startswith("|"):
            table_lines = [line]
            i += 1
            while i < n and lines[i].strip().startswith("|"):
                table_lines.append(lines[i])
                i += 1
            out.append(_render_table(table_lines))
            continue

        # Blockquote / Obsidian callout
        if stripped.startswith(">"):
            quote_lines: list[str] = []
            while i < n and lines[i].strip().startswith(">"):
                quote_lines.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            first = quote_lines[0].strip()
            callout_match = re.match(r"^\[!([A-Za-zÀ-ÿ-]+)\][+-]?\s*(.*)$", first)
            if callout_match:
                c_kind = callout_match.group(1).strip().lower()
                c_title = callout_match.group(2).strip()
                env_map = {
                    "theorem": "theoreme",
                    "theoreme": "theoreme",
                    "théorème": "theoreme",
                    "definition": "definition",
                    "définition": "definition",
                    "example": "exemple",
                    "exemple": "exemple",
                }
                warn_kinds = {"warning", "caution", "danger", "attention", "piege", "piège"}

                callout_items = [ql.strip() for ql in quote_lines[1:] if ql.strip()]
                inner_lines: list[str] = []
                bullet_items = [re.sub(r"^[-*]\s+", "", item) for item in callout_items if re.match(r"^[-*]\s+", item)]
                if bullet_items and len(bullet_items) == len(callout_items):
                    inner_lines.append(r"\begin{itemize}")
                    for item in bullet_items:
                        inner_lines.append(r"\item " + format_inline(item))
                    inner_lines.append(r"\end{itemize}")
                else:
                    for idx_q, ql in enumerate(callout_items):
                        suffix = r"\\" if idx_q < len(callout_items) - 1 else ""
                        inner_lines.append(format_inline(ql) + suffix)

                if c_kind in env_map:
                    env_name = env_map[c_kind]
                    opt_arg = f"[{format_inline(c_title)}]" if c_title else ""
                    out.append(rf"\begin{{{env_name}}}{opt_arg}")
                    out.extend(inner_lines)
                    out.append(rf"\end{{{env_name}}}")
                elif c_kind in warn_kinds:
                    display_title = c_title or c_kind.capitalize()
                    out.append(r"\begin{calloutwarn}{" + format_inline(display_title) + "}")
                    out.extend(inner_lines)
                    out.append(r"\end{calloutwarn}")
                else:
                    display_title = c_title or c_kind.capitalize()
                    out.append(r"\begin{callout}{" + format_inline(display_title) + "}")
                    out.extend(inner_lines)
                    out.append(r"\end{callout}")
            else:
                out.append(r"\begin{quote}")
                out.extend(format_inline(ql) for ql in quote_lines)
                out.append(r"\end{quote}")
            continue

        # Bullet list
        if re.match(r"^[-*]\s+", stripped):
            out.append(r"\begin{itemize}")
            while i < n and re.match(r"^\s*[-*]\s+", lines[i]):
                item_text = re.sub(r"^\s*[-*]\s+", "", lines[i]).strip()
                out.append(r"\item " + format_inline(item_text))
                i += 1
            out.append(r"\end{itemize}")
            continue

        # Numbered list
        if re.match(r"^\d+\.\s+", stripped):
            out.append(r"\begin{enumerate}")
            while i < n and re.match(r"^\s*\d+\.\s+", lines[i]):
                item_text = re.sub(r"^\s*\d+\.\s+", "", lines[i]).strip()
                out.append(r"\item " + format_inline(item_text))
                i += 1
            out.append(r"\end{enumerate}")
            continue

        # Normal paragraph
        para_lines = [stripped]
        i += 1
        while i < n:
            nxt = lines[i].strip()
            if (
                not nxt
                or nxt.startswith(("#", ">", "|", "```", "$$"))
                or nxt == "---"
                or re.match(r"^[-*]\s+", nxt)
                or re.match(r"^\d+\.\s+", nxt)
            ):
                break
            para_lines.append(nxt)
            i += 1
        out.append(format_inline(" ".join(para_lines)))

    # Strip trailing horizontal rules before returning body
    while out and (out[-1] == "" or out[-1] == r"\par\noindent\textcolor{RuleGray}{\rule{\linewidth}{0.4pt}}\par"):
        out.pop()

    return "\n".join(out)


def _augmented_env() -> dict[str, str]:
    """Return environment with user-space TinyTeX bin directory prepended if present."""
    import os

    env = dict(os.environ)
    extra_dirs = [
        Path.home() / "AppData" / "Roaming" / "TinyTeX" / "bin" / "windows",
        Path.home() / ".TinyTeX" / "bin" / "x86_64-linux",
    ]
    existing_dirs = [str(d) for d in extra_dirs if d.is_dir()]
    if existing_dirs:
        env["PATH"] = os.pathsep.join(existing_dirs + [env.get("PATH", "")])
    return env


def find_latex_compiler() -> tuple[str, str] | None:
    """Return ('latexmk'|'pdflatex'|'xelatex'|'lualatex', executable_path) if available."""
    search_path = _augmented_env().get("PATH")
    for tool in ("latexmk", "pdflatex", "xelatex", "lualatex"):
        exe = shutil.which(tool, path=search_path)
        if exe:
            return tool, exe
    return None


def compile_tex(tex_path: Path, out_dir: Path, keep_aux: bool = False) -> int:
    """Compile a .tex file into PDF and enforce zero LaTeX errors and zero Overfull boxes."""
    compiler = find_latex_compiler()
    if compiler is None:
        print(
            "ERREUR : Aucun compilateur LaTeX (latexmk, pdflatex, xelatex, lualatex) détecté dans le PATH.",
            file=sys.stderr,
        )
        return 2

    tool_name, exe = compiler
    env = _augmented_env()
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = tex_path.stem

    if tool_name == "latexmk":
        cmd = [
            exe,
            "-pdf",
            "-interaction=nonstopmode",
            "-halt-on-error",
            f"-outdir={out_dir}",
            str(tex_path),
        ]
        runs = [cmd]
    else:
        cmd = [
            exe,
            "-interaction=nonstopmode",
            "-halt-on-error",
            f"-output-directory={out_dir}",
            str(tex_path),
        ]
        runs = [cmd, cmd]

    for run_idx, run_cmd in enumerate(runs, start=1):
        proc = subprocess.run(run_cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
        if proc.returncode != 0:
            print(f"ERREUR compilation LaTeX ({tool_name}, passe {run_idx}) :", file=sys.stderr)
            print(proc.stdout[-2500:], file=sys.stderr)
            print(proc.stderr[-1500:], file=sys.stderr)
            return proc.returncode or 1

    log_path = out_dir / f"{stem}.log"
    pdf_path = out_dir / f"{stem}.pdf"
    if not pdf_path.is_file():
        print(f"ERREUR : PDF attendu non généré ({pdf_path}).", file=sys.stderr)
        return 1

    if log_path.is_file():
        log_text = log_path.read_text(encoding="utf-8", errors="replace")
        fatal = ERROR_RE.findall(log_text)
        overfull = OVERFULL_RE.findall(log_text)
        if fatal or overfull:
            print(f"ERREUR qualité LaTeX dans {log_path} :", file=sys.stderr)
            for item in fatal + overfull:
                print(f"  {item}", file=sys.stderr)
            return 1

    if not keep_aux:
        for ext in (".aux", ".fls", ".fdb_latexmk", ".out", ".toc"):
            aux_file = out_dir / f"{stem}{ext}"
            if aux_file.is_file():
                aux_file.unlink()

    print(f"PDF compilé sans erreur ni Overfull hbox : {pdf_path}")
    return 0


def build_fiche(src: Path, out_dir: Path, template_path: Path, keep_aux: bool = False) -> int:
    """Convert Markdown SRC into LaTeX if needed and compile to PDF in OUT."""
    if not src.is_file():
        print(f"ERREUR : fichier source introuvable : {src}", file=sys.stderr)
        return 1

    out_dir.mkdir(parents=True, exist_ok=True)

    if src.suffix.lower() == ".tex":
        target_tex = out_dir / src.name
        if src.resolve() != target_tex.resolve():
            shutil.copy2(src, target_tex)
        return compile_tex(target_tex, out_dir, keep_aux=keep_aux)

    if not template_path.is_file():
        print(f"ERREUR : template LaTeX introuvable : {template_path}", file=sys.stderr)
        return 1

    raw = src.read_text(encoding="utf-8")
    fm, body, parse_errors = parse_frontmatter(raw)
    if parse_errors:
        for err in parse_errors:
            print(f"ERREUR YAML ({src}): {err}", file=sys.stderr)
        return 1

    title = str(fm.get("title", src.stem))
    category = str(fm.get("category", "stem"))
    updated = str(fm.get("updated", "-"))
    tags = ", ".join(str(t) for t in fm.get("tags", [])) or "-"

    latex_body = markdown_to_latex_body(body, title)
    template = template_path.read_text(encoding="utf-8")
    tex_content = (
        template.replace("%%TITLE%%", escape_latex(title))
        .replace("%%CATEGORY%%", escape_latex(category))
        .replace("%%UPDATED%%", escape_latex(updated))
        .replace("%%TAGS%%", escape_latex(tags))
        .replace("%%BODY%%", latex_body)
    )

    out_tex = out_dir / f"{src.stem}.tex"
    out_tex.write_text(tex_content, encoding="utf-8", newline="\n")
    print(f"Fichier LaTeX généré : {out_tex}")
    return compile_tex(out_tex, out_dir, keep_aux=keep_aux)


def _is_eligible_fiche(rel_path: str, filename: str, fm: dict[str, object]) -> bool:
    """Return True if a note should be compiled during differential --sync."""
    if rel_path.startswith("00_INBOX/") or rel_path.startswith("99_SYSTEM/"):
        return False
    if filename in SPECIAL_EXCLUDED_NAMES:
        return False
    if "kanban-plugin" in fm:
        return False
    if fm.get("type") == "fiche-latex":
        return True
    return rel_path.startswith("01_SCOLAIRE/01_Sciences_Fondamentales/") or rel_path.startswith(
        "01_SCOLAIRE/02_Informatique/"
    )


def _load_manifest(manifest_path: Path) -> dict[str, dict[str, str]]:
    """Load the differential build manifest if present and valid."""
    if not manifest_path.is_file():
        return {}
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    entries = data.get("entries")
    return entries if isinstance(entries, dict) else {}


def sync_fiches(
    root: Path,
    build_dir: Path,
    template_path: Path,
    keep_aux: bool = False,
) -> int:
    """Incrementally compile new/modified fiches and remove orphan build artifacts."""
    if not template_path.is_file():
        print(f"ERREUR : template LaTeX introuvable : {template_path}", file=sys.stderr)
        return 1

    template_bytes = template_path.read_bytes()
    manifest_path = build_dir / ".fiche_manifest.json"
    old_entries = _load_manifest(manifest_path)
    new_entries: dict[str, dict[str, str]] = {}
    expected_artifacts: set[Path] = set()

    compiled = 0
    up_to_date = 0
    failed = 0

    for md_path in iter_markdown_files(root):
        rel_path = to_posix_rel(md_path, root)
        raw = md_path.read_text(encoding="utf-8")
        fm, _, parse_errors = parse_frontmatter(raw)
        if not _is_eligible_fiche(rel_path, md_path.name, fm):
            continue
        if parse_errors:
            for err in parse_errors:
                print(f"ERREUR YAML ({rel_path}): {err}", file=sys.stderr)
            failed += 1
            continue

        parent_folder = md_path.parent.name.lower() if md_path.parent != root else "root"
        out_dir = build_dir / parent_folder
        slug = md_path.stem
        pdf_path = out_dir / f"{slug}.pdf"
        tex_path = out_dir / f"{slug}.tex"
        log_path = out_dir / f"{slug}.log"

        expected_artifacts.add(pdf_path.resolve())
        expected_artifacts.add(tex_path.resolve())
        expected_artifacts.add(log_path.resolve())

        combined_hash = hashlib.sha256(
            md_path.read_bytes() + b"\n--TEMPLATE--\n" + template_bytes
        ).hexdigest()

        prev = old_entries.get(rel_path)
        needs_build = (
            not isinstance(prev, dict)
            or prev.get("hash") != combined_hash
            or not pdf_path.is_file()
        )

        if needs_build:
            rc = build_fiche(md_path, out_dir, template_path, keep_aux=keep_aux)
            if rc != 0:
                failed += 1
                continue
            compiled += 1
        else:
            up_to_date += 1

        new_entries[rel_path] = {
            "hash": combined_hash,
            "pdf": to_posix_rel(pdf_path, root),
            "tex": to_posix_rel(tex_path, root),
        }

    orphans_removed = 0
    if build_dir.is_dir():
        for artifact in sorted(build_dir.rglob("*")):
            if not artifact.is_file():
                continue
            ext = artifact.suffix.lower()
            if ext in (".pdf", ".tex", ".log") and artifact.resolve() not in expected_artifacts:
                artifact.unlink()
                if ext in (".pdf", ".tex"):
                    orphans_removed += 1
            elif ext == ".fls" and not keep_aux:
                artifact.unlink()

        for subdir in sorted((p for p in build_dir.rglob("*") if p.is_dir()), reverse=True):
            try:
                subdir.rmdir()
            except OSError:
                pass

    build_dir.mkdir(parents=True, exist_ok=True)
    manifest_payload = {"version": 1, "entries": new_entries}
    manifest_path.write_text(
        json.dumps(manifest_payload, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )

    print(
        f"[SYNC] Fiches : {compiled} compilée(s), {up_to_date} à jour, "
        f"{orphans_removed} orphelin(s) supprimé(s)."
    )
    return 1 if failed else 0


def _shift_latex_sections(latex_body: str) -> str:
    """Demote \\section* -> \\subsection* and \\subsection* -> \\subsubsection* for compendiums."""
    shifted = latex_body.replace(r"\subsection*{", r"\subsubsection*{")
    shifted = shifted.replace(r"\section*{", r"\subsection*{")
    return shifted


def _chapter_sort_key(item: tuple[Path, dict[str, object]]) -> tuple[int, str]:
    """Sort compendium chapters by numeric chapitre/chapter frontmatter then filename."""
    md_path, fm = item
    raw_chap = fm.get("chapitre") or fm.get("chapter")
    if raw_chap is not None:
        m = re.search(r"\d+", str(raw_chap))
        if m:
            return (int(m.group(0)), md_path.name.lower())
    return (9999, md_path.name.lower())


def build_recueils(
    root: Path,
    build_dir: Path,
    template_path: Path,
    keep_aux: bool = False,
) -> int:
    """Compile unified per-subject PDF compendiums (build/RECUEIL_<MATIERE>.pdf)."""
    if not template_path.is_file():
        print(f"ERREUR : template LaTeX introuvable : {template_path}", file=sys.stderr)
        return 1

    template_text = template_path.read_text(encoding="utf-8")
    by_subject: dict[str, list[tuple[Path, dict[str, object], str]]] = {}

    for md_path in iter_markdown_files(root):
        rel_path = to_posix_rel(md_path, root)
        if not rel_path.startswith("01_SCOLAIRE/"):
            continue
        if md_path.name in SPECIAL_EXCLUDED_NAMES:
            continue
        raw = md_path.read_text(encoding="utf-8")
        fm, body, parse_errors = parse_frontmatter(raw)
        if parse_errors or "kanban-plugin" in fm:
            continue
        subject = md_path.parent.name.upper()
        subject_slug = re.sub(r"[^A-Z0-9_]+", "_", subject).strip("_") or "SCOLAIRE"
        by_subject.setdefault(subject_slug, []).append((md_path, fm, body))

    if not by_subject:
        print("[RECUEIL] Aucune fiche scolaire trouvée.")
        return 0

    build_dir.mkdir(parents=True, exist_ok=True)
    failed = 0
    built = 0

    for subject_slug, entries in sorted(by_subject.items()):
        entries.sort(key=lambda item: _chapter_sort_key((item[0], item[1])))
        parts: list[str] = [r"\tableofcontents", r"\newpage"]
        latest_date = "2026-01-01"

        for md_path, fm, body in entries:
            title = str(fm.get("title", md_path.stem))
            updated = str(fm.get("updated", ""))
            if updated > latest_date:
                latest_date = updated
            converted = _shift_latex_sections(markdown_to_latex_body(body, title))
            parts.append(r"\section{" + escape_latex(title) + "}")
            parts.append(converted)
            parts.append(r"\newpage")

        if parts and parts[-1] == r"\newpage":
            parts.pop()

        tex_content = (
            template_text.replace("%%TITLE%%", escape_latex(f"Recueil — {subject_slug}"))
            .replace("%%CATEGORY%%", escape_latex(subject_slug.lower()))
            .replace("%%UPDATED%%", escape_latex(latest_date))
            .replace("%%TAGS%%", "recueil, revisions")
            .replace("%%BODY%%", "\n\n".join(parts))
        )
        out_tex = build_dir / f"RECUEIL_{subject_slug}.tex"
        out_tex.write_text(tex_content, encoding="utf-8", newline="\n")
        rc = compile_tex(out_tex, build_dir, keep_aux=keep_aux)
        if rc != 0:
            failed += 1
        else:
            built += 1

    print(f"[RECUEIL] {built} recueil(s) compilé(s), {failed} échec(s).")
    return 1 if failed else 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Convertit une note STEM Markdown en PDF LaTeX propre.")
    parser.add_argument("--src", type=Path, help="Chemin du fichier source (.md ou .tex)")
    parser.add_argument("--out", type=Path, help="Dossier de sortie pour .tex et .pdf")
    parser.add_argument("--sync", action="store_true", help="Compilation différentielle des fiches éligibles")
    parser.add_argument("--recueil", action="store_true", help="Génère un recueil PDF unifié par matière (01_SCOLAIRE)")
    parser.add_argument("--root", type=Path, default=REPO_ROOT, help="Racine du dépôt (mode --sync/--recueil)")
    parser.add_argument("--build-dir", type=Path, default=None, help="Dossier build cible")
    parser.add_argument("--template", type=Path, default=DEFAULT_TEMPLATE, help="Template LaTeX cible")
    parser.add_argument("--keep-aux", action="store_true", help="Conserver les fichiers auxiliaires (.aux, .out)")
    args = parser.parse_args()

    root = args.root.resolve()
    build_dir = args.build_dir.resolve() if args.build_dir else (root / "build")

    if args.recueil:
        return build_recueils(root, build_dir, args.template, keep_aux=args.keep_aux)

    if args.sync:
        return sync_fiches(root, build_dir, args.template, keep_aux=args.keep_aux)

    if not args.src or not args.out:
        parser.error("--src et --out sont requis hors mode --sync / --recueil.")
    return build_fiche(args.src, args.out, args.template, keep_aux=args.keep_aux)


if __name__ == "__main__":
    raise SystemExit(main())
