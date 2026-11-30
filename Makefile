PYTHON ?= python3

.PHONY: help test run install clean

help:
	@echo "make test    - run the test suite"
	@echo "make run     - show the CLI help"
	@echo "make install - install test dependencies"
	@echo "make clean   - remove caches"

test:
	$(PYTHON) -m pytest -q

run:
	$(PYTHON) port.py --help

install:
	$(PYTHON) -m pip install pytest

clean:
	rm -rf __pycache__ tests/__pycache__ .pytest_cache
