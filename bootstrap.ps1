<#
.SYNOPSIS
    Script de reprise sur sinistre pour le Second Cerveau (Windows natif).
.DESCRIPTION
    Installe les dependances Python, verifie la presence de LaTeX,
    configure le hook Git versionne et controle la structure du coffre.
#>

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $RepoRoot

Write-Host "=== Bootstrap Second Cerveau (Windows) ===" -ForegroundColor Cyan

# 1. Verification de Python (py)
if (-not (Get-Command py -ErrorAction SilentlyContinue)) {
    Write-Error "Le lanceur Python 'py' est introuvable. Installez Python 3.12+ depuis python.org."
    exit 1
}
$pyVer = & py --version
Write-Host "[OK] Python detecte : $pyVer" -ForegroundColor Green

# 2. Installation des dependances Python
Write-Host "[INFO] Installation des dependances Python..." -ForegroundColor Yellow
& py -m pip install --upgrade pip
& py -m pip install -r "99_SYSTEM/requirements.txt"
if ($LASTEXITCODE -ne 0) {
    Write-Error "Echec de l'installation des dependances Python."
    exit 1
}
Write-Host "[OK] Dependances Python installees." -ForegroundColor Green

# 3. Verification de LaTeX (PATH + TinyTeX utilisateur)
$tinyTexWin = Join-Path $env:APPDATA "TinyTeX\bin\windows"
if (Test-Path $tinyTexWin) {
    $env:PATH = "$tinyTexWin;$env:PATH"
}
$latexTool = @("latexmk", "pdflatex", "lualatex", "xelatex") | Where-Object { Get-Command $_ -ErrorAction SilentlyContinue } | Select-Object -First 1
if ($latexTool) {
    Write-Host "[OK] Compilateur LaTeX detecte : $latexTool" -ForegroundColor Green
} else {
    Write-Warning "Aucun compilateur LaTeX (pdflatex/lualatex/latexmk) detecte. Installez TinyTeX ou MiKTeX pour compiler les fiches PDF."
}

# 4. Configuration du hook Git versionne
if (Test-Path ".git") {
    & git config core.hooksPath "99_SYSTEM/hooks"
    if ($LASTEXITCODE -eq 0) {
        Write-Host "[OK] Git hooksPath configure sur 99_SYSTEM/hooks." -ForegroundColor Green
    } else {
        Write-Warning "Impossible de configurer git config core.hooksPath."
    }
}

# 5. Verification de la structure des dossiers
$requiredDirs = @(
    "00_INBOX",
    "01_SCOLAIRE",
    "02_ASSOCIATIF",
    "03_VIE_PRIVEE",
    "99_SYSTEM/scripts",
    "99_SYSTEM/templates",
    "99_SYSTEM/assets",
    "99_SYSTEM/hooks",
    "build",
    "tests"
)
foreach ($dir in $requiredDirs) {
    if (-not (Test-Path $dir)) {
        New-Item -ItemType Directory -Path $dir -Force | Out-Null
        Write-Host "[CREE] Dossier manquant cree : $dir" -ForegroundColor Yellow
    } else {
        Write-Host "[OK] Dossier present : $dir" -ForegroundColor Green
    }
}

Write-Host "`nBootstrap termine. Executez 'py 99_SYSTEM/scripts/validate_brain.py' et 'py -m pytest' pour verifier." -ForegroundColor Cyan
