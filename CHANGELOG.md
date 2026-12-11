# Changelog

All notable changes to DesignForge are recorded here. The format follows Keep a Changelog; versions
use semantic versioning.

## [Unreleased]

## [0.1.0] - 2026-12-11

### Added

- The `handbook` theme, imported from HandbookForge with its Git history (`CF-DEC-005`):
  `design.py` (tokens, validation, CSS, SCSS, Typst and DOCX values), the token schema, the
  Inter and JetBrains Mono fonts with their licences, the reading and portal stylesheets, the
  shared scripts, the favicon, the DOCX reference and the Typst style.
- Selectable themes (`DF-DEC-001`): `designforge.themes` (`list_themes`, `load_theme`,
  `theme_dir`, `use_theme`); every generator reads the active theme, `handbook` by default.
- Repository baseline: CoreForge `hygiene` and `code` callers (v0.6.0, blocking), `ci`
  (`make check`, `make full` with a wheel content check), Dependabot, security policy, and the
  `release` workflow (CoreForge `reusable-release.yml`).
