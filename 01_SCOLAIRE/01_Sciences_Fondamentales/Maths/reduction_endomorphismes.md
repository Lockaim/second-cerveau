---
title: "Réduction des endomorphismes : diagonalisation et trigonalisation"
domain: scolaire
category: maths
type: fiche-latex
status: en-cours
tags: [maths, algebre-lineaire, reduction, fiche-latex]
updated: 2026-11-24
deadline: 2026-12-10
---

# Réduction des endomorphismes : diagonalisation et trigonalisation

> [!NOTE] Objectifs de la fiche
> - Maîtriser les critères nécessaires et suffisants de diagonalisabilité et de trigonalisabilité en dimension finie.
> - Savoir relier polynôme caractéristique, polynôme minimal, sous-espaces propres et invariants spectraux.
> - Éviter les confusions classiques entre $\mathbb{R}$ et $\mathbb{C}$ et entre multiplicité algébrique et géométrique.

---

## 1. Définitions formelles

Soient $\mathbb{K} \in \{\mathbb{R}, \mathbb{C}\}$, $E$ un $\mathbb{K}$-espace vectoriel de **dimension finie** $n \ge 1$, et $u \in \mathcal{L}(E)$.

### Définition 1 — Valeur propre, vecteur propre, sous-espace propre

Un scalaire $\lambda \in \mathbb{K}$ est **valeur propre** de $u$ s'il existe $x \in E \setminus \{0_E\}$ tel que $u(x) = \lambda x$. L'ensemble $E_\lambda(u) = \ker(u - \lambda \operatorname{id}_E)$ est alors un sous-espace vectoriel non nul appelé **sous-espace propre** associé à $\lambda$.

- Le **spectre** de $u$ est $\operatorname{Sp}_{\mathbb{K}}(u) = \{\lambda \in \mathbb{K} \mid \ker(u - \lambda \operatorname{id}_E) \neq \{0_E\}\}$.
- **Polynôme caractéristique** (en base quelconque avec matrice $A = \operatorname{Mat}_{\mathcal{B}}(u)$) :

$$
\chi_u(X) = \det(X I_n - A) = X^n - \operatorname{tr}(A)\,X^{n-1} + \dots + (-1)^n \det(A)
$$

---

## 2. Théorèmes et hypothèses exactes

### Théorème 1 — Caractérisation de la diagonalisabilité

**Hypothèses** : $E$ est un $\mathbb{K}$-ev de dimension finie $n \ge 1$ et $u \in \mathcal{L}(E)$.

**Équivalences** : les propositions suivantes sont équivalentes :
1. $u$ est diagonalisable (il existe une base de $E$ formée de vecteurs propres de $u$).
2. $E = \bigoplus_{\lambda \in \operatorname{Sp}_{\mathbb{K}}(u)} E_\lambda(u)$, soit $\sum_{\lambda \in \operatorname{Sp}_{\mathbb{K}}(u)} \dim E_\lambda(u) = n$.
3. $\chi_u$ est **scindé sur $\mathbb{K}$** et pour tout $\lambda \in \operatorname{Sp}_{\mathbb{K}}(u)$, $\dim E_\lambda(u) = m_\lambda(\chi_u)$.
4. Il existe un polynôme $P \in \mathbb{K}[X]$ **scindé à racines simples** tel que $P(u) = 0$.

### Théorème 2 — Condition suffisante (non nécessaire) de diagonalisabilité

**Hypothèse** : $\chi_u$ possède $n$ racines distinctes dans $\mathbb{K}$ (polynôme scindé à racines simples).

**Conclusion** : $u$ est diagonalisable et $\dim E_\lambda(u) = 1$ pour toute valeur propre $\lambda$.

> [!IMPORTANT] Réciproque fausse !
> La matrice identité $I_n$ ($n \ge 2$) est diagonalisable bien que $\chi_{I_n}(X) = (X - 1)^n$ admette une racine multiple d'ordre $n$.

### Théorème 3 — Trigonalisation et Théorème spectral

