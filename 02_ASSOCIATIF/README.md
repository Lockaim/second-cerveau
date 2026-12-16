---
title: "02_ASSOCIATIF — Pôle Associatif"
domain: associatif
category: index-associatif
type: suivi
status: revise
tags: [associatif, campus, index]
updated: 2026-11-24
---

# 02_ASSOCIATIF

Centralise la gestion opérationnelle, éditoriale et logistique des engagements associatifs.

## Associations et pôles


<!-- AUTO-INDEX:START -->
- [[02_ASSOCIATIF/RaiseYourVoice/README|RaiseYourVoice]]
- [[02_ASSOCIATIF/STAFF_COM/README|STAFF_COM]]
<!-- AUTO-INDEX:END -->
## Outils et templates

- Template événement : [[99_SYSTEM/templates/tpl_asso_event|tpl_asso_event]]
- Référentiels agents : [[99_SYSTEM/skills/skill-com-rhétorique|Skill Communication & Rhétorique]] et [[99_SYSTEM/skills/skill-ops-perso|Skill Ops & Perso]]

## Vue dynamique

```dataview
TABLE type, ("<span class=\"status-badge status-" + default(status, "archive") + "\">" + default(status, "-") + "</span>") AS status, updated
WHERE file.folder = this.file.folder AND file.name != "README"
SORT updated DESC
```

## Connexions

- [[/README|Index principal]]
- [[01_SCOLAIRE/03_Humanites_Langues/Communication/README|Communication]]
- [[03_VIE_PRIVEE/Mobilite_Admin/README|Mobilité & Admin]]
