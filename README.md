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
make validate                           # Valide YAML Frontmatter, liens [[...]] et orphelins
make dashboard                          # Régénère DASHBOARD.md
make all                                # Enchaîne validate + dashboard
make fiche SRC=<note.md> OUT=<dossier>  # Compile une note STEM en PDF LaTeX
```

## Connexions

- [[DASHBOARD|Tableau de bord]]
- [[99_SYSTEM/templates/README|Catalogue des templates]]
- [[99_SYSTEM/skills/README|Skills agents par domaine]]
