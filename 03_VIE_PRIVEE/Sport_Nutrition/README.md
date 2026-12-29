---
title: "Sport_Nutrition — Index"
domain: prive
category: sport-nutrition
type: suivi
status: revise
tags: [sport, nutrition, sans-lactose, meal-prep, index]
updated: 2026-11-24
---

# Sport_Nutrition

Programmation d'entraînement, suivi des charges, recettes structurées et plans alimentaires **sans lactose**, **sans courgettes/courges** et **sans poivrons/piments/paprika** (**concombre et whey autorisés**). Synchronisé avec la PWA **Daily Cuisine** via `99_SYSTEM/scripts/sync_nutrition.py`.

## Suivis actifs


<!-- AUTO-INDEX:START -->
- [[03_VIE_PRIVEE/Sport_Nutrition/recettes/README|recettes]]
- [[03_VIE_PRIVEE/Sport_Nutrition/bloc_hypertrophie_nutrition_s1|Bloc Hypertrophie & Plan Nutritionnel Semaine 1]]
- [[03_VIE_PRIVEE/Sport_Nutrition/planning_hebdo|Planning repas hebdomadaire]]
- [[03_VIE_PRIVEE/Sport_Nutrition/profil_nutrition|Profil nutritionnel & Garde-fou alimentaire]]
<!-- AUTO-INDEX:END -->
## Outils et règles

- Profil & garde-fou (source de vérité) : [[03_VIE_PRIVEE/Sport_Nutrition/profil_nutrition|profil_nutrition]]
- Planning & courses synchronisés : [[03_VIE_PRIVEE/Sport_Nutrition/planning_hebdo|planning_hebdo]]
- Bibliothèque de recettes : [[03_VIE_PRIVEE/Sport_Nutrition/recettes/README|recettes]]
- Templates : [[99_SYSTEM/templates/tpl_sport_nutrition|tpl_sport_nutrition]] · [[99_SYSTEM/templates/tpl_recette|tpl_recette]]
- Skill : [[99_SYSTEM/skills/skill-ops-perso|Skill Ops & Perso]]

## Vue dynamique

```dataview
TABLE type, ("<span class=\"status-badge status-" + default(status, "archive") + "\">" + default(status, "-") + "</span>") AS status, updated
WHERE file.folder = this.file.folder AND file.name != "README"
SORT updated DESC
```

## Connexions

- [[03_VIE_PRIVEE/README|Vie Privée]]
- [[DASHBOARD|Tableau de bord]]
