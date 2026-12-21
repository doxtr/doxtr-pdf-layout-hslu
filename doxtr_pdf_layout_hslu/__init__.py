"""HSLU (Hochschule Luzern) academic Sphinx LuaLaTeX PDF layout engine."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from doxtr_theme_core import (
    DEFAULT_CORE_THEME_SPEC,
    compute_dark_palette,
    deep_update,
    get_active_theme,
    register_layout,
)

__version__ = "0.2.0"

PACKAGE_DIR = Path(__file__).resolve().parent
LATEX_STYLES_DIR = PACKAGE_DIR / "latex_styles"

register_layout(
    "pdf",
    "hslu",
    "doxtr_pdf_layout_hslu",
    priority=100,
)


def _escape_latex(text: str) -> str:
    replacements = {
        "\\": r"\textbackslash{}",
        "{": r"\{",
        "}": r"\}",
        "$": r"\$",
        "&": r"\&",
        "#": r"\#",
        "^": r"\textasciicircum{}",
        "_": r"\_",
        "~": r"\textasciitilde{}",
        "%": r"\%",
    }
    return "".join(replacements.get(ch, ch) for ch in str(text or ""))


def _hex_to_rgb_str(hex_color: str) -> str:
    clean = str(hex_color or "#00508C").strip().lstrip("#")
    if len(clean) == 3:
        clean = "".join(ch * 2 for ch in clean)
    if len(clean) != 6:
        return "0.0000, 0.3137, 0.5490"
    r = int(clean[0:2], 16) / 255.0
    g = int(clean[2:4], 16) / 255.0
    b = int(clean[4:6], 16) / 255.0
    return f"{r:.4f}, {g:.4f}, {b:.4f}"


def _resolve_profile_safe(config: Any) -> Any:
    cached = getattr(config, "_hslu_resolved_profile", None)
    if cached is not None:
        return cached
    try:
        from doxtr_theme_hslu.profiles import resolve_hslu_profile

        return resolve_hslu_profile(config)
    except Exception:
        from types import SimpleNamespace

        return SimpleNamespace(
            key="wirtschaft",
            display_name="Wirtschaft",
            short_label="Wirtschaft · Eulenskript 2023",
            school_name="Hochschule Luzern – Wirtschaft",
            print_mode="twoside",
            margins={"top": "25mm", "bottom": "25mm", "inner": "25mm", "outer": "25mm"},
            line_spacing=1.3,
            figure_caption_position="top",
            table_caption_position="top",
            lists_position="front",
            separate_cover_and_title=True,
            citation_style="apa7",
            declaration_type="eidesstattlich",
            header_style="eulenskript",
            text_align="justify",
            show_list_of_listings=False,
            show_logo=bool(getattr(config, "doxtr_theme_hslu_show_logo", True)),
            dept_accent_light="#00508C",
            dept_accent_dark="#6DB3F2",
            document_meta=dict(getattr(config, "doxtr_theme_hslu_document_meta", None) or {}),
        )


def _hslu_admon_variant(token: str) -> dict[str, str]:
    return {
        "title_background_color": f"dd:{token}",
        "title_icon_box_background_color": f"dd:{token}",
        "title_font_color": f"dd:{token}:contrast:fg:page",
        "title_icon_color": "dd:this:title_icon_box_background_color:contrast:fg:page",
        "content_background_color": "dd:surface",
        "content_background_color_nested": "dd:surface_alt",
        "content_font_color": "dd:text",
    }


def _hslu_need_variant(token: str) -> dict[str, str]:
    return {
        "title_background_color": f"dd:{token}",
        "title_font_color": f"dd:{token}:contrast:fg:page",
        "title_color": f"dd:{token}:contrast:fg:page",
        "title_icon_color": f"dd:{token}:contrast:fg:page",
        "segmentation_color": f"dd:{token}",
        "metadata_background_color": "dd:surface",
        "metadata_key_color": f"dd:{token}",
        "metadata_font_color": "dd:text_muted",
    }


def _build_hslu_pdf_defaults(spec: Any = None, profile: Any = None) -> dict[str, Any]:
    effective_spec = spec if spec is not None else DEFAULT_CORE_THEME_SPEC
    fonts = getattr(effective_spec, "fonts", None) or DEFAULT_CORE_THEME_SPEC.fonts
    main_font = getattr(fonts, "main_font", None) or "Liberation Serif"
    sans = getattr(fonts, "sans_font", None) or "Liberation Sans"
    mono = getattr(fonts, "mono_font", None) or "IBM Plex Mono"

    core_light = DEFAULT_CORE_THEME_SPEC.light.to_semantic_dict()
    core_dark = (
        DEFAULT_CORE_THEME_SPEC.dark.to_semantic_dict()
        if DEFAULT_CORE_THEME_SPEC.dark is not None
        else {}
    )
    spec_light = effective_spec.light.to_semantic_dict() if getattr(effective_spec, "light", None) else {}
    merged_light = {**core_light, **spec_light}
    semantic_defaults: dict[str, Any] = dict(merged_light)
    if effective_spec.name == "core":
        if core_dark:
            semantic_defaults["dark"] = core_dark
    elif getattr(effective_spec, "dark", None) is not None:
        spec_dark = effective_spec.dark.to_semantic_dict()
        semantic_defaults["dark"] = compute_dark_palette(
            merged_light,
            spec_dark,
            strategy=str(getattr(effective_spec, "dark_strategy", "auto") or "auto"),
        )

    tab_pos = getattr(profile, "table_caption_position", "top") if profile else "top"

    return {
        "semantic_palette": semantic_defaults,
        "globals": {
            "light": {
                "show_release": False,
                "wcag_level": 4.5,
            },
            "dark": {
                "wcag_level": 4.5,
            },
        },
        "title_page": {
            "template": "default",
            "page_color": "dd:page",
            "top_line": False,
            "title_font": sans,
            "title_size": r"\fontsize{26pt}{32pt}\selectfont",
            "title_color": "dd:this:page_color:contrast:fg:text:aaa",
            "subtitle_font": sans,
            "subtitle_size": r"\fontsize{14pt}{19pt}\selectfont",
            "subtitle_color": "dd:this:page_color:contrast:fg:text_muted",
            "author_font": sans,
            "author_size": r"\fontsize{11.5pt}{15pt}\selectfont",
            "author_color": "dd:this:page_color:contrast:fg:text:aaa",
            "date_font": sans,
            "date_size": r"\fontsize{10pt}{13pt}\selectfont",
            "date_color": "dd:this:page_color:contrast:fg:text_muted",
            "release_version_font": mono,
            "release_version_size": r"\fontsize{9pt}{12pt}\selectfont",
            "release_version_color": "dd:this:page_color:contrast:fg:primary",
        },
        "headings": {
            "align": "left",
            "numbers_in_margin": False,
            "chapter": {
                "font": sans,
                "size": r"\fontsize{18pt}{22pt}\selectfont",
                "color": "dd:text",
                "line_color": "dd:primary",
                "number_font": sans,
                "number_color": "dd:primary",
            },
            "section": {
                "font": sans,
                "size": r"\fontsize{14pt}{18pt}\selectfont",
                "color": "dd:text",
                "number_font": sans,
                "number_color": "dd:primary",
            },
            "subsection": {
                "font": sans,
                "size": r"\fontsize{12pt}{16pt}\selectfont",
                "color": "dd:text",
                "number_font": sans,
                "number_color": "dd:secondary",
            },
            "subsubsection": {
                "font": sans,
                "size": r"\fontsize{11pt}{15pt}\selectfont",
                "color": "dd:text_muted",
                "number_font": sans,
                "number_color": "dd:text_muted",
            },
        },
        "parts": {
            "font": sans,
            "color": "dd:primary",
            "number_font": sans,
            "number_color": "dd:accent",
            "number_part_font": sans,
            "number_part_color": "dd:text_muted",
            "number_number_font": sans,
            "number_number_color": "dd:accent",
        },
        "epigraphs": {
            "font": main_font,
            "color": "dd:text_muted",
            "author_font": sans,
            "author_color": "dd:primary",
        },
        "draft": {
            "color": "dd:border",
            "font": sans,
        },
        "admonitions": {
            "generic": _hslu_admon_variant("primary"),
            "note": _hslu_admon_variant("info"),
            "tip": _hslu_admon_variant("success"),
            "hint": _hslu_admon_variant("secondary"),
            "important": _hslu_admon_variant("primary"),
            "warning": _hslu_admon_variant("warning"),
            "caution": _hslu_admon_variant("accent"),
            "danger": _hslu_admon_variant("danger"),
            "error": _hslu_admon_variant("danger"),
            "attention": _hslu_admon_variant("warning"),
            "seealso": _hslu_admon_variant("secondary"),
        },
        "needs": {
            "generic": _hslu_need_variant("primary"),
            "req": _hslu_need_variant("secondary"),
            "spec": _hslu_need_variant("info"),
            "decision": _hslu_need_variant("success"),
            "risk": _hslu_need_variant("danger"),
        },
        "highlights": {
            "title_font": sans,
            "title_font_color": "dd:primary",
            "border_color": "dd:primary",
            "content_font_color": "dd:text",
            "content_background_color": "dd:surface",
        },
        "todo": {
            "title_font": sans,
            "title_font_color": "dd:warning:contrast:fg:page",
            "title_background_color": "dd:warning",
            "content_font_color": "dd:text",
            "content_background_color": "dd:surface",
        },
        "code": {
            "generic": {
                "style": "default",
                "show_mac_dots": False,
                "border_width": "0.5pt",
                "title_font": sans,
                "title_background_color": "dd:surface_alt",
                "title_font_color": "dd:text",
                "icon_color": "dd:primary",
                "content_font": mono,
                "content_font_size": r"\fontsize{8.5pt}{11.5pt}\selectfont",
                "content_background_color": "dd:code_bg",
                "content_font_color": "dd:code_fg",
                "border_color": "dd:border",
            },
        },
        "tables": {
            "generic": {
                "title_style": "classic",
                "caption_position": tab_pos,
                "header_background_color": "dd:surface_alt",
                "header_font_color": "dd:text",
                "header_font": sans,
                "header_font_size": r"\fontsize{9.5pt}{12pt}\selectfont",
                "row_color_odd": "dd:surface",
                "row_color_even": "dd:page",
                "border_color": "dd:border",
                "title_background_color": "dd:primary",
                "title_font_color": "dd:primary:contrast:fg:page",
                "title_font": sans,
                "title_font_size": r"\fontsize{9.5pt}{12pt}\selectfont",
                "title_background_fade_mask_color": "dd:page",
            },
        },
        "figures": {
            "generic": {
                "caption_background_color": "dd:page",
                "caption_font_color": "dd:text_muted",
                "caption_font": sans,
                "caption_font_size": r"\fontsize{9.5pt}{12.5pt}\selectfont",
                "caption_padding": "2pt",
                "caption_align": "left",
            },
        },
        "sidebar": {
            "border_radius": "0pt",
            "border_width": "0.5pt",
            "border_color": "dd:border",
            "title_font": sans,
            "title_background_color": "dd:primary",
            "title_font_color": "dd:primary:contrast:fg:page",
            "title_icon_color": "dd:primary:contrast:fg:page",
            "subtitle_font": sans,
            "subtitle_font_color": "dd:primary",
            "content_font_color": "dd:text",
            "content_background_color": "dd:surface",
        },
        "topic": {
            "title_position": "top",
            "border_width": "0.5pt",
            "cutaway_depth": "0pt",
            "title_font": sans,
            "title_background_color": "dd:primary",
            "title_font_color": "dd:primary:contrast:fg:page",
            "title_icon_color": "dd:primary:contrast:fg:page",
            "border_color": "dd:border",
            "bottom_frame_color": "dd:primary",
            "cutaway_fill_color": "dd:page",
            "content_font_color": "dd:text",
            "content_background_color": "dd:surface",
        },
        "contents": {
            "border_width": "0.5pt",
            "cutaway_depth": "0pt",
            "title_font": sans,
            "title_background_color": "dd:primary",
            "title_font_color": "dd:primary:contrast:fg:page",
            "title_icon_color": "dd:primary:contrast:fg:page",
            "border_color": "dd:border",
            "bottom_frame_color": "dd:primary",
            "cutaway_fill_color": "dd:page",
            "content_font_color": "dd:text",
            "content_background_color": "dd:surface",
        },
        "toc": {
            "title_font": sans,
            "title_color": "dd:text",
            "chapter_font": sans,
            "chapter_color": "dd:text",
            "section_font": sans,
            "section_color": "dd:text",
            "subsection_font": sans,
            "subsection_color": "dd:text_muted",
            "dot_leader_color": "dd:border",
            "page_number_font": mono,
            "page_number_color": "dd:primary",
        },
        "links": {
            "inner_color": "dd:link",
            "outer_color": "dd:primary",
        },
    }


def _format_contact_rows_latex(entries: list[Any], *, include_role: bool = False) -> str:
    rows: list[str] = []
    for item in entries:
        if isinstance(item, dict):
            name = _escape_latex(item.get("name", ""))
            role = _escape_latex(item.get("role", "")) if include_role else ""
            addr = _escape_latex(item.get("address", ""))
            phone = _escape_latex(item.get("phone", ""))
            email = _escape_latex(item.get("email", ""))
            lines = [f"\\textbf{{{name}}}"]
            if role:
                lines.append(f"\\textit{{{role}}}")
            if addr:
                lines.append(addr)
            contact = " \\textbar{} ".join(p for p in (phone, email) if p)
            if contact:
                lines.append(contact)
            rows.append("\\\\\n".join(lines))
        elif item:
            rows.append(f"\\textbf{{{_escape_latex(str(item))}}}")
    return "\\\\[0.75em]\n".join(rows)


def _format_author_names_latex(entries: list[Any], fallback: str) -> str:
    names: list[str] = []
    for item in entries:
        if isinstance(item, dict) and item.get("name"):
            names.append(_escape_latex(item["name"]))
        elif item:
            names.append(_escape_latex(str(item)))
    return ", ".join(names) if names else _escape_latex(fallback)


def _build_hslu_preamble_latex(config: Any, profile: Any) -> str:
    is_dark = bool(getattr(config, "doxtr_dark_mode", False))
    meta = dict(getattr(profile, "document_meta", None) or {})
    project_title = str(meta.get("title") or getattr(config, "project", "") or "Wissenschaftliche Arbeit")
    subtitle = str(meta.get("subtitle") or "")
    school = str(meta.get("school") or getattr(profile, "school_name", "Hochschule Luzern"))
    program = str(meta.get("program") or "")
    work_type = str(meta.get("work_type") or "Wissenschaftliche Arbeit")
    date_str = str(meta.get("date") or getattr(config, "today", "") or "")
    learning_group = str(meta.get("learning_group") or "")
    partner = str(meta.get("partner") or "")
    cover_credit = str(meta.get("cover_credit") or "")
    authors_list = list(meta.get("authors") or [])
    supervisors_list = list(meta.get("supervisors") or [])
    fallback_author = str(getattr(config, "author", "") or "")

    author_names_tex = _format_author_names_latex(authors_list, fallback_author)
    authors_table_tex = _format_contact_rows_latex(authors_list) if authors_list else f"\\textbf{{{author_names_tex}}}"
    supervisors_table_tex = _format_contact_rows_latex(supervisors_list, include_role=True)

    accent_hex = profile.dept_accent_dark if is_dark else profile.dept_accent_light
    accent_rgb = _hex_to_rgb_str(accent_hex)
    muted_hex = "#A4B0C2" if is_dark else "#4E5664"
    muted_rgb = _hex_to_rgb_str(muted_hex)
    surface_hex = "#171E29" if is_dark else "#F4F5F7"
    surface_rgb = _hex_to_rgb_str(surface_hex)

    # Resolve logo file name if enabled
    logo_file = ""
    if profile.show_logo:
        custom_logo = getattr(config, "latex_logo", None)
        if custom_logo and Path(str(custom_logo)).is_file():
            logo_file = Path(str(custom_logo)).name
            if str(custom_logo) not in config.latex_additional_files:
                config.latex_additional_files.append(str(custom_logo))
        else:
            try:
                from doxtr_theme_hslu import ASSETS_DIR

                fname = "hslu_logo_dark.png" if is_dark else "hslu_logo_light.png"
                candidate = ASSETS_DIR / fname
                if candidate.is_file():
                    logo_file = fname
                    if str(candidate) not in config.latex_additional_files:
                        config.latex_additional_files.append(str(candidate))
            except Exception:
                logo_file = ""

    lang = str(getattr(config, "language", "") or "").lower()
    german_labels_tex = ""
    if lang.startswith("de"):
        german_labels_tex = r"""
