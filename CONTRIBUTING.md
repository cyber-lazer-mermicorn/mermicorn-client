# Contributing

## Guidelines

1. All code must be async-first
2. Full type hints required
3. Test coverage > 90%
4. Minimal dependencies — justify any new ones
5. Documentation for all public methods

## Development Setup

```bash
# Install in development mode
pip install -e ".[dev]"

# Run tests
pytest tests/ -v

# Run type checker
mypy mermicorn_client/

# Run linter
ruff check mermicorn_client/
```

## Code Style

- Follow PEP 8
- Use ruff for formatting
- Maximum line length: 88 characters
- Docstrings: Google style

## Pull Requests

1. Create feature branch from main
2. Add tests for new functionality
3. Update documentation
4. Ensure all CI checks pass
5. Request review from Cherry
