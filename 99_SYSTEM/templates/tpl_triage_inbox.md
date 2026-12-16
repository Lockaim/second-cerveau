<%*
const activeFile = tp.config.target_file;
if (!activeFile) {
  new Notice("Erreur : aucun fichier actif détecté.");
  return;
}

if (activeFile.basename === "README" || activeFile.basename === "DASHBOARD") {
  new Notice("Action bloquée : impossible de trier README.md ou DASHBOARD.md.");
  return;
}

const allFolders = app.vault
  .getAllLoadedFiles()
  .filter((f) => f.children !== undefined && /^(01_SCOLAIRE|02_ASSOCIATIF|03_VIE_PRIVEE)\//.test(f.path))
  .map((f) => f.path)
  .sort((a, b) => a.localeCompare(b));

if (allFolders.length === 0) {
  new Notice("Erreur : aucun sous-dossier cible trouvé dans les pôles.");
  return;
}

const targetFolder = await tp.system.suggester(allFolders, allFolders, false, "Choisir le dossier cible :");
if (!targetFolder) {
  new Notice("Triage annulé.");
  return;
}

const rawTitleInput = await tp.system.prompt("Titre propre de la note :", tp.file.title);
if (!rawTitleInput || !rawTitleInput.trim()) {
  new Notice("Triage annulé : titre vide.");
  return;
}
const cleanTitle = rawTitleInput.trim();
const safeTitle = cleanTitle.replace(/\\/g, "\\\\").replace(/"/g, '\\"');

const slug =
  cleanTitle
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "_")
    .replace(/^_+|_+$/g, "") || "note_triee";

const parts = targetFolder.split("/").filter(Boolean);
const domainMap = {
  "01_SCOLAIRE": "scolaire",
  "02_ASSOCIATIF": "associatif",
  "03_VIE_PRIVEE": "prive",
};
const domain = domainMap[parts[0]] || "scolaire";

const catMap = {
  RaiseYourVoice: "raise-your-voice",
  STAFF_COM: "staff-com",
  Projet_OCR: "projet-ocr",
  Sport_Nutrition: "sport-nutrition",
  Mobilite_Admin: "mobilite-admin",
  Projets_Perso: "projets-perso",
};
const rawParent = parts[parts.length - 1] || "general";
const category =
  catMap[rawParent] ||
  rawParent
    .replace(/^\d+_/, "")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/([a-z])([A-Z])/g, "$1-$2")
    .replace(/[_\s]+/g, "-")
    .toLowerCase();

const typeMap = {
  scolaire: "cours",
  associatif: "evenement",
  prive: "suivi",
};
const noteType = typeMap[domain] || "cours";
const today = tp.date.now("YYYY-MM-DD");

const rawContent = await app.vault.read(activeFile);
const body = rawContent.replace(/^---\r?\n[\s\S]*?\r?\n---\r?\n*/, "").trimStart();

const newFrontmatter = [
  "---",
  `title: "${safeTitle}"`,
  `domain: ${domain}`,
  `category: ${category}`,
  `type: ${noteType}`,
  "status: en-cours",
  `tags: [${category}]`,
  `updated: ${today}`,
  "---",
  "",
].join("\n");

await app.vault.modify(activeFile, newFrontmatter + body);
await tp.file.move(`${targetFolder}/${slug}`);
new Notice(`Note triée vers ${targetFolder}/${slug}.md`);
-%>