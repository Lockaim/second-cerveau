---
title: "TP Électronique : Filtre passe-bas RC du 1er ordre et diagramme de Bode"
domain: scolaire
category: electronique
type: tp
status: revise
tags: [electronique, tp, filtre-rc, bode, analogique]
updated: 2026-11-24
---

# TP : Filtre passe-bas RC du 1er ordre et diagramme de Bode

> [!NOTE] Cadre expérimental
> - **Montage** : dipôle $R = 1{,}0\text{ k}\Omega$ ($\pm 1\%$) en série avec condensateur $C = 100\text{ nF}$ ($\pm 5\%$), sortie prélevée aux bornes de $C$.
> - **Régime** : sinusoïdal forcé, faible amplitude ($U_{\text{eff}} = 1{,}0\text{ V}$) pour rester en régime linéaire sans saturation.

---

## 1. Modèle théorique (hypothèse sortie à vide)

Sous l'hypothèse d'une impédance d'entrée infinie du dispositif de mesure ($I_s = 0$), le pont diviseur de tension en notation complexe donne la fonction de transfert :

$$
\underline{H}(j\omega) = \frac{\underline{U}_s}{\underline{U}_e} = \frac{1}{1 + j \frac{\omega}{\omega_c}}, \qquad \omega_c = \frac{1}{RC}, \qquad f_c = \frac{1}{2\pi RC} \approx 1{,}59\text{ kHz}
$$

- **Gain en décibels** : $G_{\text{dB}}(\omega) = 20 \log_{10}|\underline{H}(j\omega)| = -10\log_{10}\left(1 + \left(\frac{\omega}{\omega_c}\right)^2\right)$.
- **Phase** : $\varphi(\omega) = -\arctan\left(\frac{\omega}{\omega_c}\right) \in \left]-\frac{\pi}{2}, 0\right[$.

---

## 2. Vérification des cas limites et mesures

| Fréquence $f$ | Régime | Gain théorique | Phase théorique | Gain mesuré |
| :--- | :--- | :--- | :--- | :--- |
| $100\text{ Hz}$ ($\omega \ll \omega_c$) | Bande passante | $\approx 0\text{ dB}$ | $\approx 0^\circ$ | $-0{,}04\text{ dB}$ |
| $1{,}59\text{ kHz}$ ($\omega = \omega_c$) | Coupure à $-3\text{ dB}$ | $-3{,}01\text{ dB}$ | $-45^\circ$ | $-3{,}08\text{ dB}$ |
| $15{,}9\text{ kHz}$ ($\omega = 10\,\omega_c$) | Atténuation $-20\text{ dB/déc}$ | $-20{,}04\text{ dB}$ | $-84{,}3^\circ$ | $-20{,}2\text{ dB}$ |

---

## 3. Pièges de manipulation

> [!WARNING] Points de vigilance en TP
> - Vérifier l'impédance d'entrée de l'oscilloscope ($1\text{ M}\Omega \parallel 15\text{ pF}$) : avec une sonde $\times 1$ et un très faible $C$, la capacité parasite du câble modifie $f_c$.
> - Ne jamais oublier la masse commune entre GBF et oscilloscope (risque de court-circuit via la terre).

---

## Connexions

- [[01_SCOLAIRE/01_Sciences_Fondamentales/Electronique/README|Électronique — Index]]
- [[01_SCOLAIRE/01_Sciences_Fondamentales/Physique/README|Physique]]
- [[01_SCOLAIRE/02_Informatique/Assembleur/x86_64_appels_systeme_pile|Assembleur x86-64]] — Du filtrage matériel analogique à l'acquisition numérique bas-niveau.
- [[99_SYSTEM/skills/skill-stem|Skill STEM]]
