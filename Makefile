export UV_SKIP_WHEEL_FILENAME_CHECK=1
SRC = src
CONFIG_FILE = config.json
VENV = .venv
VENV_FILE = $(VENV)/.pyinstall.timestamp
UV_FILES = pyproject.toml uv.lock
UV_RUN = uv run python3 -m

all: install run

install: $(VENV_FILE)

$(VENV_FILE): $(UV_FILES)
	@echo "Installing..."
	UV_SKIP_WHEEL_FILENAME_CHECK=1 uv sync
	@touch $(VENV_FILE)

run: install
	@echo "Running..."
	$(UV_RUN) $(SRC) $(CONFIG_FILE)

debug: install
	@echo "debugging..."
	$(UV_RUN) pdb -m $(SRC) $(CONFIG_FILE)

lint: install
	@echo "Linting..."
	@echo "Flake8: "
	$(UV_RUN) flake8 src
	@echo "Mypy: "
	$(UV_RUN) mypy src --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict: install
	@echo "Linting strictly..."
	@echo "Flake8: "
	$(UV_RUN) flake8 src
	@echo "Mypy: "
	$(UV_RUN) mypy src --strict

clean:
	@echo "Cleaning temporary files..."
	@find . -type d -name "__pycache__" -exec rm -rf {} +
	@rm -rf .mypy_cache
	@rm -rf .pytest_cache
	@rm -rf $(VENV)

test: install
	$(UV_RUN) pytest -v

.PHONY: all run clean lint lint-strict debug install test