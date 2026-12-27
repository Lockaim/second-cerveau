# Second Cerveau — Automatisation Makefile (GNU Make / mingw32-make)

ifeq ($(OS),Windows_NT)
	PYTHON := py -3
else
	PYTHON := python3
endif

.PHONY: all validate dashboard fiche sync-fiches anki help

all:
	$(PYTHON) 99_SYSTEM/scripts/validate_brain.py --fix
	$(PYTHON) 99_SYSTEM/scripts/build_fiche.py --sync
	$(PYTHON) 99_SYSTEM/scripts/build_anki.py
	$(PYTHON) 99_SYSTEM/scripts/build_dashboard.py
	@$(PYTHON) 99_SYSTEM/scripts/validate_brain.py --quiet

sync-fiches:
	$(PYTHON) 99_SYSTEM/scripts/build_fiche.py --sync

anki:
	$(PYTHON) 99_SYSTEM/scripts/build_anki.py

validate:
	$(PYTHON) 99_SYSTEM/scripts/validate_brain.py

dashboard:
	$(PYTHON) 99_SYSTEM/scripts/build_dashboard.py

fiche:
ifndef SRC
	$(error Usage: make fiche SRC=<chemin.md> OUT=<dossier>)
endif
ifndef OUT
	$(error Usage: make fiche SRC=<chemin.md> OUT=<dossier>)
endif
	$(PYTHON) 99_SYSTEM/scripts/build_fiche.py --src "$(SRC)" --out "$(OUT)"

help:
	@echo Targets disponibles :
	@echo   make validate                          - Valide YAML Frontmatter, liens [[...]] et orphelins
	@echo   make dashboard                         - Genere DASHBOARD.md a la racine
	@echo   make sync-fiches                       - Compile en differentiel les fiches STEM/Info
	@echo   make anki                              - Genere les paquets Anki (.apkg) en differentiel
	@echo   make all                               - Enchaine validate + sync-fiches + anki + dashboard + re-validation
	@echo   make fiche SRC=note.md OUT=dossier     - Genere et compile une fiche STEM en PDF LaTeX
