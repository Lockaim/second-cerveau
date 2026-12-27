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
const rawParent = parts.length > 0 ? parts[parts.length - 1] : "informatique";
const category = catMap[rawParent] || rawParent
  .replace(/^\d+_/, "")
  .normalize("NFD")
  .replace(/[\u0300-\u036f]/g, "")
  .replace(/([a-z])([A-Z])/g, "$1-$2")
  .replace(/[_\s]+/g, "-")
  .toLowerCase();

let rawTitle = tp.file.title || "Nouveau cours informatique";
if (/^(Untitled|Sans titre)/i.test(rawTitle)) {
  const prompted = await tp.system.prompt("Titre de la note informatique :", "");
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
tags: [informatique, systemes]
updated: <% tp.date.now("YYYY-MM-DD") %>
---

# <% rawTitle %>

> [!NOTE] Résumé technique
> Synthèse en 2 lignes du mécanisme étudié, de son niveau d'abstraction (algorithme, langage, ABI, matériel) et de son coût typique.

---

## 1. Concept et modèle d'exécution

- **Problème résolu** : description précise des entrées, sorties et invariants.
- **Modèle d'exécution** : modèle RAM, modèle mémoire C, pipeline CPU ou convention d'appel.

---

## 2. Structures de données

- **Représentation en mémoire** : taille (`sizeof`), alignement (`alignof`), padding, contigüité vs indirection.
- **Invariants structurels** : propriétés toujours vraies avant/après chaque opération.

---

## 3. Complexité temporelle et spatiale

| Opération | Meilleur cas | Cas moyen | Pire cas | Espace auxiliaire |
| :--- | :--- | :--- | :--- | :--- |
| Accès / Recherche | $O(1)$ | $O(\cdot)$ | $O(\cdot)$ | $O(1)$ |
| Insertion / Mise à jour | $O(\cdot)$ | $O(\cdot)$ | $O(\cdot)$ | $O(\cdot)$ |
| Suppression | $O(\cdot)$ | $O(\cdot)$ | $O(\cdot)$ | $O(1)$ |

- **Facteurs matériels (constantes cachées)** : localité cache (L1/L2), prédiction de branchements, coût d'allocations dynamiques.

---

## 4. Gestion mémoire, registres et ABI

- **Pile vs Tas** : durée de vie des objets, responsabilité de libération, risque de fuite ou *use-after-free*.
- **Registres / Convention d'appel** (si bas-niveau) : registres d'arguments, valeur de retour, registres *caller-saved* vs *callee-saved*, alignement de pile.
- **Effets sur les drapeaux / registres d'état** : `ZF`, `CF`, `SF`, `OF`.

---

## 5. Cas limites et sécurité

> [!WARNING] Pièges mémoire & edge cases
> - Entrée vide / taille $n = 0$ / pointeur `NULL`.
> - Dépassement d'entier (*signed/unsigned overflow*) ou débordement de tampon (*off-by-one*).
> - Aliases mémoire (`restrict`), boutisme (*endianness*) et alignement non respecté.

---

## 6. Extraits de code annotés

```c
/* Exemple minimal commenté : vérifier invariants et cas limites */
```

---

## 7. Tests et vérifications

- [ ] Tests unitaires nominaux et aux bornes ($0$, $1$, max, `NULL`).
- [ ] Vérification mémoire (`-Wall -Wextra -Werror -fsanitize=address,undefined` / `valgrind`).

---

## Connexions

- [[01_SCOLAIRE/02_Informatique/README|Informatique]]
- [[01_SCOLAIRE/01_Sciences_Fondamentales/Electronique/README|Électronique]]
- [[99_SYSTEM/skills/skill-dev|Skill Dev — Ingénierie & Bas-niveau]]
- [[99_SYSTEM/templates/README|Catalogue des templates]]

---

## Révision active
#flashcards

Question :: Réponse

## Questions de cours

- *Rappel actif sans regarder le cours :* expliquer les invariants, complexités et pièges mémoire/ABI.