- **Trigonalisation** : Sous l'hypothèse que $E$ est de dimension finie, $u$ est trigonalisable sur $\mathbb{K}$ **si et seulement si** $\chi_u$ est scindé sur $\mathbb{K}$ (donc **toujours** vrai sur $\mathbb{C}$).
- **Théorème spectral (réel)** : Si $E$ est un espace **euclidien** et $u \in \mathcal{S}(E)$ est un endomorphisme **symétrique** ($\forall x,y \in E,\ \langle u(x), y \rangle = \langle x, u(y) \rangle$), alors $u$ est diagonalisable dans une **base orthonormée** de $E$ et ses sous-espaces propres sont deux à deux orthogonaux.

---

## 3. Formulaires et invariants

| Objet / Invariant | Formule (si $\chi_u$ scindé de racines $\lambda_1, \dots, \lambda_n$ avec multiplicité) | Remarque |
| :--- | :--- | :--- |
| Trace | $\operatorname{tr}(A) = \sum_{i=1}^n a_{ii} = \sum_{k=1}^n \lambda_k$ | Invariant par similitude |
| Déterminant | $\det(A) = \prod_{k=1}^n \lambda_k$ | $0 \in \operatorname{Sp}(u) \Leftrightarrow u$ non inversible |
| Encadrement dimension | $1 \le \dim E_\lambda(u) \le m_\lambda(\chi_u)$ | Valable pour toute $\lambda \in \operatorname{Sp}(u)$ |
| Puissances ($A = P D P^{-1}$) | $A^k = P D^k P^{-1}$ pour tout $k \in \mathbb{N}$ | Étendu à $k \in \mathbb{Z}$ si $0 \notin \operatorname{Sp}(A)$ |

---

## 4. Méthode de résolution en 4 étapes

1. **Calculer $\chi_A(X)$ sous forme factorisée** : utiliser opérations sur lignes/colonnes pour éviter de développer un déterminant brut de degré $\ge 3$.
2. **Vérifier si $\chi_A$ est scindé dans $\mathbb{K}$** : sur $\mathbb{R}$, une racine complexe non réelle bloque immédiatement la diagonalisation et la trigonalisation réelles.
3. **Calculer $\dim E_\lambda = n - \operatorname{rg}(A - \lambda I_n)$** pour chaque valeur propre multiple ; si $\dim E_\lambda < m_\lambda$ pour au moins une valeur propre, $A$ n'est pas diagonalisable.
4. **Construire $P$ et vérifier** : concaténer des bases des $E_\lambda$ dans les colonnes de $P$, vérifier $\det(P) \neq 0$ et contrôler $A P = P D$.

---

## 5. Pièges d'examen

> [!WARNING] Erreurs classiques à éviter
> - Oublier que $0_E$ n'est **jamais** un vecteur propre (même si $0$ peut être valeur propre).
> - Écrire $P D P^{-1}$ sans vérifier que le corps de base est $\mathbb{R}$ (ex. rotation plane d'angle $\theta \notin \pi\mathbb{Z}$ : diagonalisable sur $\mathbb{C}$, pas sur $\mathbb{R}$).
> - Confondre matrices semblables ($B = P^{-1} A P$) et matrices équivalentes ($B = Q^{-1} A P$) : deux matrices équivalentes n'ont pas forcément le même spectre.
> - Contre-exemple nilpotent : $N = \begin{pmatrix} 0 & 1 \\ 0 & 0 \end{pmatrix}$ a $\chi_N(X) = X^2$ scindé, mais $\dim E_0(N) = 1 < 2$, donc $N$ n'est pas diagonalisable.

---

## Connexions

- [[01_SCOLAIRE/01_Sciences_Fondamentales/Maths/README|Maths — Index]]
- [[01_SCOLAIRE/02_Informatique/Projet_OCR/ocr_pipeline_architecture|Projet OCR]] — Décomposition en valeurs propres et PCA pour la classification.
- [[99_SYSTEM/skills/skill-stem|Skill STEM]]
- [[99_SYSTEM/templates/tpl_cours_stem|tpl_cours_stem.md]]
