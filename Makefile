PYTHON ?= python3

.PHONY: test build-ecosystem

test:
	PYTHONPATH=src $(PYTHON) -m unittest discover -s tests -v

build-ecosystem:
	PYTHONPATH=src $(PYTHON) -m federated_ecosystem.cli build --manifest data/ecosystem_hubs.json --repo-root . --export-dir reports
