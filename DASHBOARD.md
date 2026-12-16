---
title: "Tableau de bord — Second Cerveau"
domain: prive
category: systeme
type: suivi
status: revise
tags: [dashboard, pilotage, index]
updated: 2026-12-16
cssclasses: [dashboard]
---

# Tableau de bord — Second Cerveau

<!-- STATS:START -->
> Statistiques générées automatiquement le `2026-12-16` par `99_SYSTEM/scripts/build_dashboard.py`.

| Indicateur | Valeur |
| :--- | :--- |
| Notes de contenu actives | **20** |
| Scolaire / Associatif / Privé | 15 / 4 / 1 |
| Statuts (`inbox` / `en-cours` / `revise` / `archive`) | 0 / 17 / 3 / 0 |
| Captures `00_INBOX/` | **0** |
| Échéances actives suivies | **5** |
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

## Connexions

- [[/README|Index principal]]
- [[00_INBOX/README|00_INBOX]]
- [[01_SCOLAIRE/README|01_SCOLAIRE]]
- [[02_ASSOCIATIF/README|02_ASSOCIATIF]]
- [[03_VIE_PRIVEE/README|03_VIE_PRIVEE]]
- [[99_SYSTEM/README|99_SYSTEM]]
