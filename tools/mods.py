#!/usr/bin/env python3
"""Reads the DRH Mods Index and writes what the site shows of it: mods.json,
one record a mod, and a page for each in content/mods/. Zola makes no page out
of data alone, so this runs before it.

    python3 tools/mods.py

With INDEX_SINCE, a time in seconds, it waits for an index published since.
"""
import json
import os
import re
import shutil
import time
import tomllib
import urllib.request
from email.utils import parsedate_to_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = ROOT / "content" / "mods"

# The index says nothing of what a mod is about: the first kind with a word of
# the mod's id is its own.
KINDS = {
    "fix": ("Fixes", ["fix"]),
    "speed": ("Performance", ["boost", "bench", "sweep", "fps"]),
    "map": ("Maps", ["map", "compass", "floor"]),
    "party": ("Players", ["party", "friend", "online", "social", "chat", "ping"]),
    "hero": ("Heroes", ["hero", "weapon", "ascension", "loadout", "pet", "record", "skin"]),
    "loot": ("Loot", ["loot", "chest", "gift", "inventory"]),
    "time": ("Time savers", ["quick", "instant", "restart", "afk"]),
    "screen": ("Interface", ["screen", "display", "hud", "popup", "menu", "settings", "health", "timer", "cooldown", "hitbox", "proximity"]),
    "other": ("Other", [""]),
}


def markdown(text):
    """The mod's text, its author's, made safe to show. Its HTML shows as
    written: an invisible character after each `<` keeps it from opening a tag,
    in code as elsewhere. A picture becomes a link, since the site loads none
    from elsewhere, and a link to anything but a web address its text alone."""
    text = re.sub(r"<(https?://[^\s<>]+)>", r"[\1](\1)", text).replace("![", "[")
    text = re.sub(r"\[([^\]]*)\]\((?!https?://)[^)]*\)", r"\1", text)
    text = re.sub(r"^ {0,3}\[[^\]]+\]:\s*(?!https?://).*$", "", text, flags=re.M)
    return text.replace("<", "<\u2060")


def read_index(url, since, tries=25, pause=30):
    """GitHub Pages can serve the index before for ten minutes after a new one
    is published. Past that, it is read as it is."""
    for left in reversed(range(tries)):
        with urllib.request.urlopen(url, timeout=30) as answer:
            entries = json.load(answer)["entries"]
            published = parsedate_to_datetime(answer.headers["Last-Modified"]).timestamp()
        if published >= since:
            return entries
        if left:
            time.sleep(pause)
    print("::warning::The index is older than the one this build was asked for.")
    return entries


def main():
    config = tomllib.loads((ROOT / "config.toml").read_text())
    entries = read_index(config["extra"]["mods_index_data"], int(os.environ.get("INDEX_SINCE") or 0))

    # The index has one entry per version, in order: a mod shows as its last
    # one not withdrawn, with the downloads of all.
    mods = {}
    for entry in entries:
        if not re.fullmatch(r"[a-z][a-z0-9_]*", entry["id"]):
            raise SystemExit(f"not a mod's id: {entry['id']!r}")
        mod = mods.setdefault(entry["id"], {"downloads": 0})
        mod["downloads"] += entry.get("downloads", 0)
        if not entry.get("yanked"):
            mod.update({key: entry.get(key) for key in ("id", "name", "version", "author", "description", "source", "published", "drh")})
            if not re.fullmatch(r"https://github\.com/[\w.-]+/[\w.-]+", entry["source"]):
                raise SystemExit(f"not a GitHub repository: {entry['source']!r}")
            mod["text"] = markdown(entry.get("longDescription") or "")
            mod["needs"] = sorted(entry.get("dependencies") or {})
    mods = sorted((mod for mod in mods.values() if "id" in mod), key=lambda mod: -mod["downloads"])

    shutil.rmtree(PAGES, ignore_errors=True)
    PAGES.mkdir()
    for mod in mods:
        mod["kind"] = next(kind for kind, (_, words) in KINDS.items() if any(word in mod["id"] for word in words))
        front = {"title": mod["name"], "description": mod["description"], "path": f"mods/{mod['id']}", "template": "mod.html"}
        lines = [f"{key} = {json.dumps(value, ensure_ascii=False)}" for key, value in front.items()]
        (PAGES / f"{mod['id']}.md").write_text("+++\n" + "\n".join(lines) + f"\n\n[extra]\nid = \"{mod['id']}\"\n+++\n")

    counts = [{"id": kind, "name": name, "count": sum(mod["kind"] == kind for mod in mods)} for kind, (name, _) in KINDS.items()]
    data = {"kinds": [kind for kind in counts if kind["count"]], "mods": mods}
    (ROOT / "mods.json").write_text(json.dumps(data, ensure_ascii=False, indent=1))
    print(f"{len(mods)} mods")


main()
