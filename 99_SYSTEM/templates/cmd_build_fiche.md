<%*
const isWin = process.platform === "win32";
const cmdName = isWin ? "LaTeX: Build Active Fiche [Win]" : "LaTeX: Build Active Fiche [Linux]";
const src = tp.file.path(true);
const folder = (tp.file.folder(false) || "root").toLowerCase();
const out = `build/${folder}`;
await tp.user[cmdName]({ SRC: src, OUT: out });
new Notice("Fiche PDF compilée");
-%>
