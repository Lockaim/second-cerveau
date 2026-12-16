---
title: "Optimisation en C — Compilateur, Mémoire Cache et Aliasing"
domain: scolaire
category: informatique
type: cours
status: en-cours
tags: [optimisation, gcc, clang, cache, simd, restrict, false-sharing, soa, aos, c]
updated: 2026-11-25
---

# Optimisation en C — Compilateur, Mémoire Cache et Aliasing

> [!NOTE] Résumé technique
> L'optimisation en C repose sur trois leviers : les passes du compilateur (flags `-O2`/`-O3`/`-flto`), l'exploitation de la hiérarchie mémoire (caches L1/L2/L3 et localité spatiale/temporelle) et l'élimination de l'aliasing via `restrict`. Toujours **mesurer avant d'optimiser**.

---

## 1. Concept et modèle d'exécution

- **Problème résolu** : réduire la latence et l'empreinte mémoire d'un programme C sans modifier sa sémantique observable.
- **Modèle d'exécution** : pipeline CPU superscalaire out-of-order. Les goulots d'étranglement sont rarement le CPU pur mais les accès mémoire (cache misses L1 ≈ 4 cycles, RAM ≈ 200 cycles) et les mispredictions de branchements.

---

## 2. Flags de compilation (`gcc` / `clang`)

| Flag | Effet |
| :--- | :--- |
| `-O2` | Standard de production — inlining, réordonnancement, élimination de code mort |
| `-O3` | Déroulage de boucles (*loop unrolling*) + auto-vectorisation SIMD agressive |
| `-march=native` | Instructions spécifiques au CPU hôte (AVX2, AVX-512…) |
| `-flto` | *Link-Time Optimization* — optimisation et inlining inter-fichiers `.o` |
| `-fprofile-generate` / `-fprofile-use` | PGO (*Profile-Guided Optimization*) — optimise sur données réelles |

---

## 3. Localité mémoire & Architecture des données

| Disposition | Avantage | Inconvénient |
| :--- | :--- | :--- |
| **AoS** (*Array of Structures*) | Accès à tous les champs d'un objet groupés | Charge des champs inutiles en cache lors d'accès vectoriels |
| **SoA** (*Structure of Arrays*) | Accès vectoriel SIMD optimal — cohérence de cache maximale | Accès à un objet complet = plusieurs déréférencements |

- **Row-major order** : en C, les tableaux 2D sont contigus ligne par ligne. Toujours itérer sur les **lignes** à l'extérieur et les **colonnes** à l'intérieur pour exploiter le *prefetching* matériel (lignes de cache de 64 octets).

---

## 4. Qualificateurs & Directives d'optimisation

- **`restrict`** : promet au compilateur qu'aucun autre pointeur ne référence la même zone mémoire dans la portée courante. Débloque la vectorisation SIMD (`-O3` + `-march=native`).
- **`static inline`** : suggère le remplacement direct du corps de la fonction à l'appel. Idéal dans les headers pour les fonctions courtes (évite le coût d'appel + permet l'inlining LTO).
- **`__builtin_expect(cond, 0)`** : indique au compilateur qu'une branche est peu probable (ex. gestion d'erreur) pour optimiser le pipeline d'instructions.

---

## 5. Cas limites et sécurité

> [!WARNING] Pièges mémoire & edge cases
> - **Optimisation prématurée** : toujours mesurer d'abord (`perf stat`, `perf record`, `valgrind --tool=callgrind`). Le compilateur fait souvent mieux que l'humain.
> - **Strict Aliasing & UB** : déréférencer un `int *` casté en `float *` viole la règle de *strict aliasing* → sous `-O2`/`-O3`, le compilateur peut supprimer des écritures jugées impossibles. Utiliser `memcpy` ou une `union` pour le *type punning*.
> - **False Sharing** (threads) : deux threads écrivent des variables distinctes sur la même ligne de cache (64 octets) → invalidation L1 en cascade. Fix : `alignas(64)`.
> - **`-march=native`** : binaire non portable sur CPU différents (instruction set mismatch → SIGILL).

---

## 6. Extraits de code annotés

### SoA vs AoS

```c
/* Moins performant (AoS) : charge z même si on ne somme que x et y */
typedef struct { float x, y, z; } Vec3_AoS;

/* Optimal pour SIMD et cache (SoA) : */
typedef struct {
    float * restrict x;
    float * restrict y;
    float * restrict z;
} Vec3_SoA;

/* Somme vectorisable automatiquement avec -O3 -march=native */
void sum_x(const Vec3_SoA *v, float *out, int n) {
    for (int i = 0; i < n; i++) {
        out[i] = v->x[i] + v->y[i]; /* accès contigus, SIMD-friendly */
    }
}
```

### Branche improbable avec `__builtin_expect`

```c
#define unlikely(x) __builtin_expect(!!(x), 0)

int process(int *buf, int n) {
    if (unlikely(buf == NULL || n <= 0)) return -1; /* Hors du chemin chaud */
    /* Chemin chaud : traitement normal */
    return 0;
}
```

---

## 7. Tests et vérifications

- [ ] Profiler avec `perf stat -e cache-misses,cache-references ./programme` avant et après optimisation.
- [ ] Vérifier l'absence de régression fonctionnelle après activation de `-O3` (UB latent révélé).
- [ ] Tester sur CPU cible si `-march=native` est utilisé (portabilité).
- [ ] Compilation de référence : `-Wall -Wextra -Werror -fsanitize=address,undefined` pour détecter les UB avant d'activer les optimisations agressives.

---

## Connexions

- [[01_SCOLAIRE/02_Informatique/Programmation/pthread_synchronisation|Threads POSIX — False Sharing et alignas(64)]]
- [[01_SCOLAIRE/02_Informatique/Programmation/pointeurs|Pointeurs — restrict et strict aliasing]]
- [[01_SCOLAIRE/02_Informatique/Programmation/bitwise|Opérations bitwise — Optimisations O(1) cycle CPU]]
- [[01_SCOLAIRE/02_Informatique/Projet_OCR/ocr_pipeline_architecture|Projet OCR — Optimisation du pipeline de binarisation]]
- [[01_SCOLAIRE/02_Informatique/README|Informatique]]
- [[99_SYSTEM/skills/skill-dev|Skill Dev — Ingénierie & Bas-niveau]]
- [[99_SYSTEM/templates/tpl_cours_info|Template cours informatique]]

<!-- RELATED:START -->
## Notes connexes
- [[01_SCOLAIRE/02_Informatique/Programmation/pthread_synchronisation|Threads POSIX (pthread) — Synchronisation, Mutex et Variables de Condition]]
- [[01_SCOLAIRE/02_Informatique/Programmation/graphes_prog|Graphes_prog]]
<!-- RELATED:END -->
