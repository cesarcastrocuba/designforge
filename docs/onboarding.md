# Onboarding

This page gets a new contributor, human or agent, from a fresh clone to a first pull request.

## 1. Read the rules

[`AGENTS.md`](https://github.com/cesarcastrocuba/designforge/blob/main/AGENTS.md) gives the roles
(Owner, Implementer, Reviewer) and the rules: every theme validates and meets its contrast pairs,
a change to the default theme changes every published look (say so in the pull request and the
changelog), and a bundled font or image needs a rights review and a row in `NOTICE.md`.
[Status](project/status.qmd) and [Decisions](project/decisions.qmd) say where things stand.

## 2. Set up

```bash
git clone https://github.com/cesarcastrocuba/designforge
cd designforge
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]" -r requirements-coreforge.txt
make check PYTHON=.venv/bin/python
```

## 3. Find your way

- [Architecture](architecture.md): the modules and how a theme flows into each output.
- [Codebase guide](codebase-guide.md): where each file lives and which test covers it.
- [Tokens and themes](get-started/tokens-and-themes.md): the data every module reads.

## 4. Make a change

Branch from `main` as `<type>/<topic>`, keep the change to one subject, run `make check` (and
`make full` before handing off), update `CHANGELOG.md` and the pages that describe the change, and
open a pull request whose title is a Conventional Commit ([Contributing](contributing.md)). A
different person or agent reviews it; the Owner merges.

## 5. See your change

Build this site with your checkout to see the look as callers will:

```bash
python -m docsite build && python -m docsite check
quarto render _docsite
```
