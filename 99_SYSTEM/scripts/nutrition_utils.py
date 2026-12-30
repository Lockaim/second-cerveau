#!/usr/bin/env python3
"""Shared nutrition helpers, profile/recipe Markdown codecs, and vault validation."""

from __future__ import annotations

import datetime as dt
import re
import unicodedata
from pathlib import Path
from typing import Any

from brain_utils import NoteInfo, parse_frontmatter, to_posix_rel

SCHEMA_VERSION = 1
GIST_FILE = "daily-cuisine.json"
SPORT_NUTRITION_REL = "03_VIE_PRIVEE/Sport_Nutrition"
PROFILE_REL = f"{SPORT_NUTRITION_REL}/profil_nutrition.md"
RECIPES_DIR_REL = f"{SPORT_NUTRITION_REL}/recettes"
PLANNING_REL = f"{SPORT_NUTRITION_REL}/planning_hebdo.md"

NEEDS_START = "<!-- NEEDS:START -->"
NEEDS_END = "<!-- NEEDS:END -->"
PLANNING_START = "<!-- PLANNING:START -->"
PLANNING_END = "<!-- PLANNING:END -->"

DAYS = [
    "Lundi",
    "Mardi",
    "Mercredi",
    "Jeudi",
    "Vendredi",
    "Samedi",
    "Dimanche",
]

STATUS_LABELS = {
    "todo": "À faire",
    "prepped": "Préparé",
    "eaten": "Mangé",
    "skipped": "Sauté",
}

STORAGE_LABELS = {
    "frigo": "Frigo",
    "congelo": "Congélo",
    "placard": "Placard",
    "minute": "Minute",
}

VALID_STORAGES = tuple(STORAGE_LABELS.keys())

DEFAULT_PROFILE: dict[str, Any] = {
    "sex": "m",
    "age": 22,
    "heightCm": 175.0,
    "weightKg": 73.5,
    "pal": 1.55,
    "goal": 1.0,
    "cyclePhase": "none",
}

# Concombre est explicitement autorisé ; whey est dans DEFAULT_WHITE.
DEFAULT_EXCL: list[str] = [
    "lait",
    "fromage",
    "parmesan",
    "emmental",
    "mozzarella",
    "comté",
    "gruyère",
    "beurre",
    "crème fraîche",
    "crème liquide",
    "mascarpone",
    "ricotta",
    "lactose",
    "feta",
    "chèvre",
    "yaourt laitier",
    "courgette",
    "courge",
    "potiron",
    "potimarron",
    "butternut",
    "citrouille",
    "pâtisson",
    "poivron",
    "paprika",
    "piment",
    "cayenne",
    "piquillo",
    "espelette",
]

DEFAULT_WHITE: list[str] = [
    "boisson d'avoine",
    "boisson soja",
    "boisson de soja",
    "lait d'avoine",
    "lait de soja",
    "lait d'amande",
    "lait de coco",
    "crème de soja",
    "crème d'avoine",
    "yaourt au soja",
    "yaourt soja",
    "whey",
    "beurre de cacahuète",
    "purée de cacahuète",
    "beurre d'amande",
    "chocolat noir sans lait",
]

DEFAULT_SLOTS: list[dict[str, str]] = [
    {"id": "petit-dejeuner", "time": "08:00", "label": "Petit-déjeuner"},
    {"id": "collation", "time": "10:00", "label": "Collation matin"},
    {"id": "midi", "time": "12:30", "label": "Repas midi"},
    {"id": "gouter", "time": "16:30", "label": "Goûter"},
    {"id": "soir", "time": "20:00", "label": "Repas soir"},
]

CYCLE_TIPS = {
    "none": "Sans phase renseignée, aucun ajustement n’est appliqué.",
    "men": "Règles : les besoins en fer sont plus sensibles. Associe une source de fer à de la vitamine C.",
    "fol": "Phase folliculaire : pas d’ajustement calorique. Bonne fenêtre pour des séances intenses.",
    "ovu": "Ovulation : pas d’ajustement calorique. Pense à bien t’hydrater.",
    "lut": "Phase lutéale : la dépense de repos peut monter d’environ 8 %, ajoutés ici.",
}

