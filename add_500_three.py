# -*- coding: utf-8 -*-
"""Append 500 new entries each to facial expressions, how they said it, and how they moved."""
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "Writing-Word-Banks.html"


def norm(s):
    s = html.unescape(s).lower().replace("\u2019", "'")
    return re.sub(r"[^a-z0-9]+", "", s)


def load(path, existing):
    seen = set(existing)
    rows = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        group, term, meaning = line.split("|", 2)
        k = norm(term)
        if k in seen:
            continue
        seen.add(k)
        rows.append((group.strip(), term.strip(), meaning.strip()))
        if len(rows) == 500:
            break
    if len(rows) != 500:
        raise SystemExit(f"{path.name}: only {len(rows)} fresh items")
    return rows


def blocks(rows, start):
    groups = []
    for group, term, meaning in rows:
        if not groups or groups[-1][0] != group:
            groups.append((group, []))
        groups[-1][1].append((term, meaning))
    n = start
    out = []
    for group, items in groups:
        lines = []
        for term, meaning in items:
            lines.append(
                f"            <li><strong>{n}. {html.escape(term)}</strong> – {html.escape(meaning)}</li>"
            )
            n += 1
        out.append(
            '        <div class="entry filterable">\n'
            f"          <h3>{html.escape(group)}</h3>\n"
            '          <ul class="def-list">\n'
            + "\n".join(lines)
            + "\n          </ul>\n"
            "        </div>"
        )
    return "\n".join(out), n


def existing(text, sid):
    m = re.search(rf'<section id="{sid}">(.*?)</section>', text, re.S)
    if not m:
        raise SystemExit(f"missing {sid}")
    return set(norm(x) for x in re.findall(r"<strong>\d+\. ([^<]+)</strong>", m.group(1))), m


def main():
    text = SRC.read_text(encoding="utf-8")
    jobs = [
        (
            "faceexpr",
            "face_more.txt",
            601,
            '            <li><strong>600. the true face</strong> – the expression left when the performance stops</li>\n          </ul>\n        </div>\n      </section>',
        ),
        (
            "saidly",
            "said_more.txt",
            501,
            "            <li><strong>500. abruptly</strong> – cut short</li>\n          </ul>\n        </div>\n      </section>",
        ),
        (
            "moved",
            "move_more2.txt",
            601,
            "            <li><strong>600. came back to center</strong> – returned to the stance she had left</li>\n          </ul>\n        </div>\n      </section>",
        ),
    ]
    for sid, path, start, anchor in jobs:
        have, _ = existing(text, sid)
        rows = load(ROOT / path, have)
        html_blocks, end = blocks(rows, start)
        if anchor not in text:
            raise SystemExit(f"anchor missing for {sid}")
        text = text.replace(
            anchor,
            anchor.replace(
                "      </section>",
                "\n" + html_blocks + "\n      </section>",
                1,
            ),
            1,
        )
        print(sid, "now through", end - 1)

    text = text.replace(
        '<a href="#faceexpr">Facial expressions (600)</a>',
        '<a href="#faceexpr">Facial expressions (1100)</a>',
        1,
    )
    text = text.replace(
        "7. 600 Words to Describe Facial Expressions",
        "7. 1100 Words to Describe Facial Expressions",
        1,
    )
    text = text.replace(
        "numbered 1–600. The first 200 are the original list. The rest are grouped.",
        "numbered 1–1100. The first 200 are the original list. The rest are grouped.",
        1,
    )
    text = text.replace(
        '<a href="#saidly">How they said it (500)</a>',
        '<a href="#saidly">How they said it (1000)</a>',
        1,
    )
    text = text.replace(
        '<a href="#moved">How they moved (600)</a>',
        '<a href="#moved">How they moved (1100)</a>',
        1,
    )
    SRC.write_text(text, encoding="utf-8")
    (ROOT / "docs" / "word-banks.html").write_text(text, encoding="utf-8")
    print("wrote")


if __name__ == "__main__":
    main()
