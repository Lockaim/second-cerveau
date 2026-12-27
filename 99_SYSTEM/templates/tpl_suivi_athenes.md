<%*
let rawTitle = tp.file.title || "Suivi Athènes — ACG";
if (/^(Untitled|Sans titre)/i.test(rawTitle)) {
  const prompted = await tp.system.prompt("Titre du suivi Athènes :", "");
  if (prompted && prompted.trim()) rawTitle = prompted.trim();
}
const safeTitle = rawTitle.replace(/\\/g, "\\\\").replace(/"/g, '\\"');
const slug = rawTitle.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_+|_+$/g, "") || "suivi_athenes";
if (slug !== tp.file.title) await tp.file.rename(slug);
-%>
---
title: "<% safeTitle %>"
domain: prive
category: mobilite-admin
type: suivi
status: en-cours
tags: [athenes, acg, mobilite, admin]
updated: <% tp.date.now("YYYY-MM-DD") %>
deadline: 2027-01-15
---

# <% rawTitle %>

## Équivalences ECTS & Learning Agreement

| Cours ACG (Athènes) | Crédits US / ECTS | Équivalent école | Statut LA |
| :--- | :--- | :--- | :--- |
| Cours 1 | 3 US / 6 ECTS | À valider | En cours |

## Checklist administrative

- [ ] Learning Agreement signé (3 parties) 📅 2027-01-10
- [ ] Logement confirmé & bail signé 📅 2027-01-15
- [ ] Assurance santé / carte européenne (CEAM) & rapatriement 📅 2027-01-15
- [ ] Banque (carte sans frais à l'étranger) & forfait mobile UE
- [ ] Titres de transport Athènes (OASA / Ath.ena Card)

## Budget prévisionnel

| Poste | Estimation mensuelle (€) | Notes |
| :--- | :--- | :--- |
| Loyer + charges | 0 € | |
| Alimentation | 0 € | Contraintes strictes sans lactose/courgettes/poivrons |
| Transports | 0 € | |

## Connexions

- [[03_VIE_PRIVEE/Mobilite_Admin/README|Mobilité & Administratif]]
- [[DASHBOARD|Tableau de bord]]
- [[99_SYSTEM/templates/README|Catalogue des templates]]
