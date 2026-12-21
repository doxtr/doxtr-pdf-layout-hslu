# doxtr-pdf-layout-hslu

Swiss academic LuaLaTeX PDF layout engine for Sphinx and Doxtr implementing **Hochschule Luzern (HSLU)** formal specifications:

- Two-page **Deckblatt + Titelblatt** (`\sphinxmaketitle`) honoring `doxtr_emit_pagecolor` for both light and dark editions.
- Dynamic **`twoside` / `oneside`** class options, margins (`25–30 mm`), and line spacing (`1.3–1.4×`) driven by `doxtr_theme_hslu_department` (`doxtr-theme-hslu`).
- Clean booktabs academic tables, hairline figure captions (above or below image), hanging-indent APA 7th / DIN / IEEE bibliography, widow/orphan guards, and department-matched `scrlayer-scrpage` running headers & footers.
- Optional default HSLU logo (overridable via `latex_logo` / `doxtr_footer_logo`, or disabled via `doxtr_theme_hslu_show_logo = False`).
