<%*
const folderPath = tp.file.folder(true) || "";
const parts = folderPath.split("/").filter(Boolean);
const domainMap = {
  "01_SCOLAIRE": "scolaire",
  "02_ASSOCIATIF": "associatif",
  "03_VIE_PRIVEE": "prive",
};
const domain = domainMap[parts[0]] || "prive";
const catMap = {
  "RaiseYourVoice": "raise-your-voice",
  "STAFF_COM": "staff-com",
  "Projet_OCR": "projet-ocr",
  "Sport_Nutrition": "sport-nutrition",
  "Mobilite_Admin": "mobilite-admin",
  "Projets_Perso": "projets-perso",
};
const rawParent = parts.length > 0 ? parts[parts.length - 1] : "sport-nutrition";
const category = catMap[rawParent] || rawParent
  .replace(/^\d+_/, "")
  .normalize("NFD")
  .replace(/[\u0300-\u036f]/g, "")
  .replace(/([a-z])([A-Z])/g, "$1-$2")
  .replace(/[_\s]+/g, "-")
  .toLowerCase();

let rawTitle = tp.file.title || "Suivi Sport & Nutrition";
if (/^(Untitled|Sans titre)/i.test(rawTitle)) {
  const prompted = await tp.system.prompt("Titre du suivi Sport & Nutrition :", "");
  if (prompted && prompted.trim()) {
    rawTitle = prompted.trim();
  }
}
const safeTitle = rawTitle.replace(/\\/g, "\\\\").replace(/"/g, '\\"');
const slug = rawTitle
  .normalize("NFD")
  .replace(/[\u0300-\u036f]/g, "")
  .toLowerCase()
  .replace(/[^a-z0-9]+/g, "_")
  .replace(/^_+|_+$/g, "") || "suivi_sport_nutrition";
if (slug !== tp.file.title) {
  await tp.file.rename(slug);
}
-%>
---
title: "<% safeTitle %>"
domain: <% domain %>
category: <% category %>
type: suivi
status: en-cours
tags: [sport, nutrition, sans-lactose, meal-prep]
updated: <% tp.date.now("YYYY-MM-DD") %>
---

# <% rawTitle %>

> [!WARNING] Contraintes alimentaires strictes (NON NÉGOCIABLES)
> - **100 % SANS LACTOSE** : aucun lait animal, crème, beurre classique, fromage laitier, yaourt laitier ou whey concentrée contenant du lactose. Privilégier boissons végétales enrichies, huiles végétales, œufs, viandes/poissons, légumineuses ou isolat végétal.
> - **ZÉRO COURGETTE · ZÉRO POIVRON** : exclure totalement courgettes et poivrons (frais, cuits, surgelés, ratatouille, mélanges préparés ou épices à base de poivron doux/paprika si sensible — préférer épices pures vérifiées).

---

## 1. Objectifs du bloc et constantes

- **Objectif** : prise de masse maîtrisée / maintien / recomposition.
- **Cible journalière** : `XXXX kcal` — Protéines : `XXX g` | Glucides : `XXX g` | Lipides : `XXX g`.
- **Volume hebdomadaire** : X séances (ex. Upper / Lower ou Push / Pull / Legs).

---

## 2. Programmation et surcharge progressive

| Séance | Exercice | Séries × Reps | Charge (kg) | RIR / RPE | Règle de progression |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Séance A | Exercice polyarticulaire 1 | 4 × 6–8 | - | RIR 2 | +2,5 kg si 4×8 validé |
| Séance A | Exercice accessoire 1 | 3 × 10–12 | - | RIR 1–2 | +1 rep par séance puis charge |

---

## 3. Suivi des performances et récupération

| Date | Poids matin (kg) | Sommeil (h) | Énergie (/10) | Séance & PR / Remarques |
| :--- | :--- | :--- | :--- | :--- |
| `YYYY-MM-DD` | - | - | - | - |

---

## 4. Plan alimentaire & Meal-Prep (Sans lactose · Sans courgettes · Sans poivrons)

| Repas | Composition détaillée (ingrédients vérifiés) | Protéines (g) | Glucides (g) | Lipides (g) | Énergie (kcal) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Petit-déjeuner | À compléter | 0 | 0 | 0 | 0 |
| Déjeuner | À compléter | 0 | 0 | 0 | 0 |
| Collation | À compléter | 0 | 0 | 0 | 0 |
| Dîner | À compléter | 0 | 0 | 0 | 0 |
| **TOTAL** | **Contrôle cohérence ($4P + 4G + 9L$)** | **0** | **0** | **0** | **0** |

---

## 5. Liste de courses & Batch cooking

- [ ] Protéines (œufs, volaille, poisson, tofu/tempeh, protéines végétales sans lactose).
- [ ] Glucides (riz basmati, flocons d'avoine, patate douce, pâtes, fruits).
- [ ] Légumes validés (brocolis, haricots verts, épinards, carottes, champignons, aubergines, concombres — **aucune courgette, aucun poivron**).
- [ ] Lipides (huile d'olive, noix, amandes, avocat, chocolat noir sans lait).

---

## Connexions

- [[03_VIE_PRIVEE/Sport_Nutrition/README|Sport & Nutrition]]
- [[99_SYSTEM/skills/skill-ops-perso|Skill Ops & Perso — Règles nutritionnelles]]
- [[99_SYSTEM/templates/README|Catalogue des templates]]
