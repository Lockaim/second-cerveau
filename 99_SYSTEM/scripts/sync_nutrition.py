#!/usr/bin/env python3
"""Bidirectional bridge between the Obsidian Second Brain and Daily Cuisine (daily-cuisine.json / GitHub Gist)."""

from __future__ import annotations

import argparse
import copy
import datetime as dt
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from brain_utils import REPO_ROOT, parse_frontmatter, to_posix_rel
from nutrition_utils import (
    DAYS,
    DEFAULT_EXCL,
    DEFAULT_PROFILE,
    DEFAULT_SLOTS,
    DEFAULT_WHITE,
    GIST_FILE,
    NEEDS_END,
    NEEDS_START,
    PLANNING_END,
    PLANNING_REL,
    PLANNING_START,
    PROFILE_REL,
    RECIPES_DIR_REL,
    SCHEMA_VERSION,
    STATUS_LABELS,
    compute_needs,
    format_slot_entry,
    load_nutrition_profile,
    parse_recipe_note,
    render_needs_block,
    render_recipe_note,
    slugify_snake,
)
from validate_brain import AUTO_INDEX_END, AUTO_INDEX_START, _build_auto_index_block

MIRROR_REL = "build/daily-cuisine.json"


def _now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def _pick_newer(a: dict[str, Any], b: dict[str, Any]) -> dict[str, Any]:
    return b if str(b.get("updatedAt") or "") > str(a.get("updatedAt") or "") else a


def _empty_state(updated_at: str = "1970-01-01T00:00:00.000Z") -> dict[str, Any]:
    return {
        "schemaVersion": SCHEMA_VERSION,
        "updatedAt": updated_at,
        "profile": copy.deepcopy(DEFAULT_PROFILE),
        "diet": {"excl": list(DEFAULT_EXCL), "white": list(DEFAULT_WHITE)},
        "slots": copy.deepcopy(DEFAULT_SLOTS),
        "recipes": {},
        "deletedRecipes": [],
        "meals": {},
        "prepSessions": [],
        "shopping": [],
        "deletedShopping": [],
        "dailyLogs": {},
        "weekHistory": [],
        "pantry": [],
        "shopGroupOrder": [],
    }


def _normalize_state(raw: dict[str, Any] | None) -> dict[str, Any]:
    base = _empty_state()
    if not isinstance(raw, dict):
        return base
    base["schemaVersion"] = SCHEMA_VERSION
    base["updatedAt"] = str(raw.get("updatedAt") or base["updatedAt"])
    if isinstance(raw.get("profile"), dict):
        base["profile"].update(raw["profile"])
    if isinstance(raw.get("diet"), dict):
        if isinstance(raw["diet"].get("excl"), list):
            base["diet"]["excl"] = [str(x) for x in raw["diet"]["excl"]]
        if isinstance(raw["diet"].get("white"), list):
            base["diet"]["white"] = [str(x) for x in raw["diet"]["white"]]
    if isinstance(raw.get("slots"), list) and raw["slots"]:
        base["slots"] = copy.deepcopy(raw["slots"])
    if isinstance(raw.get("recipes"), dict):
        base["recipes"] = {str(k): copy.deepcopy(v) for k, v in raw["recipes"].items() if isinstance(v, dict)}
    if isinstance(raw.get("deletedRecipes"), list):
        base["deletedRecipes"] = sorted({str(x) for x in raw["deletedRecipes"]})
    if isinstance(raw.get("meals"), dict):
        base["meals"] = copy.deepcopy(raw["meals"])
    if isinstance(raw.get("prepSessions"), list):
        base["prepSessions"] = copy.deepcopy(raw["prepSessions"])
    if isinstance(raw.get("shopping"), list):
        base["shopping"] = copy.deepcopy(raw["shopping"])
    if isinstance(raw.get("deletedShopping"), list):
        base["deletedShopping"] = sorted({str(x) for x in raw["deletedShopping"]})
    if isinstance(raw.get("dailyLogs"), dict):
        logs: dict[str, dict[str, Any]] = {}
        for date_key, entry in raw["dailyLogs"].items():
            if not re.match(r"^\d{4}-\d{2}-\d{2}$", str(date_key)) or not isinstance(entry, dict):
                continue
            logs[str(date_key)] = {
                "date": str(date_key),
                "weightKg": entry.get("weightKg"),
                "sleepHours": entry.get("sleepHours"),
                "energy": entry.get("energy"),
                "waterMl": int(round(float(entry.get("waterMl") or 0))),
                "extras": copy.deepcopy(entry.get("extras") if isinstance(entry.get("extras"), list) else []),
                "updatedAt": str(entry.get("updatedAt") or base["updatedAt"]),
            }
        base["dailyLogs"] = logs
    if isinstance(raw.get("weekHistory"), list):
        hist = [copy.deepcopy(w) for w in raw["weekHistory"] if isinstance(w, dict) and w.get("weekId")]
        hist.sort(key=lambda w: str(w.get("weekId") or ""), reverse=True)
        base["weekHistory"] = hist[:52]
    if isinstance(raw.get("pantry"), list):
        base["pantry"] = sorted({str(x).strip() for x in raw["pantry"] if str(x).strip()})
    if isinstance(raw.get("shopGroupOrder"), list):
        seen: list[str] = []
        for g in raw["shopGroupOrder"]:
            gs = str(g).strip()
            if gs and gs not in seen:
                seen.append(gs)
        base["shopGroupOrder"] = seen
    return base


