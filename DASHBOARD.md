---
title: "Tableau de bord — Second Cerveau"
domain: prive
category: systeme
type: suivi
status: revise
tags: [dashboard, pilotage, index]
updated: 2026-12-29
cssclasses: [dashboard]
---

# Tableau de bord — Second Cerveau

<!-- STATS:START -->
> Statistiques générées automatiquement le `2026-12-29` par `99_SYSTEM/scripts/build_dashboard.py`.

| Indicateur | Valeur |
| :--- | :--- |
| Notes de contenu actives | **31** |
| Scolaire / Associatif / Privé | 14 / 4 / 13 |
| Statuts (`inbox` / `en-cours` / `revise` / `archive`) | 0 / 17 / 14 / 0 |
| Maturité (`draft` / `growing` / `evergreen`) | 0 / 23 / 8 |
| Fiches dues aujourd'hui (SM-2) | **0** |
| Captures `00_INBOX/` | **0** |
| Échéances actives suivies | **5** |
| Liens suggérés en attente | **0** |
| Audit hygiène (tags proches / assets orphelins / notes > 300L) | 23 / 1 / 1 |
| Nutrition (cible / recettes) | **2672 kcal** (118 g P) · 10 recettes |
<!-- STATS:END -->

> [!info]+ 1. Inbox à trier
> ```dataview
> LIST
> FROM "00_INBOX"
> WHERE file.name != "README"
> SORT file.mtime DESC
> ```

> [!warning]+ 2. Échéances proches
> ```dataview
> TABLE deadline, echeance, domain, ("<span class=\"status-badge status-" + default(status, "archive") + "\">" + default(status, "-") + "</span>") AS status
> FROM ""
> WHERE (deadline != null OR echeance != null) AND !startswith(file.folder, "99_SYSTEM")
> SORT default(deadline, echeance) ASC
> ```

> [!abstract]+ 3. Notes actives (`en-cours`)
> ```dataview
> TABLE domain, category, type, updated
> FROM ""
> WHERE status = "en-cours" AND !startswith(file.folder, "99_SYSTEM")
> SORT updated DESC
> ```

> [!todo]+ 4. Tâches ouvertes
> ```tasks
> not done
> sort by due
> limit 15
> ```

> [!abstract]+ 5. Radar de stagnation
> ### Notes dormantes (> 14 jours)
> ```dataview
> TABLE domain AS "Pôle", category AS "Catégorie", updated AS "Dernière modif"
> FROM ""
> WHERE status = "en-cours" AND updated <= date(today) - dur(14 days) AND file.name != "DASHBOARD"
> SORT updated ASC
> ```

> [!tip]+ 6. Échéances Athènes de la semaine
> ```tasks
> not done
> path includes Mobilite_Admin
> due before in 7 days
> sort by due
> ```

> [!info]+ 7. Fiches dues aujourd'hui (SM-2)
> ```dataview
> TABLE category AS "Matière", stability AS "Stabilité (j)", next_review AS "Échéance"
> FROM ""
> WHERE next_review != null AND next_review <= date(today)
> SORT next_review ASC
> ```

## Connexions

- [[/README|Index principal]]
- [[00_INBOX/README|00_INBOX]]
- [[01_SCOLAIRE/README|01_SCOLAIRE]]
- [[02_ASSOCIATIF/README|02_ASSOCIATIF]]
- [[03_VIE_PRIVEE/README|03_VIE_PRIVEE]]
- [[99_SYSTEM/README|99_SYSTEM]]
