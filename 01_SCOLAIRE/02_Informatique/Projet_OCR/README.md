---
title: "Projet OCR — Index"
domain: scolaire
category: projet-ocr
type: suivi
status: revise
tags: [projet-ocr, vision, c, ia, index]
updated: 2026-11-24
---

# Projet_OCR

Dépôt de conception, architecture logicielle, journal de débogage et benchmarks du projet OCR (détection et résolution de grilles / reconnaissance de caractères).

## Documents du projet


<!-- AUTO-INDEX:START -->
- [[01_SCOLAIRE/02_Informatique/Projet_OCR/benchmark_binarisation|Benchmark binarisation : Sauvola vs Otsu pour le Projet OCR]]
- [[01_SCOLAIRE/02_Informatique/Projet_OCR/ocr_pipeline_architecture|Projet OCR : Architecture du pipeline et journal technique]]
<!-- AUTO-INDEX:END -->

## Vue dynamique

```dataview
TABLE type, ("<span class=\"status-badge status-" + default(status, "archive") + "\">" + default(status, "-") + "</span>") AS status, updated
WHERE file.folder = this.file.folder AND file.name != "README"
SORT updated DESC
```

## Connexions

- [[01_SCOLAIRE/02_Informatique/README|Informatique]]
- [[01_SCOLAIRE/03_Humanites_Langues/Ethique/README|Éthique]] — Impacts sociétaux, explicabilité et biais des modèles.
- [[01_SCOLAIRE/03_Humanites_Langues/Communication/README|Communication]] — Soutenance technique et dossier de groupe.
- [[99_SYSTEM/templates/tpl_projet_technique|tpl_projet_technique]]
