"""Tests for ``doxtr_pdf_layout_hslu`` layout registration, profiles, headers, covers, and LuaLaTeX compilation."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest
from PIL import Image
from sphinx.application import Sphinx

import doxtr_pdf_layout_hslu as pdf_hslu
from doxtr_theme_core import get_layout


def test_pdf_layout_hslu_registered() -> None:
    reg = get_layout("pdf", "hslu")
    assert reg is not None
    assert reg.extension_name == "doxtr_pdf_layout_hslu"
    assert pdf_hslu.LATEX_STYLES_DIR.is_dir()
    for rel in (
        "title_page/default.tex_t",
        "figure/default.tex_t",
        "table/default.tex_t",
        "admonition/default.tex_t",
        "code/default.tex_t",
        "sidebar/default.tex_t",
        "topic/default.tex_t",
    ):
        assert (pdf_hslu.LATEX_STYLES_DIR / rel).is_file()


def _make_mini_project(
    root: Path,
    *,
    department: str = "wirtschaft",
    show_logo: bool = True,
    dark_mode: bool = False,
    citation_style: str | None = None,
) -> tuple[Path, Path]:
    src = root / "src"
    out = root / f"latex_{department}_{'dark' if dark_mode else 'light'}"
    src.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (320, 120), (20, 80, 140)).save(src / "chart.png")

    extra_cit = f'doxtr_theme_hslu_citation_style = "{citation_style}"\n' if citation_style else ""
    (src / "conf.py").write_text(
        f"""
project = "Wissenschaftliche Musterarbeit"
author = "Laura Beispiel"
language = "de"
extensions = ["doxtr_theme_hslu", "sphinxcontrib.bibtex"]
bibtex_bibfiles = ["refs.bib"]
doxtr_theme_hslu_department = "{department}"
doxtr_theme_hslu_show_logo = {show_logo}
doxtr_theme_hslu_explicit_toc = True
{extra_cit}doxtr_dark_mode = {dark_mode}
doxtr_theme_hslu_enforce_hierarchy = "off"
doxtr_theme_hslu_document_meta = {{
    "program": "Master of Science",
    "work_type": "Master-Thesis",
    "date": "21. Dezember 2026",
    "learning_group": "MSc-26a",
    "authors": [{{"name": "Laura Beispiel", "address": "Luzern", "email": "laura@example.ch"}}],
    "supervisors": [{{"name": "Prof. Dr. Max Muster", "role": "Erstbetreuer", "email": "max@example.ch"}}],
    "partner": "Beispiel AG, Luzern",
    "cover_credit": "Titelbild: Eigene Darstellung.",
}}
""",
        encoding="utf-8",
    )
    (src / "refs.bib").write_text(
        """
@book{bendel2023,
  author = {Bendel Larcher, Sylvia},
  title = {Eulenskript},
  year = {2023},
  publisher = {Hochschule Luzern Wirtschaft},
}
""",
        encoding="utf-8",
    )
    (src / "index.rst").write_text(
        """
.. hslu-titlepage::

Wissenschaftliche Musterarbeit
==============================

.. hslu-frontmatter::

.. toctree::
   :maxdepth: 2

   summary

.. hslu-mainmatter::

.. toctree::
   :maxdepth: 3
   :numbered: 4

   einleitung

.. hslu-backmatter::

.. toctree::
   :maxdepth: 2

   literatur
   erklaerung
""",
        encoding="utf-8",
    )
    (src / "summary.rst").write_text(
        "Management Summary\n==================\n\nKurzzusammenfassung der Ergebnisse.\n\n.. hslu-toc::\n\n.. hslu-list-of-figures::\n\n.. hslu-list-of-tables::\n",
        encoding="utf-8",
    )
    (src / "einleitung.rst").write_text(
        """
Einleitung
==========

Hintergrund mit Zitat :cite:`bendel2023`.

.. _fig-test:

.. figure:: chart.png
   :width: 60%

   Beispielabbildung

.. hslu-source:: Eigene Berechnung (2026)

.. _tab-test:

.. list-table:: Beispieltabelle (in CHF)
   :header-rows: 1

   * - Jahr
     - Wert
   * - 2025
     - 1'200
   * - 2026
     - 1'450
""",
        encoding="utf-8",
    )
    (src / "literatur.rst").write_text(
        "Literaturverzeichnis\n====================\n\n.. bibliography::\n   :all:\n",
        encoding="utf-8",
    )
    (src / "erklaerung.rst").write_text(
        "Erklärung\n=========\n\n.. hslu-declaration::\n   :confidential:\n",
        encoding="utf-8",
    )
    return src, out


def test_pdf_layout_standalone_defaults_and_sphinx_build(tmp_path: Path) -> None:
    assert pdf_hslu._resolve_profile_safe(SimpleNamespace()).key == "wirtschaft"
    defaults = pdf_hslu._build_hslu_pdf_defaults()
    for key in ("headings", "tables", "figures", "title_page", "globals"):
        assert key in defaults

    src = tmp_path / "src_standalone"
    out = tmp_path / "latex_standalone"
    src.mkdir(parents=True, exist_ok=True)
    (src / "conf.py").write_text(
        """
