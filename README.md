# Python LeetCode

LeetCode problems solved in Python.

## Quick Start

```bash
# Install dependencies
just install

# Set up a new problem
just lc https://leetcode.com/problems/two-sum/

# Run all tests
just test
```

## Commands

Using [just](https://github.com/casey/just) for task automation:

```bash
just                  # List all available commands
just install          # Install dependencies with uv
just lc <url>         # Set up new LeetCode problem
just test             # Run all tests
just test-one <name>  # Run specific problem (e.g., just test-one q1_two_sum)
just format           # Format code with ruff
just lint             # Lint code with ruff
just fix              # Auto-fix linting issues
just check            # Format and auto-fix
just clean            # Remove build artifacts (__pycache__, .pytest_cache, etc.)
just clean-all        # Remove everything including .venv (requires reinstall)
```

**Reproducibility**: After `just clean`, run `just install && just test` to verify clean environment.

## Structure

```
problems/{difficulty}/q{number}_{slug}/solution.py
tests/{difficulty}/q{number}_{slug}/test_solution.py
```

## Zed Setup

This project uses Astral's modern Python toolchain:

- **[uv](https://docs.astral.sh/uv/)**: Fast Python package installer and resolver
- **[ruff](https://docs.astral.sh/ruff/)**: Extremely fast Python linter and formatter
- **[ty](https://docs.astral.sh/ty/)**: Next-generation Python type checker

The `.zed/settings.json` configures:
- Ty for type checking (replaces pyright/basedpyright)
- Ruff for linting and formatting
- Format on save enabled
- Python path pointing to `.venv/bin/python`

This setup provides instant feedback in Zed with minimal configuration.
