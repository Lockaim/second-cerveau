<%*
const folderPath = tp.file.folder(true) || "";
const rawParent = folderPath.split("/").filter(Boolean).pop() || "scolaire";
const matiere = rawParent.replace(/^\d+_/, "").toLowerCase();
let rawTitle = tp.file.title || "Erreur — Chapitre";
if (/^(Untitled|Sans titre)/i.test(rawTitle)) {
  const prompted = await tp.system.prompt("Titre de l'entrée carnet d'erreurs :", "");
  if (prompted && prompted.trim()) rawTitle = prompted.trim();
}
const safeTitle = rawTitle.replace(/\\/g, "\\\\").replace(/"/g, '\\"');
const slug = rawTitle.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_+|_+$/g, "") || "carnet_erreur";
if (slug !== tp.file.title) await tp.file.rename(slug);
-%>
---
title: "<% safeTitle %>"
domain: scolaire
category: <% matiere %>
type: suivi
status: en-cours
tags: [carnet-erreurs, revisions]
updated: <% tp.date.now("YYYY-MM-DD") %>
matiere: <% matiere %>
chapitre: ""
cause_erreur: ""
statut: a-revoir
---

# <% rawTitle %>

## Énoncé

- Contexte de l'exercice ou du sujet (TD, khôlle, annale).

## Cause de l'erreur

- Identifier la cause racine (hypothèse oubliée, erreur de signe, confusion de théorème, cas limite).

## Correction détaillée

- Rédiger la démonstration ou le code corrigé étape par étape.

## Connexions

- [[01_SCOLAIRE/HUB_REVISIONS|Hub Révisions S3]]
- [[99_SYSTEM/templates/README|Catalogue des templates]]
