"""DesignForge: the shared look of the forges' sites and documents, in selectable themes.

- :mod:`designforge.themes`: packaged themes (``handbook`` is the default), ``use_theme``;
- :mod:`designforge.design`: tokens, validation, and the CSS, SCSS, Typst and DOCX values built
  from the active theme;
- :mod:`designforge.assets`: the shared fonts, stylesheets, scripts, DOCX and Typst references;
- :mod:`designforge.docx`: the document fonts named and embedded in a Word file;
- :mod:`designforge.reference_docx`: the generator of the packaged DOCX reference;
- :mod:`designforge.social`: the sites' 1200 x 630 social card (extra ``images``).

Decisions: ``CF-DEC-005`` in CoreForge (the theme lives here, not in CoreForge) and ``DF-DEC-001``.
"""

__version__ = "0.12.1"
