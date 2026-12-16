---
name: skill-stem
description: "Rigueur mathématique, formalisme LaTeX et vérification systématique des cas limites pour Maths, Physique et Électronique."
title: "Skill STEM — Rigueur Mathématique & Formalisme LaTeX"
domain: scolaire
category: stem
type: suivi
status: revise
tags: [skill, stem, maths, physique, electronique, latex]
updated: 2026-11-24
---

# SKILL : Pôle STEM (`01_Sciences_Fondamentales/`)

## Quand activer ce skill

Activer systématiquement pour toute création, révision ou vérification de note dans `01_SCOLAIRE/01_Sciences_Fondamentales/` (**Maths**, **Physique**, **Électronique**) ou lors de la génération d'une fiche LaTeX via `tpl_fiche.tex`.

## Règles impératives

1. **Hypothèses explicites avant toute conclusion**
   - Aucun théorème ne doit être énoncé sans la liste exacte et quantifiée de ses hypothèses (corps $\mathbb{R}$ ou $\mathbb{C}$, dimension finie, régularité $C^k$, régime sinusoïdal établi, linéarité, approximation des régimes quasi-stationnaires).
   - Toujours distinguer condition nécessaire ($\Rightarrow$), condition suffisante ($\Leftarrow$) et équivalence ($\Leftrightarrow$).
2. **Formalisme LaTeX propre**
   - Utiliser `$...$` pour les expressions en ligne et `$$...$$` (ou environnements `align*` / `cases`) pour les équations clés.
   - En physique et électronique, toujours préciser les grandeurs vectorielles/complexes ($\vec{E}$, $\underline{Z}$), les conventions d'orientation (récepteur vs générateur) et les unités SI.
   - Éviter les lignes mathématiques trop longues susceptibles de produire un `Overfull \hbox` lors de la compilation PDF.
3. **Vérification des cas limites et contre-exemples**
   - Contrôler systématiquement : dimension $n=0$ ou $n=1$, valeurs nulles ($\lambda=0$, $R=0$, $\omega \to 0$, $\omega \to +\infty$), non-commutativité matricielle ($AB \neq BA$), existence de diviseurs potentiellement nuls.
   - Vérifier l'homogénéité dimensionnelle de chaque formule physique finale.
   - Lister explicitement les **pièges d'examen** et fournir au moins un contre-exemple lorsque la réciproque d'un théorème est fausse.

## Protocole de rédaction

1. S'appuyer sur [[99_SYSTEM/templates/tpl_cours_stem|tpl_cours_stem.md]].
2. Relier la note via `## Connexions` aux matières sœurs (`Maths` ↔ `Physique` ↔ `Electronique` ↔ `Algorithmie`).
3. Vérifier la compilabilité LaTeX avec `make fiche SRC=<note.md> OUT=<dossier>` pour toute note de type `fiche-latex`.

## Checklist de contrôle avant livraison

- [ ] Toutes les variables et quantificateurs ($\forall$, $\exists$) sont définis.
- [ ] Chaque théorème comporte ses hypothèses complètes et un point sur la réciproque.
- [ ] Les cas limites ($\omega \to 0$, $\omega \to \infty$, $\det = 0$, etc.) sont vérifiés.
- [ ] Le code LaTeX compile sans erreur ni `Overfull \hbox`.

## Connexions

- [[99_SYSTEM/skills/README|Index des skills]]
- [[01_SCOLAIRE/01_Sciences_Fondamentales/README|Sciences Fondamentales]]
- [[99_SYSTEM/templates/tpl_cours_stem|tpl_cours_stem.md]]
