#!/usr/bin/env python3
"""Packs the whole site into one HTML file, to show the draft privately before it is published.

    python3 tools/preview.py OUT.html

The site itself does not need this file and has no build step. The packed page is the only one with a script:
it shows one page of the site at a time, by the part of the address after #.
"""
import base64
import json
import mimetypes
import os
import posixpath
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FIRST = "ru/index.html"


def slug(path):
    return path.replace("/index.html", "").replace(".html", "").replace("/", "-") or "index"


def data(path):
    kind = mimetypes.guess_type(path)[0] or "application/octet-stream"
    if path.endswith(".woff"):
        kind = "font/woff"
    with open(os.path.join(ROOT, path), "rb") as f:
        return "data:%s;base64,%s" % (kind, base64.b64encode(f.read()).decode())


pages = []
for folder, dirs, names in os.walk(ROOT):
    dirs[:] = sorted(d for d in dirs if not d.startswith((".", "_")))
    for n in sorted(names):
        if n.endswith(".html") and not n.startswith("_"):
            pages.append(os.path.relpath(os.path.join(folder, n), ROOT).replace(os.sep, "/"))

images, sections, meta = {}, [], {}
for page in pages:
    html = open(os.path.join(ROOT, page), encoding="utf-8").read()
    lang = re.search(r'<html lang="(\w+)"', html).group(1)
    look = re.search(r'<body class="(\w)"', html).group(1)
    title = re.search(r"<title>(.*?)</title>", html).group(1)
    body = re.search(r"<body[^>]*>(.*)</body>", html, re.S).group(1)
    body = re.sub(r'<a class="skip".*?</a>\n?', "", body).replace('<main id="main">', "<main>")
    me = slug(page)

    def link(m):
        if m.group(1).startswith("mailto:"):
            return m.group(0)
        target, _, anchor = m.group(1).partition("#")
        if not target:
            return 'href="#%s" data-to="%s"' % (me, anchor)
        return 'href="#%s"' % slug(posixpath.normpath(posixpath.join(posixpath.dirname(page), target)))

    def image(m):
        path = posixpath.normpath(posixpath.join(posixpath.dirname(page), m.group(1)))
        images.setdefault(path, data(path))
        return 'data-src="%s"' % path

    body = re.sub(r'href="([^"]+)"', link, body)
    body = re.sub(r'src="([^"]+)"', image, body)
    body = re.sub(r' id="(pliego|jornada|carnet|s-\w+)"', r' data-id="\1"', body)
    sections.append('<div class="page" data-page="%s" lang="%s" hidden>%s</div>' % (me, lang, body))
    meta[me] = [look, title, lang]

css = ""
for name in ("instrument",):
    text = open(os.path.join(ROOT, "assets", name + ".css"), encoding="utf-8").read()
    css += re.sub(r'url\("(fonts/[^"]+)"\)', lambda m: 'url("%s")' % data("assets/" + m.group(1)), text) + "\n"

script = """
const META = %s, IMG = %s, FIRST = %s;
const pages = new Map([...document.querySelectorAll('.page')].map(p => [p.dataset.page, p]));
function show() {
  const id = pages.has(location.hash.slice(1)) ? location.hash.slice(1) : FIRST;
  const page = pages.get(id);
  for (const p of pages.values()) p.hidden = p !== page;
  page.querySelectorAll('img[data-src]').forEach(i => { i.removeAttribute('loading'); i.src = IMG[i.dataset.src]; i.removeAttribute('data-src'); });
  document.body.className = META[id][0];
  document.documentElement.lang = META[id][2];
  window.scrollTo(0, 0);
}
document.addEventListener('click', e => {
  const a = e.target.closest('a[data-to]');
  if (!a) return;
  e.preventDefault();
  const t = a.closest('.page').querySelector('[data-id="' + a.dataset.to + '"]');
  if (t) t.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
});
window.addEventListener('hashchange', show);
show();
""" % (json.dumps(meta, ensure_ascii=False), json.dumps(images), json.dumps(slug(FIRST)))

SEARCH = ("A private preview of the website of three iPhone apps, Pliego, Minuto and Carnet, before it is published. "
          "It looks like an aluminium instrument panel with a dot-matrix display, in English and Russian, "
          "with a privacy policy and a support page for each app.")
out = ('<!DOCTYPE html>\n<html lang="ru">\n<head>\n<meta charset="utf-8">\n'
       '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
       '<title>Сайт Project Duo</title>\n<meta name="claude:search" content="%s">\n'
       '<style>\n%s\n</style>\n</head>\n<body>\n%s\n<script>%s</script>\n</body>\n</html>\n') % (SEARCH, css, "\n".join(sections), script)
open(sys.argv[1], "w", encoding="utf-8").write(out)
print("%d pages, %.1f MB" % (len(pages), len(out.encode()) / 1e6))
