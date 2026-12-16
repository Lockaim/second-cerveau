---
title: "Projet OCR : Architecture du pipeline et journal technique"
domain: scolaire
category: projet-ocr
type: projet
status: en-cours
tags: [projet-ocr, c, vision, pipeline, architecture]
updated: 2026-11-24
deadline: 2026-12-18
---

# Projet OCR : Architecture du pipeline et journal technique

> [!INFO] Périmètre & Livrables
> - **Objectif** : pipeline complet en C (SDL2) capable de redresser, binariser, segmenter une grille et reconnaître les caractères via un réseau de neurones entraîné.
> - **Stack** : C11, `gcc -Wall -Wextra -Werror -fsanitize=address`, SDL2, Makefile.
> - **Échéance soutenance finale** : `2026-12-18`.

---

## 1. Architecture logicielle

```mermaid
flowchart LR
    A["Image brute (PNG/JPG)"] --> B["preprocess.c : Niveaux de gris & Sauvola"]
    B --> C["geom.c : Hough & Rotation bilinéaire"]
    C --> D["grid.c : Détection grille & Découpage tuiles 28x28"]
    D --> E["nn.c : Réseau de neurones MLP"]
    E --> F["solver.c : Résolution & Rendu final"]
```

- **Séparation stricte des modules** : aucune dépendance directe entre `solver.c` et SDL2 ; la structure `ImageGray` encapsule largeur, hauteur et tampon contigu `uint8_t *data`.

---

## 2. Pipeline de traitement

1. **Chargement & niveaux de gris** : conversion pondérée luminance $Y = 0{,}299R + 0{,}587G + 0{,}114B$.
2. **Prétraitement** : filtre médian $3 \times 3$ optionnel puis binarisation adaptative (Otsu global → migration prévue vers Sauvola).
3. **Redressement géométrique** : transformée de Hough pour estimer l'angle dominant $\theta$, puis rotation par interpolation bilinéaire (échantillonnage inverse pour éviter les pixels noirs orphelins).
4. **Extraction & OCR** : extraction de $81$ vignettes centrées sur leur barycentre en $28 \times 28$ normalisées dans $[0, 1]$, puis inférence MLP.

---

## 3. Journal de débogage

| Date | Composant | Symptôme observé | Cause racine | Correctif appliqué | Statut |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 2026-11-18 | `geom.c` | Fuite de 12 Mo par rotation sous ASan | Surface SDL temporaire non libérée sur branche erreur | Ajout d'un bloc `cleanup` unique avec `SDL_FreeSurface` | Résolu |
| 2026-11-21 | `grid.c` | Faux pics sur bordure blanche | Projection de Sobel incluant 4 px de bordure bruitée | Troncature marge 2 % + seuillage relatif à la médiane | Résolu |
| 2026-11-24 | `preprocess.c` | Perte de traits sur ombres diagonales | Seuillage global d'Otsu inadapté à l'éclairage non uniforme | Prototype Sauvola en cours | En cours |

---

## 4. Benchmarks et métriques

| Jeu de test | Temps pipeline (ms) | Mémoire pic (Mo) | Précision tuiles | Cible |
| :--- | :--- | :--- | :--- | :--- |
| Image scannée propre (`1024×1024`) | 145 ms | 18 Mo | 98,7 % | $\ge 97\%$ |
| Photo smartphone avec ombre | 290 ms | 34 Mo | 84,2 % | $\ge 95\%$ |

---

## 5. Tâches restantes et risques

- [ ] Implémenter le seuillage adaptatif de Sauvola via images intégrales (`uint64_t`) sans dépassement.
- [ ] Ajouter un banc de tests unitaires automatisé sur 20 images de référence dans `tests/`.
- [ ] Vérifier l'absence de fuite mémoire sur l'ensemble du binaire final (`AddressSanitizer` + `Valgrind`).

---

## Connexions

- [[01_SCOLAIRE/02_Informatique/Projet_OCR/README|Projet OCR — Index]]
- [[01_SCOLAIRE/02_Informatique/Projet_OCR/benchmark_binarisation|Benchmark Sauvola vs Otsu — Binarisation adaptative]]
- [[01_SCOLAIRE/01_Sciences_Fondamentales/Maths/reduction_endomorphismes|Maths — Réduction & SVD]]
- [[01_SCOLAIRE/02_Informatique/Assembleur/x86_64_appels_systeme_pile|Assembleur x86-64]]
- [[01_SCOLAIRE/03_Humanites_Langues/Ethique/ethique_algorithmes_biais|Éthique des algorithmes]]
- [[01_SCOLAIRE/03_Humanites_Langues/Communication/dossier_ethique_ia_ocr|Dossier de communication OCR]]
- [[99_SYSTEM/skills/skill-dev|Skill Dev]]
- [[99_SYSTEM/templates/tpl_projet_technique|tpl_projet_technique.md]]

<!-- RELATED:START -->
## Notes connexes
- [[01_SCOLAIRE/02_Informatique/Projet_OCR/benchmark_binarisation|Benchmark binarisation : Sauvola vs Otsu pour le Projet OCR]]
- [[01_SCOLAIRE/03_Humanites_Langues/Communication/dossier_ethique_ia_ocr|Plan de dossier de groupe : Transparence et fiabilité des systèmes OCR]]
- [[01_SCOLAIRE/03_Humanites_Langues/Ethique/ethique_algorithmes_biais|Éthique des systèmes de reconnaissance et biais algorithmiques]]
<!-- RELATED:END -->
