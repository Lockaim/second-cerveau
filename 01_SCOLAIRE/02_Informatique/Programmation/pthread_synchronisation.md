---
title: "Threads POSIX (pthread) — Synchronisation, Mutex et Variables de Condition"
domain: scolaire
category: informatique
type: cours
status: en-cours
tags: [pthread, threads, mutex, condition-variable, data-race, deadlock, false-sharing, c]
updated: 2026-11-25
---

# Threads POSIX (pthread) — Synchronisation, Mutex et Variables de Condition

> [!NOTE] Résumé technique
> Au sein d'un même processus, les threads partagent le tas, les variables globales et le code, mais chacun possède sa propre pile et ses registres. La synchronisation correcte (mutex, variables de condition, atomiques) est indispensable pour éviter les data races — Undefined Behavior en C11.

---

## 1. Concept et modèle d'exécution

- **Problème résolu** : paralléliser des tâches indépendantes ou producteur/consommateur tout en garantissant la cohérence des données partagées.
- **Modèle d'exécution** : modèle mémoire C11. Les threads partagent le **tas** (*heap*), `.data`, `.bss`, `.text`, mais chacun possède sa propre **pile** (*stack*) et ses registres CPU. Les opérations non atomiques sur des données partagées constituent un *data race* = UB.

---

## 2. Structures de données

### Primitives essentielles (`<pthread.h>`)

| Primitive | Rôle |
| :--- | :--- |
| `pthread_mutex_t` | Exclusion mutuelle — protège une section critique |
| `pthread_cond_t` | Attente passive d'un changement d'état (sans *busy-waiting*) |
| `<stdatomic.h>` | Opérations *lock-free* pour compteurs ou drapeaux simples |
| `pthread_create` | Lance un thread |
| `pthread_join` | Attend la fin + récupère la valeur de retour + libère le descripteur |
| `pthread_detach` | Libération automatique à la terminaison du thread |

---

## 3. Complexité temporelle et spatiale

| Opération | Coût |
| :--- | :--- |
| `pthread_mutex_lock` / `unlock` | $O(1)$ — instruction atomique + syscall si contention |
| `pthread_cond_wait` | $O(1)$ — suspend le thread (libère le CPU) |
| `pthread_create` | $O(1)$ amorti — allocation de pile (~8 Mo par défaut sur Linux) |

- **Facteurs matériels** : *false sharing* peut annuler tout gain de parallélisme même sans contention de mutex.

---

## 4. Gestion mémoire, registres et ABI

- **Pile par thread** : chaque thread obtient une pile indépendante allouée par le noyau (taille configurable via `pthread_attr_setstacksize`). Variables locales d'un thread invisibles des autres.
- **Passage d'arguments** : `pthread_create` passe un `void *arg` — caster proprement et **ne jamais passer l'adresse d'une variable locale** qui sera détruite à la sortie de la *stack frame* appelante.

---

## 5. Cas limites et sécurité

> [!WARNING] Pièges mémoire & edge cases
> - **Data Race** : accès concurrent sans synchronisation à une même adresse mémoire (au moins une écriture) → *Undefined Behavior* en C11. Détectable avec `-fsanitize=thread`.
> - **Deadlock** : Thread A verrouille $M_1$ puis attend $M_2$, Thread B verrouille $M_2$ puis attend $M_1$. **Fix** : imposer un ordre global strict d'acquisition des verrous.
> - **Spurious wakeup** : `pthread_cond_wait` peut se réveiller sans signal. Toujours envelopper dans une boucle `while (!condition)`.
> - **False Sharing** : deux threads écrivent dans des variables distinctes sur la même ligne de cache (64 octets) → invalidation en cascade du cache L1. **Fix** : espacer avec `alignas(64)`.

---

## 6. Extraits de code annotés

### Pattern canonique : Mutex + Variable de condition (Producteur/Consommateur)

```c
#include <pthread.h>
#include <stdbool.h>

pthread_mutex_t mtx = PTHREAD_MUTEX_INITIALIZER;
pthread_cond_t  cv  = PTHREAD_COND_INITIALIZER;
bool ready = false;

void *consumer(void *arg) {
    (void)arg;
    pthread_mutex_lock(&mtx);
    /* TOUJOURS une boucle while (protection contre les spurious wakeups) */
    while (!ready) {
        pthread_cond_wait(&cv, &mtx);
    }
    /* Section critique : donnée prête */
    pthread_mutex_unlock(&mtx);
    return NULL;
}

void *producer(void *arg) {
    (void)arg;
    pthread_mutex_lock(&mtx);
    ready = true;
    pthread_cond_signal(&cv); /* ou pthread_cond_broadcast(&cv) pour tous les consommateurs */
    pthread_mutex_unlock(&mtx);
    return NULL;
}
```

### Fix False Sharing avec `alignas`

```c
#include <stdalign.h>
#include <stdatomic.h>

/* Chaque compteur sur sa propre ligne de cache (64 octets) */
typedef struct {
    alignas(64) atomic_long count;
} PaddedCounter;

PaddedCounter counters[4]; /* 4 cœurs, 0 false sharing */
```

---

## 7. Tests et vérifications

- [ ] Compiler avec `-fsanitize=thread` pour détecter les data races à l'exécution.
- [ ] Vérifier l'absence de deadlock avec `helgrind` (Valgrind).
- [ ] Tester le scénario où le producteur signal **avant** que le consommateur n'entre dans `wait` — le `while (!ready)` doit couvrir ce cas.
- [ ] Vérifier que chaque thread `pthread_join`'é libère correctement ses ressources (zéro fuite mémoire).

---

## Connexions

- [[01_SCOLAIRE/02_Informatique/Programmation/optimisation_c|Optimisation C — False Sharing et localité mémoire]]
- [[01_SCOLAIRE/02_Informatique/Programmation/pointeurs|Pointeurs — Passage d'arguments à pthread_create]]
- [[01_SCOLAIRE/02_Informatique/Projet_OCR/ocr_pipeline_architecture|Projet OCR — Architecture pipeline parallélisable]]
- [[01_SCOLAIRE/02_Informatique/README|Informatique]]
- [[99_SYSTEM/skills/skill-dev|Skill Dev — Ingénierie & Bas-niveau]]
- [[99_SYSTEM/templates/tpl_cours_info|Template cours informatique]]

<!-- RELATED:START -->
## Notes connexes
- [[01_SCOLAIRE/02_Informatique/Programmation/graphes_prog|Graphes_prog]]
- [[01_SCOLAIRE/02_Informatique/Programmation/optimisation_c|Optimisation en C — Compilateur, Mémoire Cache et Aliasing]]
<!-- RELATED:END -->
