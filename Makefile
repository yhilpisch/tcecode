PYTHON ?= python3

.PHONY: check-quality check-code check-notebooks check-quality-exec

check-quality: check-code check-notebooks

check-code:
	$(PYTHON) tools/validate_code.py

check-notebooks:
	$(PYTHON) tools/validate_notebooks.py

check-quality-exec:
	$(PYTHON) tools/validate_code.py --execute --timeout 60
	$(PYTHON) tools/validate_notebooks.py --execute --timeout 300
