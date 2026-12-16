---
title: "01_SCOLAIRE — Pôle Académique"
domain: scolaire
category: index-scolaire
type: suivi
status: revise
tags: [scolaire, index, etudes]
updated: 2026-11-24
---

# 01_SCOLAIRE

Regroupe l'ensemble des cours, fiches LaTeX, TP, projets techniques et dossiers d'humanités/langues.

## Sous-pôles


<!-- AUTO-INDEX:START -->
- [[01_SCOLAIRE/01_Sciences_Fondamentales/README|01_Sciences_Fondamentales]]
- [[01_SCOLAIRE/02_Informatique/README|02_Informatique]]
- [[01_SCOLAIRE/03_Humanites_Langues/README|03_Humanites_Langues]]
- [[01_SCOLAIRE/HUB_REVISIONS|Hub Révisions S3]]
<!-- AUTO-INDEX:END -->
## Skills associés

- [[99_SYSTEM/skills/skill-stem|Skill STEM]]
- [[99_SYSTEM/skills/skill-dev|Skill Dev & Bas-niveau]]
- [[99_SYSTEM/skills/skill-com-rhétorique|Skill Communication & Rhétorique]]

## Vue dynamique

```dataview
TABLE type, ("<span class=\"status-badge status-" + default(status, "archive") + "\">" + default(status, "-") + "</span>") AS status, updated
WHERE file.folder = this.file.folder AND file.name != "README"
SORT updated DESC
```

## Connexions

- [[/README|Index principal]]
- [[02_ASSOCIATIF/README|02_ASSOCIATIF]] — Transfert des compétences oratoires et de gestion de projet.
- [[03_VIE_PRIVEE/README|03_VIE_PRIVEE]] — Projets techniques personnels et organisation.