\AtBeginDocument{%
  \renewcommand{\figurename}{Abb.}%
  \renewcommand{\tablename}{Tab.}%
  \renewcommand{\listfigurename}{Abbildungsverzeichnis}%
  \renewcommand{\listtablename}{Tabellenverzeichnis}%
  \renewcommand{\contentsname}{Inhaltsverzeichnis}%
  \renewcommand{\bibname}{Literaturverzeichnis}%
}
"""

    align_tex = r"\raggedright" if profile.text_align == "raggedright" else ""
    line_stretch = f"{float(profile.line_spacing):.2f}"
    sep_cover_flag = r"\hsluSeparateCovertrue" if profile.separate_cover_and_title else r"\hsluSeparateCoverfalse"
    show_logo_flag = r"\hsluShowLogotrue" if (profile.show_logo and logo_file) else r"\hsluShowLogofalse"

    # Running headers & footers matching profile.header_style
    header_style = getattr(profile, "header_style", "eulenskript")
    short_title_tex = _escape_latex(project_title[:70] + ("…" if len(project_title) > 70 else ""))
    group_tex = _escape_latex(learning_group)
    logo_footer_cmd = (
        rf"{{\includegraphics[height=1.25em]{{{logo_file}}}}}" if (profile.show_logo and logo_file) else ""
    )

    if header_style == "ta_ebook":
        header_tex = rf"""
