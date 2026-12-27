<%*
const grade = await tp.system.suggester(
  [
    "1 — À revoir (demain)",
    "2 — Difficile (intervalle réduit)",
    "3 — Bien (intervalle SM-2 standard)",
    "4 — Facile (intervalle étendu)"
  ],
  ["1", "2", "3", "4"],
  false,
  "Évaluation SM-2 de la note :"
);
if (!grade) {
  new Notice("Révision annulée");
  return;
}
const file = tp.file.path(true);
await tp.user["Spaced Repetition: Review Note"]({ FILE: file, GRADE: grade });
new Notice(`Révision SM-2 enregistrée (note ${grade}/4)`);
-%>
