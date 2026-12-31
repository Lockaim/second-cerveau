"""Tests for nutrition_utils, sync_nutrition, [NUTRITION] validation, and dashboard integration."""

from __future__ import annotations

import shutil
from pathlib import Path

import build_dashboard
import nutrition_utils
import sync_nutrition
import validate_brain

REPO_ROOT = Path(__file__).resolve().parents[1]


def _setup_minimal_sport_vault(tmp_path: Path) -> Path:
    sport_dir = tmp_path / "03_VIE_PRIVEE" / "Sport_Nutrition"
    rec_dir = sport_dir / "recettes"
    rec_dir.mkdir(parents=True, exist_ok=True)
    (sport_dir / "README.md").write_text(
        "---\n"
        'title: "Sport_Nutrition"\n'
        "domain: prive\n"
        "category: sport-nutrition\n"
        "type: suivi\n"
        "status: revise\n"
        "tags: [sport, nutrition]\n"
        "updated: 2026-12-29\n"
        "---\n\n"
        "# Sport_Nutrition\n\n"
        "- [[03_VIE_PRIVEE/Sport_Nutrition/profil_nutrition|Profil]]\n"
        "- [[03_VIE_PRIVEE/Sport_Nutrition/planning_hebdo|Planning]]\n"
        "- [[03_VIE_PRIVEE/Sport_Nutrition/recettes/README|Recettes]]\n",
        encoding="utf-8",
    )
    (rec_dir / "README.md").write_text(
        "---\n"
        'title: "Recettes"\n'
        "domain: prive\n"
        "category: sport-nutrition\n"
        "type: suivi\n"
        "status: revise\n"
        "tags: [recette, index]\n"
        "updated: 2026-12-29\n"
        "---\n\n"
        "# Recettes\n\n"
        "<!-- AUTO-INDEX:START -->\n<!-- AUTO-INDEX:END -->\n\n"
        "- [[03_VIE_PRIVEE/Sport_Nutrition/README|Sport]]\n",
        encoding="utf-8",
    )
    (tmp_path / "DASHBOARD.md").write_text(
        "---\n"
        'title: "Dashboard"\n'
        "domain: prive\n"
        "category: systeme\n"
        "type: suivi\n"
        "status: revise\n"
        "tags: [dashboard]\n"
        "updated: 2026-12-29\n"
        "---\n\n"
        "# Dashboard\n\n"
        "<!-- STATS:START -->\n<!-- STATS:END -->\n",
        encoding="utf-8",
    )
    skill_dir = tmp_path / "99_SYSTEM" / "skills"
    skill_dir.mkdir(parents=True, exist_ok=True)
    (skill_dir / "skill-ops-perso.md").write_text(
        "---\n"
        'title: "Skill Ops"\n'
        "domain: prive\n"
        "category: ops-perso\n"
        "type: suivi\n"
        "status: revise\n"
        "tags: [skill]\n"
        "updated: 2026-12-29\n"
        "---\n\n"
        "# Skill Ops\n",
        encoding="utf-8",
    )
    return sport_dir


def test_compute_needs_matches_alimentation() -> None:
    m = nutrition_utils.compute_needs(
        {"sex": "m", "age": 22, "heightCm": 175, "weightKg": 73.5, "pal": 1.55, "goal": 1}
    )
    assert m is not None
    assert round(m["bmr"]) == 1724
    assert round(m["tdee"]) == round(1724 * 1.55)
    assert len(m["micros"]) == 14
    assert round(m["p"]) == round(1.6 * 73.5)

    f_lut = nutrition_utils.compute_needs(
        {"sex": "f", "age": 25, "heightCm": 165, "weightKg": 60, "pal": 1.375, "goal": 1, "cyclePhase": "lut"}
    )
    assert f_lut is not None
    base_bmr = 10 * 60 + 6.25 * 165 - 5 * 25 - 161
    assert abs(f_lut["cycleAdj"] - base_bmr * 0.08) < 0.01

    floored_m = nutrition_utils.compute_needs(
        {"sex": "m", "age": 40, "heightCm": 150, "weightKg": 42, "pal": 1.2, "goal": 0.85}
    )
    assert floored_m is not None
    assert floored_m["floored"] is True
    assert floored_m["target"] == 1500.0

    floored_f = nutrition_utils.compute_needs(
        {"sex": "f", "age": 16, "heightCm": 155, "weightKg": 40, "pal": 1.2, "goal": 0.85}
    )
    assert floored_f is not None
    assert floored_f["underAge"] is True
    assert floored_f["floored"] is True
    assert floored_f["target"] == 1200.0