\clearpairofpagestyles
\KOMAoptions{{headsepline=0.4pt, footsepline=0pt}}
\setkomafont{{pageheadfoot}}{{\sffamily\fontsize{{8.5pt}}{{10pt}}\selectfont\color{{hsluMuted}}}}
\setkomafont{{pagenumber}}{{\sffamily\fontsize{{8.5pt}}{{10pt}}\selectfont\color{{hsluMuted}}}}
\ihead{{{short_title_tex}}}
\chead{{{author_names_tex}}}
\ohead{{{group_tex}}}
\ifoot[{logo_footer_cmd}]{{{logo_footer_cmd}}}
\ofoot[\pagemark]{{\pagemark}}
"""
    elif header_style == "editorial":
        header_tex = rf"""
\clearpairofpagestyles
\KOMAoptions{{headsepline=0pt, footsepline=0pt}}
\setkomafont{{pageheadfoot}}{{\sffamily\fontsize{{8pt}}{{10pt}}\selectfont\color{{hsluMuted}}}}
\setkomafont{{pagenumber}}{{\sffamily\fontsize{{8.5pt}}{{10pt}}\selectfont\color{{hsluMuted}}}}
\lehead{{\headmark}}
\rohead{{{short_title_tex}}}
\ifoot[{logo_footer_cmd}]{{{logo_footer_cmd}}}
\ofoot[\pagemark]{{\pagemark}}
"""
    else:
        # eulenskript (twoside academic standard)
        header_tex = rf"""
