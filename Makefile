MAIN = pac-man.py
SRC = src
CONFIG_FILE = config.json
VENV = .venv
VENV_FILE = $(VENV)/.pyinstall.timestamp
UV_FILES = pyproject.toml uv.lock
UV_RUN = uv run python3

all: install run

install: $(VENV_FILE)

$(VENV_FILE): $(UV_FILES)
	@echo "Installing..."
	UV_SKIP_WHEEL_FILENAME_CHECK=1 uv sync
	@touch $(VENV_FILE)

run: install
	@echo "Running..."
	$(UV_RUN) $(MAIN) $(CONFIG_FILE)

debug: install
	@echo "debugging..."
	$(UV_RUN) -m pdb $(MAIN) $(CONFIG_FILE)

lint: install
	@echo "Linting..."
	@echo "Flake8: "
	$(UV_RUN) -m flake8 src
	@echo "Mypy: "
	$(UV_RUN) -m mypy src --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

clean:
	@echo "Cleaning temporary files..."
	@find . -type d -name "__pycache__" -exec rm -rf {} +
	@rm -rf .mypy_cache
	@rm -rf .pytest_cache
	@rm -rf $(VENV)

test: install
	$(UV_RUN) -m pytest

.PHONY: all run clean lint debug install test