def merge_states(local_raw: dict[str, Any] | None, remote_raw: dict[str, Any] | None) -> dict[str, Any]:
    """Merge two daily-cuisine states (identical semantics to daily-cuisine/src/sync.js)."""
    if not remote_raw:
        return _normalize_state(local_raw)
    if not local_raw:
        return _normalize_state(remote_raw)

    local = _normalize_state(local_raw)
    remote = _normalize_state(remote_raw)
    remote_newer = str(remote["updatedAt"]) > str(local["updatedAt"])
    merged = copy.deepcopy(remote if remote_newer else local)

    deleted_recipes = set(local["deletedRecipes"]) | set(remote["deletedRecipes"])
    recipes: dict[str, Any] = {}
    for rid in set(local["recipes"].keys()) | set(remote["recipes"].keys()):
        if rid in deleted_recipes:
            continue
        lr = local["recipes"].get(rid)
        rr = remote["recipes"].get(rid)
        if lr and rr:
            recipes[rid] = copy.deepcopy(_pick_newer(lr, rr))
        else:
            recipes[rid] = copy.deepcopy(lr or rr)

    deleted_shopping = set(local["deletedShopping"]) | set(remote["deletedShopping"])
    shop_map: dict[str, dict[str, Any]] = {}
    for item in [*local["shopping"], *remote["shopping"]]:
        if not isinstance(item, dict):
            continue
        iid = str(item.get("id") or "")
        if not iid or iid in deleted_shopping:
            continue
        prev = shop_map.get(iid)
        shop_map[iid] = copy.deepcopy(item) if prev is None else copy.deepcopy(_pick_newer(prev, item))

    daily_logs: dict[str, dict[str, Any]] = {}
    for date_key in set(local["dailyLogs"].keys()) | set(remote["dailyLogs"].keys()):
        la = local["dailyLogs"].get(date_key)
        rb = remote["dailyLogs"].get(date_key)
        if la and rb:
            daily_logs[date_key] = copy.deepcopy(_pick_newer(la, rb))
        else:
            daily_logs[date_key] = copy.deepcopy(la or rb)

    history_map: dict[str, dict[str, Any]] = {}
    for entry in [*local["weekHistory"], *remote["weekHistory"]]:
        wid = str(entry.get("weekId") or "")
        if not wid:
            continue
        prev = history_map.get(wid)
        if prev is None or str(entry.get("archivedAt") or "") > str(prev.get("archivedAt") or ""):
            history_map[wid] = copy.deepcopy(entry)
    week_history = sorted(history_map.values(), key=lambda w: str(w.get("weekId") or ""), reverse=True)[:52]

    merged["recipes"] = recipes
    merged["deletedRecipes"] = sorted(deleted_recipes)
    merged["shopping"] = list(shop_map.values())
    merged["deletedShopping"] = sorted(deleted_shopping)
    merged["dailyLogs"] = daily_logs
    merged["weekHistory"] = week_history
    merged["updatedAt"] = remote["updatedAt"] if remote_newer else local["updatedAt"]
    return merged


def _load_mirror(root: Path) -> dict[str, Any] | None:
    mirror_path = root / MIRROR_REL
    if not mirror_path.is_file():
        return None
    try:
        return _normalize_state(json.loads(mirror_path.read_text(encoding="utf-8")))
    except (OSError, json.JSONDecodeError):
        return None