_NEGATIVE_PAREN_RE = re.compile(
    r"\([^)]*\b(?:sans|aucun|aucune|absence|zero|zéro|exclure|exclu|interdit)\b[^)]*\)",
    flags=re.IGNORECASE,
)
_NEGATIVE_INLINE_RE = re.compile(
    r"\b(?:sans|aucun|aucune|zero|zéro)\s+[a-zà-ÿ0-9'’-]+",
    flags=re.IGNORECASE,
)
_INGS_COMMENT_RE = re.compile(r"<!--\s*ings:\s*(.*?)\s*-->", flags=re.IGNORECASE)
_NUMBERED_STEP_RE = re.compile(r"^\s*\d+\.\s+(.*)$")


def norm_text(value: str) -> str:
    """Lowercase and strip Unicode combining diacritics (matching daily-cuisine/src/utils.js)."""
    decomposed = unicodedata.normalize("NFD", str(value or "").lower())
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def slugify_snake(value: str) -> str:
    """Convert any label/ID into ASCII snake_case for managed Obsidian filenames."""
    slug = re.sub(r"[^a-z0-9]+", "_", norm_text(value)).strip("_")
    return slug or "recette"


def _yaml_quote(value: str) -> str:
    """Quote a scalar safely for brain_utils' flat YAML parser."""
    escaped = str(value).replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ")
    return f'"{escaped}"'


def _to_float(value: Any, default: float | None = None) -> float | None:
    if value is None or value == "":
        return default
    try:
        return float(str(value).strip().replace(",", "."))
    except ValueError:
        return default


def _to_int(value: Any, default: int = 0) -> int:
    num = _to_float(value, None)
    return default if num is None else int(round(num))


def _format_num(value: float | int | None) -> str:
    if value is None:
        return ""
    num = float(value)
    if num.is_integer():
        return str(int(num))
    return f"{num:.2f}".rstrip("0").rstrip(".")


def find_excluded_hits(
    text: str,
    excl: list[str] | None = None,
    white: list[str] | None = None,
) -> list[str]:
    """Detect excluded ingredients after masking whitelist exceptions longest-first."""
    excl_list = excl if excl is not None else DEFAULT_EXCL
    white_list = white if white is not None else DEFAULT_WHITE
    if not text or not excl_list:
        return []

    cleaned = " " + norm_text(text).replace("’", "'") + " "

    for w in sorted((x for x in white_list if x), key=len, reverse=True):
        nw = norm_text(w).replace("’", "'").strip()
        if not nw:
            continue
        pattern = re.compile(rf"(^|[^a-z0-9]){re.escape(nw)}(s|x)?(?=$|[^a-z0-9])")
        cleaned = pattern.sub(r"\1 ", cleaned)

    hits: list[str] = []
    for e in excl_list:
        ne = norm_text(e).replace("’", "'").strip()
        if not ne:
            continue
        pattern = re.compile(rf"[^a-z0-9]{re.escape(ne)}(s|x)?(?=$|[^a-z0-9])")
        if pattern.search(cleaned):
            hits.append(e)
    return hits


def get_micronutrients(sex: str, age: float) -> list[tuple[str, float | int, str]]:
    """Return the 14 ANSES/EFSA reference micronutrient targets (matching daily-cuisine)."""
    f = sex == "f"
    return [
        ("Calcium", 1000 if age < 25 else 950, "mg"),
        ("Fer", 16 if (f and age < 51) else 11, "mg"),
        ("Magnésium", 300 if f else 380, "mg"),
        ("Zinc", 8 if f else 11, "mg"),
        ("Potassium", 3500, "mg"),
        ("Sodium (maximum)", 2000, "mg"),
        ("Iode", 150, "µg"),
        ("Sélénium", 70, "µg"),
        ("Vitamine A", 650 if f else 750, "µg"),
        ("Vitamine B6", 1.5 if f else 1.7, "mg"),
        ("Vitamine B9 (folates)", 330, "µg"),
        ("Vitamine B12", 4, "µg"),
        ("Vitamine C", 110, "mg"),
        ("Vitamine D", 15, "µg"),
    ]