def test_find_excluded_hits_cucumber_and_whey_allowed() -> None:
    assert "concombre" not in nutrition_utils.DEFAULT_EXCL
    assert "whey" in nutrition_utils.DEFAULT_WHITE

    assert nutrition_utils.find_excluded_hits("Concombre frais, whey vanille, boisson d'avoine") == []
    assert nutrition_utils.find_excluded_hits("Beurre de cacahuète, crème de soja, yaourt au soja") == []

    assert "beurre" in nutrition_utils.find_excluded_hits("Beurre doux")
    assert "crème liquide" in nutrition_utils.find_excluded_hits("Crème liquide entière")
    assert "courgette" in nutrition_utils.find_excluded_hits("Courgettes rôties")
    hits = nutrition_utils.find_excluded_hits("Poivron rouge et paprika")
    assert "poivron" in hits and "paprika" in hits


def test_macro_coherence_check() -> None:
    ok, comp, diff = nutrition_utils.check_macro_coherence(690, 42, 72, 26, tolerance=0.03)
    assert ok is True and round(comp) == 690 and diff == 0.0

    bad, _, bad_diff = nutrition_utils.check_macro_coherence(400, 42, 72, 26, tolerance=0.03)
    assert bad is False and bad_diff > 0.03


def test_roundtrip_import_and_build_state(tmp_path: Path) -> None:
    _setup_minimal_sport_vault(tmp_path)
    source = sync_nutrition.build_state_from_vault(
        REPO_ROOT,
        base_state=sync_nutrition._empty_state("2026-12-29T00:00:00.000Z"),
    )
    source["meals"]["0_0"] = {
        "id": "m-0-0",
        "recipeId": "pancakes",
        "portions": 1,
        "storage": "minute",
        "status": "todo",
        "datePrep": None,
    }
    source["shopping"] = [
        {
            "id": "s-1",
            "group": "Féculents & légumes",
            "name": "Concombre",
            "qty": "1",
            "done": False,
            "auto": False,
            "updatedAt": "2026-12-29T00:00:00.000Z",
        }
    ]
    stats = sync_nutrition.write_state_to_vault(tmp_path, source)
    assert stats["recipes_written"] == 10
    assert (tmp_path / nutrition_utils.PROFILE_REL).is_file()
    assert (tmp_path / nutrition_utils.PLANNING_REL).is_file()

    rebuilt = sync_nutrition.build_state_from_vault(tmp_path)
    assert len(rebuilt["recipes"]) == 10
    pancakes = rebuilt["recipes"]["pancakes"]
    assert any("Whey" in ing["name"] for ing in pancakes["ingredients"])
    assert len(pancakes["steps"][0]["ingredients"]) == 6
    assert pancakes["nutritionPerPortion"] == {"kcal": 420, "p": 33, "c": 49, "f": 10}

    thon = rebuilt["recipes"]["thon-olives"]
    assert any("Concombre" in ing["name"] for ing in thon["ingredients"])

    # Clean dashboard integration
    build_dashboard.generate_dashboard(tmp_path)
    dash = (tmp_path / "DASHBOARD.md").read_text(encoding="utf-8")
    assert "Nutrition (cible / recettes)" in dash
    assert "10 recettes" in dash

    # Clean validation with 0 errors
    assert validate_brain.validate_vault(tmp_path, strict_inbox=True, quiet=True) == 0


def test_merge_states_concurrent_and_tombstones() -> None:
    local = sync_nutrition._empty_state("2026-12-29T12:00:00.000Z")
    local["recipes"]["rec-a"] = {"id": "rec-a", "title": "A", "updatedAt": "2026-12-29T12:00:00.000Z"}
    local["deletedRecipes"] = ["rec-del"]
    local["shopping"] = [{"id": "s1", "name": "Concombre", "updatedAt": "2026-12-29T12:00:00.000Z"}]
    local["deletedShopping"] = ["s-del"]

    remote = sync_nutrition._empty_state("2026-12-29T11:30:00.000Z")
    remote["recipes"]["rec-b"] = {"id": "rec-b", "title": "B", "updatedAt": "2026-12-29T11:30:00.000Z"}
    remote["recipes"]["rec-del"] = {"id": "rec-del", "title": "Del", "updatedAt": "2026-12-29T11:00:00.000Z"}
    remote["shopping"] = [
        {"id": "s2", "name": "Whey", "updatedAt": "2026-12-29T11:30:00.000Z"},
        {"id": "s-del", "name": "Old", "updatedAt": "2026-12-29T11:00:00.000Z"},
    ]

    merged = sync_nutrition.merge_states(local, remote)
    assert "rec-a" in merged["recipes"] and "rec-b" in merged["recipes"]
    assert "rec-del" not in merged["recipes"]
    shop_ids = {i["id"] for i in merged["shopping"]}
    assert shop_ids == {"s1", "s2"}