def _save_mirror(root: Path, state: dict[str, Any]) -> Path:
    mirror_path = root / MIRROR_REL
    mirror_path.parent.mkdir(parents=True, exist_ok=True)
    mirror_path.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return mirror_path


def build_state_from_vault(root: Path, base_state: dict[str, Any] | None = None) -> dict[str, Any]:
    """Assemble a complete schemaVersion=1 state from Obsidian notes + optional mirror/base state."""
    seed = _normalize_state(base_state if base_state is not None else _load_mirror(root))
    cfg = load_nutrition_profile(root)

    state = copy.deepcopy(seed)
    state["profile"] = cfg["profile"]
    state["diet"] = cfg["diet"]
    state["slots"] = cfg["slots"]

    recipes: dict[str, Any] = {}
    recipes_dir = root / RECIPES_DIR_REL
    if recipes_dir.is_dir():
        for md_path in sorted(recipes_dir.glob("*.md")):
            if md_path.name == "README.md":
                continue
            recipe = parse_recipe_note(md_path, root)
            recipes[recipe["id"]] = recipe

    state["recipes"] = recipes
    state["deletedRecipes"] = [rid for rid in state["deletedRecipes"] if rid not in recipes]
    timestamps = [cfg["updatedAt"], seed.get("updatedAt", "")]
    timestamps.extend(str(r.get("updatedAt") or "") for r in recipes.values())
    state["updatedAt"] = max((t for t in timestamps if t), default=_now_iso())
    return state


def _yaml_list_block(key: str, values: list[str]) -> list[str]:
    out = [f"{key}:"]
    for item in values:
        escaped = str(item).replace("\\", "\\\\").replace('"', '\\"')
        out.append(f'  - "{escaped}"')
    return out


def _render_profile_file(existing_text: str | None, state: dict[str, Any], today_iso: str) -> str:
    profile = state["profile"]
    diet = state["diet"]
    slots = state["slots"]
    needs = compute_needs(profile)
    needs_block = render_needs_block(needs)

    def _fmt_list_inline(items: list[str]) -> str:
        quoted = [f'"{str(x).replace(chr(34), chr(92) + chr(34))}"' for x in items]
        return "[" + ", ".join(quoted) + "]"

    synced_at = str(state.get("updatedAt") or f"{today_iso}T00:00:00.000Z")
    fm_lines = [
        "---",
        'title: "Profil nutritionnel & Garde-fou alimentaire"',
        "domain: prive",
        "category: sport-nutrition",
        "type: suivi",
        "status: revise",
        "tags: [nutrition, profil, sans-lactose, daily-cuisine]",
        f"updated: {today_iso}",
        f"synced_at: \"{synced_at}\"",
        f"sex: {profile.get('sex', 'm')}",
        f"age: {profile.get('age', 22)}",
        f"height_cm: {profile.get('heightCm', 175)}",
        f"weight_kg: {profile.get('weightKg', 73.5)}",
        f"pal: {profile.get('pal', 1.55)}",
        f"goal: {profile.get('goal', 1)}",
        f"cycle_phase: {profile.get('cyclePhase', 'none')}",
        f"diet_excl: {_fmt_list_inline(diet.get('excl', []))}",
        f"diet_white: {_fmt_list_inline(diet.get('white', []))}",
        f"slots: {_fmt_list_inline([format_slot_entry(s) for s in slots])}",
        "---",
    ]
    new_fm = "\n".join(fm_lines)

    if existing_text and NEEDS_START in existing_text and NEEDS_END in existing_text:
        _, body, _ = parse_frontmatter(existing_text)
        pat = re.compile(re.escape(NEEDS_START) + r".*?" + re.escape(NEEDS_END), flags=re.DOTALL)
        new_body = pat.sub(lambda _: needs_block, body, count=1)
        return new_fm + "\n" + new_body.lstrip("\n").rstrip() + "\n"

    return (
        new_fm
        + "\n\n# Profil nutritionnel & Garde-fou alimentaire\n\n"
        + "Source de vérité unique partagée entre **Obsidian (`second-cerveau`)** et la PWA **Daily Cuisine**.\n\n"
        + "> [!IMPORTANT] Règles tranchées\n"
        + "> - **Concombre autorisé**\n"
        + "> - **Whey autorisée** (liste blanche)\n"
        + "> - **Exclusions strictes** : produits laitiers/lactose, courgette et courges, poivron/piment/paprika.\n\n"
        + "## Besoins journaliers calculés\n\n"
        + needs_block
        + "\n\n## Connexions\n\n"
        + "- [[03_VIE_PRIVEE/Sport_Nutrition/README|Sport & Nutrition]]\n"
        + "- [[03_VIE_PRIVEE/Sport_Nutrition/recettes/README|Index des recettes]]\n"
        + "- [[03_VIE_PRIVEE/Sport_Nutrition/planning_hebdo|Planning hebdomadaire]]\n"
        + "- [[99_SYSTEM/skills/skill-ops-perso|Skill Ops & Perso]]\n"
    )