def compute_needs(profile: dict[str, Any]) -> dict[str, Any] | None:
    """Compute Mifflin-St Jeor BMR/TDEE, goal kcal, macros, fiber, water, and 14 micros."""
    sex = "f" if str(profile.get("sex", "m")).lower() == "f" else "m"
    age = _to_float(profile.get("age"))
    height_cm = _to_float(profile.get("heightCm"))
    weight_kg = _to_float(profile.get("weightKg"))
    pal = _to_float(profile.get("pal"), 1.55) or 1.55
    goal = _to_float(profile.get("goal"), 1.0) or 1.0
    cycle_phase = str(profile.get("cyclePhase", "none")) if sex == "f" else "none"

    if not age or age <= 0 or not height_cm or height_cm <= 0 or not weight_kg or weight_kg <= 0:
        return None

    bmr_base = 10 * weight_kg + 6.25 * height_cm - 5 * age + (5 if sex == "m" else -161)
    cycle_adj = bmr_base * 0.08 if cycle_phase == "lut" else 0.0
    bmr = bmr_base + cycle_adj
    tdee = bmr_base * pal + cycle_adj
    floor = 1500 if sex == "m" else 1200
    target = tdee * goal
    floored = False
    if target < floor:
        target = float(floor)
        floored = True

    protein_per_kg = 2.0 if goal < 1 else (1.8 if goal > 1 else 1.6)
    p = protein_per_kg * weight_kg
    f = (0.28 * target) / 9.0
    c = max(0.0, (target - 4.0 * p - 9.0 * f) / 4.0)
    kp, kf, kc = 4.0 * p, 9.0 * f, 4.0 * c
    total_kcal = kp + kf + kc or 1.0
    fiber = (14.0 * target) / 1000.0
    water_l = (35.0 * weight_kg) / 1000.0

    return {
        "sex": sex,
        "age": age,
        "heightCm": height_cm,
        "weightKg": weight_kg,
        "pal": pal,
        "goal": goal,
        "cyclePhase": cycle_phase,
        "bmrBase": bmr_base,
        "cycleAdj": cycle_adj,
        "bmr": bmr,
        "tdee": tdee,
        "target": target,
        "floor": floor,
        "floored": floored,
        "underAge": age < 18,
        "proteinPerKg": protein_per_kg,
        "p": p,
        "c": c,
        "f": f,
        "fiber": fiber,
        "waterL": water_l,
        "pctP": (kp / total_kcal) * 100.0,
        "pctC": (kc / total_kcal) * 100.0,
        "pctF": (kf / total_kcal) * 100.0,
        "micros": get_micronutrients(sex, age),
        "cycleTip": CYCLE_TIPS.get(cycle_phase, CYCLE_TIPS["none"]),
    }


def check_macro_coherence(
    kcal: float,
    p: float,
    c: float,
    f: float,
    tolerance: float = 0.03,
) -> tuple[bool, float, float]:
    """Return (is_coherent, computed_kcal, relative_diff) for 4P + 4G + 9L vs kcal."""
    computed = 4.0 * float(p) + 4.0 * float(c) + 9.0 * float(f)
    declared = float(kcal)
    if declared <= 0:
        return True, computed, 0.0
    diff_pct = abs(computed - declared) / declared
    return diff_pct <= tolerance, computed, diff_pct


def parse_slot_entry(raw: str) -> dict[str, str] | None:
    """Parse '08:00|petit-dejeuner|Petit-déjeuner' into {id, time, label}."""
    parts = [p.strip() for p in str(raw).split("|")]
    if len(parts) < 3 or not parts[0] or not parts[1]:
        return None
    return {"time": parts[0], "id": parts[1], "label": "|".join(parts[2:]).strip()}


def format_slot_entry(slot: dict[str, Any]) -> str:
    return f"{slot.get('time', '12:00')}|{slot.get('id', 'midi')}|{slot.get('label', 'Repas')}"


