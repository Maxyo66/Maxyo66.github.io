#!/usr/bin/env python3
"""Flag copy that reads as AI-written.

Usage: python3 tools/voice-check.py [files...]   (defaults to every page's .html)
Checks visible text only (styles are skipped, scripts are kept because the
portfolio's copy lives in its JS). Exit code 1 if anything is flagged.
"""
import glob, html, re, sys

CHECKS = {
    "em-dash": r"—",
    "not-just": r"\b(not (just|only|merely)|isn['’]t just|more than just)\b",
    "x-not-y": r"\b\w+, not \w+ed\b|, don['’]t \w+\.",
    "dot tag line": r"\w[\w’' -]{2,} · [\w’' -]{2,} · [\w’' -]{2,}",
    "buzzword": r"\b(seamless(ly)?|elevate[sd]?|crafted|handcrafted|journey|bespoke|curated|leverage|delve|tapestry|"
                r"vibrant|effortless(ly)?|immersive|game[- ]chang\w*|cutting[- ]edge|robust|empower\w*|testament|"
                r"meticulous(ly)?|stunning|breathtaking|pixel[- ]perfect|brought to life|heavy lifting|"
                r"same page|never looks the same twice|whether you['’]re)\b",
}
# Known-fine spots: sign-offs, the fps meter, depth labels and payment chips.
ALLOW = re.compile(r"— (Max|fps)\b|\d+ m · |Cash · Card")
SKIP_LINE = re.compile(r"[;{}=]|\bfunction\b|=>")  # code, not copy

def text_of(path):
    t = open(path, encoding="utf-8", errors="ignore").read()
    t = re.sub(r"(?s)<style[^>]*>.*?</style>", " ", t)
    t = re.sub(r"data:[^\"')\s]+", "", t)
    t = re.sub(r"<[^>]+>", "\n", t)
    return html.unescape(t)

def main(files):
    hits = 0
    for f in files:
        for n, line in enumerate(text_of(f).splitlines(), 1):
            for m in re.finditer(r"'([^']{12,})'|\"([^\"]{12,})\"|^([^'\"]+)$", line):
                s = next(g for g in m.groups() if g).strip()
                if not s or (SKIP_LINE.search(s) and not re.search(r"[a-z]{3,} [a-z]{3,} [a-z]{3,}", s)):
                    continue
                if ALLOW.search(s):
                    continue
                for name, pat in CHECKS.items():
                    for x in re.finditer(pat, s, re.I):
                        hits += 1
                        print(f"{f}: {name}: …{s[max(0, x.start()-40):x.end()+40]}…")
    print(f"{hits} flag(s)")
    return 1 if hits else 0

if __name__ == "__main__":
    files = sys.argv[1:] or [p for p in glob.glob("**/*.html", recursive=True)
                             if "node_modules" not in p and not p.startswith("tools/")]
    sys.exit(main(files))
