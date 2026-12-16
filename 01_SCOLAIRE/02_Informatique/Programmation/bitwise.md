---
title: "Opérations Bit-à-bit (Bitwise) — Idiomes, Bitmasks et Pièges"
domain: scolaire
category: informatique
type: cours
status: en-cours
tags: [bitwise, bitmask, manipulation-bits, operateurs-bit, c, uint32]
updated: 2026-11-25
---

# Opérations Bit-à-bit (Bitwise) — Idiomes, Bitmasks et Pièges

> [!NOTE] Résumé technique
> Les opérations bit-à-bit manipulent directement les registres au niveau du bit en $O(1)$ cycle CPU. Elles sont indispensables pour les bitmasks de permissions, le codage/décodage de protocoles, le hachage et les optimisations basse consommation.

---

## 1. Concept et modèle d'exécution

- **Problème résolu** : manipuler des sous-ensembles d'état compactés dans un entier (flags, permissions, masques de couleur, champs de protocole réseau).
- **Modèle d'exécution** : instructions machine directes (`AND`, `OR`, `XOR`, `NOT`, `SHL`, `SHR`) — un cycle CPU chacune sur toute architecture moderne.

---

## 2. Structures de données

### Invariants structurels

- Toujours utiliser des **types non signés** (`uint8_t`, `uint16_t`, `uint32_t`, `uint64_t` de `<stdint.h>` ou littéraux `1U`, `1UL`, `1ULL`) pour éviter l'UB sur les décalages.
- Les `enum` de flags doivent utiliser `1U << k` (unsigned) et non `1 << k` (signed).

---

## 3. Complexité temporelle et spatiale

| Opération | Complexité |
| :--- | :--- |
| Toutes les opérations bitwise | $O(1)$ — 1 cycle CPU |
| Comptage de bits à 1 (`__builtin_popcount`) | $O(1)$ — instruction `POPCNT` HW |
| Isolation du LSB (`x & -x`) | $O(1)$ |

---

## 4. Idiomes fondamentaux

| **Opération**                       | **Expression C**      | **Effet**                                    |
| :---------------------------------- | :-------------------- | :------------------------------------------- |
| **Mettre le bit $k$ à 1** (*Set*)   | `x \|= (1U << k)`     | Force le $k$-ième bit à 1                    |
| **Mettre le bit $k$ à 0** (*Clear*) | `x &= ~(1U << k)`     | Force le $k$-ième bit à 0                    |
| **Inverser le bit $k$** (*Toggle*)  | `x ^= (1U << k)`      | Inverse l'état du $k$-ième bit               |
| **Lire le bit $k$** (*Test*)        | `(x >> k) & 1U`       | Retourne `0` ou `1`                          |
| **Isoler le LSB à 1**               | `x & -x`              | Garde uniquement le bit à 1 le plus à droite |
| **Éteindre le LSB à 1**             | `x & (x - 1)`         | Met à 0 le bit à 1 le plus à droite          |
| **Tester puissance de 2**           | `x && !(x & (x - 1))` | Vrai ssi $x = 2^k$ ($x \neq 0$)              |

---

## 5. Cas limites et sécurité

> [!WARNING] Pièges critiques
> - **Priorité des opérateurs** : `==` et `!=` ont une priorité **supérieure** à `&`, `^` et `|`. `if (flags & MASK == 0)` est évalué comme `flags & (MASK == 0)`. Toujours parenthéser : `(flags & MASK) == 0`.
> - **Types signés = UB** : `1 << 31` sur un `int` 32 bits signé → UB (débordement dans le bit de signe). Toujours `1U << 31`.
> - **Décalage >= taille du type** : `x << 32` sur un `uint32_t` est un UB (comportement indéfini selon C11 §6.5.7).
> - **`>>` sur entier signé négatif** : décalage arithmétique (extension de signe) vs logique — dépend de l'implémentation. Toujours utiliser des non-signés.

---

## 6. Extraits de code annotés

### Bitmask de permissions (pattern canonique)

```c
#include <stdint.h>

enum Permissions {
    PERM_READ  = 1U << 0, /* 0b001 */
    PERM_WRITE = 1U << 1, /* 0b010 */
    PERM_EXEC  = 1U << 2  /* 0b100 */
};

void update_perms(uint32_t *flags) {
    *flags |= (PERM_READ | PERM_WRITE); /* Active R et W */
    *flags &= ~PERM_EXEC;               /* Désactive X */
    if ((*flags & PERM_WRITE) != 0) {   /* Parenthèses obligatoires ! */
        /* Écriture autorisée */
    }
}
```

### Comptage de bits à 1 (Kernighan)

```c
/* O(k) où k = nombre de bits à 1 — plus rapide que O(32) naïf */
int popcount_k(uint32_t x) {
    int count = 0;
    while (x) {
        x &= (x - 1); /* Éteint le LSB à 1 */
        count++;
    }
    return count;
    /* En production : __builtin_popcount(x) → instruction POPCNT sur x86 */
}
```

---

## 7. Tests et vérifications

- [ ] Tester `update_perms` avec `flags = 0`, `flags = 0xFF`, `flags = PERM_EXEC` seul.
- [ ] Vérifier `popcount_k(0) == 0`, `popcount_k(0xFFFFFFFF) == 32`, `popcount_k(1U << 31) == 1`.
- [ ] Compiler avec `-Wall -Wextra -Werror -fsanitize=undefined` pour détecter les décalages hors-bornes.
- [ ] Tester la priorité des opérateurs : écrire un test unitaire qui échoue intentionnellement sans parenthèses.

---

## Connexions

- [[01_SCOLAIRE/02_Informatique/Programmation/optimisation_c|Optimisation C — Opérations O(1) cycle CPU]]
- [[01_SCOLAIRE/02_Informatique/Assembleur/x86_64_appels_systeme_pile|Assembleur x86-64 — Instructions AND/OR/XOR au niveau registre]]
- [[01_SCOLAIRE/02_Informatique/Projet_OCR/ocr_pipeline_architecture|Projet OCR — Bitmasks pour masques de pixels]]
- [[01_SCOLAIRE/02_Informatique/README|Informatique]]
- [[99_SYSTEM/skills/skill-dev|Skill Dev — Ingénierie & Bas-niveau]]
- [[99_SYSTEM/templates/tpl_cours_info|Template cours informatique]]

<!-- RELATED:START -->
## Notes connexes
- [[01_SCOLAIRE/02_Informatique/Programmation/graphes_prog|Graphes_prog]]
- [[01_SCOLAIRE/02_Informatique/Programmation/pointeurs|Pointeurs en C — Arithmétique, const et Pièges fatals]]
<!-- RELATED:END -->
