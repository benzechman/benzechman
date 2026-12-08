import sys, os, textwrap, random, math
from xml.sax.saxutils import escape as E
OUT = sys.argv[1]
W, X0 = 920, 12
FS, LH, CW = 16, 24, 9.63
FULL = 82                      # chars, full-width measure
IMG_W, GAP = 330, 28
SIDE = int((W - 2*X0 - IMG_W - GAP) / CW)   # chars beside an image
SPEED = 425.0
FOLD_T, SLOW = 1.1, 210.0   # first section fills in FOLD_T seconds, the rest advances at SLOW px/s
FOLD = [470]
def T(yg):
    return yg / FOLD[0] * FOLD_T if yg <= FOLD[0] else FOLD_T + (yg - FOLD[0]) / SLOW                  # px per second for the page scan
THEMES = {
 "light": dict(bg="#ffffff", ink="#24292f", key="#8a6d1f", val="#0a3069", gold="#9e7e38", rule="#d0d7de", mut="#57606a", ph="#f6f8fa", phs="#afb8c1"),
 "dark":  dict(bg="#0d1117", ink="#c9d1d9", key="#d4b55a", val="#79c0ff", gold="#cfb53b", rule="#30363d", mut="#8b949e", ph="#161b22", phs="#484f58"),
}
def wrap(s, n): return textwrap.wrap(s, n, break_on_hyphens=False)

def truss(t, x, y, w):
    random.seed(7)
    TW, TH = 460, 270; h = w * TH / TW
    N = {0:(70,185),1:(230,185),2:(390,185),3:(70,85),4:(230,85),5:(390,85)}
    M = [(0,1),(1,2),(3,4),(4,5),(0,3),(1,4),(2,5),(0,4),(4,2)]
    HUES = ["#e5534b","#3fb950","#58a6ff","#d29922","#bc8cff","#39c5cf","#f778ba","#f0883e","#7ee787"]
    GOLD, GRAY, T = t["gold"], t["mut"], 14
    css = [f'''.tx{{animation-duration:{T}s;animation-iteration-count:infinite;animation-timing-function:ease-in-out}}
.tn{{fill:{GRAY};animation-name:tn}}.tg{{fill:{GRAY};animation-name:tg}}
@keyframes tn{{0%{{opacity:0}}4%,18%{{opacity:.75}}24%,100%{{opacity:0}}}}
@keyframes tg{{0%{{opacity:0}}4%,32%{{opacity:.75}}38%,100%{{opacity:0}}}}
.tm{{stroke:{GOLD};stroke-width:3;stroke-linecap:round;fill:none;animation-name:tm}}
@keyframes tm{{0%,56%{{stroke-dashoffset:200;opacity:0}}57%{{opacity:1}}68%,93%{{stroke-dashoffset:0;opacity:1}}98%,100%{{stroke-dashoffset:0;opacity:0}}}}
.tnd{{fill:{GOLD};animation-name:tnd}}
@keyframes tnd{{0%,66%{{opacity:0}}70%,93%{{opacity:1}}98%,100%{{opacity:0}}}}
.tok{{fill:{GOLD};font-weight:700;font-size:15px;animation-name:tok}}
@keyframes tok{{0%,76%{{opacity:0}}80%,93%{{opacity:1}}98%,100%{{opacity:0}}}}
.tst{{font-size:14px;fill:{GRAY}}}''']
    for i, hcol in enumerate(HUES):
        css.append(f'.tp{i}{{fill:{GRAY};animation-name:tp{i}}}@keyframes tp{i}{{0%{{opacity:0;fill:{GRAY}}}4%,40%{{opacity:.8;fill:{GRAY}}}45%,56%{{opacity:.9;fill:{hcol}}}68%,93%{{opacity:.28;fill:{GRAY}}}98%,100%{{opacity:0}}}}')
    stages = [("S1 Clean: remove noise and stray points",2,20),("S2 Segment: keep structure, drop the ground",22,38),("S3 Patches: find the flat surface patches",40,54),("S4 Members: join patches, size members",56,74),("S5 Verify: check members against truth",76,94)]
    for i,(lab,a,b) in enumerate(stages):
        css.append(f'.ts{i}{{animation-name:ts{i}}}@keyframes ts{i}{{0%,{a-2}%{{opacity:0}}{a}%,{b}%{{opacity:1}}{b+2}%,100%{{opacity:0}}}}')
    css.append('@media (prefers-reduced-motion:reduce){.tx{animation:none}.tn,.tg,.tst{opacity:0}.ts4{opacity:1}}')
    o = [f'<svg x="{x:.1f}" y="{y:.1f}" width="{w}" height="{h:.1f}" viewBox="0 0 {TW} {TH}">']
    dots = []
    for i,(a,b) in enumerate(M):
        (x1,y1),(x2,y2) = N[a],N[b]; L = math.hypot(x2-x1,y2-y1)
        for _ in range(int(L/2.6)):
            u = random.random(); j = random.gauss(0,2.4); nx, ny = -(y2-y1)/L, (x2-x1)/L
            dots.append((x1+(x2-x1)*u+nx*j+random.gauss(0,.8), y1+(y2-y1)*u+ny*j+random.gauss(0,.8), f'tp{i}'))
    for _ in range(110): dots.append((random.uniform(20,440), random.uniform(25,215), 'tn'))
    for cx,cy in ((330,70),(120,150)):
        for _ in range(55): dots.append((random.gauss(cx,16), random.gauss(cy,12), 'tn'))
    for _ in range(150): dots.append((random.uniform(20,440), 203+random.gauss(0,2.2), 'tg'))
    random.shuffle(dots)
    o += [f'<circle class="tx {c}" cx="{a:.1f}" cy="{b:.1f}" r="1.6"/>' for a,b,c in dots]
    for a,b in M:
        (x1,y1),(x2,y2) = N[a],N[b]
        o.append(f'<line class="tx tm" stroke-dasharray="200" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>')
    o += [f'<circle class="tx tnd" cx="{a}" cy="{b}" r="5"/>' for a,b in N.values()]
    o.append(f'<text class="tx tok" x="{TW/2}" y="42" text-anchor="middle">9 of 9 members matched</text>')
    o += [f'<text class="tx tst ts{i}" x="{TW/2}" y="252" text-anchor="middle">{lab}</text>' for i,(lab,a,b) in enumerate(stages)]
    o.append('</svg>')
    return ''.join(css), '\n'.join(o), h


