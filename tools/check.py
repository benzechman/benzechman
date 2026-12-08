"""Hard checks for the profile repo. Exits nonzero if any fails.
usage: python tools/check.py [repo dir, default .]

  1. every local image path in README.md (src, srcset, markdown images) exists
  2. no en dash, em dash or horizontal bar (U+2013, U+2014, U+2015) in any text file
  3. nothing shaped like a phone number in any text file (data URIs are skipped)
  4. every SVG parses as XML, is under 400 KB, has no script and no external reference
"""
import os, re, sys
import xml.etree.ElementTree as ET

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
TEXT_EXT = {".md", ".svg", ".py", ".txt", ".json", ".yml", ".yaml", ".html", ".css", ".js", ".csv", ".gitignore"}
DASHES = {chr(c): f"U+{c:04X}" for c in (0x2013, 0x2014, 0x2015)}
PHONE = re.compile(r"(?<![\w.])(?:\+?1[-. ]?)?(?:\(\d{3}\)\s?|\d{3}[-.])\d{3}[-.]\d{4}(?![\w.])")
DATA_URI = re.compile(r"data:[\w/+.-]+;base64,[A-Za-z0-9+/=]+")
MAX_SVG = 400 * 1024
fails = []

def fail(msg): fails.append(msg)

def files():
    for dp, dns, fns in os.walk(ROOT):
        dns[:] = [d for d in dns if d != ".git"]
        for f in fns:
            yield os.path.join(dp, f)

def rel(p): return os.path.relpath(p, ROOT).replace(os.sep, "/")

# 1. README image paths
readme = os.path.join(ROOT, "README.md")
if not os.path.isfile(readme):
    fail("README.md is missing")
else:
    md = open(readme, encoding="utf-8").read()
    refs = re.findall(r'(?:src|srcset)="([^"]+)"', md) + re.findall(r"!\[[^\]]*\]\(([^)\s]+)", md)
    for r in refs:
        for part in r.split(","):
            p = part.strip().split(" ")[0]
            if not p or re.match(r"^[a-z]+:", p): continue      # http(s) and data URIs are not local files
            if not os.path.isfile(os.path.join(ROOT, *p.split("/"))):
                fail(f"README.md: image path does not exist: {p}")

# 2 and 3. dashes and phone numbers in text files
for p in files():
    name = os.path.basename(p); ext = os.path.splitext(name)[1].lower() or name
    if ext not in TEXT_EXT: continue
    try:
        text = open(p, encoding="utf-8").read()
    except UnicodeDecodeError:
        fail(f"{rel(p)}: not valid UTF-8"); continue
    for ln, line in enumerate(text.splitlines(), 1):
        for ch, code in DASHES.items():
            if ch in line: fail(f"{rel(p)}:{ln}: contains {code}")
        m = PHONE.search(DATA_URI.sub("", line))
        if m: fail(f"{rel(p)}:{ln}: looks like a phone number: {m.group(0)}")

# 4. SVGs
for p in files():
    if not p.lower().endswith(".svg"): continue
    size = os.path.getsize(p)
    if size >= MAX_SVG: fail(f"{rel(p)}: {size / 1024:.0f} KB, over 400 KB")
    try:
        root = ET.parse(p).getroot()
    except ET.ParseError as e:
        fail(f"{rel(p)}: not well-formed XML: {e}"); continue
    for el in root.iter():
        tag = el.tag.split("}")[-1]
        if tag == "script": fail(f"{rel(p)}: contains a script element")
        for k, v in el.attrib.items():
            if k.split("}")[-1] == "href" and not (v.startswith("data:") or v.startswith("#")):
                fail(f"{rel(p)}: external reference {v[:60]}")
    raw = open(p, encoding="utf-8").read()
    for u in re.findall(r"url\(\s*['\"]?([^)'\"]+)", raw):
        if not (u.startswith("data:") or u.startswith("#")): fail(f"{rel(p)}: external url() {u[:60]}")
    if "@import" in raw: fail(f"{rel(p)}: CSS @import")

if fails:
    print(f"check: {len(fails)} problem(s)")
    for f in fails: print("  " + f)
    sys.exit(1)
print("check: all passed")
