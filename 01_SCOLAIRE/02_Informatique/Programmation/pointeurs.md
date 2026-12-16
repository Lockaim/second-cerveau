---
title: "Pointeurs en C — Arithmétique, const et Pièges fatals"
domain: scolaire
category: informatique
type: cours
status: en-cours
tags: [pointeurs, arithmetique-pointeurs, const, dangling-pointer, wild-pointer, c]
updated: 2026-11-25
---

# Pointeurs en C — Arithmétique, const et Pièges fatals

> [!NOTE] Résumé technique
> Un pointeur est une variable contenant l'adresse mémoire virtuelle d'un objet typé. La maîtrise de l'arithmétique des pointeurs, des qualificateurs `const` et des doubles pointeurs est indispensable pour toute programmation bas-niveau en C.

---

## 1. Concept et modèle d'exécution

- **Problème résolu** : accéder et manipuler la mémoire indirectement, passer des tableaux et des structures de grande taille par référence, modifier les variables de l'appelant depuis une fonction.
- **Modèle d'exécution** : modèle mémoire C (C11). Un pointeur `T *p` occupe `sizeof(void *)` octets (8 octets sur x86-64). L'arithmétique est **scalée par `sizeof(T)`**.

---

## 2. Structures de données

### Arithmétique & Équivalence tableaux

- **Pas d'incrémentation** : pour `T *p`, l'expression `p + k` calcule l'adresse `adresse(p) + k × sizeof(T)`.
- **Array decay** : dans la majorité des expressions, un tableau `T arr[N]` se dégrade en pointeur vers son premier élément (`&arr[0]`), **sauf** avec `sizeof(arr)` et `&arr`.
- `arr[i]` est strictement équivalent à `*(arr + i)`.

### Qualificateurs `const` (Lecture de droite à gauche)

| Expression | Pointeur | Valeur pointée |
| :--- | :--- | :--- |
| `const int *p` | mutable | constante |
| `int * const p` | constant | mutable |
| `const int * const p` | constant | constante |

---

## 3. Complexité temporelle et spatiale

| Opération | Coût |
| :--- | :--- |
| Déréférencement `*p` | $O(1)$ — potentiellement coûteux si cache miss |
| Arithmétique `p + k` | $O(1)$ — calcul d'adresse pure |
| `malloc(n)` | $O(1)$ amorti (allocateur système) |
| `free(p)` | $O(1)$ amorti |

---

## 4. Gestion mémoire, registres et ABI

- **Pile vs Tas** : les variables locales vivent sur la pile (durée de vie limitée à la *stack frame*) ; les allocations `malloc` vivent sur le tas (durée de vie jusqu'au `free` correspondant).
- **Convention d'appel System V AMD64** : `rdi`, `rsi`, `rdx`, `rcx`, `r8`, `r9` pour les 6 premiers arguments ; `rax` pour la valeur de retour. Un pointeur en argument occupe un registre entier 64 bits.
- **`void *`** : pointeur générique (pas d'arithmétique définie par la norme ISO C). Caster en `uint8_t *` ou `char *` pour manipuler des octets bruts.

---

## 5. Cas limites et sécurité

> [!WARNING] Pièges mémoire & edge cases
> - **Dangling pointer** : renvoyer l'adresse d'une variable locale (`int x = 42; return &x;`) ou réutiliser un pointeur après `free(p)` sans l'avoir remis à `NULL`. La *stack frame* est détruite au retour.
> - **Wild pointer** (*pointeur non initialisé*) : contient une adresse aléatoire. Toujours initialiser à `NULL` ou à une adresse valide.
> - **Arithmétique sur `void *`** : interdite par la norme ISO C (taille inconnue), bien que tolérée par GCC (pas de 1 octet). Caster explicitement.
> - **Strict aliasing** : déréférencer un `int *` casté en `float *` est un *Undefined Behavior* sous `-O2`/`-O3`. Utiliser `memcpy` ou une `union` pour le *type punning*.

---

## 6. Extraits de code annotés

```c
#include <stdlib.h>
#include <stdint.h>

/* 1. Double pointeur : modifier l'adresse pointée par l'appelant */
int alloc_buffer(char **out_buf, size_t size) {
    *out_buf = malloc(size);
    return (*out_buf != NULL) ? 0 : -1;
}

/* 2. Pointeur de fonction (signature requise par qsort) */
int cmp_int(const void *a, const void *b) {
    int va = *(const int *)a;
    int vb = *(const int *)b;
    return (va > vb) - (va < vb); /* Évite l'overflow de (va - vb) */
}

/* 3. Manipulation d'octets bruts sans violation de strict aliasing */
float int_bits_to_float(uint32_t bits) {
    float result;
    memcpy(&result, &bits, sizeof(float)); /* Type punning légal */
    return result;
}
```

---

## 7. Tests et vérifications

- [ ] Toujours vérifier la valeur de retour de `malloc` avant déréférencement.
- [ ] Remettre le pointeur à `NULL` immédiatement après `free`.
- [ ] Compiler avec `-fsanitize=address,undefined` pour détecter les accès invalides et les UB.
- [ ] `valgrind --leak-check=full` : zéro octets perdus, zéro invalid read/write.

---

## Connexions

- [[01_SCOLAIRE/02_Informatique/Algorithmie/linked_list|Listes chaînées — Application du double pointeur]]
- [[01_SCOLAIRE/02_Informatique/Algorithmie/graphes|Graphes — Pointeurs vers nœuds d'adjacence]]
- [[01_SCOLAIRE/02_Informatique/Assembleur/x86_64_appels_systeme_pile|Assembleur x86-64 — Convention d'appel et registres]]
- [[01_SCOLAIRE/02_Informatique/README|Informatique]]
- [[99_SYSTEM/skills/skill-dev|Skill Dev — Ingénierie & Bas-niveau]]
- [[99_SYSTEM/templates/tpl_cours_info|Template cours informatique]]

<!-- RELATED:START -->
## Notes connexes
- [[01_SCOLAIRE/02_Informatique/Algorithmie/linked_list|Listes chaînées — Complexités, Double Pointeur et Pièges]]
- [[01_SCOLAIRE/02_Informatique/Programmation/graphes_prog|Graphes_prog]]
- [[01_SCOLAIRE/02_Informatique/Programmation/bitwise|Opérations Bit-à-bit (Bitwise) — Idiomes, Bitmasks et Pièges]]
<!-- RELATED:END -->