import numpy as np, colorsys
from PIL import Image
CVB = "/Users/benzechman/Desktop/1.2 Job Hunt/Drafting Docs/CV Build"
IMGS = {
 "tower": (CVB + "/lifecycle_figure/src/tower_cut.png", "alpha", "ink", True),
 "foot": (CVB + "/photo_options/field_3_footbridge_cloud.png", "white", "photo", False),
 "logo": ("/Users/benzechman/Desktop/arco-murray.jpg", "white", "ink", False),
 "seal": ("/Users/benzechman/Projects/benzechman-profile-tools/sources/wfu_seal_gold.png", "alpha", "ink", False),
 "render": ("/Users/benzechman/Desktop/260728-ALLIANCE-PLAINFIELD-RENDER-scaled copy.jpg", "all", "photo", False),
}
RAMP = " .,:;i1tfLCG08@"
class Art: pass
def make_art(key, cols, cw, ch, th, crop=None):
    path, maskmode, dens, mono = IMGS[key]
    im = Image.open(path).convert("RGBA")
    if crop: im = im.crop(crop)
    a = np.asarray(im).astype(float); rgb = a[..., :3]; H, Wd = rgb.shape[:2]
    if maskmode == "alpha": fg = a[..., 3] > 60
    elif maskmode == "white": fg = np.linalg.norm(255 - rgb, axis=-1) > 30
    else: fg = np.ones((H, Wd), bool)
    if maskmode != "all":   # trim to content
        ys, xs = np.where(fg); y0, y1, x0, x1 = ys.min(), ys.max()+1, xs.min(), xs.max()+1
        rgb, fg = rgb[y0:y1, x0:x1], fg[y0:y1, x0:x1]; H, Wd = rgb.shape[:2]
    rows_n = max(1, int(round(cols * cw * H / Wd / ch)))
    A = Art(); A.cw, A.ch, A.cols, A.rows_n = cw, ch, cols, rows_n; A.rows = []; A.pal = {}
    dark = th == "dark"
    for r in range(rows_n):
        cells = []
        for c in range(cols):
            ya, yb = int(r*H/rows_n), max(int((r+1)*H/rows_n), int(r*H/rows_n)+1)
            xa, xb = int(c*Wd/cols), max(int((c+1)*Wd/cols), int(c*Wd/cols)+1)
            m = fg[ya:yb, xa:xb]
            if m.mean() < 0.3: cells.append(None); continue
            col = rgb[ya:yb, xa:xb][m].mean(0) / 255.0
            lum = float(col @ [0.299, 0.587, 0.114])
            ink = (lum if (dark and dens == "photo") else 1 - lum)
            if dens == "ink": ink = (min(1.0, m.mean() * 1.6) if maskmode == "white" else ink * min(1.0, m.mean() * 1.25))
            i = int(round((ink ** 0.8) * (len(RAMP) - 1))); i = max(2 if dens == "photo" else 1, min(len(RAMP) - 1, i))
            if mono: key2 = "ink"
            else:
                h, l, sat = colorsys.rgb_to_hls(*col)
                l = max(l, 0.60) if dark else min(l, 0.50)
                sat = min(1.0, sat * 1.5 + 0.05) if sat > 0.06 else sat
                rr, gg, bb = colorsys.hls_to_rgb(h, l, sat)
                q = lambda v: min(255, int(round(v * 255 / 36.0)) * 36)
                key2 = "#%02x%02x%02x" % (q(rr), q(gg), q(bb))
            cells.append((RAMP[i], key2))
        A.rows.append(cells)
    A.w, A.h = cols * cw, rows_n * ch
    return A
def place_art(sec, A, x, top, prefix):
    """emit art rows; returns css. records extents for text flow."""
    A.x, A.top = x, top; A.ext = []
    pal = {}
    for r, cells in enumerate(A.rows):
        idx = [i for i, c in enumerate(cells) if c]
        if not idx: A.ext.append(None); continue
        a, b = idx[0], idx[-1]
        A.ext.append((x + a * A.cw, x + (b + 1) * A.cw))
        runs = []; cur = None
        for i in range(a, b + 1):
            c = cells[i]; ch_, col = (c if c else (" ", cur[1] if cur else "ink"))
            if cur and cur[1] == col: cur[0] += ch_
            else: cur = [ch_, col]; runs.append(cur)
        frag = ""
        for txt, col in runs:
            if col == "ink": frag += E(txt)
            else:
                cls = pal.setdefault(col, f"{prefix}{len(pal)}"); frag += f'<tspan class="{cls}">{E(txt)}</tspan>'
        y = top + (r + 1) * A.ch - A.ch * 0.2
        sec.add(y, f'<text class="l art {prefix}" @D@ x="{x + a*A.cw:.1f}" y="{y:.1f}" textLength="{(b - a + 1)*A.cw:.1f}" lengthAdjust="spacingAndGlyphs">{frag}</text>')
    sec.xcss = getattr(sec, "xcss", "") + f".{prefix}{{font-size:{A.ch*0.92:.1f}px}}" + "".join(f".{c}{{fill:{k}}}" for k, c in pal.items())
    A.bottom = top + A.h
def lim(A, side, y, x_default, n_default):
    """available (x, nchars) for a text line with baseline y beside art A."""
    lo, hi = y - 22, y + 10
    xs = [e for r, e in enumerate(A.ext) if e and A.top + r*A.ch < hi and A.top + (r+1)*A.ch > lo]
    if not xs: return x_default, n_default
    if side == "R":
        xl = min(e[0] for e in xs) - 20
        return x_default, max(18, min(n_default, int((xl - x_default) / CW)))
    xr = max(e[1] for e in A.ext if e) + 22
    return xr, max(18, min(n_default, int((W - X0 - xr) / CW)))
def flow(sec, A, side, items, n_full=FULL):
    for kind, text in items:
        if kind == "gap": sec.y += text; continue
        words = text.split(); first = True
        ind = {"p": 0, "b": 2, "sub": 3, "mu": 0}[kind]
        while words:
            x, n = lim(A, side, sec.y, X0, n_full)
            n -= ind; line = []
            while words and len(" ".join(line + [words[0]])) <= n: line.append(words.pop(0))
            if not line: line.append(words.pop(0))
            ln = " ".join(line)
            if kind == "p": sec.t(x, ln)
            elif kind == "mu": sec.t(x, ln, "mu")
            elif kind == "b":
                if first: sec.t(x, f'<tspan class="g b">&gt; </tspan>{E(ln)}', raw=True)
                else: sec.t(x + 2*CW, ln)
            else:
                if first: sec.t(x, f'<tspan class="g b">## </tspan><tspan class="b">{E(ln)}</tspan>', raw=True)
                else: sec.t(x + 3*CW, ln, "b")
            first = False; sec.y += LH
        sec.y += {"p": 10, "b": 5, "sub": 2, "mu": 6}[kind]
    sec.y = max(sec.y, A.bottom + 26)

import io, base64
from PIL import ImageEnhance, ImageDraw
def png_uri(im):
    b = io.BytesIO(); im.save(b, "PNG", optimize=True); return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()
def make_pix(key, wpx, scale, th, crop=None, colors=12, thr=0.35, dither=True, sat=1.25, con=1.15, dark_mode="keep", gamma=1.0):
    path, maskmode, dens, mono = IMGS[key]
    im = Image.open(path).convert("RGBA")
    if crop: im = im.crop(crop)
    a = np.asarray(im).astype(float); rgb = a[..., :3]
    if maskmode == "alpha": fg = a[..., 3] > 60
    elif maskmode == "white": fg = np.linalg.norm(255 - rgb, axis=-1) > 30
    else: fg = np.ones(rgb.shape[:2], bool)
    if maskmode != "all":
        ys, xs = np.where(fg); y0, y1, x0, x1 = ys.min(), ys.max()+1, xs.min(), xs.max()+1
        rgb, fg = rgb[y0:y1, x0:x1], fg[y0:y1, x0:x1]
    H, Wd = fg.shape; hpx = max(1, int(round(wpx * H / Wd)))
    cov = np.asarray(Image.fromarray((fg*255).astype(np.uint8)).resize((wpx, hpx), Image.BOX)).astype(float) / 255
    pre = Image.fromarray((rgb * fg[..., None]).astype(np.uint8)).resize((wpx, hpx), Image.BOX)
    small = np.asarray(pre).astype(float) / np.maximum(cov, 1e-3)[..., None]
    small = small.clip(0, 255)
    small = 255 * (small / 255) ** gamma
    if th == "dark" and dark_mode == "invert":
        small = 255 - small * 0.8
    elif th == "dark" and dark_mode == "lighten":
        small = small + (255 - small) * 0.45
    img = Image.fromarray(small.astype(np.uint8))
    img = ImageEnhance.Color(img).enhance(sat); img = ImageEnhance.Contrast(img).enhance(con)
    q = img.quantize(colors=colors, method=Image.MEDIANCUT, dither=Image.FLOYDSTEINBERG if dither else Image.NONE).convert("RGBA")
    arr = np.asarray(q).copy(); mask = cov >= thr; arr[..., 3] = mask * 255
    A = Art(); A.img = Image.fromarray(arr); A.scale = scale; A.cw = A.ch = scale
    A.w, A.h = wpx * scale, hpx * scale; A.mask = mask; A.rows_n = hpx
    return A
def make_mono(key, wpx, scale, color, thr=0.4):
    """One-colour pixel art from the alpha channel of a mark (used for the seal, drawn in the theme gold)."""
    al = np.asarray(Image.open(IMGS[key][0]).convert("RGBA"))[..., 3]
    hpx = max(1, int(round(wpx * al.shape[0] / al.shape[1])))
    cov = np.asarray(Image.fromarray(al).resize((wpx, hpx), Image.LANCZOS)).astype(float) / 255
    mask = cov >= thr
    arr = np.zeros((hpx, wpx, 4), np.uint8); arr[..., :3] = tuple(int(color[i:i+2], 16) for i in (1, 3, 5)); arr[..., 3] = mask * 255
    A = Art(); A.img = Image.fromarray(arr); A.scale = scale; A.cw = A.ch = scale
    A.w, A.h = wpx * scale, hpx * scale; A.mask = mask; A.rows_n = hpx
    return A
