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
const rawParent = parts.length > 0 ? parts[parts.length - 1] : "communication";
const category = catMap[rawParent] || rawParent
  .replace(/^\d+_/, "")
  .normalize("NFD")
  .replace(/[\u0300-\u036f]/g, "")
  .replace(/([a-z])([A-Z])/g, "$1-$2")
  .replace(/[_\s]+/g, "-")
  .toLowerCase();

let rawTitle = tp.file.title || "Nouvelle note humanités";
if (/^(Untitled|Sans titre)/i.test(rawTitle)) {
  const prompted = await tp.system.prompt("Titre du thème / dossier :", "");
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
tags: [humanites, communication]
updated: <% tp.date.now("YYYY-MM-DD") %>
---

# <% rawTitle %>

---

## 1. Contexte et problématique

- **Question directrice** : formulation précise et nuancée de la problématique.
- **Enjeux** : technique, humain, sociétal, juridique ou organisationnel.

---

## 2. Thèses, antithèses et synthèse

### Thèse — [Position A]
- Argument principal, preuves empiriques et auteurs de référence.

### Antithèse — [Position B / Limites]
- Objections majeures, effets de bord, angles morts.

### Synthèse / Position défendue
- Dépassement argumenté et recommandations concrètes.

---

## 3. Plan de dossier de groupe / Prise de parole

| Partie | Angle & Message clé | Durée / Volume | Responsable |
| :--- | :--- | :--- | :--- |
| Introduction | Accroche, définition, problématique | 15 % | - |
| Développement | Preuves structurées et cas d'étude | 70 % | - |
| Conclusion | Synthèse actionnable & ouverture | 15 % | - |

---

## 4. Glossaire idiomatique et technique (FR / EN)

| Terme / Expression | Équivalent idiomatique (EN / FR) | Registre & Contexte d'usage |
| :--- | :--- | :--- |
| Exemple de terme | *Idiomatic phrasing* | Soutenance / essai académique |

---

## 5. Grille d'analyse critique

| Critère d'évaluation | Constat / Preuve | Niveau de risque ou d'impact | Piste d'amélioration |
| :--- | :--- | :--- | :--- |
| Fiabilité des sources | - | - | - |
| Biais & parties prenantes | - | - | - |
| Clarté argumentative | - | - | - |

---

## Connexions

- [[01_SCOLAIRE/03_Humanites_Langues/README|Humanités & Langues]]
- [[02_ASSOCIATIF/RaiseYourVoice/README|RaiseYourVoice]]
- [[99_SYSTEM/skills/skill-com-rhétorique|Skill Communication & Rhétorique]]
- [[99_SYSTEM/templates/README|Catalogue des templates]]