def _render_planning_block(state: dict[str, Any], recipe_stems: dict[str, str]) -> str:
    slots = state.get("slots") or DEFAULT_SLOTS
    meals = state.get("meals") or {}
    recipes = state.get("recipes") or {}
    needs = compute_needs(state.get("profile") or DEFAULT_PROFILE)

    total_meals = len(meals)
    eaten_count = sum(1 for m in meals.values() if m.get("status") == "eaten")
    prepped_count = sum(1 for m in meals.values() if m.get("status") == "prepped")

    day_kcals: list[float] = []
    day_prots: list[float] = []
    for d in range(7):
        dk = 0.0
        dp = 0.0
        for s in range(len(slots)):
            entry = meals.get(f"{d}_{s}")
            if not entry or entry.get("status") == "skipped":
                continue
            portions = float(entry.get("portions") or 1)
            rec = recipes.get(str(entry.get("recipeId") or ""))
            nut = (rec or {}).get("nutritionPerPortion") if rec else entry.get("nutrition")
            if isinstance(nut, dict):
                dk += float(nut.get("kcal") or 0) * portions
                dp += float(nut.get("p") or 0) * portions
        if dk > 0:
            day_kcals.append(dk)
            day_prots.append(dp)

    avg_kcal = round(sum(day_kcals) / len(day_kcals)) if day_kcals else 0
    avg_p = round(sum(day_prots) / len(day_prots)) if day_prots else 0
    target_str = f" / cible **{round(needs['target'])} kcal** (**{round(needs['p'])} g P**)" if needs else ""

    lines = [
        PLANNING_START,
        "> Bloc généré automatiquement par `99_SYSTEM/scripts/sync_nutrition.py`.",
        "",
        f"- Moyenne journalière planifiée : **{avg_kcal} kcal** (**{avg_p} g P**){target_str}",
        f"- Avancement : **{eaten_count}/{total_meals}** mangés · **{prepped_count}** préparés · **{len(recipes)}** recettes actives",
        "",
        "### Grille 7 × 5",
        "",
        "| Créneau | " + " | ".join(DAYS) + " |",
        "| :--- | " + " | ".join([":---"] * 7) + " |",
    ]
    for s_idx, slot in enumerate(slots):
        cells = [f"**{slot.get('time', '')}** {slot.get('label', '')}"]
        for d_idx in range(7):
            entry = meals.get(f"{d_idx}_{s_idx}")
            if not entry:
                cells.append("—")
                continue
            rid = str(entry.get("recipeId") or "")
            rec = recipes.get(rid)
            status = STATUS_LABELS.get(str(entry.get("status") or "todo"), "À faire")
            if rec and rid in recipe_stems:
                label = rec["title"].replace("|", "-")
                cells.append(f"[[{RECIPES_DIR_REL}/{recipe_stems[rid]}\\|{label}]] *({status})*")
            elif entry.get("title"):
                cells.append(f"{str(entry['title']).replace('|', '-')} *({status})*")
            else:
                cells.append(f"— *({status})*")
        lines.append("| " + " | ".join(cells) + " |")

    sessions = state.get("prepSessions") or []
    if sessions:
        lines.extend(["", "### Sessions de batch-prep", ""])
        for sess in sessions:
            lines.append(f"#### {sess.get('title', 'Batch-prep')}")
            for st in sess.get("steps") or []:
                mark = "x" if st.get("done") else " "
                lines.append(f"- [{mark}] {st.get('text', '')}")
            lines.append("")

    shopping = state.get("shopping") or []
    if shopping:
        lines.extend(["### Liste de courses", ""])
        groups: dict[str, list[dict[str, Any]]] = {}
        for item in shopping:
            groups.setdefault(str(item.get("group") or "Autres"), []).append(item)
        ordered_groups = list(dict.fromkeys([*(state.get("shopGroupOrder") or []), *groups.keys()]))
        for group_name in ordered_groups:
            items = groups.get(group_name)
            if not items:
                continue
            lines.append(f"**{group_name}**")
            for item in items:
                mark = "x" if item.get("done") else " "
                qty = f" ({item['qty']})" if item.get("qty") else ""
                lines.append(f"- [{mark}] {item.get('name', '')}{qty}")
            lines.append("")

    pantry = state.get("pantry") or []
    if pantry:
        lines.extend(["### Garde-manger (en stock)", "", ", ".join(str(x) for x in pantry), ""])

    daily_logs = state.get("dailyLogs") or {}
    if daily_logs:
        lines.extend(
            [
                "### Suivi quotidien",
                "",
                "| Date | Poids (kg) | Sommeil (h) | Énergie (/10) | Eau (L) | Extras (kcal) |",
                "| :--- | :--- | :--- | :--- | :--- | :--- |",
            ]
        )
        for date_key in sorted(daily_logs.keys(), reverse=True)[:14]:
            log = daily_logs[date_key]
            w = f"{log['weightKg']}" if log.get("weightKg") is not None else "—"
            sl = f"{log['sleepHours']}" if log.get("sleepHours") is not None else "—"
            en = f"{log['energy']}" if log.get("energy") is not None else "—"
            water_l = f"{(float(log.get('waterMl') or 0) / 1000.0):.2f}"
            extras_kcal = sum(int(round(float(x.get("kcal") or 0))) for x in (log.get("extras") or []))
            lines.append(f"| `{date_key}` | {w} | {sl} | {en} | {water_l} | {extras_kcal} |")
        lines.append("")

    week_history = state.get("weekHistory") or []
    if week_history:
        lines.extend(
            [
                "### Historique des semaines",
                "",
                "| Semaine | Moy. kcal | Cible | Prot. (g) | Adhérence | Poids moy. |",
                "| :--- | :--- | :--- | :--- | :--- | :--- |",
            ]
        )
        for wk in week_history[:12]:
            wp = f"{wk['avgWeightKg']} kg" if wk.get("avgWeightKg") is not None else "—"
            lines.append(
                f"| `{wk.get('weekId', '')}` | {wk.get('avgKcal', 0)} | {wk.get('targetKcal', 0)} | "
                f"{wk.get('avgP', 0)} | {wk.get('adherencePct', 0)} % | {wp} |"
            )
        lines.append("")

    lines.append(PLANNING_END)
    return "\n".join(lines).replace("\n\n\n", "\n\n")