def place_pix(sec, A, x, top, grow=1.6):
    A.x, A.top = x, top; A.ext = []
    for r in range(A.rows_n):
        idx = np.where(A.mask[r])[0]
        A.ext.append((x + idx[0]*A.scale, x + (idx[-1]+1)*A.scale) if len(idx) else None)
    n = getattr(sec, "npix", 0); sec.npix = n + 1
    sec.add(top + 4, f'<image class="px" @P@ x="{x:.1f}" y="{top:.1f}" width="{A.w}" height="{A.h}" href="{png_uri(A.img)}"/>'.replace("@P@", f'@D@ data-g="{grow}" data-n="{A.rows_n}"'))
    A.bottom = top + A.h
def stage_imgs(t):
    random.seed(7)
    N = {0:(70,185),1:(230,185),2:(390,185),3:(70,85),4:(230,85),5:(390,85)}
    M = [(0,1),(1,2),(3,4),(4,5),(0,3),(1,4),(2,5),(0,4),(4,2)]
    HUES = ["#e5534b","#3fb950","#58a6ff","#d29922","#bc8cff","#39c5cf","#f778ba","#f0883e","#7ee787"]
    k = 74 / 460.0; cv = lambda x, y: (int(round(x*k)), int(round((y-40)*k)))
    sd = []
    for i,(a,b) in enumerate(M):
        (x1,y1),(x2,y2) = N[a],N[b]; L = math.hypot(x2-x1,y2-y1)
        for _ in range(int(L/3.2)):
            u = random.random(); j = random.gauss(0,3.2); nx, ny = -(y2-y1)/L, (x2-x1)/L
            sd.append((x1+(x2-x1)*u+nx*j, y1+(y2-y1)*u+ny*j, i))
    nz = [(random.uniform(15,445), random.uniform(45,225)) for _ in range(60)] + [(random.gauss(330,16), random.gauss(75,12)) for _ in range(30)] + [(random.gauss(120,16), random.gauss(150,12)) for _ in range(30)]
    gd = [(random.uniform(10,450), 203+random.gauss(0,3)) for _ in range(90)]
    GOLD, GRAY = t["gold"], t["mut"]; out = []
    for st in range(5):
        im = Image.new("RGBA", (74, 32), (0,0,0,0)); d = ImageDraw.Draw(im)
        P = lambda x, y, c: d.point(cv(x, y), fill=c)
        if st == 0:
            for x,y in nz+gd: P(x,y,GRAY)
            for x,y,_ in sd: P(x,y,t["ink"])
        elif st == 1:
            for x,y,_ in sd: P(x,y,t["ink"])
        elif st == 2:
            for x,y,m in sd: P(x,y,HUES[m])
        else:
            for a,b in M: d.line([cv(*N[a]), cv(*N[b])], fill=GOLD, width=1)
            if st == 4:
                for x,y in N.values():
                    cx, cy = cv(x,y); d.rectangle([cx-1, cy-1, cx+1, cy+1], fill=t["ink"])
        out.append(png_uri(im))
    return out

def strip(sec, t):
    random.seed(7)
    N = {0:(70,185),1:(230,185),2:(390,185),3:(70,85),4:(230,85),5:(390,85)}
    M = [(0,1),(1,2),(3,4),(4,5),(0,3),(1,4),(2,5),(0,4),(4,2)]
    HUES = ["#e5534b","#3fb950","#58a6ff","#d29922","#bc8cff","#39c5cf","#f778ba","#f0883e","#7ee787"]
    sd = []
    for i,(a,b) in enumerate(M):
        (x1,y1),(x2,y2) = N[a],N[b]; L = math.hypot(x2-x1,y2-y1)
        for _ in range(int(L/5.5)):
            u = random.random(); j = random.gauss(0,3.0); nx, ny = -(y2-y1)/L, (x2-x1)/L
            sd.append((x1+(x2-x1)*u+nx*j, y1+(y2-y1)*u+ny*j, i))
    nz = [(random.uniform(15,445), random.uniform(40,215)) for _ in range(70)] + [(random.gauss(330,16), random.gauss(70,12)) for _ in range(30)] + [(random.gauss(120,16), random.gauss(150,12)) for _ in range(30)]
    gd = [(random.uniform(15,445), 205+random.gauss(0,2.5)) for _ in range(70)]
    names = [("S1","Clean","remove noise"),("S2","Segment","drop the ground"),("S3","Patches","flat surface patches"),("S4","Members","join and size members"),("S5","Verify","9 of 9 matched")]
    PW, PH, G = 164, 168, 19; y0 = sec.y - 14
    GOLD, GRAY = t["gold"], t["mut"]
    simgs = stage_imgs(t)
    for i,(code,name,cap) in enumerate(names):
        px = X0 + i*(PW+G)
        arrow = f'<path d="M{px+PW+4} {y0+PH/2}h9m-4-4l4 4l-4 4" fill="none" stroke="{GOLD}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>' if i < 4 else ''
        sec.add(y0 + 20 + i*26, f'<g class="l" @D@><rect class="pn pn{i}" x="{px}" y="{y0}" width="{PW}" height="{PH}" rx="10"/><circle cx="{px+24}" cy="{y0+21}" r="13" fill="{GOLD}"/><text class="bd" x="{px+24}" y="{y0+25.5}" text-anchor="middle">{code}</text><text class="b" x="{px+45}" y="{y0+26.5}">{name}</text><image class="pxi" x="{px+8}" y="{y0+52}" width="148" height="64" href="{simgs[i]}"/><text class="sm" x="{px+PW/2}" y="{y0+PH-17}" text-anchor="middle">{cap}</text>{arrow}</g>')
    sec.xcss = getattr(sec, "xcss", "") + f'.bd{{font-size:11.5px;font-weight:800;fill:{t["bg"]}}}.pn{{fill:none;stroke:{t["rule"]};stroke-width:1.5;animation:pn 10s linear infinite}}@keyframes pn{{0%,18%{{stroke:{GOLD};stroke-width:2.2}}20%,100%{{stroke:{t["rule"]};stroke-width:1.5}}}}' + "".join(f'.pn{i}{{animation-delay:{6+i*2}s}}' for i in range(5)) + '@media (prefers-reduced-motion:reduce){.pn{animation:none}}'
    sec.y = y0 + PH + 44

