---
title: "Assembleur x86-64 : Convention System V, pile et appels système"
domain: scolaire
category: assembleur
type: cours
status: revise
tags: [assembleur, x86-64, abi, system-v, linux, bas-niveau]
updated: 2026-11-24
---

# Assembleur x86-64 : Convention d'appel System V, pile et appels système

> [!NOTE] Résumé technique
> Spécification de l'interface binaire (ABI System V AMD64) sous Linux : passage des paramètres par registres, organisation des cadres de pile alignés à 16 octets et transition noyau via `syscall`.

---

## 1. Concept et modèle d'exécution

- **Architecture** : processeur x86-64 en mode long 64 bits (adresses virtuelles sur 64 bits, *little-endian*).
- **Pile d'exécution** : croît vers les **adresses basses** (`push` décrémente `rsp` de 8 octets ; `pop` l'incrémente de 8 octets).
- **Pointeur d'instruction** : `rip` (adressage relatif `[rel sym]` obligatoire pour du code indépendant de la position / PIE).

---

## 2. Structures de données et registres (System V AMD64 ABI)

| Rôle dans l'appel | Registres entiers / pointeurs | Préservation par l'appelé (*callee*) |
| :--- | :--- | :--- |
| Paramètres 1 à 6 (fonction C) | `rdi`, `rsi`, `rdx`, `rcx`, `r8`, `r9` | Non (*caller-saved*) |
| Valeur de retour | `rax` (et `rdx` si 128 bits) | Non (*caller-saved*) |
| Paramètres `syscall` Linux | `rax` (n° syscall), `rdi`, `rsi`, `rdx`, `r10`, `r8`, `r9` | `rcx` et `r11` écrasés par le CPU |
| Registres préservés | `rbx`, `rbp`, `rsp`, `r12`, `r13`, `r14`, `r15` | **Oui (*callee-saved*)** |

---

## 3. Complexité temporelle et spatiale

| Opération | Temps | Espace pile | Coût matériel |
| :--- | :--- | :--- | :--- |
| Passage d'argument par registre | $O(1)$ | $0$ octet | $\le 1$ cycle (pas d'accès mémoire) |
| `push` / `pop` sur pile | $O(1)$ | $8$ octets | L1d cache hit (~3–4 cycles) + *stack engine* |
| Changement de contexte `syscall` | $O(1)$ | Cadre noyau | ~100–300 cycles (passage ring 3 → ring 0, KPTI) |

---

## 4. Gestion mémoire, alignement et ABI

- **Règle stricte d'alignement à 16 octets** :
  - Juste **avant** l'instruction `call`, `rsp` doit être multiple de `16` (`rsp % 16 == 0`).
  - L'instruction `call` empile l'adresse de retour (8 octets), donc à l'entrée de la fonction appelée `rsp % 16 == 8`.
  - Un prologue `push rbp` rétablit alors l'alignement `rsp % 16 == 0` avant toute allocation locale `sub rsp, 16*k`.
- **Zone rouge (*Red Zone*)** : 128 octets sous `rsp` utilisables par une fonction *leaf* (sans `call` ni signal) en espace utilisateur System V, **interdits** dans le noyau ou sous Windows x64.

---

## 5. Cas limites et sécurité

> [!WARNING] Pièges critiques en x86-64
> - **Crash `SIGSEGV` sur instructions SSE/AVX (`movaps`)** : provoqué par un défaut d'alignement de `rsp` à 16 octets lors d'un appel à `printf` ou `malloc`.
> - **Oubli de `r10` dans `syscall`** : le noyau utilise `r10` à la place de `rcx` pour le 4e argument car l'instruction matérielle `syscall` sauvegarde `rip` dans `rcx` et `rflags` dans `r11`.
> - **Écriture partielle 32 bits vs 8/16 bits** : écrire dans `eax` met à zéro les 32 bits de poids fort de `rax`, mais écrire dans `al` ou `ax` laisse les bits supérieurs intacts (risque de valeur résiduelle).

---

## 6. Extrait de code annoté (NASM, Linux x86-64)

```nasm
; int64_t sum_array(const int64_t *arr, size_t n)
; Entrées : rdi = arr (peut être NULL), rsi = n
; Sortie  : rax = somme (0 si arr == NULL ou n == 0)
global sum_array
section .text

sum_array:
    xor     eax, eax            ; somme = 0 (met à zéro tout rax)
    test    rdi, rdi            ; garde contre pointeur NULL
    jz      .done
    test    rsi, rsi            ; garde contre n == 0
    jz      .done

    xor     ecx, ecx            ; indice i = 0
.loop:
    add     rax, [rdi + rcx*8]  ; accès int64_t[i]
    inc     rcx
    cmp     rcx, rsi
    jb      .loop               ; saut non signé (size_t)
.done:
    ret
```

---

## 7. Tests et vérifications

- [x] Assemblage NASM (`nasm -f elf64`) et édition de liens avec driver de test C (`gcc -Wall -Wextra -Werror`).
- [x] Cas testés : tableau vide (`n = 0`), pointeur `NULL`, 1 élément négatif, tableau de grande taille sous Valgrind (`0 errors`).

---

## Connexions

- [[01_SCOLAIRE/02_Informatique/Assembleur/README|Assembleur — Index]]
- [[01_SCOLAIRE/01_Sciences_Fondamentales/Electronique/tp_filtre_rc_bode|Électronique — TP Filtre RC]]
- [[01_SCOLAIRE/02_Informatique/Projet_OCR/ocr_pipeline_architecture|Projet OCR]] — Optimisation mémoire et caches en C.
- [[99_SYSTEM/skills/skill-dev|Skill Dev]]
- [[99_SYSTEM/templates/tpl_cours_info|tpl_cours_info.md]]

<!-- RELATED:START -->
## Notes connexes
- [[01_SCOLAIRE/02_Informatique/Programmation/graphes_prog|Graphes_prog]]
<!-- RELATED:END -->
