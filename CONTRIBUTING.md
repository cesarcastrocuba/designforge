# Contributing

1. Read [`AGENTS.md`](AGENTS.md).
2. Branch from `main` as `<type>/<topic>` (for example `feat/night-theme`); the pull request title
   is a Conventional Commit.
3. Set up and check:

   ```bash
   python3 -m venv .venv
   .venv/bin/pip install -e ".[dev]"
   make check PYTHON=.venv/bin/python
   make full PYTHON=.venv/bin/python
   ```

4. Update `CHANGELOG.md` and the documentation that describes the change.

## Repository checks

Pull requests run `ci` (`make check` and `make full`) and the CoreForge SDLC baseline:
`hygiene` (actionlint, zizmor, gitleaks, typos, editorconfig, conventions) and `code` (Ruff,
mypy, dependency audit, licences), both pinned to a CoreForge release and blocking
(`CF-DEC-004`).