def tiles(sec, t, th):
    """Header row: one tile per role, newest first. Each tile pops in after the one before it."""
    GOLD = t["gold"]
    truss_uri = stage_imgs(t)[4]
    logo = make_pix("logo", 62, 2, th, crop=(0, 60, 325, 186), colors=4, thr=0.45, dither=False, sat=1.0, con=1.0, dark_mode="lighten")
    seal = make_mono("seal", 64, 1, GOLD)
    items = [
      ("2025 TO PRESENT", ("img", truss_uri, 148, 64), "Clayton Lab", "Undergraduate Researcher"),
      ("2026", ("img", png_uri(logo.img), logo.w, logo.h), "ARCO/Murray", "Project Management Intern, Industrial Team"),
      ("2025", ("txt", "NYPA", 30), "New York Power Authority", "Civil/Structural Engineering Developmental Intern"),
      ("2024", ("txt", "McCarthy", 21), "McCarthy Engineering", "Civil Engineering Intern"),
      ("2023 TO 2026", ("img", png_uri(seal.img), seal.w, seal.h), "Wake Forest Football", "Student Manager, then Defensive Student Assistant"),
    ]
    TW, G, TH = 168, 14, 190; y0 = sec.y
    for i, (yr, mark, orgname, role) in enumerate(items):
        x = X0 + i * (TW + G); cx = x + TW / 2
        o = [f'<rect class="tile" x="{x}" y="{y0}" width="{TW}" height="{TH}" rx="10"/>',
             f'<rect x="{x+12}" y="{y0+13}" width="7" height="7" fill="{GOLD}"/>',
             f'<text class="yr" x="{x+26}" y="{y0+20.5}">{yr}</text>']
        if mark[0] == "img":
            _, uri, mw, mh = mark
            o.append(f'<image class="pxi" x="{cx-mw/2:.1f}" y="{y0+33+(64-mh)/2:.1f}" width="{mw}" height="{mh}" href="{uri}"/>')
        else:
            _, word, fs = mark
            o.append(f'<text class="wm" x="{cx}" y="{y0+65+fs*0.34:.1f}" text-anchor="middle" style="font-size:{fs}px">{E(word)}</text>')
            o.append(f'<rect x="{cx-22}" y="{y0+89}" width="44" height="3" fill="{GOLD}"/>')
        yy = y0 + 120
        for ln in wrap(orgname, 18): o.append(f'<text class="to" x="{x+12}" y="{yy}">{E(ln)}</text>'); yy += 17
        yy += 2
        for ln in wrap(role, 22): o.append(f'<text class="tr" x="{x+12}" y="{yy}">{E(ln)}</text>'); yy += 14.5
        sec.el.append((y0 + 10 + i * 0.001, f'<g class="pop" style="animation-delay:{0.25 + i*0.11:.2f}s">' + "".join(o) + '</g>'))
    sec.xcss = getattr(sec, "xcss", "") + (f'.tile{{fill:none;stroke:{t["rule"]};stroke-width:1.5}}.yr{{font-size:11.5px;font-weight:700;letter-spacing:1.5px;fill:{GOLD}}}'
      f'.wm{{font-weight:800;letter-spacing:1px}}.to{{font-size:13.5px;font-weight:700}}.tr{{font-size:11px;fill:{t["val"]}}}'
      '.pop{transform-box:fill-box;transform-origin:50% 60%;animation:pop .5s cubic-bezier(.2,.9,.3,1.2) both}'
      '@keyframes pop{0%{opacity:0;transform:translateY(14px) scale(.82)}60%{opacity:1}100%{opacity:1;transform:none}}'
      '@media (prefers-reduced-motion:reduce){.pop{animation:none}}')
    sec.y = y0 + TH + 14

def repo_pointer(sec, t, x, wpx, label, url):
    """A boxed pointer line: gold label, then the address, then an arrow that nudges right."""
    y = sec.y; GOLD = t["gold"]
    sec.add(y, f'<g class="l" @D@><rect class="ptr" x="{x}" y="{y-24:.1f}" width="{wpx}" height="62" rx="10"/>'
               f'<text class="yr" x="{x+16}" y="{y-2:.1f}">{E(label)}</text>'
               f'<text class="v b" x="{x+16}" y="{y+23:.1f}" style="font-size:14.5px">{E(url)}</text>'
               f'<path class="nudge" d="M{x+wpx-40} {y+7:.1f}h18m-7-7l7 7l-7 7" fill="none" stroke="{GOLD}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></g>')
    sec.xcss = getattr(sec, "xcss", "") + (f'.ptr{{fill:none;stroke:{GOLD};stroke-width:1.8}}.yr{{font-size:11.5px;font-weight:700;letter-spacing:1.5px;fill:{GOLD}}}'
      '.nudge{animation:nudge 1.6s ease-in-out infinite}@keyframes nudge{0%,100%{transform:translateX(0)}50%{transform:translateX(6px)}}'
      '@media (prefers-reduced-motion:reduce){.nudge{animation:none}}')
    sec.y = y + 62

class Sec:
    def __init__(s, name, alt, href=None): s.name, s.alt, s.href = name, alt, href; s.y = 26; s.el = []; s.css = {}
    def add(s, y, frag): s.el.append((y, frag))
    def t(s, x, txt, cls="", anchor=None, y=None, raw=False):
        y = s.y if y is None else y
        a = f' text-anchor="{anchor}"' if anchor else ''
        s.add(y, f'<text class="l {cls}" @D@ x="{x:.1f}" y="{y:.1f}"{a}>{txt if raw else E(txt)}</text>')
    def label(s, txt):
        s.y += 6
        wpx = len(txt) * 10.4 + 14
        s.add(s.y, f'<g class="l" @D@><text class="lab" x="{X0}" y="{s.y:.1f}">{E(txt)}</text><line class="rl" x1="{X0+wpx:.1f}" x2="{W-X0}" y1="{s.y-4.5:.1f}" y2="{s.y-4.5:.1f}"/></g>')
        s.y += 36
    def org(s, name, where, role, dates):
        s.t(X0, name, "org"); s.t(W - X0, where, "mu", "end"); s.y += 26
        s.t(X0, role, "v b"); s.t(W - X0, dates, "mu", "end"); s.y += 34
    def para(s, text, x=X0, n=FULL, cls=""):
        for ln in wrap(text, n): s.t(x, ln, cls); s.y += LH
        s.y += 10
    def sub(s, title, x=X0, n=FULL):
        lines = wrap(title, n - 3)
        for i, ln in enumerate(lines):
            s.t(x, (f'<tspan class="g b">## </tspan>' if i == 0 else '') + f'<tspan class="b">{E(ln)}</tspan>', raw=True) if i == 0 else s.t(x + 3*CW, ln, "b")
            s.y += LH
        s.y += 4
    def bullets(s, items, x=X0, n=FULL):
        for it in items:
            for i, ln in enumerate(wrap(it, n - 2)):
                if i == 0: s.t(x, f'<tspan class="g b">&gt; </tspan>{E(ln)}', raw=True)
                else: s.t(x + 2*CW, ln)
                s.y += LH
            s.y += 5
        s.y += 8
    def kv(s, pairs, x=X0, kw=15):
        for k, v in pairs:
            s.t(x, f'<tspan class="k">{E(k)}</tspan>', raw=True); s.t(x + kw*CW, v, "v"); s.y += LH
        s.y += 10
    def row(s, side, label, fn, visual=None):
        y0 = s.y
        tx = X0 + (IMG_W + GAP if side == "L" else 0)
        ix = X0 if side == "L" else W - X0 - IMG_W
        fn(tx, SIDE)
        ch = s.y - y0 - 18
        top = y0 - 17
        if visual:
            s.pending = (ix, top, ch)
        else:
            h = max(170, min(ch, 250)); ty = top + max(0, (ch - h) / 2)
            lw = len(label) * 7.4 + 26
            s.add(ty + h/2, f'<g class="l" @D@><rect class="ph" x="{ix}" y="{ty:.1f}" width="{IMG_W}" height="{h:.1f}" rx="10"/><rect class="phl" x="{ix+IMG_W/2-lw/2:.1f}" y="{ty+h/2-15:.1f}" width="{lw:.1f}" height="30" rx="6"/><text class="sm" x="{ix+IMG_W/2}" y="{ty+h/2+4.5:.1f}" text-anchor="middle">{E(label)}</text></g>')
            s.y = max(s.y, y0 + h + 6)
        s.y += 12
        return ix, top, ch


def make_ph(label, w=IMG_W, h=190):
    A = Art(); A.label, A.w, A.h, A.ch, A.rows_n = label, w, h, 10, int(h / 10); return A
def place_ph(sec, A, x, top):
    A.x, A.top, A.bottom = x, top, top + A.h
    A.ext = [(x, x + A.w)] * A.rows_n
    lw = len(A.label) * 7.4 + 26
    sec.add(top + A.h/2, f'<g class="l" @D@><rect class="ph" x="{x}" y="{top:.1f}" width="{A.w}" height="{A.h}" rx="10"/><rect class="phl" x="{x+A.w/2-lw/2:.1f}" y="{top+A.h/2-15:.1f}" width="{lw:.1f}" height="30" rx="6"/><text class="sm" x="{x+A.w/2}" y="{top+A.h/2+4.5:.1f}" text-anchor="middle">{E(A.label)}</text></g>')
