---
title: "Second Cerveau — Index Principal"
domain: prive
category: systeme
type: suivi
status: revise
tags: [index, second-cerveau, navigation]
updated: 2026-11-24
---

# Second Cerveau — Architecture Hybride

Système unifié de gestion des connaissances (Obsidian / Neovim + LaTeX + Python/Makefile) couvrant la vie **scolaire**, **associative** et **privée**.

## Navigation par Pôles

- **[[DASHBOARD|Tableau de bord dynamique]]** — Vue consolidée de l'inbox, des notes `en-cours` et des échéances.
- **[[00_INBOX/README|00_INBOX]]** — Zone de capture brute à trier et contextualiser.
- **[[01_SCOLAIRE/README|01_SCOLAIRE]]** — Sciences fondamentales, informatique et humanités/langues.
- **[[02_ASSOCIATIF/README|02_ASSOCIATIF]]** — RaiseYourVoice (éloquence) et STAFF_COM (événements & communication campus).
- **[[03_VIE_PRIVEE/README|03_VIE_PRIVEE]]** — Sport & Nutrition, mobilité/administratif et projets personnels.
- **[[99_SYSTEM/README|99_SYSTEM]]** — Templates Markdown/LaTeX, scripts de validation/indexation et skills agents.

## Commandes d'automatisation

```bash
py 99_SYSTEM/scripts/validate_brain.py --fix         # Valide, met à jour AUTO-INDEX et maillage BM25
py 99_SYSTEM/scripts/build_fiche.py --sync           # Compilation PDF différentielle
py 99_SYSTEM/scripts/build_fiche.py --recueil        # Recueils PDF unifiés par matière
py 99_SYSTEM/scripts/build_anki.py                   # Export différentiel Anki (.apkg)
py 99_SYSTEM/scripts/review_scheduler.py --file <note.md> --grade <1|2|3|4>
py 99_SYSTEM/scripts/link_suggester.py               # Suggestions de liens dans 00_INBOX/
py 99_SYSTEM/scripts/audit_health.py                 # Audit d'hygiène (tags, assets, notes longues)
py 99_SYSTEM/scripts/ingest_pdf.py <pdf> --pole <dossier>
py 99_SYSTEM/scripts/build_dashboard.py              # Régénère DASHBOARD.md et HUB_REVISIONS.md
py 99_SYSTEM/scripts/sync_nutrition.py --refresh --no-remote  # Pont local Daily Cuisine (NEEDS + planning_hebdo + build/daily-cuisine.json)
py 99_SYSTEM/scripts/sync_nutrition.py --gist        # Synchro Gist privé (requiert DAILY_CUISINE_GIST_TOKEN)
py -m pytest                                         # Exécute la suite de tests unitaires
```

## Raccourcis Templater (Obsidian)

| Raccourci | Template | Action |
| :--- | :--- | :--- |
| `Ctrl + Shift + M` | `tpl_triage_inbox.md` | Triage rapide d'une capture `00_INBOX/` |
| `Ctrl + Shift + V` | `cmd_sync_validate.md` | Sync complète (validate + PDF + Anki + dashboard) |
| `Ctrl + Shift + B` | `cmd_build_fiche.md` | Compile la fiche active en PDF LaTeX |
| `Ctrl + Shift + R` | `cmd_review_note.md` | Évaluation SM-2 (`1..4`) et planification `next_review` |

## Connexions

- [[DASHBOARD|Tableau de bord]]
- [[99_SYSTEM/templates/README|Catalogue des templates]]
- [[99_SYSTEM/skills/README|Skills agents par domaine]]
