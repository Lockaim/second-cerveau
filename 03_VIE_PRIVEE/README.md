---
title: "03_VIE_PRIVEE — Pôle Personnel"
domain: prive
category: index-prive
type: suivi
status: revise
tags: [prive, organisation, sante, projets, index]
updated: 2026-11-24
---

# 03_VIE_PRIVEE

## Sous-pôles


<!-- AUTO-INDEX:START -->
- [[03_VIE_PRIVEE/Mobilite_Admin/README|Mobilite_Admin]]
- [[03_VIE_PRIVEE/Projets_Perso/README|Projets_Perso]]
- [[03_VIE_PRIVEE/Sport_Nutrition/README|Sport_Nutrition]]
<!-- AUTO-INDEX:END -->
## Référentiel agent

- [[99_SYSTEM/skills/skill-ops-perso|Skill Ops & Perso]]

## Vue dynamique

```dataview
TABLE type, ("<span class=\"status-badge status-" + default(status, "archive") + "\">" + default(status, "-") + "</span>") AS status, updated
WHERE file.folder = this.file.folder AND file.name != "README"
SORT updated DESC
```

## Connexions

- [[/README|Index principal]]
- [[01_SCOLAIRE/README|01_SCOLAIRE]]
- [[02_ASSOCIATIF/README|02_ASSOCIATIF]]
