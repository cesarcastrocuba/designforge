.PHONY: check full

PYTHON ?= python

# Fast checks: lint, types on the typed modules, and the theme and token tests.
check:
	$(PYTHON) -m ruff check .
	$(PYTHON) -m mypy
	$(PYTHON) -m pytest -q

# The wheel must carry every theme, font, stylesheet and script.
full: check
	$(PYTHON) scripts/check_wheel.py
