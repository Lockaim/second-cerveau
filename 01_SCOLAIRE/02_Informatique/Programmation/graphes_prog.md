---
title: "Graphes_prog"
domain: scolaire
category: programmation
type: cours
status: en-cours
tags: [programmation]
updated: 2026-12-16
---
# Graphes — Représentations, Parcours et Complexités

> [!NOTE] Résumé technique
> Un graphe $G = (V, E)$ est une structure abstraite centrale en algorithmie. Le choix de représentation mémoire (matrice, liste, CSR) détermine les complexités d'accès et l'efficacité des parcours BFS/DFS.

---

## 1. Concept et modèle d'exécution

- **Problème résolu** : modéliser des relations binaires entre des entités (sommets $V$) via des arêtes $E$. Entrée : ensemble de paires $(u, v)$ et poids optionnels. Sortie : structure interrogeable (voisins, chemins, cycles).
- **Modèle d'exécution** : modèle RAM. Les graphes creux vivent en liste d'adjacence sur le tas ; les graphes denses utilisent une matrice 2D contiguë en mémoire.

---

## 2. Structures de données

### Représentation en mémoire & Complexités

| **Structure** | **Espace** | **Tester arête (u,v)** | **Parcourir voisins de u** | **Usage optimal** |
| :--- | :--- | :--- | :--- | :--- |
| **Matrice d'adjacence** (`int adj[V][V]`) | $O(\|V\|^2)$ | $O(1)$ | $O(\|V\|)$ | Graphes denses ($\|E\| \approx \|V\|^2$) |
| **Liste d'adjacence** (`Node **adj`) | $O(\|V\| + \|E\|)$ | $O(\deg(u))$ | $O(\deg(u))$ | Graphes creux (cas général) |
| **CSR** (*Compressed Sparse Row*) | $O(\|V\| + \|E\|)$ | $O(\log(\deg(u)))$ | $O(\deg(u))$ | Calcul haute performance (cache-friendly) |

- **Invariants structurels** : pour un graphe non orienté, chaque arête $(u, v)$ est stockée deux fois (`adj[u] → v` et `adj[v] → u`).

---

## 3. Complexité temporelle et spatiale

| Opération | Meilleur cas | Cas moyen | Pire cas | Espace auxiliaire |
| :--- | :--- | :--- | :--- | :--- |
| BFS / DFS | $O(\|V\| + \|E\|)$ | $O(\|V\| + \|E\|)$ | $O(\|V\| + \|E\|)$ | $O(\|V\|)$ |
| Test arête (matrice) | $O(1)$ | $O(1)$ | $O(1)$ | $O(1)$ |
| Test arête (liste) | $O(1)$ | $O(\deg(u)/2)$ | $O(\deg(u))$ | $O(1)$ |

- **Facteurs matériels** : la liste d'adjacence provoque du *pointer chasing* (cache misses) ; la matrice est cache-friendly en ligne.

---

## 4. Gestion mémoire, registres et ABI

- **Tas** : les nœuds `Edge` sont alloués dynamiquement avec `malloc`. Libération récursive/itérative obligatoire (risque de fuite mémoire).
- **`calloc` vs `malloc`** : `calloc(n, sizeof(Edge *))` initialise tous les pointeurs à `NULL` — invariant capital pour éviter les déréférencements invalides.

---

## 5. Cas limites et sécurité

> [!WARNING] Pièges mémoire & edge cases
> - Graphe vide ($|V| = 0$ ou $|E| = 0$) : allouer un tableau de taille 0 est légal en C (pointeur non-NULL mais non déréférençable).
> - Oublier `bool visited[V]` → boucle infinie sur tout cycle.
> - DFS récursif sur chemin linéaire de $10^5$ nœuds → *stack overflow* : basculer sur pile explicite allouée sur le tas.
> - Graphe non orienté : toujours appeler `graph_add_edge` **deux fois** (dans les deux sens).

---

## 6. Extraits de code annotés

### Implémentation standard (Liste d'adjacence)

```c
#include <stdlib.h>

typedef struct Edge {
    int to;
    int weight;
    struct Edge *next;
} Edge;

typedef struct Graph {
    int num_vertices;
    Edge **adj;
} Graph;

Graph *graph_create(int n) {
    Graph *g = malloc(sizeof(Graph));
    if (!g) return NULL;
    g->num_vertices = n;
    g->adj = calloc(n, sizeof(Edge *)); /* Initialise tous les pointeurs à NULL */
    if (!g->adj) { free(g); return NULL; }
    return g;
}

void graph_add_edge(Graph *g, int u, int v, int w) {
    Edge *e = malloc(sizeof(Edge));
    if (!e) return; /* Toujours vérifier malloc */
    e->to = v;
    e->weight = w;
    e->next = g->adj[u];
    g->adj[u] = e;
}

void graph_free(Graph *g) {
    for (int i = 0; i < g->num_vertices; i++) {
        Edge *curr = g->adj[i];
        while (curr) {
            Edge *nxt = curr->next;
            free(curr);
            curr = nxt;
        }
    }
    free(g->adj);
    free(g);
}
```

### Parcours BFS (file FIFO)

```c
#include <stdbool.h>
/* BFS depuis la source src — O(|V| + |E|) */
void bfs(Graph *g, int src) {
    bool *visited = calloc(g->num_vertices, sizeof(bool));
    int *queue = malloc(g->num_vertices * sizeof(int));
    int head = 0, tail = 0;
    visited[src] = true;
    queue[tail++] = src;
    while (head < tail) {
        int u = queue[head++];
        for (Edge *e = g->adj[u]; e; e = e->next) {
            if (!visited[e->to]) {
                visited[e->to] = true;
                queue[tail++] = e->to;
            }
        }
    }
    free(visited);
    free(queue);
}
```

---

## 7. Tests et vérifications

- [ ] `graph_create(0)` → pointeur valide, aucun accès hors bornes.
- [ ] `graph_add_edge` suivi de `graph_free` : zéro fuite détectée par Valgrind.
- [ ] BFS sur graphe avec cycle : terminaison garantie, chaque sommet visité exactement une fois.
- [ ] DFS sur chemin linéaire de 1 000 nœuds : pas de stack overflow (vérifier avec pile explicite).
- [ ] Compilation : `-Wall -Wextra -Werror -fsanitize=address,undefined`.

---

## Connexions

- [[01_SCOLAIRE/02_Informatique/Algorithmie/linked_list|Listes chaînées — Prérequis pointeurs]]
- [[01_SCOLAIRE/02_Informatique/Programmation/pointeurs|Pointeurs — Arithmétique et double pointeur]]
- [[01_SCOLAIRE/02_Informatique/Projet_OCR/ocr_pipeline_architecture|Projet OCR — Architecture du pipeline]]
- [[01_SCOLAIRE/02_Informatique/README|Informatique]]
- [[99_SYSTEM/skills/skill-dev|Skill Dev — Ingénierie & Bas-niveau]]
- [[99_SYSTEM/templates/tpl_cours_info|Template cours informatique]]

<!-- RELATED:START -->
## Notes connexes
- [[01_SCOLAIRE/02_Informatique/Algorithmie/graphes|Graphes]]
- [[01_SCOLAIRE/02_Informatique/Algorithmie/linked_list|Listes chaînées — Complexités, Double Pointeur et Pièges]]
- [[01_SCOLAIRE/02_Informatique/Programmation/pointeurs|Pointeurs en C — Arithmétique, const et Pièges fatals]]
<!-- RELATED:END -->
