<%*
const folderPath = tp.file.folder(true) || "";
const parts = folderPath.split("/").filter(Boolean);
const domainMap = {
  "01_SCOLAIRE": "scolaire",
  "02_ASSOCIATIF": "associatif",
  "03_VIE_PRIVEE": "prive",
};
const domain = domainMap[parts[0]] || "associatif";
const catMap = {
  "RaiseYourVoice": "raise-your-voice",
  "STAFF_COM": "staff-com",
  "Projet_OCR": "projet-ocr",
  "Sport_Nutrition": "sport-nutrition",
  "Mobilite_Admin": "mobilite-admin",
  "Projets_Perso": "projets-perso",
};
const rawParent = parts.length > 0 ? parts[parts.length - 1] : "raise-your-voice";
const category = catMap[rawParent] || rawParent
  .replace(/^\d+_/, "")
  .normalize("NFD")
  .replace(/[\u0300-\u036f]/g, "")
  .replace(/([a-z])([A-Z])/g, "$1-$2")
  .replace(/[_\s]+/g, "-")
  .toLowerCase();

let rawTitle = tp.file.title || "Nouvel événement associatif";
if (/^(Untitled|Sans titre)/i.test(rawTitle)) {
  const prompted = await tp.system.prompt("Nom de l'événement :", "");
  if (prompted && prompted.trim()) {
    rawTitle = prompted.trim();
  }
}
const safeTitle = rawTitle.replace(/\\/g, "\\\\").replace(/"/g, '\\"');
const slug = rawTitle
  .normalize("NFD")
  .replace(/[\u0300-\u036f]/g, "")
  .toLowerCase()
  .replace(/[^a-z0-9]+/g, "_")
  .replace(/^_+|_+$/g, "") || "nouvel_evenement";
if (slug !== tp.file.title) {
  await tp.file.rename(slug);
}
-%>
---
title: "<% safeTitle %>"
domain: <% domain %>
category: <% category %>
type: evenement
status: en-cours
tags: [associatif, evenement, logistique]
updated: <% tp.date.now("YYYY-MM-DD") %>
deadline: <% tp.date.now("YYYY-MM-DD", 14) %>
---

# <% rawTitle %>

> [!INFO] Fiche signalétique
> - **Association** : RaiseYourVoice / STAFF_COM
> - **Date & Horaire** : `YYYY-MM-DD`, `HH:MM – HH:MM`
> - **Lieu** : Amphithéâtre / Salle / Campus
> - **Public & Jauge** : nombre de participants attendus
> - **Budget prévisionnel** : montant validé

---

## 1. Rétroplanning

| Échéance | Date cible | Jalon / Action | Référent | Statut |
| :--- | :--- | :--- | :--- | :--- |
| J-30 | `YYYY-MM-DD` | Réservation salle & validation direction | - | À faire |
| J-14 | `YYYY-MM-DD` | Lancement communication & billetterie | - | À faire |
| J-7 | `YYYY-MM-DD` | Confirmation jurys / intervenants & conducteur | - | À faire |
| J-1 | `YYYY-MM-DD` | Test son/micro/vidéo & installation | - | À faire |
| J+2 | `YYYY-MM-DD` | Bilan, remerciements & archivage REX | - | À faire |

---

## 2. Répartition des rôles

| Pôle | Référent | Responsabilités le jour J | Contacts / Backups |
| :--- | :--- | :--- | :--- |
| Coordination générale | - | Respect du timing, relation campus | - |
| Régie / Technique | - | Micros, projection, enregistrement | - |
| Accueil & Jurys | - | Émargement, loges, collation | - |
| Communication | - | Photos/vidéos, stories, relances | - |

---

## 3. Checklist logistique

- [ ] Autorisation salle et sécurité campus confirmées par écrit.
- [ ] Matériel audio (micros HF + piles de rechange) testé.
- [ ] Support de projection (diapos, chrono orateurs, câble HDMI/adaptateur) vérifié.
- [ ] Signalétique, badges, feuilles d'émargement et grilles de notation imprimés.
- [ ] Plan B en cas d'imprévu (intervenant absent, coupure réseau).

---

## 4. Brouillons de communication

### Annonce campus / Mail
> **Objet :** [Nom de l'événement] — Date & Inscriptions
>
> Message court, clair (Quoi, Quand, Où, Pourquoi, Lien d'inscription).

### Post réseaux sociaux
> Accroche directe + 3 points clés + appel à l'action.

---

## 5. Retour d'expérience (REX)

- **Ce qui a fonctionné** : ...
- **Points à améliorer** : ...

---

## Connexions

- [[02_ASSOCIATIF/README|Pôle Associatif]]
- [[01_SCOLAIRE/03_Humanites_Langues/Communication/README|Communication]]
- [[99_SYSTEM/skills/skill-ops-perso|Skill Ops & Perso]]
- [[99_SYSTEM/skills/skill-com-rhétorique|Skill Communication & Rhétorique]]
- [[99_SYSTEM/templates/README|Catalogue des templates]]
