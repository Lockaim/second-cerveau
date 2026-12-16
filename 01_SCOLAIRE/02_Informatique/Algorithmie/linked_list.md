---
title: "Listes chaînées — Complexités, Double Pointeur et Pièges"
domain: scolaire
category: algorithmie
type: cours
status: en-cours
tags: [liste-chainee, pointeurs, double-pointeur, use-after-free, algorithmie]
updated: 2026-11-25
---

# Listes chaînées — Complexités, Double Pointeur et Pièges

> [!NOTE] Résumé technique
> Une liste chaînée est une collection de nœuds alloués dynamiquement sur le tas, reliés par des pointeurs. Elle offre une insertion/suppression en $O(1)$ en tête, mais un accès séquentiel en $O(n)$ et une mauvaise localité cache par rapport aux tableaux continus.

---

## 1. Concept et modèle d'exécution

- **Problème résolu** : collection dynamique de taille inconnue à la compilation, avec insertions/suppressions fréquentes en tête ou position connue. Entrée : valeurs à insérer. Sortie : séquence ordonnée accessible par traversée.
- **Modèle d'exécution** : modèle RAM. Chaque nœud est alloué séparément sur le tas — pas de contigüité mémoire garantie (source de cache misses).

---

## 2. Structures de données

- **Représentation en mémoire** : chaque nœud `Node` contient une valeur et un pointeur `next` (ou `prev` pour doublement chaînée). `sizeof(Node)` = `sizeof(int)` + `sizeof(Node *)` + padding éventuel.
- **Invariants structurels** : le dernier nœud a `next == NULL` ; la tête `head` vaut `NULL` si et seulement si la liste est vide.

---

## 3. Complexité temporelle et spatiale

| **Opération** | **Liste simple** | **Liste double** | **Tableau dynamique** |
| :--- | :--- | :--- | :--- |
| **Accès à l'index $i$** | $O(n)$ | $O(n)$ | $O(1)$ |
| **Insertion / Suppression en tête** | $O(1)$ | $O(1)$ | $O(n)$ |
| **Insertion / Suppression en queue** | $O(1)$ avec `tail` | $O(1)$ | $O(1)$ amorti |
| **Suppression d'un nœud $p$ connu** | $O(n)$ (besoin du précédent) | $O(1)$ | $O(n)$ |

- **Facteurs matériels** : chaque saut `curr->next` peut provoquer un *cache miss* (*pointer chasing*), rendant le parcours bien plus lent qu'un tableau contigu à taille égale.

---

## 4. Gestion mémoire, registres et ABI

- **Tas** : chaque nœud est `malloc`'é individuellement. La libération doit traverser toute la liste — oublier de sauvegarder `curr->next` **avant** `free(curr)` provoque un *use-after-free*.
- **Double pointeur `Node **indirect`** : permet de modifier le pointeur *vers* un nœud (y compris `head`) sans cas particulier, en écrivant à travers le pointeur vers pointeur.

---

## 5. Cas limites et sécurité

> [!WARNING] Pièges mémoire & edge cases
> - **Use-after-free** : accéder à `curr->next` après `free(curr)` — toujours sauvegarder `next` avant libération.
> - **Perte de la tête** : itérer avec `head = head->next` directement au lieu d'un curseur `curr`.
> - **Liste vide** : `head == NULL` — toute opération doit vérifier `*indirect != NULL` avant déréférencement.
> - **Performance cache** : sur de grands volumes, préférer un tableau dynamique (`realloc`) pour ses accès séquentiels cache-friendly.

---

## 6. Extraits de code annotés

### Pattern avancé : Double pointeur (élimination des cas limites)

```c
#include <stdlib.h>

typedef struct Node {
    int val;
    struct Node *next;
} Node;

/* Supprime le premier nœud contenant target, sans cas particulier sur head */
void list_remove(Node **head, int target) {
    Node **indirect = head;
    while (*indirect != NULL && (*indirect)->val != target) {
        indirect = &(*indirect)->next;
    }
    if (*indirect != NULL) {
        Node *to_free = *indirect;
        *indirect = to_free->next; /* Redirige le lien avant free */
        free(to_free);
    }
}

/* Libération complète : sauvegarde de next obligatoire avant free */
void list_free(Node **head) {
    Node *curr = *head;
    while (curr != NULL) {
        Node *next = curr->next; /* CRITIQUE : sauvegarder avant free */
        free(curr);
        curr = next;
    }
    *head = NULL; /* Évite le dangling pointer sur l'appelant */
}
```

---

## 7. Tests et vérifications

- [ ] Suppression sur liste vide (`head == NULL`) : aucun crash.
- [ ] Suppression du premier élément : `head` correctement mis à jour.
- [ ] Suppression du dernier élément : `next` du précédent mis à `NULL`.
- [ ] `list_free` suivi de vérification Valgrind : zéro octets perdus, zéro accès invalide.
- [ ] Compilation : `-Wall -Wextra -Werror -fsanitize=address,undefined`.

---

## Connexions

- [[01_SCOLAIRE/02_Informatique/Programmation/pointeurs|Pointeurs — Arithmétique et double pointeur]]
- [[01_SCOLAIRE/02_Informatique/Algorithmie/graphes|Graphes — Utilise les listes chaînées pour les listes d'adjacence]]
- [[01_SCOLAIRE/02_Informatique/README|Informatique]]
- [[99_SYSTEM/skills/skill-dev|Skill Dev — Ingénierie & Bas-niveau]]
- [[99_SYSTEM/templates/tpl_cours_info|Template cours informatique]]

<!-- RELATED:START -->
## Notes connexes
- [[01_SCOLAIRE/02_Informatique/Algorithmie/graphes|Graphes]]
- [[01_SCOLAIRE/02_Informatique/Programmation/pointeurs|Pointeurs en C — Arithmétique, const et Pièges fatals]]
- [[01_SCOLAIRE/02_Informatique/Programmation/graphes_prog|Graphes_prog]]
<!-- RELATED:END -->
