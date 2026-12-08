# GeoDinQGIS help – sources

The help PDFs `help/GeODinQGIS_Help_de.pdf` and `help/GeODinQGIS_Help_en.pdf` are built from the
Markdown files in this folder. Change the Markdown, then rebuild the PDFs – do not edit the PDFs.

```
help/src/
  build_help.py                 builds the PDFs
  style.css                     layout (fonts, colours, header/footer, boxes, tables)
  img/                          images used by both languages (logos, icons/, screenshots)
  de/GeODinQGIS_Help_de.md      German text       + de/img/  German screenshots
  en/GeODinQGIS_Help_en.md      English text      + en/img/  English screenshots
```

`help/src` is not part of the plugin package (`export-ignore` in `.gitattributes`).

## Build

```
python help/src/build_help.py          # de and en
python help/src/build_help.py de       # only German
python help/src/build_help.py --html   # also writes <lang>/_build.html for debugging
```

Requirements:

- [pandoc](https://pandoc.org/installing.html) (2.9 or newer) in `PATH`
- [WeasyPrint](https://doc.courtbouillon.org/weasyprint/stable/first_steps.html):
  `pip install weasyprint` (Linux/WSL), on Windows easiest the standalone `weasyprint.exe` in `PATH`
- Fonts: Calibri (Windows) or Carlito; DejaVu Sans Mono or Consolas

Support address and website in the footer of every page are set once in `build_help.py`
(`SUPPORT_MAIL`, `WEBSITE`). Header text, title and the title of the contents are in the
front matter at the top of each Markdown file.

## Writing the Markdown

Normal pandoc Markdown. Keep German and English in the same structure.

| What | Syntax |
|------|--------|
| Chapter (new page, numbered `1.`) | `# Title` |
| Section (numbered `1.1`) | `## Title` |
| Sub-heading (in the contents, not numbered) | `### Title` |
| Label (grey, not in the contents) | `#### Title` |
| Not numbered / not in the contents | `# Title {.unnumbered .unlisted}` |
| List (`–`), second level (`•`) | `- item`, indent 4 spaces for the second level |
| Line break inside a list item | `\` at the end of the line |
| Command line | fenced code block (inside a list item indented by 4 spaces) |
| Image with caption | `![Caption](img/file.png){width=300pt}` alone in a paragraph |
| Image without caption | `![](../img/file.png){.center width=330pt}` |
| Small icon in text or table | `![](../img/icons/error.png){.inline}` |
| Button / symbol with icon and description | `![](../img/icons/ddx.png) Title` + next line `:   description` |
| Symbol without description | `![](../img/icons/database.png) Title` |
| Boxes | `::: note` / `::: caution` / `::: new` … `:::` – the first line is the box title (Hinweis/Note, Achtung/Caution, Neu/New …) |

Literal `*`, `<` and `>` in normal text must be escaped: `\*.qml`, `\<Version\>` (not needed inside `code`).
Image paths are relative to the Markdown file: `img/` = screenshots of this language,
`../img/` = shared images, `../img/icons/` = icons.
