# -*- coding: utf-8 -*-
"""Add an 800-item worldbuilding bank of places, buildings, plants, and objects."""
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "Writing-Word-Banks.html"
DATA = ROOT / "world_items.txt"


def norm(s):
    s = s.lower().replace("’", "'")
    return re.sub(r"[^a-z0-9]+", "", s)


def main():
    rows = []
    for line in DATA.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        group, term, meaning = line.split("|", 2)
        rows.append((group.strip(), term.strip(), meaning.strip()))
    if len(rows) != 800:
        raise SystemExit(f"expected 800 items, found {len(rows)}")
    seen = set()
    for _, term, _ in rows:
        k = norm(term)
        if k in seen:
            raise SystemExit(f"duplicate phrase: {term}")
        seen.add(k)

    groups = []
    for group, term, meaning in rows:
        if not groups or groups[-1][0] != group:
            groups.append((group, []))
        groups[-1][1].append((term, meaning))

    n = 1
    blocks = []
    for group, items in groups:
        lines = []
        for term, meaning in items:
            lines.append(
                f"            <li><strong>{n}. {html.escape(term)}</strong> – {html.escape(meaning)}</li>"
            )
            n += 1
        blocks.append(
            '        <div class="entry filterable">\n'
            f"          <h3>{html.escape(group)}</h3>\n"
            '          <ul class="def-list">\n'
            + "\n".join(lines)
            + "\n          </ul>\n"
            "        </div>"
        )
    if n != 801:
        raise SystemExit(f"numbering ended at {n - 1}")

    section = (
        '      <section id="worldbuild">\n'
        "        <h2>97. Worldbuilding — places, buildings, and things</h2>\n"
        '        <p class="note">Eight hundred concrete things to put in a scene so a place can be seen: land, water, buildings, streets, rooms, doors, furniture, plants, and the small objects people leave behind. Each line is something you can set beside a character, with a short note on what it looks like.</p>\n'
        + "\n".join(blocks)
        + "\n      </section>\n\n"
    )
    text = SRC.read_text(encoding="utf-8")
    if 'id="worldbuild"' in text:
        raise SystemExit("worldbuild section already present")
    needle = '      <footer>\n        <p>Volume 2 word banks — built from your reference images. Sections 1–96.'
    if needle not in text:
        raise SystemExit("footer anchor missing")
    text = text.replace(needle, section + needle.replace("1–96", "1–97"), 1)
    old_nav = '      <a href="#scenes">Describing scenes</a>\n'
    new_nav = old_nav + '      <a href="#worldbuild">Worldbuilding (800)</a>\n'
    if old_nav not in text:
        raise SystemExit("nav anchor missing")
    text = text.replace(old_nav, new_nav, 1)
    SRC.write_text(text, encoding="utf-8")
    (ROOT / "docs" / "word-banks.html").write_text(text, encoding="utf-8")
    index = ROOT / "docs" / "index.html"
    idx = index.read_text(encoding="utf-8")
    idx = idx.replace("96 sections.", "97 sections.", 1)
    index.write_text(idx, encoding="utf-8")
    print("groups:", ", ".join(f"{g} ({len(items)})" for g, items in groups))


if __name__ == "__main__":
    main()
