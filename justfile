# List available recipes
default:
    @just --list

# Install dependencies
install:
    uv sync

# Set up a new LeetCode problem
lc url:
    uv run python scripts/setup_problem.py {{url}}

# Run all tests
test:
    uv run pytest -v

# Run tests for a specific problem (e.g., just test-one q1_two_sum)
test-one problem:
    uv run pytest tests/ -k {{problem}} -v

# Format code with ruff
format:
    uv run ruff format .

# Lint code with ruff (ignore expected LeetCode signature issues)
lint:
    uv run ruff check . || true

# Auto-fix linting issues
fix:
    uv run ruff check --fix . || true

# Format and lint
check: format fix

# Clean all untracked files and build artifacts
clean:
    @echo "Removing untracked files and build artifacts..."
    git clean -fdX
    @echo "Clean complete!"

# Clean everything including .venv (WARNING: requires reinstall)
clean-all:
    @echo "Removing all untracked files including .venv..."
    git clean -fdx
    @echo "Run 'just install' to reinstall dependencies"
