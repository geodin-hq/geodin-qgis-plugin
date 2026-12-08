#!/usr/bin/env python3
"""Build the GeoDinQGIS help PDFs from the Markdown sources.

    python build_help.py            # builds de and en
    python build_help.py de         # builds only the German help
    python build_help.py --html     # additionally writes the intermediate HTML

Sources : help/src/<lang>/GeODinQGIS_Help_<lang>.md (+ images in help/src/img and help/src/<lang>/img)
Layout  : help/src/style.css
Output  : help/GeODinQGIS_Help_<lang>.pdf

Requirements: pandoc (https://pandoc.org) and WeasyPrint (pip install weasyprint,
or the weasyprint executable in PATH). Fonts: Calibri (Windows) or Carlito, DejaVu Sans Mono or Consolas.
"""

import html
import re
import shutil
import subprocess
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent
OUT = SRC.parent

# Footer of every page - change the addresses here
SUPPORT_MAIL = "support@geodin.com"
WEBSITE = "www.geodin.com"
AUTHOR = "Fugro Germany Land GmbH"


def read_front_matter(text):
    """Simple 'key: value' YAML front matter between two '---' lines."""
    meta = {}
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S)
    if m:
        for line in m.group(1).splitlines():
            if ":" in line and not line.lstrip().startswith("#"):
                key, value = line.split(":", 1)
                meta[key.strip()] = value.strip().strip("\"'")
    return meta


def pandoc(md_file):
    cmd = ["pandoc", "-f", "markdown-smart", "-t", "html5", "--wrap=none", str(md_file)]
    return subprocess.run(cmd, check=True, capture_output=True, encoding="utf-8").stdout


def number_headings(body):
    """Number h1 (1.) and h2 (1.1) unless class 'unnumbered'; return body and TOC entries."""
    toc, h1, h2 = [], 0, 0
    pattern = re.compile(r'<h([1-3])([^>]*)>(.*?)</h\1>', re.S)

    def repl(m):
        nonlocal h1, h2
        level, attrs, inner = int(m.group(1)), m.group(2), m.group(3)
        classes = re.search(r'class="([^"]*)"', attrs)
        classes = classes.group(1).split() if classes else []
        hid = re.search(r'id="([^"]*)"', attrs)
        num = ""
        if "unnumbered" not in classes:
            if level == 1:
                h1, h2 = h1 + 1, 0
                num = "%d." % h1
            elif level == 2:
                h2 += 1
                num = "%d.%d" % (h1, h2)
        if hid and "unlisted" not in classes:
            toc.append((level, hid.group(1), num, re.sub(r"<[^>]+>", "", inner)))
        if num:
            inner = '<span class="num">%s </span>%s' % (num, inner)
        return "<h%d%s>%s</h%d>" % (level, attrs, inner, level)

    return pattern.sub(repl, body), toc


def icon_items(body):
    """A paragraph that starts with an icon (img/icons/...) is an entry without description,
    e.g. '![](../img/icons/database.png) Datenbank'. Render it like the definition list entries."""
    body = re.sub(r'<p>(<img [^>]*src="[^"]*/icons/[^"]*"[^>]*>)\s*(.*?)</p>',
                  r'<dl>\n<dt>\1\2</dt>\n</dl>', body, flags=re.S)
    # merge neighbouring lists into one list
    return re.sub(r'</dl>\s*<dl>', '', body)


def toc_html(toc, title):
    items = []
    for level, hid, num, text in toc:
        num = '<span class="num">%s</span>' % num if num else ""
        items.append('<li class="l%d"><a href="#%s">%s%s</a></li>' % (level, hid, num, text))
    return '<div id="toc"><div class="toc-title">%s</div><ul>%s</ul></div>' % (
        html.escape(title), "\n".join(items))


def build_html(lang):
    md_file = SRC / lang / ("GeODinQGIS_Help_%s.md" % lang)
    meta = read_front_matter(md_file.read_text(encoding="utf-8"))
    body, toc = number_headings(icon_items(pandoc(md_file)))
    logo_qgis = "../img/logo_qgis.png"
    logo_fugro = "../img/logo_fugro.png"
    return """<!DOCTYPE html>
<html lang="{lang}"><head><meta charset="utf-8">
<title>{title}</title><meta name="author" content="{author}">
<link rel="stylesheet" href="../style.css"></head>
<body>
<div id="header"><img src="{logo_qgis}"><div>{header}</div></div>
<div id="footer"><img src="{logo_fugro}"><div><a href="mailto:{mail}">{mail}</a><span class="sep">·</span><a href="https://{web}/">{web}</a></div></div>
<div class="title">{title}</div>
<div class="subtitle">{subtitle}</div>
{toc}
{body}
</body></html>""".format(
        lang=lang, title=html.escape(meta.get("title", "")), author=html.escape(AUTHOR),
        header=html.escape(meta.get("header", "")), subtitle=html.escape(meta.get("subtitle", "")),
        logo_qgis=logo_qgis, logo_fugro=logo_fugro, mail=SUPPORT_MAIL, web=WEBSITE,
        toc=toc_html(toc, meta.get("toc-title", "Contents")), body=body)


def write_pdf(html_text, base_dir, pdf_file):
    try:
        import weasyprint
    except ImportError:
        exe = shutil.which("weasyprint")
        if not exe:
            sys.exit("WeasyPrint not found: pip install weasyprint (or put weasyprint.exe in PATH)")
        tmp = base_dir / "_build.html"
        tmp.write_text(html_text, encoding="utf-8")
        try:
            subprocess.run([exe, str(tmp), str(pdf_file)], check=True)
        finally:
            tmp.unlink()
        return
    weasyprint.HTML(string=html_text, base_url=str(base_dir) + "/").write_pdf(str(pdf_file))


def main(args):
    keep_html = "--html" in args
    langs = [a for a in args if not a.startswith("-")] or ["de", "en"]
    if not shutil.which("pandoc"):
        sys.exit("pandoc not found (https://pandoc.org/installing.html)")
    for lang in langs:
        text = build_html(lang)
        if keep_html:
            (SRC / lang / "_build.html").write_text(text, encoding="utf-8")
        pdf = OUT / ("GeODinQGIS_Help_%s.pdf" % lang)
        write_pdf(text, SRC / lang, pdf)
        print("written:", pdf)


if __name__ == "__main__":
    main(sys.argv[1:])
