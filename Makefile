PYTHON ?= python3

.PHONY: venv install test lint format report bot serve

venv:
	$(PYTHON) -m venv .venv

install: venv
	.venv/bin/pip install -e ".[dev]"

test:
	.venv/bin/pytest

lint:
	.venv/bin/ruff check .
	.venv/bin/ruff format --check .

format:
	.venv/bin/ruff format .
	.venv/bin/ruff check --fix .

report:
	.venv/bin/python -m novaskill.build_report

bot:
	.venv/bin/python -m novaskill.bot

serve:
	cd web && $(PYTHON) -m http.server 8765
