---
name: skill-dev
description: "Approche ingénieur bas-niveau, analyse de complexité, sécurité mémoire et tests automatisés pour Informatique et Projets techniques."
title: "Skill Dev — Ingénierie Bas-Niveau, Complexité & Tests"
domain: scolaire
category: informatique
type: suivi
status: revise
tags: [skill, dev, informatique, assembleur, c, tests]
updated: 2026-11-24
---

# SKILL : Pôle Dev & Informatique (`02_Informatique/`, `Projets_Perso/`)

## Quand activer ce skill

Activer pour toute note d'**Algorithmie**, **Programmation**, **Assembleur**, **Projet OCR** ou **Projets Perso** (homelab, scripts, systèmes).

## Règles impératives

1. **Pensée bas-niveau et modèle d'exécution**
   - Raisonner jusqu'au matériel : taille exacte des types (`stdint.h`), alignement, padding de structures, boutisme (*endianness*), localité spatiale/temporelle du cache.
   - En assembleur, documenter systématiquement l'ABI (ex. System V AMD64 : `rdi`, `rsi`, `rdx`, `rcx`, `r8`, `r9`, retour `rax`), l'alignement à 16 octets de `rsp` avant `call`, et la préservation des registres *callee-saved* (`rbx`, `rbp`, `r12`–`r15`).
2. **Complexité complète et réaliste**
   - Donner la complexité temporelle (meilleur, moyen, pire cas, amortie si pertinent) et spatiale auxiliaire en notation $O(\cdot)$ / $\Theta(\cdot)$, sans masquer les constantes liées aux allocations ou défauts de cache.
3. **Sécurité mémoire et cas limites**
   - Traquer systématiquement : pointeur `NULL`, taille nulle, débordement d'entier (`size_t` wraparound), accès hors bornes (*off-by-one*), fuite mémoire, *use-after-free* et comportement indéfini (*Undefined Behavior*).
   - Toujours inclure la gestion explicite des erreurs (codes de retour, `errno`, invariants vérifiés par `assert`).
4. **Tests automatisés et reproductibilité**
   - Toute implémentation ou spécification de module doit définir ses cas de test nominaux, limites et d'erreur, ainsi que les drapeaux de vérification (`-Wall -Wextra -Werror -fsanitize=address,undefined`, `valgrind`, `pytest` / `unittest`).

## Protocole de rédaction

1. Choisir [[99_SYSTEM/templates/tpl_cours_info|tpl_cours_info.md]] pour les cours/concepts et [[99_SYSTEM/templates/tpl_projet_technique|tpl_projet_technique.md]] pour les projets (ex. `Projet_OCR`).
2. Maintenir un journal de débogage factuel (Symptôme → Cause racine → Correctif → Test de non-régression).
3. Relier dans `## Connexions` aux fondements matériels (`Electronique`) ou mathématiques (`Maths`) et aux enjeux éthiques (`Ethique`) quand le projet manipule des données réelles.

## Checklist de contrôle avant livraison

- [ ] Complexités temporelle et spatiale explicitement justifiées.
- [ ] Invariants mémoire / registres et cas limites documentés.
- [ ] Extraits de code sans comportement indéfini ni allocation non libérée.
- [ ] Plan de tests automatisés défini (nominal + bornes + erreurs).

## Connexions

- [[99_SYSTEM/skills/README|Index des skills]]
- [[01_SCOLAIRE/02_Informatique/README|Informatique]]
- [[99_SYSTEM/templates/tpl_cours_info|tpl_cours_info.md]]
- [[99_SYSTEM/templates/tpl_projet_technique|tpl_projet_technique.md]]
