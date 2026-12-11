# Agent and contributor instructions

These rules apply to every contributor, human or AI, whatever tool or model is used. They describe
**roles, not products**. Status lives only in [`STATUS.md`](STATUS.md); decisions live only in
[`docs/decisions.md`](docs/decisions.md).

## Mission

Maintain DesignForge, the shared look of the forges (HandbookForge, DocForge, MediaForge): themes,
design tokens, fonts, stylesheets, scripts and look templates such as DOCX and Typst references.
Generic site utilities without a look (`llms.txt`, sitemap, metadata, site checks, contrast) live
in CoreForge; content templates (book template, document types) live in each forge.

## Roles

| Role | Responsibility |
| --- | --- |
| **Owner** | Approves decisions marked *Owner*, new themes, licences of bundled assets and releases. Merges to `main`. |
| **Implementer** | Makes one scoped change in an exclusive write set, runs the checks and records evidence. |
| **Reviewer** | A *different* person or agent. Reviews the exact pull-request HEAD and posts classified findings. |

An implementer must never review or merge their own work.

## Workflow

1. Read `STATUS.md`, `docs/decisions.md` and the pull request or issue that scopes the change.
2. Create a short-lived branch from `main` named `<type>/<topic>`; the pull request title is a
   Conventional Commit.
3. Run `make check` (and `make full` before handoff) and record the commands and results in the
   pull request.
4. The Owner merges (squash only, except an import that must keep history) and approves releases.

## Rules

- Every theme validates against the token schema and meets its declared contrast pairs (WCAG 2.2
  AA for text). A change to the default theme changes every published look: say so in the pull
  request and in `CHANGELOG.md`.
- Callers pin DesignForge by a released commit; released tags are never moved or deleted.
- No product logic here: a forge's pages, templates and checks stay in the forge.
- Never invent build results or validation claims. Report the commands actually run.
- No secrets, personal data or unlicensed third-party assets; a bundled font or image needs a
  rights review and a `NOTICE.md` row.
- Repository documentation is written in English.
