<%*
const folderPath = tp.file.folder(true) || "";
const parts = folderPath.split("/").filter(Boolean);
const domainMap = {
  "01_SCOLAIRE": "scolaire",
  "02_ASSOCIATIF": "associatif",
  "03_VIE_PRIVEE": "prive",
};
const domain = domainMap[parts[0]] || "scolaire";
const catMap = {
  "RaiseYourVoice": "raise-your-voice",
  "STAFF_COM": "staff-com",
  "Projet_OCR": "projet-ocr",
  "Sport_Nutrition": "sport-nutrition",
  "Mobilite_Admin": "mobilite-admin",
  "Projets_Perso": "projets-perso",
};
const rawParent = parts.length > 0 ? parts[parts.length - 1] : "maths";
const category = catMap[rawParent] || rawParent
  .replace(/^\d+_/, "")
  .normalize("NFD")
  .replace(/[\u0300-\u036f]/g, "")
  .replace(/([a-z])([A-Z])/g, "$1-$2")
  .replace(/[_\s]+/g, "-")
  .toLowerCase();

let rawTitle = tp.file.title || "Nouvelle fiche STEM";
if (/^(Untitled|Sans titre)/i.test(rawTitle)) {
  const prompted = await tp.system.prompt("Titre de la note STEM :", "");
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
  .replace(/^_+|_+$/g, "") || "nouvelle_note";
if (slug !== tp.file.title) {
  await tp.file.rename(slug);
}
-%>
---
title: "<% safeTitle %>"
domain: <% domain %>
category: <% category %>
type: cours
status: en-cours
tags: [stem, cours]
updated: <% tp.date.now("YYYY-MM-DD") %>
---

# <% rawTitle %>

> [!NOTE] Objectifs d'apprentissage
> - Maîtriser les définitions formelles et le domaine de validité des résultats.
> - Savoir appliquer les théorèmes avec vérification explicite de chaque hypothèse.
> - Identifier les pièges classiques d'examen et vérifier les cas limites.

---

## 1. Définitions formelles

### Définition 1 — [Nom du concept]

Soit $E$ un espace muni de la structure adaptée. On définit...

$$
\forall x \in D,\quad f(x) = \dots
$$

- **Conditions d'existence / domaine** : préciser explicitement $D$, la dimension finie ou non, le corps $\mathbb{K} \in \{\mathbb{R}, \mathbb{C}\}$.

---

## 2. Théorèmes et propriétés (hypothèses exactes)

### Théorème 1 — [Nom du théorème]

**Hypothèses** :
1. Hypothèse $H_1$ (ex. dimension finie, continuité sur un compact, régularité $C^k$).
2. Hypothèse $H_2$.

**Conclusion** :
- Énoncé rigoureux et quantifié.

> [!IMPORTANT] Cas limites et réciproque
> Préciser si la réciproque est vraie ou fournir un contre-exemple si elle est fausse.

---

## 3. Équations et formulaires

| Grandeur / Formule | Expression LaTeX | Domaine / Unités (SI) |
| :--- | :--- | :--- |
| Formule clé 1 | $E = \dots$ | Préciser unité / cadre |
| Formule clé 2 | $\nabla \cdot \vec{E} = \frac{\rho}{\varepsilon_0}$ | Régime général |

---

## 4. Méthodes de résolution

1. **Étape 1 — Vérification des hypothèses** : contrôler systématiquement le cadre (dimension, linéarité, régime permanent, etc.).
2. **Étape 2 — Mise en équation / Choix d'outil** : choisir la base, le repère ou la transformée adaptée.
3. **Étape 3 — Calcul et contrôle de cohérence** : vérifier l'homogénéité dimensionnelle, la parité, la trace ou les valeurs aux bornes.

---

## 5. Pièges d'examen

> [!WARNING] Erreurs fréquentes à éviter
> - Oublier une hypothèse critique (ex. : hypothèse de dimension finie, corps algébriquement clos, division par un terme potentiellement nul).
> - Confondre implication directe et équivalence.
> - Négliger les cas dégénérés ($n=0$, $\lambda = 0$, $\omega \to 0$ ou $\omega \to +\infty$).

---

## 6. Applications et exercices types

- **Exercice type 1** : énoncé bref + idée clé de résolution.

---

## Connexions

- [[01_SCOLAIRE/01_Sciences_Fondamentales/README|Sciences Fondamentales]]
- [[99_SYSTEM/skills/skill-stem|Skill STEM — Règles de rigueur]]
- [[99_SYSTEM/templates/README|Catalogue des templates]]
- Syntaxe à compléter sur les vraies notes : `[[Note_Liee|Raison du lien]]`

---

## Révision active
#flashcards

Question :: Réponse

## Questions de cours

- *Rappel actif sans regarder le cours :* énoncer les définitions, hypothèses clés et contre-exemples principaux.
