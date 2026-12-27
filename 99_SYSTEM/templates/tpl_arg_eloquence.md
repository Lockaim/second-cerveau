<%*
let rawTitle = tp.file.title || "Argumentaire — RaiseYourVoice";
if (/^(Untitled|Sans titre)/i.test(rawTitle)) {
  const prompted = await tp.system.prompt("Sujet de l'argumentaire :", "");
  if (prompted && prompted.trim()) rawTitle = prompted.trim();
}
const safeTitle = rawTitle.replace(/\\/g, "\\\\").replace(/"/g, '\\"');
const slug = rawTitle.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_+|_+$/g, "") || "arg_eloquence";
if (slug !== tp.file.title) await tp.file.rename(slug);
-%>
---
title: "<% safeTitle %>"
domain: associatif
category: raise-your-voice
type: evenement
status: en-cours
tags: [eloquence, rhetorique, raise-your-voice]
updated: <% tp.date.now("YYYY-MM-DD") %>
---

# <% rawTitle %>

> [!argument] Thèse centrale
> Formuler la thèse en une phrase percutante et mémorisable.

## Thèse & Antithèse

- **Thèse** : arguments principaux, preuves et progression logique.
- **Antithèse (objection adverse)** : meilleur argument adverse et réfutation préparée.

## Procédé rhétorique

- **Figure clé** : (anaphore, chiasme, prétérition, gradation, métaphore filée) + phrase exacte à placer.
- **Rythme & silence** : marquer les pauses de 2 secondes avant la chute.

## Référence culturelle / historique

- Anecdote, citation exacte ou fait historique vérifié servant d'ancrage.

## Relance orale (Q&R)

- Phrase de rebond face à une question piège du jury ou du public.

## Connexions

- [[02_ASSOCIATIF/RaiseYourVoice/README|RaiseYourVoice]]
- [[99_SYSTEM/skills/skill-com-rhétorique|Skill Communication & Rhétorique]]
- [[99_SYSTEM/templates/README|Catalogue des templates]]