def block(sec, side, art, items, n_full=FULL, dy=-18):
    """art: an Art from make_pix, or a string label for a placeholder. Text in items flows around it."""
    A = make_ph(art) if isinstance(art, str) else art
    x = X0 if side == "L" else W - X0 - A.w - (0 if isinstance(art, str) else 4)
    (place_ph if isinstance(art, str) else place_pix)(sec, A, x, sec.y + dy)
    flow(sec, A, side, items, n_full)
def md_items(sec, items):
    for kind, text in items:
        if kind == "gap": continue
        sec.md.append({"p": text, "b": "- " + text, "sub": "**" + text + "**", "mu": "*" + text + "*"}[kind])
        if kind != "b": sec.md.append("")

def content(t, th):
    S = []
    def new(name, alt, href=None):
        s = Sec(name, alt, href); s.md = []; S.append(s); return s
    def org(s, name, where, role, dates):
        s.org(name, where, role, dates); s.md += [f"### {name}", "", f"**{role}** | {where} | {dates}", ""]
    def fl(s, side, art, items, n_full=FULL, dy=-18):
        block(s, side, art, items, n_full, dy); md_items(s, items); s.md.append("")
    def plain(s, items):
        A = Art(); A.ext = []; A.top = 0; A.ch = 1; A.bottom = 0
        flow(s, A, "R", items); s.y -= 26; md_items(s, items); s.md.append("")

    # ---------------- hero / education
    s = new("01_hero", "Benjamin D. Zechman. Wake Forest University, B.S. in Engineering, Civil and Environmental Concentration, Minor in Mathematics. 2025 to present: Clayton Lab, Undergraduate Researcher. 2026: ARCO/Murray, Project Management Intern, Industrial Team. 2025: New York Power Authority, Civil/Structural Engineering Developmental Intern. 2024: McCarthy Engineering, Civil Engineering Intern. 2023 to 2026: Wake Forest Football, Student Manager, then Defensive Student Assistant.")
    s.y = 52; s.t(X0, "BENJAMIN D. ZECHMAN", "name"); s.y += 38
    A = make_mono("seal", 72, 2, t["gold"])
    place_pix(s, A, W - X0 - A.w - 2, 4, grow=0.7)
    s.t(X0, "Wake Forest University", "org"); s.y += 26
    s.t(X0, "B.S. in Engineering, Civil & Environmental Concentration", "v b"); s.y += 24
    s.t(X0, "Minor in Mathematics", "v b"); s.y += 34
    HERO_P = "I will graduate from Wake Forest in Spring of 2027 as a recipient all four years of the Larry D. Smith Scholarship and have earned Dean's List honors in all six semesters so far (Fall 2023 to Spring 2026) with a 3.53 cumulative GPA and an elevated 3.81 GPA in my Engineering program of studies. I had the opportunity to earn those marks while spending my first three years on the Wake Forest Football Staff and researching inside the Clayton Lab, both roles that, by the conclusion, grew into taking on the responsibilities of a graduate assistant."
    s.md += ["# Benjamin D. Zechman", "", "**Wake Forest University** | B.S. in Engineering, Civil & Environmental Concentration | Minor in Mathematics", "", HERO_P, "", ""]
    it = [("p", "I will graduate from Wake Forest in Spring of 2027 as a recipient all four years of the Larry D. Smith Scholarship and have earned Dean's List honors in all six semesters so far (Fall 2023 to Spring 2026) with a 3.53 cumulative GPA and an elevated 3.81 GPA in my Engineering program of studies.")]   # the header shows the first sentence of the CV summary; the written version keeps both
    flow(s, A, "R", it); s.y += 4
    tiles(s, t, th)

    # ---------------- research
    s = new("02_research", "Research Experience: Clayton Lab, Wake Forest University Department of Engineering, Undergraduate Researcher, August 2025 to present. Five MATLAB scripts, S1 Clean, S2 Segment, S3 Patches, S4 Members, S5 Verify, shown with a water tower scan. Full method, code and results: github.com/benzechman/uav-photogrammetry-structural-measurement", "https://github.com/benzechman/uav-photogrammetry-structural-measurement")
    s.label("RESEARCH EXPERIENCE"); s.md += ["## Research Experience", ""]
    org(s, "Clayton Lab, Wake Forest University Department of Engineering", "Winston-Salem, NC", "Undergraduate Researcher", "August 2025 to Present")
    strip(s, t)
    # Short version for the profile page: sentences selected from the CV. The full method lives in the research repo README.
    RES_FULL = [("p", "I have had the chance to research under Dr. Clayton, Chair of Wake Forest's Department of Engineering, and develop a UAV-based structural measurement pipeline that turns drone photogrammetry into usable engineering measurements. The inspiration is a low-cost alternative to LiDAR inspection: I priced the camera system item by item against three tiers of UAV LiDAR, and an entry-level LiDAR drone system costs about 7.6 times the likely camera kit. The capturing process my research examines uses for each structure only a DJI Mini 4 Pro and a handheld Sony a7 III, and then the processing software Pix4Dmatic to generate the point cloud utilized."), ("p", "The pipeline, built entirely in MATLAB, cleans the raw point cloud and automatically separates individual structural members by geometry, surface patching, and spatial density. I researched the point-cloud methods behind each stage and wrote the pipeline as five scripts in base MATLAB with no toolboxes, coding the noise filtering, surface segmentation, and geometric primitive fitting myself and using AI coding agents to help build, audit, and batch-run the code. It measures each member's shape, orientation, and cross section, then scores the results against reference measurements in an automated pass/fail report."), ("p", 'When looking to test it, I constructed a synthetic system that generates progressively degraded models of a pedestrian bridge with known dimensions and traces each measurement failure back to the stage that caused it. I am now constructing a report as well as looking to verify the scripts on further field examples.'), ("p", 'The point cloud runs through five scripts in base MATLAB. S1 cleans out noise and stray points, S2 separates the structure from the ground, S3 splits it into flat surface patches, S4 joins the patches into members and measures each one, and S5 checks every member against the known truss.'), ("b", 'I verified the system on five synthetic point clouds of one truss with known member sizes and rising noise and clutter; on four of five it matched nine of nine members with a median length error under 0.7%.'), ("b", 'I am now in the process of constructing a report that we are looking to move to publication by the conclusion of my time at WFU.')]
    md_items(s, RES_FULL); s.md += ["", "Code, method and results: [github.com/benzechman/uav-photogrammetry-structural-measurement](https://github.com/benzechman/uav-photogrammetry-structural-measurement)", ""]
    it = [("p", "I have had the chance to research under Dr. Clayton, Chair of Wake Forest's Department of Engineering, and develop a UAV-based structural measurement pipeline that turns drone photogrammetry into usable engineering measurements. The pipeline, built entirely in MATLAB, cleans the raw point cloud and automatically separates individual structural members by geometry, surface patching, and spatial density. It measures each member's shape, orientation, and cross section, then scores the results against reference measurements in an automated pass/fail report."),
          ("b", 'I verified the system on five synthetic point clouds of one truss with known member sizes and rising noise and clutter; on four of five it matched nine of nine members with a median length error under 0.7%.')]
    A = make_pix("tower", 74, 3, th, colors=6, thr=0.30, sat=1.0, con=1.0, dark_mode="invert", gamma=0.45)
    place_pix(s, A, W - X0 - A.w - 4, s.y - 22)
    bot = A.bottom; A.bottom = -1e9; flow(s, A, "R", it, 80); A.bottom = bot   # s.y is now the end of the text, not of the tower
    s.y = max(s.y + 30, bot - 62)
    repo_pointer(s, t, X0, W - 2*X0 - A.w - 40, "FULL METHOD, CODE AND RESULTS", 'github.com/benzechman/uav-photogrammetry-structural-measurement')
    s.y = max(s.y, A.bottom) + 18

    # ---------------- ARCO
    s = new("03_arco", "Professional Experience: ARCO/Murray National Construction (Design-Build), Project Management Intern, Industrial Team, Chicago, IL, May 2026 to August 2026. Shown with the ARCO Murray logo and a rendering of the cross-dock warehouse.")
    s.label("PROFESSIONAL EXPERIENCE"); s.md += ["## Professional Experience", "", "### ARCO/Murray National Construction (Design-Build)", "", "**Project Management Intern, Industrial Team** | Chicago, IL | May 2026 to August 2026", ""]
    A = make_pix("logo", 124, 2, th, crop=(0, 0, 325, 186), colors=4, thr=0.45, dither=False, sat=1.0, con=1.0, dark_mode="lighten")
    place_pix(s, A, W - X0 - A.w - 4, s.y - 22)
    s.t(X0, "ARCO/Murray National Construction (Design-Build)", "org"); s.y += 26
    s.t(X0, "Project Management Intern, Industrial Team", "v b"); s.y += 24
    s.t(X0, "Chicago, IL  |  May 2026 to August 2026", "mu"); s.y += 34
    it = [("p", "I worked on three projects in one summer, from buyout to closeout: I bought out trades on a new cross-dock warehouse, closed out two finished logistics centers, and compared dewatering vendors for a third site. I also reconciled an executed change order for senior project managers and presented the intern capstone on switchgear procurement.")]
    flow(s, A, "R", it, 80); md_items(s, it)
    fl(s, "L", make_pix("render", 150, 3, th, colors=24, sat=1.35), [
      ("sub", "Alliance Plainfield: Trade Buyout"), ("mu", "728k SF cross-dock warehouse, Plainfield, IL"),
      ("p", "The price of work our team had forecasted and gone to agreement with for this 41.5-acre project ended up climbing with an unexpected market shift and heavy backlog, which left the agreed GMP short of what the work was forecasting to cost. Alongside the project manager, I worked with subcontractors on value engineering alternatives to the bid packages we initially distributed, allowing us to bring alternative options to the development group for solution-based alternatives. I carried the buyout for seven different trades across the cross-dock, taking each one from its first bid package through leveling to an award recommendation, for $1.4M in total."),
      ("b", "Constructed bids in instructions and solicitation packages for 10 of the trades, and then conducted my own bid round by phoning subcontractors directly, establishing a bid timeline, while contacting 4 viable subcontractors per package."),
      ("b", "Each of the bids is then leveled over a 6-day review period, catching unit pricing and quantity discrepancies between bidders and against the most up-to-date drawing sets, as the engineering teams continued to issue updated plans after the packages were out to bid."),
      ("b", "I then ran bid analysis calls with each subcontractor individually, working through each of the discrepancies on call and challenging quantities and unit prices against the competing bids while not revealing where they fell to keep a fair and even market for all."),
      ("b", "Presented my purchasing recommendation for each of the 7 trades to company leadership; my value engineering options recovered about $200k of the gap to the agreed GMP."),
      ])
    fl(s, "R", "visual: TLP Gateway 65 closeout", [
      ("sub", "TLP Gateway 65: Closeout"), ("mu", "Two 210k SF logistics centers, Merrillville, IN"),
      ("p", "When I joined the TLP Gateway 65 team, the two logistics centers had finished construction and were approaching their substantial completion date, which left the closeout as the remaining work before owner turnover. Alongside the project manager, I had the opportunity to take on the punch list on my own, building it out across the shell warehouses and interior office buildouts and working with each subcontractor to close out their remaining items. I carried the project through to its substantial completion date."),
      ("b", "Built and distributed the pre-punch list for tenant improvement offices A and C, then closed every item on it ahead of the formal punch."),
      ("b", "Coordinated outstanding work to closure across 6+ subcontractors, including riprap at the outfalls, site protection, hydroseeding, topsoil, and slab cleaning and sealing."),
      ("b", "Organized as-built drawings and warranty documentation for all trades for owner turnover."),
      ])
    fl(s, "L", "visual: bollard cost calculator", [
      ("sub", "Bollard Cost Calculator"), ("mu", "Lifecycle Cost Model"),
      ("p", "The project manager I interned under gave me a side assignment to complete throughout the summer as an individual goal for myself: finding the lowest-cost way to buy steel bollards. Alongside a fellow intern, I developed a parametric Excel lifecycle cost model that compares three procurement methods (in-house fabrication, a pipe distributor, and a turnkey subcontract) across six U.S. markets, identifying $5 to 20k in potential savings per project."),
      ("b", "Gathered quotes from pipe distributors and turnkey subcontractors across the six markets."),
      ("b", "Integrated those quotes with material, fabrication, regional freight, and labor so one set of input prices for all three methods, then handed off the calculator, contact log, quotes, and version history."),
      ])
    plain(s, [("sub", "Dewatering and Cost Comparison Sheets"), ("mu", "Vendor comparison model, Port Hendry"),
      ("p", "Two dewatering vendors bid the same work in a lump-sum style and in unit rates, so I built a 14-version model that normalizes both onto one adjustable scenario and picks the cheaper vendor for each.")])
    s.y += 26

    # ---------------- NYPA
    s = new("04_nypa", "Professional Experience: New York Power Authority (NYPA), Civil/Structural Engineering Developmental Intern, White Plains, NY, June 2025 to August 2025.")
    org(s, "New York Power Authority (NYPA)", "White Plains, NY", "Civil/Structural Engineering Developmental Intern", "June 2025 to August 2025")
    fl(s, "R", "visual: ACI 318 calculation tool", [
      ("sub", "ACI 318 Calculation Tool"),
      ("p", "I constructed an Excel calculation engine for ACI 318-14 sections 25.4 and 25.5. It allows engineers in the field to enter bar sizes and lengths that were common to NYPA's standards, and it returns development lengths, lap splices, and hook embedments with pass or fail outputs and an assumption log, enabling quick shop drawing checks. It cut a reinforcement check from hours to minutes."),
      ])
    fl(s, "L", "visual: Mine Kill Boat Launch", [
      ("sub", "Mine Kill Boat Launch Review"), ("mu", "Blenheim-Gilboa Hydroelectric Project"),
      ("p", "I reviewed structural shop drawings and IFC plans for a new boat ramp and slab-on-grade, helping verify reinforcement and site details against ACI 318 and NYSDOT standards. I also completed the concrete takeoffs for this project, including the main launch slab."),
      ])
    fl(s, "R", "visual: site visits and inspection", [
      ("sub", "Site Visits and Inspection"),
      ("p", "I had the chance to visit the Mine Kill Boat Launch, the Niagara Bridge project, and St. Lawrence in Massena over the summer, where I observed reinforcement placement and ADA curb ramp construction and took field measurements on site."),
      ("b", "I tagged defects in Inspector 5 drone data for the St. Lawrence-FDR Power Project eel ladder, then wrote repair narratives that contractors could execute, covering the saw-cut, rebar cleaning and passivation, bonding agent, repair mortar, curing, and QC checks."),
      ])

    # ---------------- McCarthy + football
    s = new("05_mccarthy_football", "Professional Experience: McCarthy Engineering Associates, Inc., Civil Engineering Intern, Reading, PA, May 2024 to August 2024. Wake Forest University Football (ACC), Student Manager, then Defensive Student Assistant, August 2023 to January 2026.")
    org(s, "McCarthy Engineering Associates, Inc.", "Reading, PA", "Civil Engineering Intern", "May 2024 to August 2024")
    fl(s, "L", "visual: McCarthy Engineering", [
      ("p", "I had the chance to check stormwater management plans, BMPs, and land development plans against local codes for zoning, erosion control, drainage, and utilities. I also worked on my first cost estimate, preliminarily pricing parts of the Stone House Park parking lot in Wyomissing after the borough's $460,000 state grant (toward about $590,000) was approved."),
      ("b", "Delineated drainage areas in AutoCAD Civil 3D and modeled runoff in Hydraflow Hydrographs."),
      ("b", "Prepared and updated cost estimates, including revisions to get estimates ready for escrow."),
      ("b", "Logged over 85 hours of surveying: as-built, boundary, topographic, and stakeout."),
      ])
    s.y += 8
    org(s, "Wake Forest University Football (ACC)", "Winston-Salem, NC", "Student Manager, then Defensive Student Assistant", "August 2023 to January 2026")
    fl(s, "R", "visual: Wake Forest Football", [
      ("p", "I spent my first three years at Wake Forest on the football staff, starting as a student manager (2023 to 2024) and finishing as a defensive student assistant (2025) with the responsibilities of a graduate assistant on a Division I athletics schedule."),
      ("b", "I had the responsibility of signaling the defensive play calls from the sideline to on-field players in every game and practice of the 2025 season."),
      ("b", "I was responsible for scouting each opponent on film to find their running backs' tendencies in the opposing red zone and then presented those findings to the linebackers every Thursday morning as we approached the game."),
      ("b", "Following practice, I tracked and distributed film to defensive groups while also getting the chance to contribute in weekly game planning meetings with the defensive staff."),
      ])

    # ---------------- projects
    s = new("06_projects", "Academic Projects: Reynolds Railway Winston-Salem Streetcar Study, McPherson Road Stormwater and Corridor Redesign, Engineering Coursework and Presentations.", "https://claude.ai/artifact/L5r66M8fBkwAvu2PuxXq3G")
    s.label("ACADEMIC PROJECTS"); s.md += ["## Academic Projects", ""]
    fl(s, "R", "visual: Reynolds Railway", [
      ("sub", "Reynolds Railway: Winston-Salem Streetcar Study"), ("mu", "Senior capstone, team of four  |  Fall 2026"),
      ("p", "For my senior capstone, my team of four is studying the feasibility of a five-station electric streetcar network linking Wake Forest's campuses, the Innovation Quarter, and healthcare hubs, with the City of Winston-Salem's Department of Transportation as our primary stakeholder. The project answers a transit system that only 1.3% of residents currently use."),
      ("b", "Built the traffic workbook and analyzed six University Parkway segments (4,212 m) with NCDOT counts."),
      ("b", "Found the busiest block at V/C 0.69 today, 1.38 with a lane removed, and 0.71 with the 2045 streetcar, so it can share the road."),
      ("b", "Proposed a five-way intersection redesign; led outreach and the schedule."),
      ])
    fl(s, "L", "visual: McPherson Road bioswale", [
      ("sub", "McPherson Road Stormwater and Corridor Redesign"), ("mu", "EGR 319 Environmental Engineering, team project  |  April 2026"),
      ("b", "Sampled three stormwater points: phosphorus at about 100 to 430 times and nitrate at about 8 to 23 times the limits used"),
      ("b", "Chose a one-way conversion from those results to cut emissions and free a lane for a sidewalk and a 4 to 5-ft bioswale that filters runoff"),
      ("b", "Co-prepared the plan overview and presented the problem statement, site walkthrough, and soil quality to our class"),
      ])
    fl(s, "R", "visual: EGR 332 structures", [
      ("sub", "Engineering Coursework and Presentations"), ("mu", "EGR 332 Structural Engineering  |  2025 to 2026"),
      ("b", "Built a four-sheet Excel calculator that sizes sawn lumber beams to NDS 2018 and ASCE 7-22 from 71 design values."),
      ("b", "Checked a 12 x 24 in reinforced concrete beam with three #9 bars: 256.2 kip-ft capacity over 220.0 kip-ft demand."),
      ("b", "Calculated ASCE 7 wind loads on Tribble Hall, a Wake Forest campus building."),
      ("b", "Modeled trusses and indeterminate frames in RISA-3D across multiple course projects, calculating the ASCE 7 dead, live, and wind loads applied to each."),
      ("b", "Final project: researching digital twins built from UAV and LiDAR scans, with NYPA's iSOC as the case study."),
      ("b", "Presentations: How NYPA Shaped My Goals (Summer 2025); switchgear procurement intern capstone (ARCO/Murray, Summer 2026); Reynolds Railway design reviews and stakeholder presentation (Fall 2026)."),
      ])

    # ---------------- skills + courses
    s = new("07_skills_courses", "Skills, certifications and courses.")
    s.label("SKILLS"); s.md += ["## Skills", ""]
    sk = [("Data and modeling", "Python, MATLAB, RStudio, Microsoft Excel (cost leveling, lifecycle and risk modeling)"), ("Engineering and BIM", "STAAD.Pro, RISA-3D, Civil 3D, Revit, SOLIDWORKS, Fusion 360, Mathcad, Hydraflow"), ("Construction management", "Procore, Bluebeam Revu, Microsoft Project"), ("Reality capture", "Flyability Inspector 5 LiDAR, Pix4D, DJI drone photogrammetry"), ("Certifications", "Procore Certified Project Manager (3 courses); Anthropic: MCP, Claude API, AI Fluency")]
    for k, v in sk:
        s.t(X0, f'<tspan class="k">{E(k)}:</tspan>', raw=True); s.y += LH
        for ln in wrap(v, FULL - 2): s.t(X0 + 2*CW, ln, "v"); s.y += LH
        s.y += 6; s.md.append(f"- **{k}:** {v}")
    s.md.append(""); s.y += 14
    s.label("COURSES"); s.md += ["## Courses", ""]
    cs = [("EGR 111","Introduction to Engineering: Thinking and Practice"),("EGR 112","Introduction to Engineering Measurement and Analysis"),("EGR 211","Materials and Mechanics"),("EGR 212","Transport Phenomena"),("EGR 213","Mechanical Computer Aided Design I"),("EGR 311","Control Systems and Instrumentation"),("EGR 312","Computational Modeling in Engineering"),("EGR 313","Capstone Design I"),("EGR 314","Capstone Design II (in progress)"),("EGR 315","Capstone Design III (Spring 2027)"),("EGR 319","Environmental Engineering"),("EGR 332","Structural Engineering (in progress)"),("EGR 355","Engineering Economics"),("EGR 381","Engineering Research (in progress)")]
    s.kv(cs, kw=10); s.md += [f"- **{c}** {n}" for c, n in cs] + [""]
    mm = "Math minor: Calculus I and II, Multivariable Calculus, Linear Algebra, Differential Equations, Multivariable Analysis, Mathematics and Social Justice, Statistics"
    for i, ln in enumerate(wrap(mm, FULL)): s.t(X0, ln, "k" if False else ""); s.y += LH
    s.md += [mm.replace("Math minor:", "**Math minor:**"), ""]
    s.y += 16
    s.t(X0, "zechbd23@wfu.edu  |  linkedin.com/in/benjamin-zechman  |  github.com/benzechman  |  Winston-Salem, NC", "mu"); s.y += 34
    s.md += ["[zechbd23@wfu.edu](mailto:zechbd23@wfu.edu) | [linkedin.com/in/benjamin-zechman](https://www.linkedin.com/in/benjamin-zechman) | [github.com/benzechman](https://github.com/benzechman) | Winston-Salem, NC", ""]
    s.t(X0, '<tspan class="g b">ben@zechman</tspan><tspan class="mu">:~$ </tspan><tspan class="cur">&#9608;</tspan>', raw=True); s.y += 10
    return S

