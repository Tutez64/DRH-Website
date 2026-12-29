#!/usr/bin/env python3
"""Checks public/ before it is deployed: its text comes in part from other
repositories, which change without a commit here.

    python3 tools/check.py

- every link and anchor inside the site leads somewhere, and every mod has
  its page;
- the sitemap lists every page but those that ask not to be indexed;
- the download pages start the download of a file of the launcher's release;
- nothing is loaded from another origin, but for the home page's video once
  asked for, and no script but
  docs.js and the home page's download.js;
- the home page keeps to the README's budget.
"""
import gzip
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
BASE = re.search(r'^base_url = "(.+)"', (ROOT / "config.toml").read_text(), re.M).group(1)
FIRST_LOAD, WHOLE_PAGE = 50_000, 110_000


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.ids, self.links, self.loaded, self.lazy, self.frames = set(), [], [], [], []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag == "a":
            self.links.append(attrs.get("href", ""))
        elif tag == "img":
            (self.lazy if attrs.get("loading") == "lazy" else self.loaded).append(attrs["src"])
        elif tag == "source":
            self.lazy.append(attrs["srcset"])
        elif tag == "iframe":
            self.frames.append((attrs.get("src", ""), attrs.get("loading")))
        elif tag == "script":
            self.loaded.append(attrs.get("src", "an inline script"))
        elif tag == "link" and "href" in attrs:
            self.loaded.append(attrs["href"])


def url_of(file):
    return "/" + file.relative_to(PUBLIC).as_posix().removesuffix("index.html")


def weight(url):
    data = (PUBLIC / url.lstrip("/")).read_bytes()
    return len(gzip.compress(data, 9)) if url.endswith((".svg", ".js")) else len(data)


texts = {url_of(f): f.read_text() for f in PUBLIC.rglob("*.html")}
pages = {url: Page(text) for url, text in texts.items()}
problems = []

for url, page in pages.items():
    for link in page.links:
        link = link.removeprefix(BASE)
        if re.match(r"https?:", link):
            continue
        path, _, anchor = link.partition("#")
        target = pages.get(path or url)
        if target is None and not (PUBLIC / path.lstrip("/")).is_file():
            problems.append(f"{url}: {link} leads nowhere")
        elif target and anchor and anchor not in target.ids:
            problems.append(f"{url}: {link}: no such section")
    for src, loading in page.frames:
        # In a closed <details>, a lazy frame loads once it is opened.
        if url != "/" or not src.startswith("https://www.youtube-nocookie.com/embed/") or loading != "lazy":
            problems.append(f"{url}: frames {src}")
    for loaded in page.loaded + page.lazy + re.findall(r"url\(([^)#]+)\)", texts[url]):
        if not loaded.startswith("/") or not (PUBLIC / loaded.lstrip("/")).is_file():
            problems.append(f"{url}: loads {loaded}, not a file of the site")
        elif loaded.endswith(".js") and (loaded, url) != ("/download.js", "/") and not (loaded == "/docs.js" and url.startswith("/docs/")):
            problems.append(f"{url}: runs {loaded}")

for mod in json.loads((ROOT / "mods.json").read_text())["mods"]:
    if f"/mods/{mod['id']}/" not in pages:
        problems.append(f"/mods/{mod['id']}/ was not built")

listed = {url.removeprefix(BASE) for url in re.findall(r"<loc>([^<]+)", (PUBLIC / "sitemap.xml").read_text())}
shown = {url for url, text in texts.items() if "noindex" not in text and url != "/404.html"}
for url in listed ^ shown:
    problems.append(f"{url}: only one of the sitemap and the page itself asks to be indexed")

home = pages["/"]
for system, end in (("windows", ".exe"), ("linux", ".AppImage"), ("macos", ".dmg")):
    text = texts[f"/download/{system}/"]
    start = re.search(r'http-equiv="?refresh', text) and re.search(r"url=(https://github\.com/Tutez64/DRH-Launcher/releases/download/[^\"' >]+)", text)
    if not start or not start.group(1).endswith(end) or start.group(1) not in pages[f"/download/{system}/"].links:
        problems.append(f"/download/{system}/ does not start its download")

if problems:
    sys.exit("\n".join(problems))

first = {*home.loaded, *re.findall(r"url\((/[^)]+)\)", texts["/"])}
first_load = len(gzip.compress(texts["/"].encode(), 9)) + sum(map(weight, first))
# A browser takes one of the lazy pictures, by the screen's width.
whole_page = first_load + max(map(weight, home.lazy), default=0)
for name, size, most in (("before scrolling", first_load, FIRST_LOAD), ("in all", whole_page, WHOLE_PAGE)):
    print(f"home page, {name}: {size / 1000:.1f} kB of {most / 1000:.0f}")
    if size > most:
        problems.append(f"/: {size} bytes {name}, over {most}")

print(f"{len(pages)} pages, {len(problems)} problems")
sys.exit("\n".join(problems) or 0)
