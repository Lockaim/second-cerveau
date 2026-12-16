---
title: "Benchmark binarisation : Sauvola vs Otsu pour le Projet OCR"
domain: scolaire
category: projet-ocr
type: projet
status: en-cours
tags: [ocr, binarisation, sauvola, otsu, traitement-image, benchmark, c]
updated: 2026-11-25
deadline: 2026-12-31
---

# Benchmark binarisation : Sauvola vs Otsu pour le Projet OCR

> [!INFO] Périmètre & Livrables
> - **Objectif** : comparer le seuillage global Otsu et le seuillage local Sauvola sur des photos smartphone ombrées, et mesurer le gain en précision de détection des lignes de grille.
> - **Stack** : C (gcc, `-O2 -march=native`), images intégrales pour calcul en $O(1)$ par pixel, images de test $2048 \times 2048$.
> - **Échéance** : `2026-12-31`.

---

## 1. Architecture logicielle

```mermaid
flowchart LR
    A["Image brute (smartphone)"] --> B["Prétraitement — niveaux de gris"]
    B --> C1["Otsu — seuil global"]
    B --> C2["Sauvola — images intégrales"]
    C1 --> D["Détection lignes de grille"]
    C2 --> D
    D --> E["Métriques — précision & latence"]
```

- **Modules** : `img_load.c` (chargement PNG/PPM), `binarize_otsu.c`, `binarize_sauvola.c` (images intégrales), `grid_detect.c`, `bench.c` (mesure `clock_gettime`).

---

## 2. Pipeline de traitement

1. **Acquisition** : chargement de l'image (`stb_image` ou PPM maison), conversion RGB → niveaux de gris (luminance ITU-R BT.601).
2. **Prétraitement** : normalisation de la plage de valeurs, précalcul des images intégrales (somme et somme des carrés) pour Sauvola — $O(W \times H)$ une fois, puis $O(1)$ par pixel.
3. **Binarisation** :
   - **Otsu** : calcul de l'histogramme global, maximisation de la variance inter-classes → seuil $t^*$ unique.
   - **Sauvola** : pour chaque pixel $(x, y)$, calcul de $\mu_{w}$ et $\sigma_{w}$ sur une fenêtre $w \times w$ via les images intégrales, seuil $t(x,y) = \mu_w \left(1 + k\left(\frac{\sigma_w}{R} - 1\right)\right)$ avec $k=0.5$, $R=128$.
4. **Export** : image binaire PNG + métriques dans un fichier CSV.

---

## 3. Journal de débogage

| Date | Composant | Symptôme observé | Cause racine | Correctif appliqué | Statut |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 2026-11-24 | `binarize_otsu.c` | Moitié de grille noire sur photo ombrée | Ombre traverse la feuille → seuil global inadapté | Passage à Sauvola local | En cours |

---

## 4. Benchmarks et métriques

| Scénario | Latence cible (ms) | Mémoire pic (Mo) | Précision grille (%) | Statut |
| :--- | :--- | :--- | :--- | :--- |
| Otsu — image $2048 \times 2048$ | < 50 ms | < 20 Mo | Référence | À mesurer |
| Sauvola — fenêtre $w=15$ | < 200 ms | < 40 Mo | Cible > Otsu | À mesurer |

---

## 5. Tâches restantes et risques

- [ ] Implémenter `binarize_sauvola.c` avec images intégrales (somme + somme des carrés).
- [ ] Valider que $O(1)$ par pixel est effectif (mesurer avec `perf stat`).
- [ ] Ajouter les tests de non-régression sur images de référence annotées.
- [ ] Benchmarker les deux algorithmes sur au moins 10 images de test variées.
- [ ] Valider le build sans avertissement ni fuite mémoire (`-Wall -Wextra -Werror -fsanitize=address,undefined`).

---

## Connexions

- [[01_SCOLAIRE/02_Informatique/Projet_OCR/ocr_pipeline_architecture|Projet OCR — Architecture du pipeline]]
- [[01_SCOLAIRE/02_Informatique/Programmation/optimisation_c|Optimisation C — Images intégrales et localité mémoire]]
- [[01_SCOLAIRE/02_Informatique/Programmation/bitwise|Opérations bitwise — Masques de pixels]]
- [[01_SCOLAIRE/03_Humanites_Langues/Ethique/ethique_algorithmes_biais|Éthique — Biais dans les algorithmes de traitement d'image]]
- [[99_SYSTEM/skills/skill-dev|Skill Dev — Ingénierie & Tests]]
- [[99_SYSTEM/templates/tpl_projet_technique|Template projet technique]]

<!-- RELATED:START -->
## Notes connexes
- [[01_SCOLAIRE/02_Informatique/Projet_OCR/ocr_pipeline_architecture|Projet OCR : Architecture du pipeline et journal technique]]
- [[01_SCOLAIRE/03_Humanites_Langues/Communication/dossier_ethique_ia_ocr|Plan de dossier de groupe : Transparence et fiabilité des systèmes OCR]]
- [[01_SCOLAIRE/03_Humanites_Langues/Ethique/ethique_algorithmes_biais|Éthique des systèmes de reconnaissance et biais algorithmiques]]
<!-- RELATED:END -->
