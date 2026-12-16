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
const rawParent = parts.length > 0 ? parts[parts.length - 1] : "projet-ocr";
const category = catMap[rawParent] || rawParent
  .replace(/^\d+_/, "")
  .normalize("NFD")
  .replace(/[\u0300-\u036f]/g, "")
  .replace(/([a-z])([A-Z])/g, "$1-$2")
  .replace(/[_\s]+/g, "-")
  .toLowerCase();

let rawTitle = tp.file.title || "Nouveau projet technique";
if (/^(Untitled|Sans titre)/i.test(rawTitle)) {
  const prompted = await tp.system.prompt("Titre du projet :", "");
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
  .replace(/^_+|_+$/g, "") || "nouveau_projet";
if (slug !== tp.file.title) {
  await tp.file.rename(slug);
}
-%>
---
title: "<% safeTitle %>"
domain: <% domain %>
category: <% category %>
type: projet
status: en-cours
tags: [projet, architecture]
updated: <% tp.date.now("YYYY-MM-DD") %>
deadline: <% tp.date.now("YYYY-MM-DD", 14) %>
---

# <% rawTitle %>

> [!INFO] Périmètre & Livrables
> - **Objectif** : description claire du produit/logiciel attendu.
> - **Stack** : langages, bibliothèques, compilateur, outils de build/test.
> - **Échéance** : `YYYY-MM-DD` (synchronisée avec le champ `deadline` du frontmatter).

---

## 1. Architecture logicielle

```mermaid
flowchart LR
    A["Entrée brute"] --> B["Prétraitement"]
    B --> C["Cœur algorithmique"]
    C --> D["Post-traitement & Sortie"]
```

- **Découpage modulaire** : liste des modules, responsabilités uniques et contrats d'interface.

---

## 2. Pipeline de traitement

1. **Acquisition / Chargement** : formats acceptés, normalisation, validation des entrées.
2. **Prétraitement** : filtrage, réduction de bruit, mise en forme des structures internes.
3. **Traitement principal** : algorithmes utilisés, paramètres clés, gestion des erreurs.
4. **Export / Interface** : format de sortie, codes de retour, logs.

---

## 3. Journal de débogage

| Date | Composant | Symptôme observé | Cause racine | Correctif appliqué | Statut |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 2026-11-24 | Module X | Description | Hypothèse vérifiée | Patch / test ajouté | Résolu |

---

## 4. Benchmarks et métriques

| Scénario / Jeu de test | Latence (ms) | Mémoire pic (Mo) | Qualité / Précision | Cible |
| :--- | :--- | :--- | :--- | :--- |
| Cas nominal | - | - | - | - |
| Cas dégradé / bruité | - | - | - | - |

---

## 5. Tâches restantes et risques

- [ ] Implémenter / finaliser le module critique.
- [ ] Ajouter les tests de non-régression automatisés.
- [ ] Valider le build sans avertissement ni fuite mémoire.

---

## Connexions

- [[01_SCOLAIRE/02_Informatique/Projet_OCR/README|Projet OCR]]
- [[01_SCOLAIRE/03_Humanites_Langues/Ethique/README|Éthique]]
- [[99_SYSTEM/skills/skill-dev|Skill Dev — Ingénierie & Tests]]
- [[99_SYSTEM/templates/README|Catalogue des templates]]
