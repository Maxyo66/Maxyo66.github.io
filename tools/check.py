#!/usr/bin/env python3
"""Checks to run before publishing. Usage: python3 tools/check.py
Exit code 1 if anything is wrong."""
import filecmp, glob, os, re, subprocess, sys, tempfile

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
bad = []
pages = ["index.html"] + sorted(glob.glob("*/index.html"))
text = {p: open(p, encoding="utf-8").read() for p in pages}

# 1. index.html was rebuilt after the last change to its source.
with tempfile.TemporaryDirectory() as tmp:
    r = subprocess.run(["node", "tools/build.js", "tools/Main.dc.html", tmp, "tools/assets.json"], capture_output=True, text=True)
    if r.returncode:
        bad.append("build failed. Run the npm line in README.md first.\n" + r.stderr[-400:])
    elif not filecmp.cmp(os.path.join(tmp, "index.html"), "index.html", shallow=False):
        bad.append("index.html doesn't match tools/Main.dc.html. Rebuild it.")

# 2. The offer has the same prices everywhere it appears.
for what, pattern in {"starter": r"[Ss]tarter sites?,? from \$(\d+)|from</span><span[^>]*>\$(\d+)|What you get <small>from \$(\d+)",
                      "intro": r"Intro deal[:,] \$(\d+)|class=\"big\">\$(\d+)",
                      "custom": r"custom animated sites? (?:start at|from) \$(\d+)|Custom animated site, from \$(\d+)"}.items():
    found = {}
    for p, t in text.items():
        for m in re.finditer(pattern, t, re.I):
            found.setdefault(next(g for g in m.groups() if g), set()).add(p)
    if not found:
        bad.append(f"no {what} price found. Update the pattern in tools/check.py.")
    if len(found) > 1:
        bad.append(f"{what} price differs: " + "; ".join(f"${k} in {', '.join(sorted(v))}" for k, v in found.items()))

# 3. Links and link previews point at things that exist.
for p, t in text.items():
    here = os.path.dirname(p)
    link = r'(?<![-\w])(?:href|src|poster)="([^"{}$+]+)"'
    if p == "index.html":  # built page: its markup is stored as JSON
        t, link = t.replace('\\"', '"'), r'"?\b(?:href|src|poster)"?[=:]"([^"{}$+]+)"'
    for u in set(re.findall(link, t)):
        if re.match(r"[a-z]+:|//|#|\$", u):
            continue
        q = u.split("#")[0].split("?")[0]
        f = q.lstrip("/") if q.startswith("/") else os.path.join(here, q)
        if f and not os.path.exists(os.path.join(f, "index.html") if f.endswith("/") else f):
            bad.append(f"{p}: {u} doesn't exist")
    m = re.search(r'og:image" content="https://maxyo66\.github\.io/([^"]+)"', t)
    if not m:
        bad.append(f"{p}: no link preview image")
    elif not os.path.exists(m.group(1)):
        bad.append(f"{p}: link preview {m.group(1)} doesn't exist")

print("\n".join("- " + b for b in bad) or f"ok, {len(pages)} pages checked")
sys.exit(1 if bad else 0)
