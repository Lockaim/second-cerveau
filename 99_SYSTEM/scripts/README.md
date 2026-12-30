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
- `validate_brain.py` : valide chaque fichier `.md`, calcule le maillage sémantique BM25 (`--fix`, protégé par garde-fou Git sauf `--force`) et la maturité (`draft`/`growing`/`evergreen`).
- `build_dashboard.py` : met à jour [[DASHBOARD|DASHBOARD.md]] (stats, maturité, SM-2, audit) et le graphe Mermaid dans [[01_SCOLAIRE/HUB_REVISIONS|HUB_REVISIONS.md]].
- `build_fiche.py` : compile une fiche STEM (`--src`/`--out`), synchronise en différentiel (`--sync`), ou génère un recueil par matière (`--recueil`).
- `review_scheduler.py` : ordonnanceur SM-2 mettant à jour `last_reviewed`, `stability` et `next_review`.
- `build_anki.py` : export différentiel des `#flashcards`, `[!definition]` et `[!theorem]` vers `build/anki_<categorie>.apkg`.
- `link_suggester.py` : détecte les mentions de titres/alias non liées et écrit `00_INBOX/liens_suggeres.md`.
- `audit_health.py` : détecte tags quasi-doublons (Levenshtein ≤ 2), assets orphelins et notes > 300 lignes.
- `ingest_pdf.py` : déplace un PDF vers `99_SYSTEM/assets/` et crée une note squelette dans `00_INBOX/`.
- `nutrition_utils.py` : calculs Mifflin-St Jeor (14 micros), filtre allergènes (concombre et whey autorisés), codecs Markdown recettes/profil et validation `[NUTRITION]` (`4P + 4G + 9L` ±3 %).
- `sync_nutrition.py` : pont bidirectionnel entre Obsidian (`profil_nutrition.md`, `recettes/*.md`, `planning_hebdo.md`) et la PWA **Daily Cuisine** (`build/daily-cuisine.json` et GitHub Gist via `DAILY_CUISINE_GIST_TOKEN`).

## Connexions

- [[99_SYSTEM/README|99_SYSTEM]]
- [[99_SYSTEM/templates/README|Templates]]
- [[DASHBOARD|Tableau de bord]]
