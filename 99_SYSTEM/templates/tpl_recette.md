<%*
let rawTitle = tp.file.title || "Nouvelle recette";
if (/^(Untitled|Sans titre)/i.test(rawTitle)) {
  const prompted = await tp.system.prompt("Titre de la recette :", "");
  if (prompted && prompted.trim()) rawTitle = prompted.trim();
}
const safeTitle = rawTitle.replace(/\\/g, "\\\\").replace(/"/g, '\\"');
const slug = rawTitle
  .normalize("NFD")
  .replace(/[\u0300-\u036f]/g, "")
  .toLowerCase()
  .replace(/[^a-z0-9]+/g, "_")
  .replace(/^_+|_+$/g, "") || "nouvelle_recette";
const recipeId = slug.replace(/_/g, "-");
if (slug !== tp.file.title) await tp.file.rename(slug);
-%>
---
title: "<% safeTitle %>"
domain: prive
category: sport-nutrition
type: recette
status: en-cours
tags: [recette, nutrition, sans-lactose, meal-prep]
updated: <% tp.date.now("YYYY-MM-DD") %>
recipe_id: "<% recipeId %>"
portions: 1
prep_min: 10
cook_min: 15
storage: frigo
kcal: 0
proteines: 0
glucides: 0
lipides: 0
synced_at: "<% tp.date.now("YYYY-MM-DD") %>T00:00:00.000Z"
---

# <% rawTitle %>

> Portions : **1** · Préparation : **10 min** · Cuisson : **15 min** · Stockage : **Frigo**
> Contraintes : **concombre autorisé**, **whey autorisée**, **0 lactose**, **0 courgette/courge**, **0 poivron/piment/paprika**.

## Ingrédients

| Ingrédient | Quantité | Unité | Rayon |
| :--- | :--- | :--- | :--- |
| Poulet (dés) | 150 | g | Protéines & poisson |

## Étapes

1. Préparez et cuisez les ingrédients 10 min à feu moyen. <!-- ings: Poulet (dés) -->

<!-- RELATED:LOCKED -->

## Connexions

- [[03_VIE_PRIVEE/Sport_Nutrition/recettes/README|Index des recettes]]
- [[03_VIE_PRIVEE/Sport_Nutrition/planning_hebdo|Planning hebdomadaire]]
- [[03_VIE_PRIVEE/Sport_Nutrition/profil_nutrition|Profil nutritionnel]]
