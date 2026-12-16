---
title: "Plan de dossier de groupe : Transparence et fiabilité des systèmes OCR"
domain: scolaire
category: communication
type: projet
status: en-cours
tags: [communication, dossier-groupe, ethique, ocr, soutenance]
updated: 2026-11-24
deadline: 2026-12-05
---

# Plan de dossier de groupe : Transparence et fiabilité des systèmes OCR

> [!NOTE] Contexte du rendu
> Dossier transversal reliant l'ingénierie du [[01_SCOLAIRE/02_Informatique/Projet_OCR/ocr_pipeline_architecture|Projet OCR]] aux enjeux d'éthique numérique et à la structuration orale travaillée à [[02_ASSOCIATIF/RaiseYourVoice/concours_eloquence_2026|RaiseYourVoice]]. Rendu écrit prévu le `2026-12-05`.

---

## 1. Contexte et problématique

- **Question directrice** : *Dans quelle mesure la fiabilité technique d'un pipeline de reconnaissance optique suffit-elle à fonder la confiance d'un utilisateur non-expert ?*
- **Enjeu éditorial** : éviter un catalogue technique jargonneux ; relier chaque choix d'algorithme (seuillage, rejet sur faible confiance) à son impact concret pour l'usager.

---

## 2. Thèses, antithèses et synthèse

### Thèse — La performance brute comme socle de confiance
- Des métriques de précision $> 98\%$ sur corpus contrôlé légitiment l'automatisation face à la saisie manuelle.

### Antithèse — L'illusion de certitude face aux cas hors-distribution
- Sans calibration de confiance, une erreur silencieuse (ex. confusion `3` / `8` sur une facture ou grille) coûte plus cher qu'une non-réponse explicite.

### Synthèse défendue
- La confiance durable repose sur la **transparence des limites** : journalisation des incertitudes, validation humaine ciblée et documentation claire des conditions d'utilisation.

---

## 3. Plan du dossier de groupe et répartition

| Partie | Angle & Message clé | Volume / Durée oral | Responsable |
| :--- | :--- | :--- | :--- |
| Introduction | Cas concret d'erreur silencieuse + problématique | 1 page / 1 min 30 | Binôme A |
| I. Chaîne technique | Vulgarisation du pipeline (prétraitement → inférence) | 2 pages / 3 min | Moi (lead tech) |
| II. Failles & Biais | Limites matérielles, éclairage, sur-confiance des modèles | 2 pages / 3 min | Binôme B |
| III. Recommandations | Interface *human-in-the-loop* et charte de transparence | 2 pages / 3 min | Moi + Binôme C |
| Conclusion | Synthèse SCQA & ouverture vers l'AI Act européen | 1 page / 1 min 30 | Binôme C |

---

## 4. Glossaire idiomatique et technique (FR / EN)

| Terme français | Équivalent idiomatique (EN) | Contexte d'usage |
| :--- | :--- | :--- |
| Dérive des données d'entrée | *Dataset shift / out-of-distribution drift* | Soutenance / analyse de robustesse |
| Boucle de validation humaine | *Human-in-the-loop (HITL)* | Recommandation UX et gouvernance |
| Faux positif silencieux | *Silent misclassification* | Démonstration des risques |
| Score de confiance calibré | *Well-calibrated confidence score* | Évaluation critique du classifieur |

---

## 5. Grille d'analyse critique avant dépôt

| Critère | Verification requise | Statut |
| :--- | :--- | :--- |
| Fil rouge unique | Transitions rédigées entre parties I, II et III (pas de copier-coller) | À relire |
| Preuves chiffrées | Intégrer le tableau de benchmark (corpus propre vs photo ombrée) | En cours |
| Préparation Q&A oral | Répéter 3 objections jury (coût calcul, vie privée, précision) | Planifié |

---

## Connexions

- [[01_SCOLAIRE/03_Humanites_Langues/Communication/README|Communication — Index]]
- [[01_SCOLAIRE/03_Humanites_Langues/Ethique/ethique_algorithmes_biais|Éthique des algorithmes]]
- [[01_SCOLAIRE/02_Informatique/Projet_OCR/ocr_pipeline_architecture|Projet OCR — Architecture]]
- [[02_ASSOCIATIF/RaiseYourVoice/concours_eloquence_2026|RaiseYourVoice — Concours 2026]]
- [[99_SYSTEM/skills/skill-com-rhétorique|Skill Communication & Rhétorique]]
- [[99_SYSTEM/templates/tpl_humanites_com|tpl_humanites_com.md]]

<!-- RELATED:START -->
## Notes connexes
- [[01_SCOLAIRE/03_Humanites_Langues/Ethique/ethique_algorithmes_biais|Éthique des systèmes de reconnaissance et biais algorithmiques]]
- [[01_SCOLAIRE/02_Informatique/Projet_OCR/ocr_pipeline_architecture|Projet OCR : Architecture du pipeline et journal technique]]
- [[01_SCOLAIRE/02_Informatique/Projet_OCR/benchmark_binarisation|Benchmark binarisation : Sauvola vs Otsu pour le Projet OCR]]
<!-- RELATED:END -->
