#!/usr/bin/env python3
"""Checks the pages: every link and file exists, ids are unique, tags close, no scripts, no outside resources.

    python3 tools/check.py
"""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
VOID = {"meta", "link", "img", "input", "br", "hr"}
problems, pages, links = [], 0, 0
FORBIDDEN = ["Project Gutenberg", "The Conversation", "Made for iPhone", "millions of books", "миллион", "все языки", "all languages"]


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack, self.ids, self.refs, self.bad, self.alts = [], [], [], [], []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag not in VOID:
            self.stack.append(tag)
        if "id" in a:
            self.ids.append(a["id"])
        for key in ("href", "src"):
            if key in a:
                self.refs.append(a[key])
        if tag in ("script", "iframe", "form") or any(k.startswith("on") for k in a):
            self.bad.append(tag)
        if tag == "img" and "alt" not in a:
            self.bad.append("img without alt " + a.get("src", ""))

    def handle_endtag(self, tag):
        if not self.stack or self.stack[-1] != tag:
            self.bad.append("unexpected </%s>" % tag)
        else:
            self.stack.pop()


def parse(path):
    page = Page()
    page.feed(open(path, encoding="utf-8").read())
    return page


files = []
for folder, dirs, names in os.walk(ROOT):
    dirs[:] = [d for d in dirs if not d.startswith((".", "_"))]
    files += [os.path.join(folder, n) for n in names if n.endswith(".html")]
parsed = {f: parse(f) for f in files}
linked = set()
for f, page in parsed.items():
    name = os.path.relpath(f, ROOT)
    text = open(f, encoding="utf-8").read()
    pages += 1
    problems += ["%s: %s" % (name, b) for b in page.bad]
    problems += ["%s: not closed <%s>" % (name, t) for t in page.stack]
    problems += ["%s: id twice: %s" % (name, i) for i in set(page.ids) if page.ids.count(i) > 1]
    problems += ["%s: says «%s»" % (name, w) for w in FORBIDDEN if w.lower() in text.lower()]
    for ref in page.refs:
        links += 1
        if ref.startswith("mailto:"):
            continue
        if re.match(r"[a-z]+:", ref):
            problems.append("%s: outside resource %s" % (name, ref))
            continue
        target, _, anchor = ref.partition("#")
        path = os.path.normpath(os.path.join(os.path.dirname(f), target)) if target else f
        if not os.path.isfile(path):
            problems.append("%s: no file %s" % (name, ref))
        elif anchor and path in parsed and anchor not in parsed[path].ids:
            problems.append("%s: no anchor %s" % (name, ref))
        linked.add(path)
for f in files:
    if f not in linked:
        problems.append("%s: no page links here" % os.path.relpath(f, ROOT))
for css in ("instrument",):
    text = open(os.path.join(ROOT, "assets", css + ".css"), encoding="utf-8").read()
    for ref in re.findall(r"url\(\"?([^\")]+)", text):
        if not ref.startswith("data:") and not os.path.isfile(os.path.join(ROOT, "assets", ref)):
            problems.append("%s.css: no file %s" % (css, ref))
    if text.count("{") != text.count("}"):
        problems.append("%s.css: braces do not match" % css)

print("%d pages, %d links and files" % (pages, links))
print("\n".join(problems) if problems else "OK")
sys.exit(1 if problems else 0)
