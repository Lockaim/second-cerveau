---
title: "Graphes"
domain: scolaire
category: algorithmie
type: cours
status: en-cours
tags: [algorithmie]
updated: 2026-12-07
---
## 1. Fiche de révision 

### Exercice 1 : Union-Find (Trouver-Réunir) & Fermeture transitive $G^*$

- **Structure du vecteur $P$ (version optimisée)** :
    
    - $P[x] < 0 \iff x$ est la **racine** de sa composante connexe, et $\vert{}P[x]\vert{}$ donne la **taille** (nombre de sommets) de cette composante.
        
    - $P[x] \ge 0 \iff P[x]$ est le **père** de $x$ dans l'arborescence.
        
- **Fermeture transitive $G^*$ d'un graphe non orienté** :
    
    - $G^*[u][v] = 1 \iff \text{trouver}(u) == \text{trouver}(v)$ (et $u \neq v$ si la diagonale est neutralisée par `X` comme sur la grille d'examen).
        
    - La relation « être dans la même composante connexe » est une relation d'équivalence : $G^*$ est une union de cliques (blocs symétriques de $1$).
        
- **Validation d'un vecteur $P$ non optimisé (Question 2)** :
    
    - Sans compression de chemins ni union pondérée, chaque racine vaut `-1` et l'union attache arbitrairement une racine à une autre ($P[r_2] = r_1$).
        
    - **3 invariants obligatoires** pour qu'un vecteur $P_i$ soit valide :
        
        1. **Mêmes composantes connexes** que $G$ (aucun lien $P[x] = y$ ne peut traverser d'une composante à une autre).
            
        2. **Exactement une racine (`-1`) par composante connexe**.
            
        3. **Absence de cycle** dans le graphe des pères (chaque composante forme une arborescence orientée vers sa racine).
            
    - _Piège classique_ : $P[x] = y$ **n'impose pas** que $\{x, y\}$ soit une arête de $G$, car l'union relie les _racines_ des arbres contenant les extrémités de l'arête.
        
- **Ajout d'une arête $\{u, v\}$ avec optimisations (Question 3)** :
    
    1. Exécuter $r_u = \text{trouver}(u)$ et $r_v = \text{trouver}(v)$ en appliquant la **compression des chemins** ($P[x] = r$ pour tout sommet $x$ traversé jusqu'à la racine).
        
    2. Si $r_u \neq r_v$, comparer les tailles ($\vert{}P[r_u]\vert{}$ vs $\vert{}P[r_v]\vert{}$, soit $P[r_u] < P[r_v]$ puisque les valeurs sont négatives) : attacher la plus petite racine sous la plus grande et sommer les tailles ($P[r_{\max}] \mathrel{+}= P[r_{\min}]$, puis $P[r_{\min}] = r_{\max}$).
        
    
    - _Complexité_ : $\mathcal{O}(\alpha(n))$ amorti par opération (quasi-constant, $\alpha$ étant la réciproque de la fonction d'Ackermann).
        

### Exercice 2 : DFS, Classification des arcs & Plus long chemin dans un DAG

- **Règles du DFS complet EPITA (Question 1a)** :
    
    - Boucle externe : sommets parcourus par ordre croissant ($0 \to n-1$). Boucle interne : listes d'adjacence déjà triées par ordre croissant.
        
    - **Classification des arcs $(x, y)$** lors d'un DFS sur graphe orienté :
        
        - **Arc d'arbre (tree edge)** : $y$ n'est pas encore visité au moment où $(x, y)$ est exploré.
            
        - **Arc avant (forward edge)** : $y$ est déjà visité et terminé (suffixe), et $y$ est un **descendant** de $x$ dans l'arbre DFS.
            
        - **Arc arrière / de retour (back edge)** : $y$ est visité en **préfixe** mais **pas encore terminé en suffixe** ($y$ est un ancêtre actif dans la pile d'appels) $\iff$ **présence d'un circuit**.
            
        - **Arc croisé (cross edge)** : $y$ est déjà terminé (suffixe), et $y$ n'est ni ancêtre ni descendant de $x$ (autre branche ou autre arbre de la forêt).
            
- **Plus long chemin dans un DAG (Questions 1b & 2)** :
    
    - **Relation de récurrence** (calculée en **suffixe**, après les appels récursifs sur les successeurs) :
        
        $$\text{Long}[x] = \begin{cases} 0 & \text{si } G.\text{adjlists}[x] = \emptyset \\ 1 + \max_{y \in G.\text{adjlists}[x]} \text{Long}[y] & \text{sinon} \end{cases}$$
        
    - **Codage à 3 états du vecteur `Long` (mémoïsation + détection de circuit)** :
        
        - `Long[x] == None` : sommet non visité (Blanc).
            
        - `Long[x] == -1` : sommet en cours de visite / marqué en **préfixe** (Gris). Rencontrer `Long[y] == -1` prouve l'existence d'un arc arrière (circuit) $\implies$ renvoyer `False` puis `None`.
            
        - `Long[x] >= 0` : sommet terminé / marqué en **suffixe** (Noir), contient la longueur optimale depuis $x$ (pas de recalcul).
            
    - **Reconstruction du chemin** : mémoriser `Next[x] = y` dès qu'un voisin améliore `longest`, chercher $s_{\max} = \arg\max_s \text{Long}[s]$, puis dérouler $x \leftarrow \text{Next}[x]$ exactement $\text{Long}[s_{\max}]$ fois.
        
    - _Complexité_ : $\mathcal{O}(\vert{}S\vert{} + \vert{}A\vert{})$ en temps, $\mathcal{O}(\vert{}S\vert{})$ en espace.
        

### Exercice 3 : BFS par niveaux & Plus courts chemins non pondérés

- **Propriété fondamentale du BFS** :
    
    - Dans un graphe non pondéré, le BFS explore les sommets par couches de distance croissante $d = 0, 1, 2, \dots$ depuis `src`. La première fois qu'un sommet $y$ est découvert, sa distance minimale est fixée définitivement.
        
- **Pièges spécifiques à `smallest_level(G, src)`** :
    
    - Distance **strictement positive** ($d > 0$) : `src` ($d = 0$) ne doit jamais être candidat.
        
    - **Égalité de taille** : conserver la plus petite distance $d$, assuré par l'inégalité stricte `len(L) < small`.
        
    - **Fin de parcours (niveau vide)** : après le dernier niveau $d_{\max}$, `q_next` (ou `L`) est vide `[]`. Il faut impérativement vérifier `L != []` avant de comparer `len(L) < small` (sinon `[]` de longueur `0` écrase le résultat).
        
    - _Complexité_ : $\mathcal{O}(\vert{}S\vert{} + \vert{}A\vert{})$ en temps, $\mathcal{O}(\vert{}S\vert{})$ en espace.
        

## 2. Analyse des conventions de code EPITA

1. **Interface stricte des structures** :
    
    - Graphe `G` : `G.order` ($n \in \mathbb{N}^*$), `G.directed` (`bool`), `G.adjlists` (`list[list[int]]`, sommets $0 \dots n-1$, listes triées).
        
    - File `queue.Queue()` : uniquement `q.enqueue(e)`, `q.dequeue()`, `q.isempty()`.
        
    - Pile (DFS itératif) : `list` standard avec `.append(e)` et `.pop()`.
        
2. **Séparation Point d'entrée / Auxiliaire** :
    
    - Fonction publique `nom_fonction(G, ...)` qui alloue les vecteurs d'état (`[False] * G.order` ou `[None] * G.order`) et gère la boucle globale `for s in range(G.order):`.
        
    - Fonction auxiliaire privée préfixée par double underscore `__nom_fonction(G, x, M, ...)` accompagnée d'une docstring précisant les invariants de marquage (préfixe vs suffixe) et le type de retour.
        
3. **Nomenclature canonique** :
    
    - `s` : sommet de départ (source).
        
    - `x` : sommet courant dépilé/défilé/visité.
        
    - `y` : voisin courant dans `for y in G.adjlists[x]:`.
        
    - `M` : tableau de booléens de marquage (`[False] * G.order`).
        
    - `dist`, `parent`, `Long`, `Next` : tableaux de taille `G.order` initialisés à `None` ou `-1`.
        

## 3. Code complet de tous les parcours de graphes (Style EPITA)

### A. Parcours en profondeur (DFS)

#### 1. DFS Récursif Standard (Simple & Complet)


```
def __dfs(G, x, M):
    """Parcours profondeur récursif depuis x. Marque les sommets visités dans M."""
    M[x] = True
    # Traitement PRÉFIXE sur x ici
    for y in G.adjlists[x]:
        if not M[y]:
            __dfs(G, y, M)
    # Traitement SUFFIXE sur x ici


def dfs_from(G, src):
    """Parcours profondeur de la composante accessible depuis src."""
    M = [False] * G.order
    __dfs(G, src, M)
    return M


def dfs_complete(G):
    """Parcours profondeur complet de tout le graphe G."""
    M = [False] * G.order
    for s in range(G.order):
        if not M[s]:
            __dfs(G, s, M)
```

#### 2. DFS Itératif avec Pile (Ordre strictement identique au récursif)

_Note technique : on empile les voisins en ordre inverse pour que `.pop()` dépile le plus petit voisin en premier._


```
def dfs_iterative(G, src):
    """Parcours profondeur itératif depuis src via une pile (list)."""
    M = [False] * G.order
    S = [src]
    while len(S) > 0:
        x = S.pop()
        if not M[x]:
            M[x] = True
            # Traitement sur x ici
            for i in range(len(G.adjlists[x]) - 1, -1, -1):
                y = G.adjlists[x][i]
                if not M[y]:
                    S.append(y)
    return M
```

#### 3. DFS à 3 états (Détection de circuit dans un graphe orienté & Tri topologique)


```
def __has_cycle_directed(G, x, state, topo):
    """
    DFS 3 états depuis x :
    state[i] = 0 (non vu), 1 (en cours / préfixe), 2 (terminé / suffixe).
    Retourne True si un circuit est détecté, sinon empile x en suffixe dans topo.
    """
    state[x] = 1
    for y in G.adjlists[x]:
        if state[y] == 1:
            return True  # Arc arrière -> circuit
        if state[y] == 0:
            if __has_cycle_directed(G, y, state, topo):
                return True
    state[x] = 2
    topo.append(x)  # Ajout en suffixe
    return False


def topological_sort(G):
    """Retourne un tri topologique de G si G est un DAG, None sinon."""
    state = [0] * G.order
    topo = []
    for s in range(G.order):
        if state[s] == 0:
            if __has_cycle_directed(G, s, state, topo):
                return None
    topo.reverse()  # L'ordre topologique est l'inverse de l'ordre suffixe
    return topo
```

#### 4. DFS de détection de cycle dans un graphe NON orienté


```
def __has_cycle_undirected(G, x, p, M):
    """
    DFS depuis x avec père p dans un graphe non orienté.
    Retourne True si un cycle est détecté.
    """
    M[x] = True
    for y in G.adjlists[x]:
        if not M[y]:
            if __has_cycle_undirected(G, y, x, M):
                return True
        elif y != p:
            return True  # Voisin déjà visité autre que le père -> cycle
    return False


def is_cyclic_undirected(G):
    """Teste si le graphe non orienté G contient au moins un cycle."""
    M = [False] * G.order
    for s in range(G.order):
        if not M[s]:
            if __has_cycle_undirected(G, s, -1, M):
                return True
    return False
```

#### 5. DFS avec Classification complète des arcs (Préfixe / Suffixe)


```
def __classify_edges(G, x, pref, suff, timer):
    """
    Classe chaque arc (x, y) en 'tree', 'forward', 'back' ou 'cross'.
    timer est une liste [t] passée par référence.
    """
    timer[0] += 1
    pref[x] = timer[0]
    for y in G.adjlists[x]:
        if pref[y] is None:
            # (x, y) -> arc d'arbre (tree edge)
            __classify_edges(G, y, pref, suff, timer)
        elif suff[y] is None:
            # y visité en préfixe mais pas terminé -> arc arrière (back edge)
            pass
        elif pref[x] < pref[y]:
            # y terminé et découvert après x -> arc avant (forward edge)
            pass
        else:
            # y terminé et découvert avant x -> arc croisé (cross edge)
            pass
    timer[0] += 1
    suff[x] = timer[0]
```

### B. Parcours en largeur (BFS)

#### 6. BFS Standard (Accessibilité & Arbre couvrant des plus courts chemins)


```
def bfs(G, src):
    """Parcours largeur depuis src. Retourne le vecteur parent de l'arbre couvrant."""
    M = [False] * G.order
    parent = [None] * G.order
    q = queue.Queue()
    q.enqueue(src)
    M[src] = True
    while not q.isempty():
        x = q.dequeue()
        for y in G.adjlists[x]:
            if not M[y]:
                M[y] = True
                parent[y] = x
                q.enqueue(y)
    return parent
```

#### 7. BFS avec Vecteur de Distances (Plus courts chemins non pondérés)


```
def bfs_distances(G, src):
    """Retourne le vecteur dist des distances minimales depuis src (None si inaccessible)."""
    dist = [None] * G.order
    q = queue.Queue()
    q.enqueue(src)
    dist[src] = 0
    while not q.isempty():
        x = q.dequeue()
        for y in G.adjlists[x]:
            if dist[y] is None:
                dist[y] = dist[x] + 1
                q.enqueue(y)
    return dist
```

#### 8. BFS Niveau par Niveau à Deux Files


```
def bfs_levels(G, src):
    """Parcours largeur par couches successives de distance."""
    M = [False] * G.order
    q = queue.Queue()
    q_next = queue.Queue()
    q.enqueue(src)
    M[src] = True
    level = 0
    while not q.isempty():
        current_nodes = []
        while not q.isempty():
            x = q.dequeue()
            current_nodes.append(x)
            for y in G.adjlists[x]:
                if not M[y]:
                    M[y] = True
                    q_next.enqueue(y)
        # Ici, current_nodes contient exactement les sommets à distance == level
        level += 1
        q, q_next = q_next, q
```

## 4. Matrice de décision : Quel parcours choisir en partiel ?

|**Questions à se poser devant l'énoncé**|**Parcours & Variante à utiliser**|**Invariant clé**|
|---|---|---|
|**Le problème parle-t-il de _distance_, _plus court chemin_, _nombre minimum d'étapes/arêtes_ ou de _niveaux/couches_ dans un graphe non pondéré ?**|**BFS** (`bfs_distances` ou `bfs_levels` à 2 files)|Le premier passage sur un sommet garantit la distance minimale $d(src, x)$.|
|**Le graphe est-il _orienté_ et demande-t-on s'il est _acyclique (DAG)_, un _ordre de dépendances (tri topologique)_ ou un _plus long chemin_ ?**|**DFS à 3 états** (`None`/`-1`/valeur ou `0`/`1`/`2`) avec traitement **suffixe**|Un arc vers un sommet en état `1` (préfixe) $\iff$ circuit. Le résultat d'un sommet dépend de ses successeurs $\implies$ calcul en remontant (suffixe).|
|**Le graphe est-il _non orienté_ et demande-t-on s'il est un _arbre_, s'il contient un _cycle_, ou combien il a de _composantes connexes_ ?**|**DFS récursif** (avec paramètre `parent` pour les cycles) ou **Union-Find** si on traite une liste d'arêtes|En non orienté, tout voisin déjà marqué différent du père direct ferme un cycle.|
|**Demande-t-on une propriété globale sur _tout_ le graphe (pas de `src` donné) ?**|**Parcours complet** : envelopper l'appel dans `for s in range(G.order): if not M[s]: ...`|Sans cette boucle externe, le parcours s'arrête à la première composante connexe ou au premier puits.|
|**Faut-il reconstituer un _chemin_ ou une _chaîne_ (liste des sommets) et non juste une longueur/distance ?**|Maintenir un tableau **`parent[y] = x`** (BFS, remonter depuis la cible) ou **`Next[x] = y`** (DP/DFS, descendre depuis la source)|`parent` pointe vers l'arrière (arbre couvrant), `Next` pointe vers l'avant (chemin optimal).|

<!-- RELATED:START -->
## Notes connexes
- [[01_SCOLAIRE/02_Informatique/Algorithmie/linked_list|Listes chaînées — Complexités, Double Pointeur et Pièges]]
- [[01_SCOLAIRE/02_Informatique/Programmation/graphes_prog|Graphes_prog]]
<!-- RELATED:END -->