def render(sec, t, off, truss_parts=None):
    H = int(sec.y + 8)
    dur = T(off + H) - T(off)
    css = f'''text{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,"Liberation Mono","DejaVu Sans Mono",monospace;white-space:pre;font-size:{FS}px;fill:{t["ink"]}}}
.name{{font-size:40px;font-weight:800;letter-spacing:2px}}.org{{font-size:20px;font-weight:700}}
.lab{{font-size:13px;font-weight:700;letter-spacing:2.5px;fill:{t["gold"]}}}.rl{{stroke:{t["rule"]};stroke-width:1}}
.k{{fill:{t["key"]};font-weight:600}}.v{{fill:{t["val"]}}}.g{{fill:{t["gold"]}}}.mu{{fill:{t["mut"]};font-size:14.5px}}.b{{font-weight:700}}
.sm{{font-size:12.5px;fill:{t["mut"]}}}.ph{{fill:{t["ph"]};stroke:{t["phs"]};stroke-width:1.5;stroke-dasharray:7 6}}.phl{{fill:{t["ph"]};stroke:{t["phs"]}}}
.px,.pxi{{image-rendering:pixelated}}.px{{animation:grow 1.6s both}}@keyframes grow{{from{{clip-path:inset(100% 0 0 0)}}to{{clip-path:inset(0 0 0 0)}}}}
.l{{animation:in .45s ease-out both}}@keyframes in{{from{{opacity:0}}to{{opacity:1}}}}
.scan{{fill:{t["gold"]};opacity:0;animation:scan {dur:.2f}s linear {T(off):.2f}s 1 both}}
@keyframes scan{{0%{{transform:translateY(0);opacity:.85}}99%{{opacity:.85}}100%{{transform:translateY({H}px);opacity:0}}}}
.cur{{animation:blink 1.1s steps(1) infinite}}@keyframes blink{{50%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.l,.scan,.cur,.px{{animation:none}}.scan{{opacity:0}}}}
'''
    css += getattr(sec, 'xcss', '') + '.art{font-weight:700}'
    body = []
    els = list(sec.el)
    if getattr(sec, "pending", None):
        ix, top, ch = sec.pending
        tc, tb, th = truss(t, ix, top + max(0, (ch - IMG_W*270/460) / 2) - 6, IMG_W)
        css += tc; els.append((top + 60, f'<g class="l" @D@>{tb}</g>'))
    for y, frag in sorted(els, key=lambda e: e[0]):
        if 'class="px"' in frag:
            import re as _re
            g = float(_re.search(r'data-g="([^"]+)"', frag).group(1)); n = int(_re.search(r'data-n="([^"]+)"', frag).group(1))
            frag = _re.sub(r' data-g="[^"]+" data-n="[^"]+"', '', frag)
            body.append(frag.replace("@D@", f'style="animation-delay:{T(off + y):.2f}s;animation-duration:{g}s;animation-timing-function:steps({n})"'))
        else:
            body.append(frag.replace("@D@", f'style="animation-delay:{T(off + y):.2f}s"'))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{E(sec.alt)}">\n<style>{css}</style>\n' + "\n".join(body) + f'\n<rect class="scan" x="0" y="0" width="{W}" height="2" rx="1"/>\n</svg>'), H

