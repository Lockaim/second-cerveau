<%*
const isWin = process.platform === "win32";
const cmdName = isWin ? "Vault: Sync & Validate [Win]" : "Vault: Sync & Validate [Linux]";
await tp.user[cmdName]();
new Notice("Vault synchronisé et validé");
-%>