def load_nutrition_profile(root: Path) -> dict[str, Any]:
    """Load profile, diet, and slots from profil_nutrition.md (with defaults fallback)."""
    profile_path = root / PROFILE_REL
    profile = dict(DEFAULT_PROFILE)
    diet = {"excl": list(DEFAULT_EXCL), "white": list(DEFAULT_WHITE)}
    slots = [dict(s) for s in DEFAULT_SLOTS]
    updated_at = "1970-01-01T00:00:00.000Z"

    if not profile_path.is_file():
        return {"profile": profile, "diet": diet, "slots": slots, "updatedAt": updated_at}

    fm, _, errs = parse_frontmatter(profile_path.read_text(encoding="utf-8"))
    if errs or not fm:
        return {"profile": profile, "diet": diet, "slots": slots, "updatedAt": updated_at}

    if "sex" in fm:
        profile["sex"] = "f" if str(fm["sex"]).lower() == "f" else "m"
    for key in ("age", "heightCm", "weightKg", "pal", "goal"):
        fm_key = re.sub(r"([A-Z])", r"_\1", key).lower()
        raw_val = fm.get(fm_key, fm.get(key))
        num = _to_float(raw_val)
        if num is not None:
            profile[key] = int(num) if key == "age" and num.is_integer() else num
    if "cycle_phase" in fm:
        profile["cyclePhase"] = str(fm["cycle_phase"])

    if isinstance(fm.get("diet_excl"), list):
        diet["excl"] = [str(x).strip() for x in fm["diet_excl"] if str(x).strip()]
    if isinstance(fm.get("diet_white"), list):
        diet["white"] = [str(x).strip() for x in fm["diet_white"] if str(x).strip()]

    if isinstance(fm.get("slots"), list):
        parsed_slots = [s for s in (parse_slot_entry(x) for x in fm["slots"]) if s]
        if parsed_slots:
            slots = parsed_slots

    raw_updated = str(fm.get("synced_at") or fm.get("updated") or "").strip()
    if raw_updated:
        updated_at = raw_updated if "T" in raw_updated else f"{raw_updated}T00:00:00.000Z"

    return {"profile": profile, "diet": diet, "slots": slots, "updatedAt": updated_at}


def _extract_markdown_section(body: str, heading_pattern: str) -> str:
    """Extract content under the first matching H2 section until the next H2 heading."""
    lines = body.splitlines()
    start_idx: int | None = None
    pat = re.compile(rf"^##\s+{heading_pattern}\s*$", flags=re.IGNORECASE)
    for idx, line in enumerate(lines):
        if pat.match(line.strip()):
            start_idx = idx + 1
            break
    if start_idx is None:
        return ""
    end_idx = len(lines)
    for idx in range(start_idx, len(lines)):
        if re.match(r"^##\s+", lines[idx].strip()):
            end_idx = idx
            break
    return "\n".join(lines[start_idx:end_idx])


def _parse_markdown_table_rows(section_text: str) -> list[list[str]]:
    """Parse data rows from the first Markdown pipe table inside section_text."""
    rows: list[list[str]] = []
    in_table = False
    header_seen = False
    for line in section_text.splitlines():
        stripped = line.strip()
        if not stripped.startswith("|"):
            if in_table:
                break
            continue
        cells = [c.strip() for c in stripped.strip("|").split("|")]
        if not in_table:
            in_table = True
            header_seen = True
            continue
        if header_seen and all(re.match(r"^:?-{2,}:?$", c.replace(" ", "")) for c in cells if c):
            header_seen = False
            continue
        rows.append(cells)
    return rows