\clearpairofpagestyles
\KOMAoptions{{headsepline=0.4pt, footsepline=0pt}}
\setkomafont{{pageheadfoot}}{{\sffamily\fontsize{{8.5pt}}{{10pt}}\selectfont\color{{hsluMuted}}}}
\setkomafont{{pagenumber}}{{\sffamily\fontsize{{8.5pt}}{{10pt}}\selectfont\color{{hsluMuted}}}}
\automark[section]{{chapter}}
\lehead{{\leftmark}}
\rohead{{\rightmark}}
\ifoot[{logo_footer_cmd}]{{{logo_footer_cmd}}}
\ofoot[\pagemark]{{\pagemark}}
"""

    return rf"""
%% ============================================================
%% DOXTR PDF LAYOUT HSLU — Swiss Academic Preamble & Metadata
%% Profile: {profile.key} ({profile.print_mode}, {profile.header_style})
%% ============================================================
\definecolor{{hsluDeptAccent}}{{rgb}}{{{accent_rgb}}}
\definecolor{{hsluMuted}}{{rgb}}{{{muted_rgb}}}
\definecolor{{hsluSurface}}{{rgb}}{{{surface_rgb}}}

\newif\ifhsluSeparateCover
{sep_cover_flag}
\newif\ifhsluShowLogo
{show_logo_flag}

