# -*- coding: utf-8 -*-
"""Add a 600-word bank of action-manner words, parallel to How they said it."""
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "Writing-Word-Banks.html"
DATA = ROOT / "move_items.txt"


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
    if len(rows) != 600:
        raise SystemExit(f"expected 600 items, found {len(rows)}")
    seen = set()
    for _, term, _ in rows:
        k = norm(term)
        if k in seen:
            raise SystemExit(f"duplicate: {term}")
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
    if n != 601:
        raise SystemExit(f"numbering ended at {n - 1}")

    section = (
        '      <section id="moved">\n'
        "        <h2>98. How they moved — deflated, hastily, shrank</h2>\n"
        '        <p class="note">Manner words for a body, the way &ldquo;solemnly&rdquo; is a manner word for speech. Use them on the action: she <em>deflated</em>; she shrank <em>hastily</em>. Each line is the word and what the movement does. Short beats such as nodded stay in Actions. Swap she/he/they.</p>\n'
        + "\n".join(blocks)
        + "\n      </section>\n\n"
    )
    text = SRC.read_text(encoding="utf-8")
    if 'id="moved"' in text:
        raise SystemExit("moved section already present")
    needle = "      <footer>\n        <p>Volume 2 word banks — built from your reference images. Sections 1–97."
    if needle not in text:
        raise SystemExit("footer anchor missing")
    text = text.replace(needle, section + needle.replace("1–97", "1–98"), 1)
    old = '      <a href="#saidly">How they said it (500)</a>\n'
    new = old + '      <a href="#moved">How they moved (600)</a>\n'
    if old not in text:
        raise SystemExit("nav anchor missing")
    text = text.replace(old, new, 1)
    SRC.write_text(text, encoding="utf-8")
    (ROOT / "docs" / "word-banks.html").write_text(text, encoding="utf-8")
    index = ROOT / "docs" / "index.html"
    idx = index.read_text(encoding="utf-8")
    idx = idx.replace("97 sections.", "98 sections.", 1)
    index.write_text(idx, encoding="utf-8")
    print("groups:", ", ".join(f"{g} ({len(items)})" for g, items in groups))


if __name__ == "__main__":
    main()
