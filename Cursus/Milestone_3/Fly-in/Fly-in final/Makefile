# Path to the Python interpreter inside the virtual environment.
PYTHON := .venv/bin/python

# Path to the pip executable inside the virtual environment.
PIP := .venv/bin/pip

# Main entry point of the project.
MAIN := fly_in.py

# Targets that do not represent real files.
.PHONY: install run debug lint lint-strict clean re

# Default target executed when running 'make'.
all: run

# Creates the virtual environment and installs all project dependencies.
install:
	python3 -m venv .venv
	$(PIP) install --upgrade pip
	$(PIP) install regex flake8 mypy

# Executes the project.
# Optional usage:
#	make run MAP=<map path>
run:
	$(PYTHON) $(MAIN) $(MAP)

# Runs the project through Python's built-in debugger.
debug:
	$(PYTHON) -m pdb $(MAIN) $(MAP)

# Executes the mandatory static analysis checks required by the project.
lint:
	$(PYTHON) -m flake8 . --exclude=.venv
	$(PYTHON) -m mypy . \
		--exclude '.venv/' \
		--warn-return-any \
		--warn-unused-ignores \
		--ignore-missing-imports \
		--disallow-untyped-defs \
		--check-untyped-defs

# Executes stricter static analysis checks.
lint-strict:
	$(PYTHON) -m flake8 . --exclude=.venv
	$(PYTHON) -m mypy . \
			--exclude '.venv/' \
			--strict

# Removes Python-generated cache files.
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +

# Performs a complete cleanup including the virtual environment.
fclean: clean
	rm -rf .venv

# Rebuilds the project environment from scratch.
re: fclean install