\newcommand{{\hsluSchool}}{{{_escape_latex(school)}}}
\newcommand{{\hsluProgram}}{{{_escape_latex(program)}}}
\newcommand{{\hsluWorkType}}{{{_escape_latex(work_type)}}}
\newcommand{{\hsluTitle}}{{{_escape_latex(project_title)}}}
\newcommand{{\hsluSubtitle}}{{{_escape_latex(subtitle)}}}
\newcommand{{\hsluDate}}{{{_escape_latex(date_str)}}}
\newcommand{{\hsluLearningGroup}}{{{_escape_latex(learning_group)}}}
\newcommand{{\hsluPartner}}{{{_escape_latex(partner)}}}
\newcommand{{\hsluCoverCredit}}{{{_escape_latex(cover_credit)}}}
\newcommand{{\hsluAuthorNames}}{{{author_names_tex}}}
\newcommand{{\hsluAuthorsTable}}{{{authors_table_tex}}}
\newcommand{{\hsluSupervisorsTable}}{{{supervisors_table_tex}}}
\newcommand{{\hsluLogoFile}}{{{logo_file}}}

%% Swiss academic spacing, widow/orphan prevention, alignment
\usepackage{{setspace}}
\setstretch{{{line_stretch}}}
\clubpenalty=10000
\widowpenalty=10000
\displaywidowpenalty=10000
{align_tex}

