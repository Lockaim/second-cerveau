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

> [!info]+ 5. Fiches dues aujourd'hui (SM-2)
> ```dataview
> TABLE category AS "Matière", stability AS "Stabilité (j)", next_review AS "Échéance"
> FROM "01_SCOLAIRE"
> WHERE next_review != null AND next_review <= date(today) AND file.name != "HUB_REVISIONS"
> SORT next_review ASC
> ```

> [!danger]+ 6. Chapitres fréquents dans le carnet d'erreurs
> ```dataview
> TABLE length(rows) AS "Occurrences", rows.cause_erreur AS "Causes"
> FROM "01_SCOLAIRE"
> WHERE cause_erreur != null AND file.name != "HUB_REVISIONS"
> GROUP BY chapitre
> SORT length(rows) DESC
> ```

## Graphe des prérequis

<!-- PREREQ-GRAPH:START -->
```mermaid
flowchart LR
  info["Aucun prérequis YAML déclaré pour le moment"]
```
<!-- PREREQ-GRAPH:END -->

## Connexions

- [[01_SCOLAIRE/README|01_SCOLAIRE — Pôle Académique]]
- [[/DASHBOARD|Tableau de bord — Second Cerveau]]
