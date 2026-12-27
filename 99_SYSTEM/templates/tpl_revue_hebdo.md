<%*
const today = tp.date.now("YYYY-MM-DD");
const slug = `revue_hebdo_${today.replace(/-/g, "_")}`;
if (slug !== tp.file.title) await tp.file.rename(slug);
-%>
---
title: "Revue Hebdomadaire — <% today %>"
domain: prive
category: systeme
type: suivi
status: en-cours
tags: [revue-hebdo, pilotage, organisation]
updated: <% today %>
---

# Revue Hebdomadaire — <% today %>

## 1. Notes révisées cette semaine

```dataview
TABLE domain AS "Pôle", category AS "Catégorie", last_reviewed AS "Révisée le", next_review AS "Prochaine"
FROM ""
WHERE last_reviewed != null AND last_reviewed >= date(today) - dur(7 days)
SORT last_reviewed DESC
```

## 2. Entrées ajoutées au carnet d'erreurs

```dataview
TABLE matiere AS "Matière", chapitre AS "Chapitre", cause_erreur AS "Cause"
FROM "01_SCOLAIRE"
WHERE cause_erreur != null AND updated >= date(today) - dur(7 days)
SORT updated DESC
```

## 3. Tâches closes cette semaine

```tasks
done
done after 7 days ago
```

## 4. Échéances Athènes de la semaine à venir

```tasks
not done
path includes Mobilite_Admin
due before in 7 days
sort by due
```

## Connexions

- [[DASHBOARD|Tableau de bord]]
- [[01_SCOLAIRE/HUB_REVISIONS|Hub Révisions S3]]
- [[99_SYSTEM/templates/README|Catalogue des templates]]
