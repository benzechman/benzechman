"""Rebuild README.md from the files page.py writes (meta.json, cta.json, full.md in the current directory).
usage: python3 tools/page.py <repo dir> && python3 tools/readme.py <repo dir>"""
import sys, json
from xml.sax.saxutils import escape
OUT = sys.argv[1]
meta = json.load(open("meta.json")); ctas = json.load(open("cta.json")); full = open("full.md").read().rstrip()
def pic(name, alt, size):
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="page/{name}_dark.svg">'
            f'<img alt="{escape(alt, {chr(34): "&quot;"})}" src="page/{name}_light.svg" {size}></picture>')
def section(name, alt, href, h):
    p = pic(name, alt, 'width="100%"')
    return f'<a href="{href}">{p}</a>' if href else p
out = [section(*meta[0]), ""]
out += ['<p align="center">'] + [f'  <a href="{href}">{pic("cta_" + key, label, f"height={chr(34)}{h}{chr(34)}")}</a>' for key, label, href, w, h in ctas] + ["</p>", ""]
for m in meta[1:]: out += [section(*m), ""]
out += ['<p align="center">'] + [f'  <a href="{href}">{label}</a>' + (" |" if i < len(ctas) - 1 else "") for i, (key, label, href, w, h) in enumerate(ctas)] + ["</p>", ""]
out += ["<details>", "<summary><b>Full written version, with links</b></summary>", "", full, "", "</details>", ""]
open(f"{OUT}/README.md", "w").write("\n".join(out))