def parse_recipe_note(note_path: Path, root: Path | None = None) -> dict[str, Any]:
    """Parse an Obsidian recipe note into the exact daily-cuisine.json recipe object."""
    raw = note_path.read_text(encoding="utf-8")
    fm, body, _ = parse_frontmatter(raw)

    title = str(fm.get("title") or note_path.stem).strip()
    recipe_id = str(fm.get("recipe_id") or slugify_snake(note_path.stem).replace("_", "-")).strip()
    portions = max(1, _to_int(fm.get("portions"), 1))
    prep_min = max(0, _to_int(fm.get("prep_min"), 0))
    cook_min = max(0, _to_int(fm.get("cook_min"), 0))
    storage = str(fm.get("storage") or "minute").strip().lower()
    if storage not in VALID_STORAGES:
        storage = "minute"
    prep_note = str(fm.get("prep_note") or "").strip()

    kcal = _to_float(fm.get("kcal"))
    p = _to_float(fm.get("proteines"))
    c = _to_float(fm.get("glucides"))
    f = _to_float(fm.get("lipides"))
    nutrition = None
    if any(v is not None and v > 0 for v in (kcal, p, c, f)):
        nutrition = {
            "kcal": int(round(kcal or 0)),
            "p": round(p or 0, 1),
            "c": round(c or 0, 1),
            "f": round(f or 0, 1),
        }

    ing_section = _extract_markdown_section(body, r"Ingr[ée]dients")
    ingredients: list[dict[str, Any]] = []
    for cells in _parse_markdown_table_rows(ing_section):
        if not cells or not cells[0]:
            continue
        name = cells[0].strip()
        q_raw = cells[1].strip() if len(cells) > 1 else ""
        u_raw = cells[2].strip() if len(cells) > 2 else ""
        g_raw = cells[3].strip() if len(cells) > 3 else ""
        q_val = _to_float(q_raw, None)
        ingredients.append(
            {
                "name": name,
                "q": (int(q_val) if q_val is not None and q_val.is_integer() else q_val),
                "u": u_raw,
                "group": g_raw,
            }
        )

    step_section = _extract_markdown_section(body, r"[ÉE]tapes")
    steps: list[dict[str, Any]] = []
    for line in step_section.splitlines():
        match = _NUMBERED_STEP_RE.match(line)
        if not match:
            continue
        raw_step = match.group(1).strip()
        ings_match = _INGS_COMMENT_RE.search(raw_step)
        step_ings: list[str] = []
        if ings_match:
            step_ings = [x.strip() for x in ings_match.group(1).split(",") if x.strip()]
            raw_step = _INGS_COMMENT_RE.sub("", raw_step).strip()
        if raw_step:
            steps.append({"text": raw_step, "ingredients": step_ings})

    updated_raw = str(fm.get("synced_at") or fm.get("updated") or "").strip()
    if updated_raw:
        updated_at = updated_raw if "T" in updated_raw else f"{updated_raw}T00:00:00.000Z"
    else:
        updated_at = dt.date.today().isoformat() + "T00:00:00.000Z"

    return {
        "id": recipe_id,
        "title": title,
        "portions": portions,
        "prepMin": prep_min,
        "cookMin": cook_min,
        "storage": storage,
        "prepNote": prep_note,
        "nutritionPerPortion": nutrition,
        "ingredients": ingredients,
        "steps": steps,
        "updatedAt": updated_at,
    }