def _update_recipes_readme_index(root: Path) -> None:
    recipes_dir = root / RECIPES_DIR_REL
    readme_path = recipes_dir / "README.md"
    if not readme_path.is_file():
        return
    existing = readme_path.read_text(encoding="utf-8")
    block = _build_auto_index_block(recipes_dir, root)
    pat = re.compile(re.escape(AUTO_INDEX_START) + r".*?" + re.escape(AUTO_INDEX_END), flags=re.DOTALL)
    if AUTO_INDEX_START in existing and AUTO_INDEX_END in existing:
        updated = pat.sub(lambda _: block, existing, count=1)
    else:
        updated = existing.rstrip() + "\n\n" + block + "\n"
    readme_path.write_text(updated, encoding="utf-8", newline="\n")


def write_state_to_vault(
    root: Path,
    state: dict[str, Any],
    today: dt.date | None = None,
) -> dict[str, int]:
    """Write profile, recipe notes, planning summary, auto-index, and build mirror."""
    today_iso = (today or dt.date.today()).isoformat()
    norm_state = _normalize_state(state)

    profile_path = root / PROFILE_REL
    profile_path.parent.mkdir(parents=True, exist_ok=True)
    existing_profile = profile_path.read_text(encoding="utf-8") if profile_path.is_file() else None
    profile_path.write_text(_render_profile_file(existing_profile, norm_state, today_iso), encoding="utf-8", newline="\n")

    recipes_dir = root / RECIPES_DIR_REL
    recipes_dir.mkdir(parents=True, exist_ok=True)

    # Map existing recipe_id -> file path to avoid duplicate files on title changes
    existing_by_id: dict[str, Path] = {}
    for md_path in sorted(recipes_dir.glob("*.md")):
        if md_path.name == "README.md":
            continue
        fm, _, _ = parse_frontmatter(md_path.read_text(encoding="utf-8"))
        rid = str(fm.get("recipe_id") or "").strip()
        if rid:
            existing_by_id[rid] = md_path

    deleted_set = set(norm_state.get("deletedRecipes") or [])
    removed = 0
    for rid in deleted_set:
        path = existing_by_id.pop(rid, None)
        if path and path.is_file():
            path.unlink()
            removed += 1

    recipe_stems: dict[str, str] = {}
    written = 0
    for rid, recipe in sorted(norm_state["recipes"].items()):
        if rid in deleted_set:
            continue
        target_path = existing_by_id.get(rid)
        if target_path is None:
            stem = slugify_snake(rid)
            target_path = recipes_dir / f"{stem}.md"
        recipe_stems[rid] = target_path.stem
        content = render_recipe_note(recipe, updated_iso=norm_state["updatedAt"])
        if not target_path.is_file() or target_path.read_text(encoding="utf-8") != content:
            target_path.write_text(content, encoding="utf-8", newline="\n")
            written += 1

    _update_recipes_readme_index(root)

    planning_path = root / PLANNING_REL
    planning_block = _render_planning_block(norm_state, recipe_stems)
    if planning_path.is_file():
        existing_plan = planning_path.read_text(encoding="utf-8")
        if PLANNING_START in existing_plan and PLANNING_END in existing_plan:
            pat = re.compile(re.escape(PLANNING_START) + r".*?" + re.escape(PLANNING_END), flags=re.DOTALL)
            updated_plan = pat.sub(lambda _: planning_block, existing_plan, count=1)
            updated_plan = re.sub(
                r"^(updated:\s*)\d{4}-\d{2}-\d{2}\s*$",
                rf"\g<1>{today_iso}",
                updated_plan,
                count=1,
                flags=re.MULTILINE,
            )
        else:
            updated_plan = existing_plan.rstrip() + "\n\n" + planning_block + "\n"
    else:
        updated_plan = (
            "---\n"
            'title: "Planning repas hebdomadaire"\n'
            "domain: prive\n"
            "category: sport-nutrition\n"
            "type: suivi\n"
            "status: en-cours\n"
            "tags: [nutrition, planning, meal-prep, daily-cuisine]\n"
            f"updated: {today_iso}\n"
            "---\n\n"
            "# Planning repas hebdomadaire\n\n"
            f"{planning_block}\n\n"
            "## Connexions\n\n"
            "- [[03_VIE_PRIVEE/Sport_Nutrition/README|Sport & Nutrition]]\n"
            "- [[03_VIE_PRIVEE/Sport_Nutrition/profil_nutrition|Profil nutritionnel]]\n"
            "- [[03_VIE_PRIVEE/Sport_Nutrition/recettes/README|Index des recettes]]\n"
        )
    planning_path.write_text(updated_plan, encoding="utf-8", newline="\n")
    _save_mirror(root, norm_state)
    return {"recipes_written": written, "recipes_removed": removed}


