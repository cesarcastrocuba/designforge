# Look templates

Beyond the web, DesignForge draws the look of the documents the forges publish. Each template reads
the active theme.

| Template | Module | Used by |
| --- | --- | --- |
| Word reference document (`assets/docx/reference.docx`): the styles Pandoc reads for a book's Word edition | `designforge.reference_docx` | HandbookForge |
| Word fonts: names the families with fallbacks and embeds the bundled faces | `designforge.docx` | HandbookForge, DocForge |
| Typst preamble: page, fonts and colours of the PDF | `design.typst_preamble` | the books |
| DOCX values and callout styles for documents built in code | `design.docx_values`, `design.docx_callout_styles` | DocForge |
| Social card (1200 x 630 PNG) and a book's richer card in Typst | `designforge.social` | every site, the books |
| Document viewer: slides, flashcards and quizzes in the browser | `designforge.viewer` | DocForge, HandbookForge |
| Posters: a chapter or a document on one page, in five models | `designforge.poster` | HandbookForge, DocForge |

How to use each is in the guides: [Word files and social cards](../guides/word-files-and-social-cards.qmd),
[Show a document in the viewer](../guides/show-a-document-in-the-viewer.qmd) and
[Show a chapter on a poster](../guides/show-a-chapter-on-a-poster.qmd). The Look section shows the
[viewer](../look/viewer.qmd), the [posters](../look/posters.qmd) and the
[social card](../look/social-cards.qmd) drawn with this theme.

Content always comes from the caller: a template draws what it is given and invents nothing.
