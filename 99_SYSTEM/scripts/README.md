---
title: "Scripts — Outillage Python & LaTeX"
domain: prive
category: systeme
type: suivi
status: revise
tags: [scripts, python, validation, dashboard, latex]
updated: 2026-11-24
---

# 99_SYSTEM/scripts

Outillage autonome en Python 3 (bibliothèque standard uniquement, sans dépendance externe obligatoire) piloté par le `Makefile` à la racine.

## Scripts disponibles

- `brain_utils.py` : module partagé de parsing YAML Frontmatter, extraction/résolution des liens `[[...]]` et découverte du dépôt.
- `validate_brain.py` : valide chaque fichier `.md` (YAML Frontmatter complet, liens `[[...]]` cassés/ambigus, notes orphelines) et renvoie un code non nul à la moindre anomalie.
- `build_dashboard.py` : génère [[DASHBOARD|DASHBOARD.md]] à la racine (inbox, notes `en-cours` par pôle, prochaines échéances).
- `build_fiche.py` : convertit une note STEM Markdown via `99_SYSTEM/templates/tpl_fiche.tex` et compile en PDF en vérifiant l'absence d'erreurs et d'`Overfull \hbox`.

## Connexions

- [[99_SYSTEM/README|99_SYSTEM]]
- [[99_SYSTEM/templates/README|Templates]]
- [[DASHBOARD|Tableau de bord]]
