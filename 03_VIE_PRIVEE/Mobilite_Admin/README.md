---
title: "Mobilite_Admin — Index"
domain: prive
category: mobilite-admin
type: suivi
status: revise
tags: [administratif, mobilite, international, index]
updated: 2026-11-24
---

# Mobilite_Admin

Suivi des démarches administratives, dossiers d'échange international, visas, assurances et rétroplannings d'échéances.

## Dossiers en cours


<!-- AUTO-INDEX:START -->
*(Aucune note dans ce dossier pour le moment.)*
<!-- AUTO-INDEX:END -->

## Vue dynamique

```dataview
TABLE type, ("<span class=\"status-badge status-" + default(status, "archive") + "\">" + default(status, "-") + "</span>") AS status, updated
WHERE file.folder = this.file.folder AND file.name != "README"
SORT updated DESC
```

## Connexions

- [[03_VIE_PRIVEE/README|Vie Privée]]
- [[01_SCOLAIRE/03_Humanites_Langues/Anglais/README|Anglais]] — Justificatifs linguistiques et préparation académique.
- [[99_SYSTEM/skills/skill-ops-perso|Skill Ops & Perso]]
