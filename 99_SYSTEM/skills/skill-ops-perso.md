---
name: skill-ops-perso
description: "Exécution opérationnelle ultra-actionnable (tableaux, checklists, rétroplannings) et respect strict des contraintes alimentaires sans lactose ni courgettes ni poivrons."
title: "Skill Ops & Perso — Logistique, Rétroplannings & Nutrition"
domain: prive
category: ops-perso
type: suivi
status: revise
tags: [skill, ops, logistique, retroplanning, nutrition, sans-lactose]
updated: 2026-11-24
---

# SKILL : Pôle Opérations, Associatif & Vie Privée

## Quand activer ce skill

Activer pour les fiches de **STAFF_COM**, la logistique de **RaiseYourVoice** (`02_ASSOCIATIF/`), ainsi que l'ensemble de `03_VIE_PRIVEE/` (**Sport_Nutrition**, **Mobilite_Admin**, **Projets_Perso**).

## Règles impératives

1. **Format ultra-actionnable**
   - Zéro prose vague : transformer chaque objectif en **tableaux structurés** (Qui / Quoi / Quand / Statut), **checklists vérifiables** (`- [ ]`) et **rétroplannings datés** (`J-X` + date ISO `YYYY-MM-DD`).
   - Synchroniser toute échéance importante avec le champ `deadline: YYYY-MM-DD` du frontmatter YAML afin qu'elle apparaisse automatiquement dans [[DASHBOARD|DASHBOARD.md]].
2. **Contraintes alimentaires STRICTES et NON NÉGOCIABLES (`Sport_Nutrition/`)**
   - Source de vérité unique : [[03_VIE_PRIVEE/Sport_Nutrition/profil_nutrition|profil_nutrition.md]] (synchronisée avec **Daily Cuisine** via `sync_nutrition.py`).
   - **100 % SANS LACTOSE** : bannir lait de vache/chèvre/brebis, beurre, crème fraîche/liquide, fromage, yaourt laitier et lactose caché. **Whey autorisée** (liste blanche) ainsi que les boissons/crèmes/yaourts végétaux.
   - **SANS COURGETTES/COURGES NI POIVRONS/PIMENTS/PAPRIKA** : bannir courgettes, courges, poivrons, piments et paprika sous toutes leurs formes. **Concombre autorisé**.
   - **Calcul des macros vérifié** : chaque plan alimentaire ou recette doit afficher les grammes de Protéines ($P$), Glucides ($G$), Lipides ($L$) et le total kcal cohérent avec $\text{kcal} \approx 4P + 4G + 9L$ ($\pm 3\%$), vérifié automatiquement par `validate_brain.py`.
3. **Gestion du risque opérationnel**
   - Pour tout événement associatif ou démarche administrative (échange international, visa, logement), prévoir explicitement les dépendances critiques, les délais incompressibles et un plan de secours.

## Protocole de rédaction

1. Utiliser [[99_SYSTEM/templates/tpl_asso_event|tpl_asso_event.md]] pour l'associatif et [[99_SYSTEM/templates/tpl_sport_nutrition|tpl_sport_nutrition.md]] pour le sport et la nutrition.
2. Vérifier chaque ingrédient d'un plan alimentaire par rapport à la double exclusion (*lactose* + *courgettes/poivrons*) avant validation.

## Checklist de contrôle avant livraison

- [ ] Chaque action a une échéance (`YYYY-MM-DD`), un responsable et un critère de réussite.
- [ ] Pour la nutrition : **0 lactose**, **0 courgette**, **0 poivron** confirmés sur toute la liste d'ingrédients.
- [ ] Les totaux P / G / L / kcal sont arithmétiquement exacts.
- [ ] Le champ `deadline` du frontmatter est renseigné si une échéance existe.

## Connexions

- [[99_SYSTEM/skills/README|Index des skills]]
- [[02_ASSOCIATIF/README|Pôle Associatif]]
- [[03_VIE_PRIVEE/README|Vie Privée]]
- [[99_SYSTEM/templates/tpl_asso_event|tpl_asso_event.md]]
- [[99_SYSTEM/templates/tpl_sport_nutrition|tpl_sport_nutrition.md]]
