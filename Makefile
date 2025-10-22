SHELL := /bin/bash
VENV := .venv
PY := $(VENV)/bin/python
PIP := $(VENV)/bin/pip
PYTHONPATH := packages

.PHONY: venv install run test fmt lint clean

venv:
	python3 -m venv $(VENV)

install: venv
	$(PY) -m pip install --upgrade pip
	$(PIP) install -r requirements.txt

run:
	PYTHONPATH=$(PYTHONPATH) $(PY) -m refactor_agent

test:
	PYTHONPATH=$(PYTHONPATH) $(PY) -m pytest -v

fmt:
	-$(PIP) install ruff >/dev/null 2>&1 || true
	$(VENV)/bin/ruff check --fix packages

lint:
	$(VENV)/bin/ruff check packages

clean:
	rm -rf $(VENV) .pytest_cache **/__pycache__

clone:
	mkdir -p $(WORK)
	cd $(WORK) && git clone git@bitbucket.org:banco_ripley/bancoripleyperu-riskengine-scripts-download-input-pccm.git || true

plan:
	PYTHONPATH=$(PYTHONPATH) $(PY) -m refactor_agent --repo $(TARGET) --plan

apply:
	PYTHONPATH=$(PYTHONPATH) $(PY) -m refactor_agent --repo $(TARGET) --apply

branch:
	cd $(TARGET) && git checkout -b refactor/ansible-auto || true

patch:
	cd $(TARGET) && git apply --check outputs/patchset.diff

pr:
		@echo "Crear PR requiere credenciales/API Bitbucket. Haz: git push -u origin refactor/ansible-auto y crea PR en UI."
