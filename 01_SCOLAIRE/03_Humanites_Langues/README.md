---
title: "03_Humanites_Langues — Index"
domain: scolaire
category: humanites-langues
type: suivi
status: revise
tags: [humanites, langues, ethique, communication, anglais, index]
updated: 2026-11-24
---

# 03_Humanites_Langues

## Matières


<!-- AUTO-INDEX:START -->
- [[01_SCOLAIRE/03_Humanites_Langues/Anglais/README|Anglais]]
- [[01_SCOLAIRE/03_Humanites_Langues/Communication/README|Communication]]
- [[01_SCOLAIRE/03_Humanites_Langues/Ethique/README|Ethique]]
<!-- AUTO-INDEX:END -->
## Outils et templates

- Template : [[99_SYSTEM/templates/tpl_humanites_com|tpl_humanites_com]]
- Référentiel agent : [[99_SYSTEM/skills/skill-com-rhétorique|Skill Communication & Rhétorique]]

## Vue dynamique

```dataview
TABLE type, ("<span class=\"status-badge status-" + default(status, "archive") + "\">" + default(status, "-") + "</span>") AS status, updated
WHERE file.folder = this.file.folder AND file.name != "README"
SORT updated DESC
```

## Connexions

- [[01_SCOLAIRE/README|Pôle Scolaire]]
- [[02_ASSOCIATIF/RaiseYourVoice/README|RaiseYourVoice]] — Mise en pratique de la rhétorique et de l'éloquence.
- [[02_ASSOCIATIF/STAFF_COM/README|STAFF_COM]] — Communication événementielle et institutionnelle.
