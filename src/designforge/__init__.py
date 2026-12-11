"""DesignForge: the shared look of the forges' sites and documents, in selectable themes.

- :mod:`designforge.themes`: packaged themes (``handbook`` is the default), ``use_theme``;
- :mod:`designforge.design`: tokens, validation, and the CSS, SCSS, Typst and DOCX values built
  from the active theme;
- :mod:`designforge.assets`: the shared fonts, stylesheets, scripts, DOCX and Typst references.

Decisions: ``CF-DEC-005`` in CoreForge (the theme lives here, not in CoreForge) and ``DF-DEC-001``.
"""

__version__ = "0.4.0"
