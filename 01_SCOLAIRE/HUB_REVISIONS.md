---
title: "Hub Révisions S3"
domain: scolaire
category: 01_SCOLAIRE
type: suivi
status: en-cours
tags: [revisions, examens]
updated: 2026-12-16
cssclasses: [dashboard]
---

# Hub Révisions S3

> [!abstract]+ 1. Avancement par matière
> ```dataview
> TABLE length(rows) AS "Total", length(filter(rows, (r) => r.status = "revise")) AS "Révisées", length(filter(rows, (r) => r.status = "en-cours")) AS "En cours"
> FROM "01_SCOLAIRE"
> WHERE file.name != "README" AND file.name != "HUB_REVISIONS"
> GROUP BY category
> ```

> [!todo]+ 2. Chapitres à réviser (`status != "revise"`)
> ```dataview
> TABLE category AS "Matière", type AS "Type", status AS "Statut", updated AS "Mis à jour"
> FROM "01_SCOLAIRE"
> WHERE status != "revise" AND file.name != "README" AND file.name != "HUB_REVISIONS"
> SORT updated ASC
> ```

> [!tip]+ 3. Cours avec flashcards actives
> ```dataview
> LIST
> FROM #flashcards AND "01_SCOLAIRE"
> SORT file.name ASC
> ```

> [!warning]+ 4. Chapitres scolaires non relus (> 10 jours)
> ```dataview
> TABLE category AS "Matière", updated AS "Dernière modif"
> FROM "01_SCOLAIRE"
> WHERE status = "en-cours" AND updated <= date(today) - dur(10 days) AND file.name != "HUB_REVISIONS"
> SORT updated ASC
> ```

## Connexions

- [[01_SCOLAIRE/README|01_SCOLAIRE — Pôle Académique]]
- [[/DASHBOARD|Tableau de bord — Second Cerveau]]