# ---------------- call-to-action buttons (one small SVG each, so each can be its own link in the README)
CTAS = [
 ("linkedin", "LinkedIn", "https://www.linkedin.com/in/benjamin-zechman", True),
 ("email", "Email", "mailto:zechbd23@wfu.edu", True),
 ("code", "Research code", "https://github.com/benzechman/uav-photogrammetry-structural-measurement", False),
 ("website", "Research website", "https://claude.ai/artifact/6nhCG4uDQxnhLGCudsY5TE", False),
 ("map", "Reynolds Railway map", "https://claude.ai/artifact/L5r66M8fBkwAvu2PuxXq3G", False),
]
CTA_H = 38
def cta_icon(key, c):
    """16 x 16 icon drawn on the pixel grid, origin at top left."""
    R = lambda x, y, w, h: f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>'
    if key == "linkedin":   # the letters "in"
        return R(1, 2, 3, 3) + R(1, 6, 3, 9) + R(6, 6, 3, 9) + R(9, 6, 4, 3) + R(12, 8, 3, 7)
    if key == "email":      # envelope
        return (f'<path d="M1 3h14v11h-14z" fill="none" stroke="{c}" stroke-width="2"/>'
                + R(3, 5, 2, 2) + R(5, 7, 2, 2) + R(7, 9, 2, 2) + R(9, 7, 2, 2) + R(11, 5, 2, 2))
    if key == "code":       # angle brackets and a slash
        return (R(4, 3, 2, 2) + R(2, 5, 2, 2) + R(0, 7, 2, 2) + R(2, 9, 2, 2) + R(4, 11, 2, 2)
                + R(10, 3, 2, 2) + R(12, 5, 2, 2) + R(14, 7, 2, 2) + R(12, 9, 2, 2) + R(10, 11, 2, 2)
                + R(8, 2, 1, 4) + R(7, 6, 1, 4) + R(6, 10, 1, 4))
    if key == "website":    # browser window
        return (f'<path d="M1 2h14v12h-14z" fill="none" stroke="{c}" stroke-width="2"/>' + R(1, 5, 14, 2) + R(4, 9, 6, 1) + R(4, 11, 8, 1))
    if key == "map":        # track with two stations
        return (R(2, 2, 4, 4) + R(10, 10, 4, 4) + R(3, 6, 2, 6) + R(3, 11, 7, 2) + R(13, 3, 1, 1) + R(11, 3, 1, 1) + R(9, 3, 1, 1) + R(13, 5, 1, 1) + R(13, 7, 1, 1))
    return ""
