---
title: "01_Sciences_Fondamentales — Index"
domain: scolaire
category: sciences-fondamentales
type: suivi
status: revise
tags: [stem, maths, physique, electronique]
updated: 2026-11-24
---

# 01_Sciences_Fondamentales

## Matières


<!-- AUTO-INDEX:START -->
- [[01_SCOLAIRE/01_Sciences_Fondamentales/Electronique/README|Electronique]]
- [[01_SCOLAIRE/01_Sciences_Fondamentales/Maths/README|Maths]]
- [[01_SCOLAIRE/01_Sciences_Fondamentales/Physique/README|Physique]]
<!-- AUTO-INDEX:END -->
## Outils et templates

- Template Markdown : [[99_SYSTEM/templates/tpl_cours_stem|tpl_cours_stem]]
- Template LaTeX : `99_SYSTEM/templates/tpl_fiche.tex` (via `make fiche SRC=... OUT=...`)
- Référentiel agent : [[99_SYSTEM/skills/skill-stem|Skill STEM]]

## Vue dynamique

```dataview
TABLE type, ("<span class=\"status-badge status-" + default(status, "archive") + "\">" + default(status, "-") + "</span>") AS status, updated
WHERE file.folder = this.file.folder AND file.name != "README"
SORT updated DESC
```

## Connexions

- [[01_SCOLAIRE/README|Pôle Scolaire]]
- [[01_SCOLAIRE/02_Informatique/README|Informatique]] — Applications en traitement du signal, algèbre pour l'OCR et architecture matérielle.
