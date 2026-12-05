# Contributing to ThoughtBaton

Thank you for your interest in improving ThoughtBaton.

## Ways to help

- Report bugs or unclear parts of the specification
- Improve documentation and examples
- Add language bindings (TypeScript, Rust, Go, etc.)
- Add integrations with popular agent frameworks
- Strengthen the verification rules
- Propose cryptographic hop signing (planned for a future version)
- Write additional tests

## Development setup

```bash
git clone <repo-url>
cd thought-baton
python -m venv .venv
source .venv/bin/activate   # or equivalent on your platform
pip install -e ".[dev]"
pytest
```

## Pull requests

- Keep changes focused.
- Add or update tests when changing behavior.
- Update the specification document if you change the contract.
- Follow existing code style (simple, readable, minimal dependencies).

## Specification changes

The specification in `docs/specification.md` is the source of truth.
If you propose a behavioral change, update the specification in the same PR
and note the version impact.

## Code of Conduct

Be respectful. Assume good intent. We want this project to be useful and
welcoming to people working on reliable agent and cognitive systems.