def cta_svg(key, label, t, primary, idx):
    fs = 12.5; cwid = fs * 0.602; tl = len(label) * cwid
    w = int(round(12 + 16 + 8 + tl + 22))
    GOLD = t["gold"]
    fg = t["bg"] if primary else t["ink"]; ic = t["bg"] if primary else GOLD
    box = (f'<rect x="1" y="1" width="{w-2}" height="{CTA_H-2}" rx="9" fill="{GOLD}"/>' if primary
           else f'<rect x="1" y="1" width="{w-2}" height="{CTA_H-2}" rx="9" fill="none" stroke="{GOLD}" stroke-width="1.6"/>')
    d0 = 0.95 + idx * 0.09   # the row arrives as the header finishes filling in
    css = (f'text{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,"Liberation Mono","DejaVu Sans Mono",monospace;font-size:{fs}px;font-weight:700;fill:{fg}}}'
           f'.b{{transform-box:fill-box;transform-origin:50% 50%;animation:pop .45s cubic-bezier(.2,.9,.3,1.2) {d0:.2f}s both}}'
           '@keyframes pop{0%{opacity:0;transform:translateY(8px) scale(.85)}60%{opacity:1}100%{opacity:1;transform:none}}'
           f'.go{{animation:go 2.4s ease-in-out {d0+0.6+idx*0.3:.2f}s infinite}}@keyframes go{{0%,60%,100%{{transform:translateX(0)}}80%{{transform:translateX(3px)}}}}'
           f'.sh{{fill:{t["bg"] if primary else GOLD};opacity:0;animation:sh 7s linear {d0+1.2+idx*1.4:.2f}s infinite}}@keyframes sh{{0%{{transform:translateX(0);opacity:.55}}9%{{transform:translateX({w-18}px);opacity:.55}}10%,100%{{transform:translateX({w-18}px);opacity:0}}}}'
           '@media (prefers-reduced-motion:reduce){.b,.go,.sh{animation:none}.sh{opacity:0}}')
    ax = w - 16
    arrow = "".join(f'<rect x="{ax+dx}" y="{CTA_H/2-1+dy:.0f}" width="2" height="2" fill="{ic}"/>' for dx, dy in ((0, -4), (2, -2), (4, 0), (2, 2), (0, 4)))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{CTA_H}" viewBox="0 0 {w} {CTA_H}" role="img" aria-label="{E(label)}">\n<style>{css}</style>\n'
            f'<g class="b">{box}<g transform="translate(12 11)">{cta_icon(key, ic)}</g>'
            f'<text x="36" y="{CTA_H/2+4.5:.1f}" textLength="{tl:.1f}" lengthAdjust="spacingAndGlyphs">{E(label)}</text>'
            f'<g class="go">{arrow}</g><rect class="sh" x="8" y="{CTA_H-5}" width="10" height="2"/></g>\n</svg>'), w

os.makedirs(f"{OUT}/page", exist_ok=True)
cta_meta = []
for i, (key, label, href, primary) in enumerate(CTAS):
    for th, t in THEMES.items():
        svg, w = cta_svg(key, label, t, primary, i)
        open(f"{OUT}/page/cta_{key}_{th}.svg", "w").write(svg)
    cta_meta.append((key, label, href, w, CTA_H))
meta = []
for th, t in THEMES.items():
    off = 0
    secs = content(t, th); FOLD[0] = int(secs[0].y + 8)
    for sec in secs:
        svg, H = render(sec, t, off)
        open(f"{OUT}/page/{sec.name}_{th}.svg", "w").write(svg)
        if th == "light": meta.append((sec.name, sec.alt, sec.href, H))
        off += H
print("total px", off, "fold", FOLD[0], "seconds", round(T(off), 1))
import json; json.dump(meta, open("meta.json", "w")); json.dump(cta_meta, open("cta.json", "w"))
open("full.md", "w").write("\n".join(l for sec in secs for l in sec.md))