def render_recipe_note(recipe: dict[str, Any], updated_iso: str | None = None) -> str:
    """Serialize a daily-cuisine.json recipe into a valid flat-YAML Obsidian note."""
    rid = str(recipe.get("id") or slugify_snake(recipe.get("title", "recette")).replace("_", "-"))
    title = str(recipe.get("title") or rid).strip()
    portions = max(1, _to_int(recipe.get("portions"), 1))
    prep_min = max(0, _to_int(recipe.get("prepMin"), 0))
    cook_min = max(0, _to_int(recipe.get("cookMin"), 0))
    storage = str(recipe.get("storage") or "minute")
    if storage not in VALID_STORAGES:
        storage = "minute"
    prep_note = str(recipe.get("prepNote") or "").strip()

    synced_at = str(recipe.get("updatedAt") or updated_iso or dt.date.today().isoformat() + "T00:00:00.000Z")
    updated_date = synced_at[:10] if re.match(r"^\d{4}-\d{2}-\d{2}", synced_at) else dt.date.today().isoformat()

    nut = recipe.get("nutritionPerPortion")
    lines = [
        "---",
        f"title: {_yaml_quote(title)}",
        "domain: prive",
        "category: sport-nutrition",
        "type: recette",
        "status: revise",
        f"tags: [recette, nutrition, sans-lactose, meal-prep, {storage}]",
        f"updated: {updated_date}",
        f"recipe_id: {_yaml_quote(rid)}",
        f"portions: {portions}",
        f"prep_min: {prep_min}",
        f"cook_min: {cook_min}",
        f"storage: {storage}",
    ]
    if prep_note:
        lines.append(f"prep_note: {_yaml_quote(prep_note)}")
    if isinstance(nut, dict):
        lines.extend(
            [
                f"kcal: {_format_num(_to_float(nut.get('kcal'), 0))}",
                f"proteines: {_format_num(_to_float(nut.get('p'), 0))}",
                f"glucides: {_format_num(_to_float(nut.get('c'), 0))}",
                f"lipides: {_format_num(_to_float(nut.get('f'), 0))}",
            ]
        )
    lines.extend(
        [
            f"synced_at: {_yaml_quote(synced_at)}",
            "---",
            "",
            f"# {title}",
            "",
            f"> Portions : **{portions}** · Préparation : **{prep_min} min** · Cuisson : **{cook_min} min** · Stockage : **{STORAGE_LABELS.get(storage, storage)}**",
        ]
    )
    if isinstance(nut, dict):
        lines.append(
            f"> Macros / portion : **{nut.get('kcal', 0)} kcal** — P `{_format_num(nut.get('p'))} g` | G `{_format_num(nut.get('c'))} g` | L `{_format_num(nut.get('f'))} g`"
        )
    if prep_note:
        lines.extend(["", prep_note])

    lines.extend(
        [
            "",
            "## Ingrédients",
            "",
            "| Ingrédient | Quantité | Unité | Rayon |",
            "| :--- | :--- | :--- | :--- |",
        ]
    )
    for ing in recipe.get("ingredients") or []:
        name = str(ing.get("name") or "").replace("|", "/")
        qty = _format_num(_to_float(ing.get("q"), None))
        unit = str(ing.get("u") or "").replace("|", "/")
        group = str(ing.get("group") or "").replace("|", "/")
        lines.append(f"| {name} | {qty} | {unit} | {group} |")

    lines.extend(["", "## Étapes", ""])
    for idx, step in enumerate(recipe.get("steps") or [], start=1):
        text = str(step.get("text") or "").strip().replace("\n", " ")
        step_ings = [str(x).strip() for x in (step.get("ingredients") or []) if str(x).strip()]
        comment = f" <!-- ings: {', '.join(step_ings)} -->" if step_ings else ""
        lines.append(f"{idx}. {text}{comment}")

    lines.extend(
        [
            "",
            "<!-- RELATED:LOCKED -->",
            "",
            "## Connexions",
            "",
            "- [[03_VIE_PRIVEE/Sport_Nutrition/recettes/README|Index des recettes]]",
            "- [[03_VIE_PRIVEE/Sport_Nutrition/planning_hebdo|Planning hebdomadaire]]",
            "- [[03_VIE_PRIVEE/Sport_Nutrition/profil_nutrition|Profil nutritionnel]]",
            "",
        ]
    )
    return "\n".join(lines)


def render_needs_block(needs: dict[str, Any] | None) -> str:
    """Render the auto-generated NEEDS block for profil_nutrition.md."""
    if not needs:
        return f"{NEEDS_START}\n*(Renseignez un âge, une taille et un poids valides dans le frontmatter.)*\n{NEEDS_END}"

    lines = [
        NEEDS_START,
        "> Bloc généré automatiquement par `99_SYSTEM/scripts/sync_nutrition.py` (Mifflin-St Jeor, ANSES/EFSA).",
        "",
        "| Indicateur | Valeur |",
        "| :--- | :--- |",
        f"| Métabolisme de base (BMR) | **{round(needs['bmr'])} kcal** |",
        f"| Dépense totale (TDEE) | **{round(needs['tdee'])} kcal** |",
        f"| Objectif calorique journalier | **{round(needs['target'])} kcal** |",
        f"| Protéines ({needs['proteinPerKg']:.1f} g/kg) | **{round(needs['p'])} g** ({round(needs['pctP'])} %) |",
        f"| Glucides | **{round(needs['c'])} g** ({round(needs['pctC'])} %) |",
        f"| Lipides (28 %) | **{round(needs['f'])} g** ({round(needs['pctF'])} %) |",
        f"| Fibres / Eau | **{round(needs['fiber'])} g** / **{needs['waterL']:.1f} L** |",
        "",
        "### Micronutriments (repères journaliers)",
        "",
        "| Nutriment | Apport indicatif |",
        "| :--- | :--- |",
    ]
    for label, val, unit in needs["micros"]:
        lines.append(f"| {label} | {val} {unit} |")
    if needs["sex"] == "f":
        lines.extend(["", f"> [!NOTE] Cycle menstruel\n> {needs['cycleTip']}"])
    lines.append(NEEDS_END)
    return "\n".join(lines)


