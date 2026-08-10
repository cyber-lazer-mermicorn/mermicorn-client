# Architecture

## Client Structure

- Pure Python package
- Minimal dependencies
- Async-first design
- Type hints throughout

## Integration Points

- mermicorn-mega-boot: Project scaffolding API
- mermicorn-token-saver: Token budget management
- mermicorn-commerce-ai: Product listing API
- mermicorn-graphic-ai: Asset generation API

## Design Principles

1. **Simple by default** — sensible defaults, optional configuration
2. **Async-first** — all I/O operations are async
3. **Type-safe** — full type hints and runtime validation
4. **Minimal footprint** — no unnecessary dependencies
5. **Graceful degradation** — fallback behavior when services unavailable
