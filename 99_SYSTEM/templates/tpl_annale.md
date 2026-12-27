<%*
const folderPath = tp.file.folder(true) || "";
const rawParent = folderPath.split("/").filter(Boolean).pop() || "scolaire";
const matiere = rawParent.replace(/^\d+_/, "").toLowerCase();
let rawTitle = tp.file.title || "Annale";
if (/^(Untitled|Sans titre)/i.test(rawTitle)) {
  const prompted = await tp.system.prompt("Titre de l'annale :", "");
  if (prompted && prompted.trim()) rawTitle = prompted.trim();
}
const safeTitle = rawTitle.replace(/\\/g, "\\\\").replace(/"/g, '\\"');
const slug = rawTitle.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_+|_+$/g, "") || "annale";
if (slug !== tp.file.title) await tp.file.rename(slug);
-%>
---
title: "<% safeTitle %>"
domain: scolaire
category: <% matiere %>
type: suivi
status: en-cours
tags: [annale, examen, revisions]
updated: <% tp.date.now("YYYY-MM-DD") %>
matiere: <% matiere %>
annee: ""
duree: ""
score: ""
---

# <% rawTitle %>

## Pièges rencontrés

- Lister les points bloquants, subtilités d'énoncé et erreurs de gestion du temps.

## Points à revoir

- [ ] Revoir les notions correspondantes et planifier une note SM-2 (`Ctrl + Shift + R`).

## Connexions

- [[01_SCOLAIRE/HUB_REVISIONS|Hub Révisions S3]]
- [[99_SYSTEM/templates/README|Catalogue des templates]]
