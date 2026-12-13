"""Fails the build on broken internal links, invalid JSON-LD, missing h1 or over-long titles and descriptions."""
import html, json, os, pathlib, re, sys
root = pathlib.Path(__file__).resolve().parent.parent / "_site"
base = os.environ.get("SITE_BASE", "").rstrip("/")
pages = sorted(root.rglob("*.html"))
paths = {"/" + str(p.relative_to(root)).replace("index.html", "") for p in pages}
files = {"/" + str(p.relative_to(root)) for p in root.rglob("*") if p.is_file()}
problems = []
for p in pages:
    s = p.read_text()
    if 'http-equiv="refresh"' in s:
        continue
    t = html.unescape(re.search(r"<title>(.*?)</title>", s).group(1))
    d = html.unescape(re.search(r'name="description" content="(.*?)"', s).group(1))
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        try:
            json.loads(m.group(1))
        except ValueError as ex:
            problems.append(f"{p}: bad JSON-LD: {ex}")
    if len(re.findall(r"<h1[\s>]", s)) != 1:
        problems.append(f"{p}: needs exactly one h1")
    if "404" not in p.name and (len(t) > 62 or len(d) > 160):
        problems.append(f"{p}: title {len(t)} or description {len(d)} too long")
    for href in re.findall(r'href="(/[^"#?]*)', s):
        h = href[len(base):] if base and href.startswith(base + "/") else href
        if h not in paths and h not in files:
            problems.append(f"{p}: broken link {href}")
    for a in re.findall(r'href="#([^"]+)"', s):
        if f'id="{a}"' not in s:
            problems.append(f"{p}: broken anchor #{a}")
print("\n".join(problems) or f"OK: {len(pages)} pages checked")
sys.exit(1 if problems else 0)
