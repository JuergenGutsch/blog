#!/usr/bin/env python
"""Convert Pretzel posts (_source/_posts) to Bevel posts (AspNetHacker.Blog/Data/Posts).

Usage:
  python tools/convert_posts.py --dry-run            # analyse all posts, write nothing, print report
  python tools/convert_posts.py --only a,b           # convert only these slugs
  python tools/convert_posts.py                      # convert everything

Changes per post:
  * 2019-01-15-slug.md  ->  slug.md   (date moves into front matter as `date:`)
  * drops `layout:`
  * {% post_url slug.md %}  ->  /YYYY/MM/DD/slug.html   (the old public URL, kept alive by the route)
  * {{ site.baseurl }}/img/x.png  ->  /img/x.png
Anything else that looks like Liquid outside code fences is listed in the report.
Exit code is 1 if anything is unresolved.
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "_source" / "_posts"
DST = ROOT / "AspNetHacker.Blog" / "Data" / "Posts"

NAME = re.compile(r"^(\d{4})-(\d{2})-(\d{2})-(.+)\.md$")
POST_URL = re.compile(r"\{%\s*post_url\s+([^\s%]+?)\s*%\}")
BASEURL = re.compile(r"\{\{\s*site\.baseurl\s*\}\}")
# Known hand-made mistakes in two old posts (missing slash / a pasted local Windows path).
WIN_PATH = re.compile(r"[A-Za-z]:\\[^\s()]*?\{\{\s*site\.baseurl\s*\}\}((?:\\[^\s()\\]+)+)")


def split_front_matter(text):
    lines = text.replace("\r\n", "\n").split("\n")
    if not lines or lines[0].strip() != "---":
        raise ValueError("no front matter")
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return lines[1:i], "\n".join(lines[i + 1:])
    raise ValueError("unterminated front matter")


KEY = re.compile(r"^([A-Za-z_]+):\s*(.*)$")
SCALARS = {"title", "teaser", "author", "image"}


def normalise_front_matter(fm):
    """Pretzel's YAML reader accepts things Bevel's strict one rejects (multi-line plain or quoted scalars,
    unescaped quotes). Re-emit title/teaser/author/image as single-line double-quoted scalars."""
    out, i = [], 0
    while i < len(fm):
        m = KEY.match(fm[i])
        if not m:
            out.append(fm[i]); i += 1; continue
        key, value = m.group(1), m.group(2)
        i += 1
        if key in SCALARS:
            parts = [value]
            while i < len(fm) and not KEY.match(fm[i]) and not fm[i].startswith("- "):
                parts.append(fm[i].strip()); i += 1
            value = " ".join(x for x in parts if x).strip()
            if len(value) >= 2 and value[0] == value[-1] == '"':
                try:
                    value = json.loads(value)
                except ValueError:
                    value = value[1:-1]
            elif len(value) >= 2 and value[0] == value[-1] == "'":
                value = value[1:-1].replace("''", "'")
            out.append(f"{key}: {json.dumps(value, ensure_ascii=False)}")
        else:
            out.append(f"{key}: {value}".rstrip() if value else f"{key}:")
    return out


def outside_fences(body):
    """Yield (line_no, line) for lines that are not inside ``` fences."""
    fenced = False
    for n, line in enumerate(body.split("\n"), 1):
        if line.startswith(("    ", "	")):
            continue  # indented code block
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if not fenced:
            yield n, line


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--only", help="comma separated slugs")
    args = ap.parse_args()
    only = set(args.only.split(",")) if args.only else None

    posts = {}  # slug -> (y, m, d, path)
    problems = []
    for p in sorted(SRC.glob("*.md")):
        m = NAME.match(p.name)
        if not m:
            problems.append(f"{p.name}: file name does not match YYYY-MM-DD-slug.md")
            continue
        y, mo, d, slug = m.groups()
        if slug in posts:
            problems.append(f"{p.name}: duplicate slug '{slug}' (also {posts[slug][3].name})")
            continue
        posts[slug] = (y, mo, d, p)

    stats = {"posts": 0, "post_url": 0, "images": 0}
    if not args.dry_run:
        DST.mkdir(parents=True, exist_ok=True)

    for slug, (y, mo, d, path) in posts.items():
        text = path.read_text(encoding="utf-8-sig")
        try:
            fm, body = split_front_matter(text)
        except ValueError as e:
            problems.append(f"{path.name}: {e}")
            continue

        def repl_post_url(m):
            target = m.group(1)
            target = target[:-3] if target.endswith(".md") else target
            if target not in posts:
                problems.append(f"{path.name}: post_url target not found: {m.group(1)}")
                return m.group(0)
            ty, tm, td, _ = posts[target]
            stats["post_url"] += 1
            return f"/{ty}/{tm}/{td}/{target}.html"

        body = POST_URL.sub(repl_post_url, body)

        def fix_win(m):
            stats["images"] += 1
            return m.group(1).replace("\\", "/")
        body = WIN_PATH.sub(fix_win, body)
        body = re.sub(r"\{\{\s*site\.baseurl\s*\}\}(?=img/)", "/", body)

        def repl_base(m):
            return ""
        # Only the `{{ site.baseurl }}/...` form is converted; check what follows.
        def base_sub(match):
            rest = body[match.end():match.end() + 1]
            if rest == "/":
                stats["images"] += 1
                return ""
            problems.append(f"{path.name}: unusual site.baseurl usage near '{body[match.start():match.end()+30]!r}'")
            return match.group(0)
        body = BASEURL.sub(base_sub, body)

        for n, line in outside_fences(body):
            # inline code spans are fine, drop them before checking
            probe = re.sub(r"`[^`]*`", "", line)
            if ("{%" in probe or "{{" in probe) and "{{::" not in probe:  # {{::x}} is AngularJS
                problems.append(f"{path.name}:{n}: leftover Liquid-like text outside code fences: {line.strip()[:80]}")

        fm = normalise_front_matter([l for l in fm if not l.startswith("layout:")])
        out = ["---", f"date: {y}-{mo}-{d}"] + fm + ["---"]
        result = "\n".join(out) + "\n" + body.lstrip("\n")
        stats["posts"] += 1
        if only is not None and slug not in only:
            continue
        if not args.dry_run:
            (DST / f"{slug}.md").write_text(result, encoding="utf-8", newline="\n")

    print(f"posts analysed: {stats['posts']}, post_url resolved: {stats['post_url']}, "
          f"baseurl prefixes removed: {stats['images']}")
    if problems:
        print(f"\n{len(problems)} problem(s):")
        for pr in problems:
            print(" -", pr)
        return 1
    print("no problems")
    return 0


if __name__ == "__main__":
    sys.exit(main())