project = "Standalone PDF Test"
author = "Test Author"
language = "de"
extensions = ["doxtr_pdf_layout_hslu"]
""",
        encoding="utf-8",
    )
    (src / "index.rst").write_text(
        "Standalone PDF Test\n===================\n\nMinimal content.\n",
        encoding="utf-8",
    )
    Sphinx(src, src, out, tmp_path / "dt_standalone", buildername="latex").build(force_all=True)
    tex = next(out.glob("*.tex")).read_text(encoding="utf-8")
    assert "DOXTR PDF LAYOUT HSLU" in tex


def test_pdf_profile_switch_tex_output(tmp_path: Path) -> None:
    pytest.importorskip("doxtr_theme_hslu")
    src_w, out_w = _make_mini_project(tmp_path / "w", department="wirtschaft", show_logo=True)
    Sphinx(src_w, src_w, out_w, tmp_path / "dt_w", buildername="latex").build(force_all=True)
    tex_w = next(out_w.glob("*.tex")).read_text(encoding="utf-8")
    assert "twoside" in tex_w
    assert "DOXTR PDF LAYOUT HSLU" in tex_w
    assert r"\hsluShowLogotrue" in tex_w
    assert r"\hsluSeparateCovertrue" in tex_w
    assert r"\counterwithout{figure}{chapter}" in tex_w
    assert r"\hsluPrintListOfFigures" in tex_w
    assert tex_w.index("Management Summary") < tex_w.index(r"\clearpage\tableofcontents\clearpage")
    assert "Eidesstattliche Erklärung" in tex_w
    assert "hslu_logo_light.png" in tex_w
    # Wirtschaft: caption BEFORE includegraphics
    assert tex_w.index("Beispielabbildung") < tex_w.index("{chart}.png")

    src_ta, out_ta = _make_mini_project(tmp_path / "ta", department="technik-architektur", show_logo=False)
    Sphinx(src_ta, src_ta, out_ta, tmp_path / "dt_ta", buildername="latex").build(force_all=True)
    tex_ta = next(out_ta.glob("*.tex")).read_text(encoding="utf-8")
    assert "oneside" in tex_ta
    assert r"\hsluShowLogofalse" in tex_ta
    assert "Redlichkeitserklärung" in tex_ta
    # T&A: caption AFTER includegraphics
    assert tex_ta.index("{chart}.png") < tex_ta.index("Beispielabbildung")


@pytest.mark.skipif(shutil.which("lualatex") is None, reason="lualatex not installed")
def test_pdf_lualatex_compiles_light_and_dark(tmp_path: Path) -> None:
    pytest.importorskip("doxtr_theme_hslu")
    for dark in (False, True):
        src, out = _make_mini_project(tmp_path / f"comp_{dark}", department="wirtschaft", dark_mode=dark)
        Sphinx(src, src, out, tmp_path / f"dt_{dark}", buildername="latex").build(force_all=True)
        tex_file = next(out.glob("*.tex"))
        for _pass in range(2):
            res = subprocess.run(
                ["lualatex", "-interaction=nonstopmode", "-halt-on-error", tex_file.name],
                cwd=out,
                capture_output=True,
                text=True,
            )
            assert res.returncode == 0, f"lualatex failed (dark={dark}):\n{res.stdout[-3000:]}"
        pdf_file = tex_file.with_suffix(".pdf")
        assert pdf_file.is_file() and pdf_file.stat().st_size > 10_000


def test_pdf_dark_mode_wcag_templates() -> None:
    cfg_dark = SimpleNamespace(doxtr_dark_mode=True, project="Test", author="Author", language="de")
    profile = pdf_hslu._resolve_profile_safe(cfg_dark)
    preamble = pdf_hslu._build_hslu_preamble_latex(cfg_dark, profile)
    assert r"\definecolor{hsluSurface}{rgb}" in preamble
    assert "colback=hsluSurface" in preamble
    assert "coltext=ddbodytextcolor" in preamble
    assert r"\@ifpackageloaded{pgfplots}" in preamble
    assert "every axis legend/.append style" in preamble

    code_tpl = (pdf_hslu.LATEX_STYLES_DIR / "code" / "default.tex_t").read_text(encoding="utf-8")
    assert "ddcodetitlebg_generic" in code_tpl
    assert "ddcodetitlefg_generic" in code_tpl
    assert "ddcodetitlebg_<< lang >>" not in code_tpl
    assert "ddcodetitlefg_<< lang >>" not in code_tpl

    table_tpl = (pdf_hslu.LATEX_STYLES_DIR / "table" / "default.tex_t").read_text(encoding="utf-8")
    assert r"\LT@makecaption" in table_tpl
    assert r"\color{ddbodytextcolor}" in table_tpl
    assert r"\sphinxlongtablecapskipadjust{0pt}" in table_tpl
    lt_block = table_tpl.split(r"\LT@makecaption", 1)[1]
    assert r"\def\par{\relax}" not in lt_block