def _github_api(token: str, path: str, method: str = "GET", payload: dict[str, Any] | None = None) -> Any:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(
        "https://api.github.com" + path,
        data=data,
        method=method,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "second-cerveau-sync-nutrition",
            **({"Content-Type": "application/json"} if payload is not None else {}),
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _find_gist_id(token: str) -> str:
    for page in range(1, 11):
        items = _github_api(token, f"/gists?per_page=100&page={page}")
        for g in items:
            if isinstance(g, dict) and GIST_FILE in (g.get("files") or {}):
                return str(g["id"])
        if len(items) < 100:
            break
    return ""


def sync_with_gist(root: Path, token: str, gist_id: str = "") -> tuple[str, dict[str, Any]]:
    """Bidirectionally merge the Obsidian vault with the secret GitHub Gist daily-cuisine.json."""
    resolved_id = gist_id.strip() or _find_gist_id(token)
    remote_text = ""
    remote_state = None

    if resolved_id:
        gist = _github_api(token, f"/gists/{resolved_id}")
        file_obj = (gist.get("files") or {}).get(GIST_FILE)
        if file_obj:
            if file_obj.get("truncated") and file_obj.get("raw_url"):
                with urllib.request.urlopen(str(file_obj["raw_url"]), timeout=20) as resp:
                    remote_text = resp.read().decode("utf-8")
            else:
                remote_text = str(file_obj.get("content") or "")
            if remote_text.strip():
                remote_state = _normalize_state(json.loads(remote_text))

    local_state = build_state_from_vault(root)
    merged = merge_states(local_state, remote_state) if remote_state else local_state
    write_state_to_vault(root, merged)

    serialized = json.dumps(merged, ensure_ascii=False, indent=2)
    files_payload = {GIST_FILE: {"content": serialized}}
    if not resolved_id:
        created = _github_api(
            token,
            "/gists",
            method="POST",
            payload={
                "description": "Daily Cuisine — Nutrition, planning et recettes",
                "public": False,
                "files": files_payload,
            },
        )
        resolved_id = str(created["id"])
    elif serialized != remote_text:
        _github_api(token, f"/gists/{resolved_id}", method="PATCH", payload={"files": files_payload})

    return resolved_id, merged


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Synchronise les notes Sport & Nutrition Obsidian avec daily-cuisine.json / GitHub Gist."
    )
    parser.add_argument("--root", type=Path, default=REPO_ROOT, help="Racine du coffre Obsidian")
    parser.add_argument("--refresh", action="store_true", help="Met à jour les blocs NEEDS/PLANNING et build/daily-cuisine.json")
    parser.add_argument("--no-remote", action="store_true", help="Rester 100 %% hors-ligne même si un token Gist est présent")
    parser.add_argument("--import-file", type=Path, help="Importer un fichier daily-cuisine.json dans le coffre")
    parser.add_argument("--export", type=Path, help="Exporter l'état du coffre vers un fichier JSON")
    parser.add_argument("--gist", action="store_true", help="Synchroniser avec le GitHub Gist privé")
    args = parser.parse_args()

    root = args.root.resolve()
    token = os.environ.get("DAILY_CUISINE_GIST_TOKEN") or os.environ.get("GITHUB_GIST_TOKEN") or ""
    gist_id = os.environ.get("DAILY_CUISINE_GIST_ID") or ""

    if args.import_file:
        incoming = _normalize_state(json.loads(args.import_file.read_text(encoding="utf-8")))
        local = build_state_from_vault(root)
        merged = merge_states(local, incoming)
        stats = write_state_to_vault(root, merged)
        print(
            f"Import terminé ({args.import_file}) : "
            f"{stats['recipes_written']} recette(s) écrite(s), {stats['recipes_removed']} supprimée(s)."
        )
        return 0

    if args.export:
        state = build_state_from_vault(root)
        args.export.parent.mkdir(parents=True, exist_ok=True)
        args.export.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        print(f"Export JSON écrit : {args.export} ({len(state['recipes'])} recettes)")
        return 0

    if args.gist:
        if not token:
            print(
                "ERREUR : Variable d'environnement DAILY_CUISINE_GIST_TOKEN absente. "
                "Définissez-la (permission Gists lecture/écriture uniquement) puis relancez.",
                file=sys.stderr,
            )
            return 1
        try:
            resolved_id, merged = sync_with_gist(root, token, gist_id)
            print(f"Synchro Gist réussie ({resolved_id}) : {len(merged['recipes'])} recettes actives.")
            return 0
        except (urllib.error.URLError, json.JSONDecodeError, OSError) as exc:
            print(f"ERREUR synchro Gist : {exc}", file=sys.stderr)
            return 1

    # Mode --refresh (par défaut)
    if token and not args.no_remote:
        try:
            resolved_id, merged = sync_with_gist(root, token, gist_id)
            print(f"Refresh + synchro Gist réussis ({resolved_id}) : {len(merged['recipes'])} recettes actives.")
            return 0
        except (urllib.error.URLError, json.JSONDecodeError, OSError) as exc:
            print(f"AVERTISSEMENT synchro Gist ignorée ({exc}), passage en mode local.", file=sys.stderr)

    state = build_state_from_vault(root)
    write_state_to_vault(root, state)
    print(f"Refresh nutrition local OK : {len(state['recipes'])} recettes -> {to_posix_rel(root / MIRROR_REL, root)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