def test_validate_nutrition_rejects_allergen_and_bad_macros(tmp_path: Path) -> None:
    sport_dir = _setup_minimal_sport_vault(tmp_path)
    sync_nutrition.write_state_to_vault(tmp_path, sync_nutrition._empty_state("2026-12-29T00:00:00.000Z"))

    # Copy existing bloc_hypertrophie_nutrition_s1.md to verify no false positives
    bloc_src = REPO_ROOT / "03_VIE_PRIVEE" / "Sport_Nutrition" / "bloc_hypertrophie_nutrition_s1.md"
    if bloc_src.is_file():
        shutil.copy2(bloc_src, sport_dir / "bloc_hypertrophie_nutrition_s1.md")

    bad_recipe = sport_dir / "recettes" / "bad_recipe.md"
    bad_recipe.write_text(
        nutrition_utils.render_recipe_note(
            {
                "id": "bad-recipe",
                "title": "Gratin de courgette au beurre",
                "portions": 1,
                "prepMin": 5,
                "cookMin": 10,
                "storage": "frigo",
                "nutritionPerPortion": {"kcal": 200, "p": 30, "c": 40, "f": 20},
                "ingredients": [
                    {"name": "Beurre", "q": 20, "u": "g", "group": "Sans lactose & épicerie"},
                    {"name": "Courgette", "q": 100, "u": "g", "group": "Féculents & légumes"},
                ],
                "steps": [{"text": "Cuire 10 min.", "ingredients": []}],
            }
        ),
        encoding="utf-8",
    )
    sync_nutrition._update_recipes_readme_index(tmp_path)
    loaded_notes, _ = __import__("brain_utils").load_vault_notes(tmp_path)
    errs = nutrition_utils.validate_nutrition_notes(tmp_path, loaded_notes)
    assert any("beurre" in e.lower() for e in errs)
    assert any("courgette" in e.lower() for e in errs)
    assert any("macros incohérentes" in e.lower() for e in errs)
    assert not any("bloc_hypertrophie_nutrition_s1.md" in e for e in errs)
    assert validate_brain.validate_vault(tmp_path, strict_inbox=True, quiet=True) == 1


def test_v2_daily_logs_history_and_pantry(tmp_path: Path) -> None:
    _setup_minimal_sport_vault(tmp_path)
    local = sync_nutrition._empty_state("2026-12-30T12:00:00.000Z")
    local["pantry"] = ["huile d'olive", "moutarde"]
    local["shopGroupOrder"] = ["Féculents & légumes", "Protéines & poisson"]
    local["dailyLogs"] = {
        "2026-12-30": {
            "date": "2026-12-30",
            "weightKg": 73.2,
            "sleepHours": 7.5,
            "energy": 8,
            "waterMl": 1750,
            "extras": [{"id": "ex1", "label": "Shaker whey", "kcal": 120, "p": 24, "c": 2, "f": 1.5}],
            "updatedAt": "2026-12-30T12:00:00.000Z",
        }
    }
    local["weekHistory"] = [
        {
            "weekId": "2026-W53",
            "archivedAt": "2026-12-30T12:00:00.000Z",
            "avgKcal": 2510,
            "targetKcal": 2672,
            "avgP": 148,
            "adherencePct": 85,
            "avgWeightKg": 73.2,
        }
    ]

    remote = sync_nutrition._empty_state("2026-12-30T10:00:00.000Z")
    remote["dailyLogs"] = {
        "2026-12-29": {
            "date": "2026-12-29",
            "weightKg": 73.5,
            "sleepHours": 8,
            "energy": 8.5,
            "waterMl": 2250,
            "extras": [],
            "updatedAt": "2026-12-29T20:00:00.000Z",
        }
    }
    remote["weekHistory"] = [
        {
            "weekId": "2026-W52",
            "archivedAt": "2026-12-27T20:00:00.000Z",
            "avgKcal": 2430,
            "targetKcal": 2672,
            "avgP": 140,
            "adherencePct": 80,
            "avgWeightKg": 73.6,
        }
    ]

    merged = sync_nutrition.merge_states(local, remote)
    assert set(merged["dailyLogs"].keys()) == {"2026-12-29", "2026-12-30"}
    assert [w["weekId"] for w in merged["weekHistory"]] == ["2026-W53", "2026-W52"]
    assert merged["pantry"] == ["huile d'olive", "moutarde"]
    assert merged["shopGroupOrder"] == ["Féculents & légumes", "Protéines & poisson"]

    sync_nutrition.write_state_to_vault(tmp_path, merged)
    planning = (tmp_path / nutrition_utils.PLANNING_REL).read_text(encoding="utf-8")
    assert "### Garde-manger (en stock)" in planning
    assert "### Suivi quotidien" in planning
    assert "| `2026-12-30` | 73.2 | 7.5 | 8 | 1.75 | 120 |" in planning
    assert "### Historique des semaines" in planning
    assert "| `2026-W53` | 2510 | 2672 | 148 | 85 % | 73.2 kg |" in planning
    assert validate_brain.validate_vault(tmp_path, strict_inbox=True, quiet=True) == 0
