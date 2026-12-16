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

Programmation d'entraînement, suivi des charges et plans alimentaires strictement **sans lactose**, **sans courgettes** et **sans poivrons**.

## Suivis actifs


<!-- AUTO-INDEX:START -->
- [[03_VIE_PRIVEE/Sport_Nutrition/bloc_hypertrophie_nutrition_s1|Bloc Hypertrophie & Plan Nutritionnel Semaine 1]]
<!-- AUTO-INDEX:END -->
## Outils et règles

- Template : [[99_SYSTEM/templates/tpl_sport_nutrition|tpl_sport_nutrition]]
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