%% Continuous numbering for figures, tables, and footnotes (Eulenskript §3.2/§3.3)
\AtBeginDocument{{%
  \counterwithout{{figure}}{{chapter}}%
  \counterwithout{{table}}{{chapter}}%
  \counterwithout{{footnote}}{{chapter}}%
}}
\KOMAoptions{{headheight=20pt}}
{german_labels_tex}

%% Block quote styling (1 pt smaller, indented, single-spaced per Eulenskript/T&A)
\AtBeginEnvironment{{quote}}{{\small\singlespacing}}

%% Source attribution line below figures & tables (Eulenskript §3.3)
\newcommand{{\hsluSourceLine}}[2]{{%
  \par\nopagebreak\vspace{{0.25em}}%
  {{\sffamily\footnotesize\color{{hsluMuted}}\textbf{{#1}} #2\par}}%
  \vspace{{0.6em}}%
}}

%% Declaration environment (Eidesstattliche / Redlichkeitserklärung)
\newenvironment{{hsluDeclaration}}[1]{{%
  \par\vspace{{1.2em}}%
  \begin{{tcolorbox}}[enhanced, breakable, sharp corners, arc=0pt,
    colback=hsluSurface, coltext=ddbodytextcolor, colframe=hsluDeptAccent,
    boxrule=0pt, leftrule=2pt, top=8pt, bottom=8pt, left=12pt, right=10pt]%
  {{\sffamily\large\bfseries\color{{hsluDeptAccent}} #1\par}}\medskip
}}{{%
  \end{{tcolorbox}}\par
}}

%% Dark/light-safe PGFPlots legend & axis defaults
\makeatletter
\AtBeginDocument{{%
  \@ifpackageloaded{{pgfplots}}{{%
    \pgfplotsset{{
      every axis legend/.append style={{fill=hsluSurface, draw=hsluMuted, text=ddbodytextcolor}},
      every axis/.append style={{axis line style={{draw=hsluMuted}}, tick style={{draw=hsluMuted}}, major grid style={{draw=hsluMuted!35}}}},
    }}%
  }}{{}}%
}}
\makeatother

%% Hanging-indent bibliography (APA 7th / Eulenskript §2.3.1)
\AtBeginEnvironment{{sphinxthebibliography}}{{%
  \singlespacing
  \setlength{{\itemsep}}{{0.65em}}%
  \setlength{{\parsep}}{{0pt}}%
  \setlength{{\itemindent}}{{-1.5em}}%
  \setlength{{\leftskip}}{{1.5em}}%
}}

%% Inline bibliography list placed directly inside the Literaturverzeichnis chapter
\makeatletter
\newenvironment{{hsluBibList}}[1]{{%
  \begingroup
  \renewcommand{{\chapter}}[2][]{{}}%
  \renewcommand{{\section}}[2][]{{}}%
  \list{{}}{{%
    \singlespacing
    \setlength{{\itemsep}}{{0.65em}}%
    \setlength{{\parsep}}{{0pt}}%
    \setlength{{\topsep}}{{0.5em}}%
    \setlength{{\leftmargin}}{{1.5em}}%
    \setlength{{\itemindent}}{{-1.5em}}%
    \setlength{{\labelwidth}}{{0pt}}%
    \setlength{{\labelsep}}{{0pt}}%
    \usecounter{{enumiv}}%
  }}%
  \def\bibitem{{\@ifnextchar[\@hslu@lbibitem\@hslu@bibitem}}%
  \def\@hslu@lbibitem[##1]##2{{\item\if@filesw{{\let\protect\noexpand\immediate\write\@auxout{{\string\bibcite{{##2}}{{##1}}}}}}\fi\hypertarget{{cite.##2}}{{}}\ignorespaces}}%
  \def\@hslu@bibitem##1{{\item\if@filesw\immediate\write\@auxout{{\string\bibcite{{##1}}{{\the\value{{\@listctr}}}}}}\fi\hypertarget{{cite.##1}}{{}}\ignorespaces}}%
  \sloppy
}}{{%
  \endlist
  \endgroup
}}
\makeatother

%% Explicit List of Figures / Tables without duplicate chapter headings
\makeatletter
\newcommand{{\hsluPrintListOfFigures}}{{\@starttoc{{lof}}}}
\newcommand{{\hsluPrintListOfTables}}{{\@starttoc{{lot}}}}
\makeatother

%% Running headers & footers
\makeatletter
\@ifundefined{{chapter}}{{\@ifundefined{{section}}{{}}{{}}}}{{}}
\makeatother
{header_tex}
\pagestyle{{scrheadings}}
"""


def _on_config_inited_hslu_pdf(app: Any, config: Any) -> None:
    """Apply HSLU PDF structural layout options before ``doxtr_pdf_layout_core`` runs."""
    active = get_active_theme(config)
    profile = _resolve_profile_safe(config)

    existing_paths = list(getattr(config, "doxtr_theme_style_paths", []) or [])
    hslu_path = str(LATEX_STYLES_DIR)
    if hslu_path not in existing_paths:
        config.doxtr_theme_style_paths = [hslu_path, *existing_paths]

    existing_defaults = dict(getattr(config, "doxtr_theme_defaults", {}) or {})
    config.doxtr_theme_defaults = deep_update(
        _build_hslu_pdf_defaults(active, profile), existing_defaults
    )

    raw = getattr(config, "_raw_config", None) or {}
    # Disable auto-appended end-of-book lists so explicit hslu-list-of-figures/tables never duplicate
    if "doxtr_show_list_of_figures" not in raw:
        config.doxtr_show_list_of_figures = False
    if "doxtr_show_list_of_tables" not in raw:
        config.doxtr_show_list_of_tables = False
    if "doxtr_show_list_of_listings" not in raw:
        config.doxtr_show_list_of_listings = False
    if "doxtr_show_release" not in raw:
        config.doxtr_show_release = False

    # Suppress core footer logo when doxtr_theme_hslu_show_logo = False (our preamble controls header/footer logo)
    if not profile.show_logo:
        config.latex_logo = None
        globals_cfg = dict(getattr(config, "doxtr_globals", None) or {})
        for mode_key in ("light", "dark"):
            mode_cfg = dict(globals_cfg.get(mode_key) or {})
            mode_cfg["footer_logo"] = ""
            globals_cfg[mode_key] = mode_cfg
        config.doxtr_globals = globals_cfg

    # Never let doxtr-pdf-layout-core re-invert pre-rendered HSLU dark/light logo variants
    excl = list(getattr(config, "doxtr_image_exclude_patterns", None) or [])
    for pat in ("hslu_logo_*.png", "*_dark.png"):
        if pat not in excl:
            excl.append(pat)
    config.doxtr_image_exclude_patterns = excl

    latex_elements = dict(getattr(config, "latex_elements", None) or {})
    raw_le = raw.get("latex_elements") or {}
    if bool(getattr(config, "doxtr_theme_hslu_explicit_toc", False)) and "tableofcontents" not in raw_le:
        latex_elements["tableofcontents"] = ""
    if "extraclassoptions" not in raw_le:
        if profile.print_mode == "oneside":
            latex_elements["extraclassoptions"] = "openany,oneside,parskip=half,numbers=noenddot"
        else:
            latex_elements["extraclassoptions"] = "openright,twoside,parskip=half,numbers=noenddot"

    m = profile.margins
    h_left = m.get("inner", m.get("left", "25mm"))
    h_right = m.get("outer", m.get("right", "25mm"))
    v_top = m.get("top", "25mm")
    v_bot = m.get("bottom", "25mm")
    sphinxsetup = str(latex_elements.get("sphinxsetup", "") or "")
    additions: list[str] = []
    if "hmargin" not in sphinxsetup:
        additions.append(f"hmargin={{{h_left},{h_right}}}")
    if "vmargin" not in sphinxsetup:
        additions.append(f"vmargin={{{v_top},{v_bot}}}")
    if additions:
        latex_elements["sphinxsetup"] = (
            f"{sphinxsetup.rstrip(', ')}, {', '.join(additions)}"
            if sphinxsetup.strip()
            else ", ".join(additions)
        )
    config.latex_elements = latex_elements


def _on_config_inited_hslu_pdf_preamble(app: Any, config: Any) -> None:
    """Inject HSLU academic preamble, macros, and headers/footers after ``doxtr_pdf_layout_core``."""
    style_paths = list(getattr(config, "doxtr_theme_style_paths", []) or [])
    if str(LATEX_STYLES_DIR) not in style_paths:
        return
    latex_elements = dict(getattr(config, "latex_elements", None) or {})
    preamble = str(latex_elements.get("preamble", "") or "")
    if not preamble or "DOXTR PDF LAYOUT HSLU" in preamble:
        return

    profile = _resolve_profile_safe(config)
    hslu_preamble = _build_hslu_preamble_latex(config, profile)
    latex_elements["preamble"] = f"{preamble}\n{hslu_preamble}"
    config.latex_elements = latex_elements


def _relocate_sphinx_bibliography(app: Any, exception: Exception | None) -> None:
    """Move Sphinx's trailing ``sphinxthebibliography`` into the ``Literaturverzeichnis`` chapter."""
    if exception is not None:
        return
    builder = getattr(app, "builder", None)
    if builder is None or str(getattr(builder, "name", "") or "").lower() != "latex":
        return
    import re

    outdir = Path(str(getattr(app, "outdir", "") or ""))
    if not outdir.is_dir():
        return

    bib_re = re.compile(
        r"\\begin\{sphinxthebibliography\}\{([^}]*)\}(.*?)\\end\{sphinxthebibliography\}",
        re.DOTALL,
    )
    chap_re = re.compile(
        r"(\\chapter\{(?:Literaturverzeichnis|Quellenverzeichnis|Bibliography|References)\}.*?)(?=\\(?:clearpage|cleardoublepage|sphinxstepscope|chapter\{|appendix))",
        re.DOTALL,
    )

    for tex_path in outdir.glob("*.tex"):
        txt = tex_path.read_text(encoding="utf-8", errors="replace")
        m_bib = bib_re.search(txt)
        if not m_bib:
            continue
        m_chap = chap_re.search(txt)
        if not m_chap or m_chap.start() > m_bib.start():
            continue
        label_arg, bib_body = m_bib.group(1), m_bib.group(2)
        inline_bib = f"\n\\makeatletter\n\\begin{{hsluBibList}}{{{label_arg}}}\n{bib_body}\\end{{hsluBibList}}\n\\makeatother\n"
        # Remove trailing sphinxthebibliography first, then insert inside Literaturverzeichnis chapter
        new_txt = txt[: m_bib.start()] + txt[m_bib.end() :]
        m_chap2 = chap_re.search(new_txt)
        if not m_chap2:
            continue
        insert_pos = m_chap2.end()
        new_txt = new_txt[:insert_pos] + inline_bib + new_txt[insert_pos:]
        tex_path.write_text(new_txt, encoding="utf-8")


def setup(app: Any) -> dict[str, Any]:
    """Sphinx extension entry point for ``doxtr_pdf_layout_hslu``."""
    app.setup_extension("doxtr_theme_core")
    register_layout("pdf", "hslu", "doxtr_pdf_layout_hslu", priority=100)
    app.setup_extension("doxtr_pdf_layout_core")
    app.connect("config-inited", _on_config_inited_hslu_pdf, priority=850)
    app.connect("config-inited", _on_config_inited_hslu_pdf_preamble, priority=950)
    app.connect("build-finished", _relocate_sphinx_bibliography, priority=999)

    return {
        "version": __version__,
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
