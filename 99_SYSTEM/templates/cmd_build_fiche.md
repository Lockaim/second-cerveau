<%*
const src = tp.file.path(true);
const folder = (tp.file.folder(false) || "root").toLowerCase();
const out = `build/${folder}`;
await tp.user["LaTeX: Build Active Fiche"]({ SRC: src, OUT: out });
new Notice("Fiche PDF compilée");
-%>
