---
title: "02_Informatique — Index"
domain: scolaire
category: informatique
type: suivi
status: revise
tags: [informatique, dev, index]
updated: 2026-11-24
---

# 02_Informatique

## Matières et projets


<!-- AUTO-INDEX:START -->
- [[01_SCOLAIRE/02_Informatique/Algorithmie/README|Algorithmie]]
- [[01_SCOLAIRE/02_Informatique/Assembleur/README|Assembleur]]
- [[01_SCOLAIRE/02_Informatique/Programmation/README|Programmation]]
- [[01_SCOLAIRE/02_Informatique/Projet_OCR/README|Projet_OCR]]
<!-- AUTO-INDEX:END -->
## Outils et templates

- Template cours informatique : [[99_SYSTEM/templates/tpl_cours_info|tpl_cours_info]]
- Template projet technique : [[99_SYSTEM/templates/tpl_projet_technique|tpl_projet_technique]]
- Référentiel agent : [[99_SYSTEM/skills/skill-dev|Skill Dev]]

## Vue dynamique

```dataview
TABLE type, ("<span class=\"status-badge status-" + default(status, "archive") + "\">" + default(status, "-") + "</span>") AS status, updated
WHERE file.folder = this.file.folder AND file.name != "README"
SORT updated DESC
```

## Connexions

- [[01_SCOLAIRE/README|Pôle Scolaire]]
- [[01_SCOLAIRE/01_Sciences_Fondamentales/README|Sciences Fondamentales]]
- [[01_SCOLAIRE/03_Humanites_Langues/Ethique/README|Éthique]] — Gouvernance des algorithmes et biais dans le Projet OCR.
