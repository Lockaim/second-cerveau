---
title: "Recettes — Index"
domain: prive
category: sport-nutrition
type: suivi
status: revise
tags: [recette, nutrition, sans-lactose, index]
updated: 2026-12-29
---

# Recettes

Bibliothèque structurée synchronisée avec la PWA **Daily Cuisine** (`daily-cuisine.json`). Chaque note utilise `type: recette` et est vérifiée automatiquement par `validate_brain.py` (allergènes + cohérence `4P + 4G + 9L` à ±3 %).

## Catalogue

<!-- AUTO-INDEX:START -->
- [[03_VIE_PRIVEE/Sport_Nutrition/recettes/boeuf_bolo|Bœuf haché bolognaise + pâtes complètes + brocolis]]
- [[03_VIE_PRIVEE/Sport_Nutrition/recettes/colin_riz|Colin citron-aneth + riz + haricots verts]]
- [[03_VIE_PRIVEE/Sport_Nutrition/recettes/fruit_olea|Fruit de saison + oléagineux]]
- [[03_VIE_PRIVEE/Sport_Nutrition/recettes/pancakes|Pancakes protéinés avoine & banane]]
- [[03_VIE_PRIVEE/Sport_Nutrition/recettes/porc_moutarde|Porc moutarde + patate douce + épinards]]
- [[03_VIE_PRIVEE/Sport_Nutrition/recettes/porc_soja|Porc sauce soja + riz + épinards]]
- [[03_VIE_PRIVEE/Sport_Nutrition/recettes/poulet_champi|Poulet crème de soja & champignons + riz + haricots verts]]
- [[03_VIE_PRIVEE/Sport_Nutrition/recettes/saumon_patate|Pavé de saumon + patate douce + épinards & carottes]]
- [[03_VIE_PRIVEE/Sport_Nutrition/recettes/thon_olives|Thon aux olives + semoule + carottes, concombre & avocat]]
- [[03_VIE_PRIVEE/Sport_Nutrition/recettes/yaourt_soja|Yaourt soja, flocons et cacahuète]]
<!-- AUTO-INDEX:END -->

## Vue dynamique

```dataview
TABLE portions AS "Portions", kcal AS "kcal", proteines AS "P (g)", storage AS "Stockage", updated
FROM "03_VIE_PRIVEE/Sport_Nutrition/recettes"
WHERE type = "recette"
SORT title ASC
```

## Connexions

- [[03_VIE_PRIVEE/Sport_Nutrition/README|Sport & Nutrition]]
- [[03_VIE_PRIVEE/Sport_Nutrition/profil_nutrition|Profil nutritionnel]]
- [[03_VIE_PRIVEE/Sport_Nutrition/planning_hebdo|Planning hebdomadaire]]
- [[99_SYSTEM/templates/tpl_recette|Template recette]]