def validate_nutrition_notes(root: Path, notes: list[NoteInfo]) -> list[str]:
    """Validate allergen rules and 4P+4G+9L macro coherence across Sport_Nutrition notes."""
    sport_dir = root / SPORT_NUTRITION_REL
    if not sport_dir.is_dir():
        return []

    cfg = load_nutrition_profile(root)
    excl = cfg["diet"]["excl"]
    white = cfg["diet"]["white"]
    errors: list[str] = []

    excluded_specials = {
        f"{SPORT_NUTRITION_REL}/README.md",
        PROFILE_REL,
        PLANNING_REL,
        f"{RECIPES_DIR_REL}/README.md",
    }

    for note in notes:
        if not note.rel_path.startswith(f"{SPORT_NUTRITION_REL}/"):
            continue
        if note.rel_path in excluded_specials:
            continue

        note_type = str(note.frontmatter.get("type") or "")

        if note_type == "recette":
            ing_section = _extract_markdown_section(note.body, r"Ingr[ée]dients")
            ing_names = [
                cells[0].strip()
                for cells in _parse_markdown_table_rows(ing_section)
                if cells and cells[0].strip()
            ]
            haystack = "\n".join([str(note.frontmatter.get("title") or ""), *ing_names])
            hits = find_excluded_hits(haystack, excl, white)
            if hits:
                errors.append(
                    f"[NUTRITION] {note.rel_path}: ingrédient(s) exclu(s) détecté(s) : {', '.join(hits)}"
                )

            kcal = _to_float(note.frontmatter.get("kcal"))
            p = _to_float(note.frontmatter.get("proteines"))
            c = _to_float(note.frontmatter.get("glucides"))
            f = _to_float(note.frontmatter.get("lipides"))
            if kcal is not None and p is not None and c is not None and f is not None:
                ok, computed, diff_pct = check_macro_coherence(kcal, p, c, f, tolerance=0.03)
                if not ok:
                    errors.append(
                        f"[NUTRITION] {note.rel_path}: macros incohérentes "
                        f"(déclaré {round(kcal)} kcal vs 4P+4G+9L={round(computed)} kcal, écart {diff_pct * 100:.1f}% > 3%)"
                    )
            continue

        if note_type == "suivi":
            plan_section = _extract_markdown_section(note.body, r"(?:\d+\.\s*)?Plan alimentaire[^\n]*")
            if not plan_section:
                continue
            for cells in _parse_markdown_table_rows(plan_section):
                if len(cells) < 6:
                    continue
                label = cells[0].strip()
                is_total = "total" in norm_text(label)
                if not is_total:
                    raw_ings = _NEGATIVE_PAREN_RE.sub(" ", cells[1])
                    raw_ings = _NEGATIVE_INLINE_RE.sub(" ", raw_ings)
                    hits = find_excluded_hits(raw_ings, excl, white)
                    if hits:
                        errors.append(
                            f"[NUTRITION] {note.rel_path} ({label}): ingrédient(s) exclu(s) : {', '.join(hits)}"
                        )
                p = _to_float(re.sub(r"[*`]", "", cells[2]))
                c = _to_float(re.sub(r"[*`]", "", cells[3]))
                f = _to_float(re.sub(r"[*`]", "", cells[4]))
                kcal = _to_float(re.sub(r"[*`]", "", cells[5]))
                if (
                    kcal is not None
                    and kcal > 0
                    and p is not None
                    and c is not None
                    and f is not None
                ):
                    ok, computed, diff_pct = check_macro_coherence(kcal, p, c, f, tolerance=0.03)
                    if not ok:
                        errors.append(
                            f"[NUTRITION] {note.rel_path} ({label}): macros incohérentes "
                            f"(déclaré {round(kcal)} kcal vs 4P+4G+9L={round(computed)} kcal, écart {diff_pct * 100:.1f}% > 3%)"
                        )

    return errors
