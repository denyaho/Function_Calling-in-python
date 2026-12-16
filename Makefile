PYTHON = uv run python3
ARGS = 

.PHONY: install run debug clean lint lint-strict


install:
	uv sync
run:
	$(PYTHON) src/ $(ARGS)

debug:

	$(PYTHON) -m pdb -m src $(ARGS)
clean:
	find . -type d -name "__pycache__" -prune -exec rm -rf {} +
	rm -rf .mypy_cache .pytest_cache

lint:
	uv run flake8 .
	uv run mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	uv run flake8 .
	uv run mypy . --strict