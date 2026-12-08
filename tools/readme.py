"""Rebuild README.md from the files page.py writes (meta.json, cta.json, full.md in the current directory).
usage: python tools/page.py <repo dir> && python tools/readme.py <repo dir>
Source images come from PROFILE_SOURCES (default C:/Users/zechbd23/gh-profile/profile-tools/sources)."""
import sys, os, json
from xml.sax.saxutils import escape
OUT = sys.argv[1]
def read(path):
    with open(path, encoding="utf-8") as fh: return fh.read()
meta = json.loads(read("meta.json")); ctas = json.loads(read("cta.json")); full = read("full.md").rstrip()
def pic(name, alt, size):
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="page/{name}_dark.svg">'
            f'<img alt="{escape(alt, {chr(34): "&quot;"})}" src="page/{name}_light.svg" {size}></picture>')
def section(name, alt, href, h):
    p = pic(name, alt, 'width="100%"')
    return f'<a href="{href}">{p}</a>' if href else p
# The page leads with the hero, research and ARCO/Murray; the link buttons follow those two sections.
BUTTONS_AFTER = "03_arco"
buttons = ['<p align="center">'] + [f'  <a href="{href}">{pic("cta_" + key, label, f"height={chr(34)}{h}{chr(34)}")}</a>' for key, label, href, w, h in ctas] + ["</p>", ""]
out = []
for m in meta:
    out += [section(*m), ""]
    if m[0] == BUTTONS_AFTER: out += buttons
assert any(m[0] == BUTTONS_AFTER for m in meta), "button anchor section is missing"
out += ['<p align="center">'] + [f'  <a href="{href}">{label}</a>' + (" |" if i < len(ctas) - 1 else "") for i, (key, label, href, w, h) in enumerate(ctas)] + ["</p>", ""]
out += ["<details>", "<summary><b>Full written version, with links</b></summary>", "", full, "", "</details>", ""]
with open(os.path.join(OUT, "README.md"), "w", encoding="utf-8", newline="\n") as fh: fh.write("\n".join(out))
