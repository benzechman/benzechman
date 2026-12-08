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
    N = {0:(62,188),1:(230,188),2:(398,188),3:(62,78),4:(230,78),5:(398,78)}   # test truss of the report, Fig. 8
    M = [(0,2),(3,5),(0,3),(1,4),(2,5),(0,4),(3,1),(1,5),(4,2)]   # 2 full chords, 3 verticals, 4 diagonals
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
# Every source image resolves from one root: PROFILE_SOURCES, or the profile-tools workspace on this PC.
# sources/manifest.md there records where each file came from.
SOURCES = os.environ.get("PROFILE_SOURCES", "C:/Users/zechbd23/gh-profile/profile-tools/sources")
def S(rel): return os.path.join(SOURCES, *rel.split("/"))
def have(rel): return os.path.isfile(S(rel))
def open_src(rel, crop=None, ref_w=None):
    """Open a source image. ref_w is the width the crop was written for: a smaller copy of the same
    photo gets the crop scaled to its own size, so the same part of the scene is used."""
    im = Image.open(S(rel))
    if crop and ref_w and im.width != ref_w:
        f = im.width / ref_w; crop = tuple(int(round(c * f)) for c in crop)
    return im.crop(crop) if crop else im
def frozen(name, th, n=None):
    """Fallback for a source that is not on this PC: the picture page.py made from it before, read back
    from the committed SVG (sources/frozen, written by profile-tools/freeze.py). One image, or n frames."""
    if n is None: return Image.open(S(f"frozen/{name}_{th}.png")).convert("RGBA")
    return [Image.open(S(f"frozen/{name}_{th}_{i}.png")).convert("RGBA") for i in range(n)]
IMGS = {
 "logo": ("arco/arco-murray.jpg", "white", "ink", False),
 "seal": ("wfu/wfu_seal_gold.png", "alpha", "ink", False),
 "render": ("arco/alliance_plainfield_render.jpg", "all", "photo", False),
 "mcc": ("mccarthy/mccarthy_logo_local_2550.jpg", "white", "ink", False),
 "swale": ("mcpherson/02_Bioswale_Detail.png", "white", "photo", False),
}
RAMP = " .,:;i1tfLCG08@"
class Art: pass
def make_art(key, cols, cw, ch, th, crop=None):
    path, maskmode, dens, mono = IMGS[key]
    im = open_src(path).convert("RGBA")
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
def limm(arts, y, n_default):
    """(x, nchars) for a text line with baseline y between several pictures: [(Art, side), ...]."""
    lo, hi = y - 22, y + 10; xl, xr = X0, W - X0
    for A, side in arts:
        xs = [e for r, e in enumerate(A.ext) if e and A.top + r*A.ch < hi and A.top + (r+1)*A.ch > lo]
        if not xs: continue
        if side == "L": xl = max(xl, max(e[1] for e in xs) + 22)
        else: xr = min(xr, min(e[0] for e in xs) - 20)
    return xl, max(18, min(n_default, int((xr - xl) / CW)))
def flow(sec, A, side, items, n_full=FULL, multi=None):
    for kind, text in items:
        if kind == "gap": sec.y += text; continue
        words = text.split(); first = True
        ind = {"p": 0, "b": 2, "sub": 3, "mu": 0}[kind]
        while words:
            x, n = limm(multi, sec.y, n_full) if multi else lim(A, side, sec.y, X0, n_full)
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
    if not multi: sec.y = max(sec.y, A.bottom + 26)

import io, base64
from PIL import ImageEnhance, ImageDraw
def png_uri(im):
    b = io.BytesIO(); im.save(b, "PNG", optimize=True); return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()
def make_pix(key, wpx, scale, th, crop=None, colors=12, thr=0.35, dither=True, sat=1.25, con=1.15, dark_mode="keep", gamma=1.0):
    path, maskmode, dens, mono = IMGS[key]
    if not have(path):   # source not on this PC: reuse the picture made from it before
        img = frozen("pix_" + key, th); mask = np.asarray(img)[..., 3] > 0
        A = Art(); A.img = img; A.scale = scale; A.cw = A.ch = scale
        A.w, A.h = img.width * scale, img.height * scale; A.mask = mask; A.rows_n = img.height
        return A
    im = open_src(path).convert("RGBA")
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
    al = np.asarray(open_src(IMGS[key][0]).convert("RGBA"))[..., 3]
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
# ---------------- visual treatments beyond the grow-in pixel art
# Every treatment is plain SVG plus CSS with embedded PNG data URIs. The finished picture is the
# default state: transient frames default to opacity 0 and every entrance uses a backwards fill,
# so with animations unsupported, stripped or reduced the final image is simply shown.
from PIL import ImageOps, ImageFilter
def hexrgb(c): return tuple(int(c[i:i+2], 16) for i in (1, 3, 5))
def tone(path, wpx, crop=None, con=1.0, gamma=1.0, sharp=120, cut=1, eq=0.0):
    """Greyscale tone map of a photo at the dither grid, 0 (black) to 1 (white)."""
    im = open_src(path).convert("L")
    if crop: im = im.crop(crop)
    hpx = max(1, int(round(wpx * im.height / im.width)))
    im = ImageOps.autocontrast(im, cutoff=cut).resize((wpx, hpx), Image.LANCZOS)
    if eq: im = Image.blend(im, ImageOps.equalize(im), eq)
    if sharp: im = im.filter(ImageFilter.UnsharpMask(radius=1, percent=sharp, threshold=0))
    a = (np.asarray(im).astype(float) / 255) ** gamma
    return ((a - 0.5) * con + 0.5).clip(0, 1)
def density(tn, th, polarity="theme", fade=0.0):
    """Share of ink per cell. Light pages draw the shadows; dark pages draw the lit parts
    (polarity 'theme'), unless the subject is a silhouette that should stay solid ('same').
    fade (share of the width) thins the ink toward the frame so the picture has no hard edge."""
    d = 1 - tn if (th == "light" or polarity == "same") else tn
    if fade:
        H, Wd = d.shape; R = max(1.0, fade * Wd)
        yy, xx = np.mgrid[0:H, 0:Wd]
        e = np.minimum(np.minimum(xx + 0.5, Wd - 0.5 - xx), np.minimum(yy + 0.5, H - 0.5 - yy))
        d = d * np.clip(e / R, 0, 1) ** 1.3
    return d
def fs_dither(d, field=None):
    """Floyd-Steinberg, serpentine, one bit. field shifts the threshold (animated grain)."""
    buf = d.astype(float).copy(); H, Wd = buf.shape; out = np.zeros((H, Wd), bool)
    for y in range(H):
        xs = range(Wd) if y % 2 == 0 else range(Wd - 1, -1, -1); st = 1 if y % 2 == 0 else -1
        for x in xs:
            old = buf[y, x]; new = old > 0.5 + (field[y, x] if field is not None else 0)
            out[y, x] = new; err = old - (1.0 if new else 0.0)
            for dx, dy, wt in ((st, 0, 7), (-st, 1, 3), (0, 1, 5), (st, 1, 1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < Wd and 0 <= ny < H: buf[ny, nx] += err * wt / 16
    return out
def _bayer(n):
    m = np.array([[0]])
    while m.shape[0] < n: m = np.block([[4*m, 4*m + 2], [4*m + 3, 4*m + 1]])
    return (m + 0.5) / (n * n)
BAYER = _bayer(8)
def bayer_dither(d):
    H, Wd = d.shape
    return d > np.tile(BAYER, (H // 8 + 1, Wd // 8 + 1))[:H, :Wd]
WAVES = [(12, 17, 1, 8, 0.0), (-14, 9, 1, 7, 1.7), (8, -21, 2, 5, 3.1), (19, 13, -1, 5, 5.0)]   # wavelength x, y, whole cycles per loop, amplitude in 1/255, phase
def ripple(Wd, H, t):
    yy, xx = np.mgrid[0:H, 0:Wd]; v = np.zeros((H, Wd))
    for lx, ly, cyc, amp, ph in WAVES: v += amp * np.sin(2 * math.pi * (xx / lx + yy / ly - cyc * t) + ph)
    return v / 255
def mono_img(mask, color):
    arr = np.zeros(mask.shape + (4,), np.uint8); arr[..., :3] = hexrgb(color); arr[..., 3] = mask * 255
    return Image.fromarray(arr)
def png_small(im):
    """Smallest PNG for a sprite: a palette image when it has few colours."""
    a = np.asarray(im.convert("RGBA")); cols = np.unique(a.reshape(-1, 4), axis=0)
    if len(cols) > 255: return png_uri(im)
    opaque = [tuple(c[:3]) for c in cols if c[3] > 0]
    pal = [(0, 0, 0)] + sorted(set(opaque)); lut = {c: i for i, c in enumerate(pal)}
    idx = np.zeros(a.shape[:2], np.uint8)
    for c in pal[1:]: idx[(a[..., :3] == c).all(-1) & (a[..., 3] > 0)] = lut[c]
    p = Image.frombytes("P", (a.shape[1], a.shape[0]), idx.tobytes()); p.putpalette([v for c in pal for v in c])
    bits = 1 if len(pal) <= 2 else 2 if len(pal) <= 4 else 4 if len(pal) <= 16 else 8
    b = io.BytesIO(); p.save(b, "PNG", optimize=True, bits=bits, transparency=0)
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()
FXN = [0]
def fx_art(wpx, hpx, scale, img=None, mask=None, pad=0):
    """Art record for a treatment. mask drives the text wrap; pad adds a caption band below."""
    FXN[0] += 1
    A = Art(); A.id = f"f{FXN[0]}"; A.img = img; A.scale = A.cw = A.ch = scale
    A.gw, A.gh = wpx, hpx; A.w, A.ih = wpx * scale, hpx * scale; A.h = A.ih + pad
    A.mask = np.ones((hpx, wpx), bool) if mask is None else mask
    A.rows_n = hpx; A.css = ""; A.pad = pad; A.extra = lambda x, top: ""
    return A
def _im(uri, x, top, A, cls, style=""):
    return f'<image class="pxi fx {cls}" style="{style}" x="{x:.1f}" y="{top:.1f}" width="{A.w}" height="{A.ih}" href="{uri}"/>'
def place_fx(sec, A, x, top):
    A.x, A.top = x, top; A.ext = []
    for r in range(A.rows_n):
        idx = np.where(A.mask[r])[0]
        A.ext.append((x + idx[0]*A.scale, x + (idx[-1]+1)*A.scale) if len(idx) else None)
    if getattr(A, "envelope", False):   # feathered pictures: wrap text around the whole box, not the ragged dither
        e = [v for v in A.ext if v]; A.ext = [(min(v[0] for v in e), max(v[1] for v in e))] * len(A.ext)
    if A.pad: A.ext += [(x, x + A.w)] * int(math.ceil(A.pad / A.scale))
    sec.add(top + 4, A.frag(x, top) + A.extra(x, top))
    sec.xcss = getattr(sec, "xcss", "") + A.css
    A.bottom = top + A.h
def fx_seq(A, frames, slot=0.24):
    """Frame sequence entrance: each transient frame holds for one slot, then the final image stays."""
    uris = [png_small(f) for f in frames]; fin = png_small(A.img); A.dur = len(frames) * slot
    def frag(x, top):
        o = [_im(u, x, top, A, "fo", f"animation-delay:@T+{i*slot:.2f}@;animation-duration:{slot}s") for i, u in enumerate(uris)]
        o.append(_im(fin, x, top, A, "fz", f"animation-delay:@T+{len(uris)*slot:.2f}@;animation-duration:.04s"))
        return "".join(o)
    A.frag = frag; return A
def fx_layers(A, layers, step=0.05, fade=0.12):
    """Layer entrance: the picture is split into layers that switch on one after another (dissolve or plot)."""
    uris = [png_small(l) for l in layers]; A.dur = len(layers) * step; A.step = step
    A.frag = lambda x, top: "".join(_im(u, x, top, A, "fz", f"animation-delay:@T+{i*step:.2f}@;animation-duration:{fade}s") for i, u in enumerate(uris))
    return A
def fx_print(A, t, axis="y", dur=1.5, loop_img=None, loop_every=7.0):
    """Raster entrance behind a gold head: rows printed top down (axis y) or columns wiped left to right (axis x).
    loop_img, if given, is a gold copy shown through a narrow band that crosses the finished image again and again."""
    n = A.gh if axis == "y" else A.gw; k = A.id; A.dur = dur
    a0, a1 = ("inset(0 0 100% 0)", "inset(0 0 0 0)") if axis == "y" else ("inset(0 100% 0 0)", "inset(0 0 0 0)")
    mv = f"translateY({A.ih}px)" if axis == "y" else f"translateX({A.w}px)"
    A.css += (f'.{k}{{animation:{k} {dur}s steps({n}) both}}@keyframes {k}{{from{{clip-path:{a0}}}to{{clip-path:{a1}}}}}'
              f'.{k}h{{fill:{t["gold"]};opacity:0;animation:{k}h {dur}s steps({n}) forwards}}@keyframes {k}h{{0%{{opacity:.9;transform:none}}99%{{opacity:.9}}100%{{opacity:0;transform:{mv}}}}}')
    if loop_img is not None:
        A.css += (f'.{k}s{{opacity:0;animation:{k}s {loop_every}s steps(44) infinite}}'
                  f'@keyframes {k}s{{0%{{opacity:1;clip-path:inset(0 100% 0 -10%)}}24%{{opacity:1;clip-path:inset(0 -10% 0 100%)}}24.1%,100%{{opacity:0;clip-path:inset(0 -10% 0 100%)}}}}')
    uri = png_small(A.img); luri = png_small(loop_img) if loop_img is not None else None
    def frag(x, top):
        head = (f'<rect class="fx {k}h" style="animation-delay:@T+0.00@" x="{x:.1f}" y="{top:.1f}" width="{A.w}" height="2"/>' if axis == "y"
                else f'<rect class="fx {k}h" style="animation-delay:@T+0.00@" x="{x:.1f}" y="{top:.1f}" width="2" height="{A.ih}"/>')
        o = _im(uri, x, top, A, k, "animation-delay:@T+0.00@") + head
        if luri: o += _im(luri, x, top, A, k + "s", f"animation-delay:@T+{dur+1.0:.2f}@")
        return o
    A.frag = frag; return A
def fx_grain(A, frames, loop=2.8):
    """Animated grain: one-bit frames cut hard one after another on a loop. Frame 0 is the resting picture."""
    k = A.id; n = len(frames); uris = [png_small(f) for f in frames]; A.dur = 0.9
    A.css += (f'.{k}{{opacity:0;animation:{k} {loop}s steps(1,end) infinite}}.{k}a{{opacity:1}}@keyframes {k}{{0%{{opacity:1}}{100/n:.3f}%,100%{{opacity:0}}}}'
              f'.{k}g{{animation:in .9s ease-out both}}')
    def frag(x, top):
        return (f'<g class="fx {k}g" style="animation-delay:@T+0.00@">'
                + "".join(_im(u, x, top, A, k + (f" {k}a" if i == 0 else ""), f"animation-delay:{-loop*((n-i)%n)/n:.3f}s") for i, u in enumerate(uris)) + '</g>')
    A.frag = frag; return A

def coarse_frames(tn, th, color, levels, dither_fn, polarity="theme", fade=0.0):
    """The same photo dithered on coarser grids, each scaled back up to the final grid."""
    H, Wd = tn.shape; out = []
    for f in levels:
        h2, w2 = max(1, H // f), max(1, Wd // f)
        small = np.asarray(Image.fromarray((tn * 255).astype(np.uint8)).resize((w2, h2), Image.BOX)).astype(float) / 255
        m = dither_fn(density(small, th, polarity, fade))
        out.append(mono_img(np.asarray(Image.fromarray(m).resize((Wd, H), Image.NEAREST)), color))
    return out
def coarse_color(img, levels):
    out = []
    for f in levels:
        w2, h2 = max(1, img.width // f), max(1, img.height // f)
        a = np.asarray(img.resize((w2, h2), Image.BOX)).copy(); a[..., 3] = (a[..., 3] > 110) * 255
        out.append(Image.fromarray(a).resize(img.size, Image.NEAREST))
    return out
def sort_frames(mask, color, windows):
    """Pixel sort: within each window of a column the ink falls to the bottom. Large windows first."""
    H, Wd = mask.shape; out = []
    for wn in windows:
        m = np.zeros_like(mask)
        for y0 in range(0, H, wn):
            seg = mask[y0:y0 + wn]; cnt = seg.sum(0); hh = seg.shape[0]
            m[y0:y0 + hh] = (np.arange(hh)[:, None] >= hh - cnt[None, :])
        out.append(mono_img(m, color))
    return out
def split_random(img, k, seed=3):
    """Dissolve: every pixel is dealt to one of k layers at random."""
    a = np.asarray(img); rs = np.random.RandomState(seed); lay = rs.randint(0, k, a.shape[:2]); out = []
    for i in range(k):
        b = a.copy(); b[..., 3] = np.where(lay == i, a[..., 3], 0); out.append(Image.fromarray(b))
    return out
class Plot:
    """Pixels recorded in the order they are drawn, so the drawing can be replayed dot by dot."""
    def __init__(s, w, h): s.w, s.h, s.px = w, h, []
    def p(s, x, y, c):
        if 0 <= x < s.w and 0 <= y < s.h: s.px.append((int(x), int(y), c))
    def line(s, x0, y0, x1, y1, c, th=1):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) or 1
        for i in range(n + 1):
            x = round(x0 + (x1 - x0) * i / n); y = round(y0 + (y1 - y0) * i / n)
            for a in range(th):
                for b in range(th): s.p(x + a, y + b, c)
    def rect(s, x0, y0, x1, y1, c):
        for y in range(y1, y0 - 1, -1):
            for x in range(x0, x1 + 1): s.p(x, y, c)
    def image(s, upto=None):
        im = Image.new("RGBA", (s.w, s.h), (0, 0, 0, 0))
        for x, y, c in (s.px if upto is None else s.px[:upto]): im.putpixel((x, y), hexrgb(c) + (255,))
        return im
    def layers(s, k):
        n = len(s.px); out = []
        for i in range(k):
            im = Image.new("RGBA", (s.w, s.h), (0, 0, 0, 0))
            for x, y, c in s.px[n*i//k: n*(i+1)//k]: im.putpixel((x, y), hexrgb(c) + (255,))
            out.append(im)
        return out
    def mask(s): return np.asarray(s.image())[..., 3] > 0
def caption(A, labels, cls="sm"):
    """Small captions under a drawing: (centre x in cells, text, delay in seconds)."""
    A.extra = lambda x, top: "".join(f'<text class="l {cls}" style="animation-delay:@T+{d:.2f}@" x="{x + cx*A.scale:.1f}" y="{top + A.ih + 15:.1f}" text-anchor="middle">{E(txt)}</text>' for cx, txt, d in labels)

def fx_pix(P):
    """Wrap a make_pix result so a treatment can be applied to it."""
    A = fx_art(P.img.width, P.img.height, P.scale, P.img, P.mask); return A
# ---------------- TLP Gateway 65: drawn, not photographed. A logistics warehouse in isometric pixel art
# (dock doors, trailers at the docks, a tractor) with a punch-list clipboard whose boxes get checked.
TLP = {
 "light": dict(ol="#3b4048", roof="#eef0f2", roofl="#d5d9de", wallA="#e4ddcf", wallB="#c3baa8", band="#2f6db5", bandB="#24548c",
               win="#5f8fc4", glass="#8cc4ee", glassd="#5b9bd5", door="#6b7480", doorl="#8a939e", pit="#2b2f36",
               lamp="#f2c94c", asph="#8d949c", stripe="#f6d365", grass="#8bc34a", tree="#4f9a3a", treed="#3a7a2b", trunk="#7a5230",
               tr1="#f7f8fa", tr2="#dfe3e8", tr3="#c4cad1", wheel="#2b2f36", cab="#d93025", cabd="#a52714", glassc="#bfe0f7",
               unit="#aab1b9", unitd="#8a929b", board="#b07a3c", boardd="#8a5c28", paper="#ffffff", line="#b8bfc7",
               clip="#9aa1a9", clipd="#6e767f", chk="#1e8e3e", box="#5f6b77"),
}
TLP["dark"] = dict(TLP["light"], ol="#0b0f14")
class Iso:
    """Isometric pixel canvas: x runs right and down, y runs left and down, z is up (two pixels per unit)."""
    def __init__(s, w, h, ox, oy):
        s.im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im); s.ox, s.oy = ox, oy
    def P(s, x, y, z=0): return (s.ox + 2 * x - 2 * y, s.oy + x + y - 2 * z)
    def poly(s, pts, fill, ol=None):
        s.d.polygon([s.P(*p) for p in pts], fill=hexrgb(fill) + (255,), outline=(hexrgb(ol) + (255,)) if ol else None)
    def line(s, a, b, c): s.d.line([s.P(*a), s.P(*b)], fill=hexrgb(c) + (255,))
    def box(s, x0, y0, z0, x1, y1, z1, top, front, side, ol=None):
        s.poly([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], top, ol)
        s.poly([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], front, ol)
        s.poly([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], side, ol)
    def flat(s, x, y, w, h, fill, ol=None):
        s.d.rectangle([x, y, x + w - 1, y + h - 1], fill=hexrgb(fill) + (255,), outline=(hexrgb(ol) + (255,)) if ol else None)
    def px(s, x, y, c): s.d.point((x, y), fill=hexrgb(c) + (255,))
def tlp_stages(th):
    """The drawing in build order: ground, building, dock doors, trailers, trees, clipboard, then one check mark at a time."""
    C = TLP[th]; L, D, HZ = 46, 20, 11
    cv = Iso(184, 120, 80, 25); stages = []
    snap = lambda: stages.append(cv.im.copy())
    cv.poly([(-2, -2, 0), (L + 3, -2, 0), (L + 3, D + 18, 0), (-2, D + 18, 0)], C["grass"])
    cv.poly([(-1, D, 0), (L + 1, D, 0), (L + 1, D + 17, 0), (-1, D + 17, 0)], C["asph"])
    for i in range(9): cv.line((1 + i * 5.5, D + 7, 0), (1 + i * 5.5, D + 16, 0), C["stripe"])      # trailer stalls
    snap()
    cv.box(0, 0, 0, L, D, HZ, C["roof"], C["wallA"], C["wallB"], C["ol"])
    for k in range(1, 5): cv.line((L * k / 5, 0.6, HZ), (L * k / 5, D - 0.6, HZ), C["roofl"])       # roof seams
    cv.poly([(0, D, HZ - 1.6), (L, D, HZ - 1.6), (L, D, HZ - 1.0), (0, D, HZ - 1.0)], C["band"])
    cv.poly([(L, 0, HZ - 1.6), (L, D, HZ - 1.6), (L, D, HZ - 1.0), (L, 0, HZ - 1.0)], C["bandB"])
    for i in range(9): cv.line((5 * i + 5, D, 0.2), (5 * i + 5, D, HZ - 1.8), C["wallB"])           # tilt-up panel joints
    for i in range(8):                                                                               # clerestory windows
        x = 1.7 + i * 5.5; cv.poly([(x, D, HZ - 3.2), (x + 2.6, D, HZ - 3.2), (x + 2.6, D, HZ - 2.4), (x, D, HZ - 2.4)], C["win"])
    cv.poly([(L, D - 9, 0), (L, D - 1, 0), (L, D - 1, HZ - 2.2), (L, D - 9, HZ - 2.2)], C["glassd"])  # office storefront
    for yy in range(0, 8, 2):
        cv.poly([(L, D - 8.6 + yy, 0.4), (L, D - 7.6 + yy, 0.4), (L, D - 7.6 + yy, HZ - 2.6), (L, D - 8.6 + yy, HZ - 2.6)], C["glass"])
    for ux, uy in ((9, 5), (22, 11), (34, 6)): cv.box(ux, uy, HZ, ux + 3, uy + 2, HZ + 1, C["unit"], C["unit"], C["unitd"])
    snap()
    doors = [1.5 + i * 5.5 for i in range(8)]
    for x in doors:                                                                                  # dock doors, pits, lights
        cv.poly([(x, D, 0), (x + 3, D, 0), (x + 3, D, 1.0), (x, D, 1.0)], C["pit"])
        cv.poly([(x, D, 1.0), (x + 3, D, 1.0), (x + 3, D, 4.4), (x, D, 4.4)], C["door"])
        for z in (1.8, 2.6, 3.4): cv.line((x + 0.3, D, z), (x + 2.7, D, z), C["doorl"])
        cv.px(*cv.P(x + 3.6, D, 4.6), C["lamp"])
    snap()
    for i, x in enumerate([doors[1], doors[2], doors[4], doors[5], doors[7]]):                     # trailers at the docks
        y0, y1 = D + 0.3, D + 12.5
        cv.box(x - 0.2, y0, 1.0, x + 3.2, y1, 5.6, C["tr1"], C["tr2"], C["tr3"], C["ol"])
        for wy in (y0 + 1.5, y0 + 3.2, y1 - 1.5):
            p = cv.P(x + 3.2, wy, 0.6); cv.flat(p[0] - 1, p[1] - 1, 2, 2, C["wheel"])
        if i == 2:                                                                                   # one still on its tractor
            cv.box(x - 0.1, y1 + 0.2, 0.6, x + 3.1, y1 + 4.4, 4.6, C["cab"], C["cab"], C["cabd"], C["ol"])
            cv.poly([(x + 0.3, y1 + 4.4, 2.8), (x + 2.7, y1 + 4.4, 2.8), (x + 2.7, y1 + 4.4, 4.2), (x + 0.3, y1 + 4.4, 4.2)], C["glassc"])
            for wy in (y1 + 1.0, y1 + 3.6):
                p = cv.P(x + 3.1, wy, 0.4); cv.flat(p[0] - 1, p[1] - 1, 2, 2, C["wheel"])
    snap()
    for tx, ty in ((L + 2, 0), (L + 2, 5), (-1, D + 16)):
        p = cv.P(tx, ty, 0); cv.flat(p[0], p[1] - 3, 1, 3, C["trunk"])
        cv.d.ellipse([p[0] - 4, p[1] - 10, p[0] + 4, p[1] - 3], fill=hexrgb(C["tree"]) + (255,))
        cv.d.ellipse([p[0] - 2, p[1] - 8, p[0] + 3, p[1] - 4], fill=hexrgb(C["treed"]) + (255,))
    snap()
    bx, by = 150, 72                                                                                 # the punch list
    cv.flat(bx, by, 30, 40, C["board"], C["boardd"]); cv.flat(bx + 3, by + 5, 24, 32, C["paper"], C["line"])
    cv.flat(bx + 9, by - 2, 12, 6, C["clip"], C["clipd"])
    rows = [by + 10 + 7 * k for k in range(4)]
    for ry in rows: cv.flat(bx + 6, ry, 5, 5, C["paper"], C["box"]); cv.flat(bx + 13, ry + 2, 11, 1, C["line"])
    snap()
    for ry in rows:
        for dx, dy in ((0, 2), (1, 3), (2, 4), (3, 3), (4, 2), (5, 1), (6, 0), (1, 2), (2, 3), (3, 2), (4, 1), (5, 0)):
            cv.px(bx + 6 + dx, ry - 1 + dy, C["chk"])
        snap()
    if th == "dark":    # a little less glare on the dark page
        for i, im in enumerate(stages):
            a = np.asarray(im).astype(float); a[..., :3] *= 0.9; stages[i] = Image.fromarray(a.astype(np.uint8))
    return stages
def diff_layers(stages):
    """Layer i holds only the pixels stage i changed, so stacking the layers in order rebuilds the last stage."""
    out, prev = [], np.zeros_like(np.asarray(stages[0]))
    for im in stages:
        a = np.asarray(im); ch = (a != prev).any(-1); b = a.copy(); b[..., 3] = np.where(ch, a[..., 3], 0)
        out.append(Image.fromarray(b)); prev = a
    return out
def art_tlp(t, th, scale=2):
    st = tlp_stages(th); img = st[-1]; mask = np.asarray(img)[..., 3] > 0
    A = fx_art(img.width, img.height, scale, img, mask); A.envelope = True
    return fx_layers(A, diff_layers(st), step=0.14, fade=0.14)
def art_bollards(t, th):
    # drawn, not photographed: three steel pipe bollards, one per procurement method named on the CV
    P = Plot(110, 50); G, K, M = t["gold"], t["ink"], t["mut"]; gy = 34
    for x in range(1, 109): P.p(x, gy, K)
    for cx in (18, 55, 92):
        for y in range(gy + 1, gy + 13):                       # footing below the slab, dotted
            for x in range(cx - 9, cx + 9):
                edge = x in (cx - 9, cx + 8) or y == gy + 12
                if edge or ((x + y) % 4 == 0 and y % 2 == 0): P.p(x, y, M)
        for y in range(gy + 9, 5, -1):                         # the pipe, bottom to top, with a dome cap
            half = 4 if y > 8 else 3 if y > 6 else 2
            for x in range(cx - half, cx + half):
                if y < gy and x == cx - 2 and y > 9: continue  # highlight stripe
                P.p(x, y, G if y < gy else M if (x + y) % 2 else G)
    A = fx_art(110, 50, 3, P.image(), P.mask(), pad=22)
    fx_layers(A, P.layers(48), step=0.04, fade=0.05)
    caption(A, [(18, "in-house", 0.75), (55, "distributor", 1.35), (92, "turnkey", 1.95)])
    return A
def art_aci(t, th):
    # drawn, not photographed: the three checks the tool returns, as bars in concrete
    P = Plot(110, 64); G, K, M = t["gold"], t["ink"], t["mut"]
    rows = []
    for r in range(3):
        y0 = r * 22; a, b = y0 + 6, y0 + 19
        for y in range(a, b + 1):
            for x in range(30, 109):
                if y in (a, b) or x in (30, 108): P.p(x, y, M)
                elif BAYER[y % 8, x % 8] < 0.11: P.p(x, y, M)
        yb = y0 + 11
        if r == 0:
            P.rect(16, yb, 78, yb + 1, G); dim = (31, 78, yb + 5)
        elif r == 1:
            P.rect(16, yb - 1, 70, yb, G); P.rect(46, yb + 2, 107, yb + 3, G); dim = (46, 70, yb + 6)
        else:
            P.rect(16, yb, 84, yb + 1, G); P.rect(83, yb, 84, yb + 6, G); dim = (31, 84, yb - 3)
        x0, x1, yd = dim
        for x in range(x0, x1 + 1): P.p(x, yd, K)
        for dy in (-1, 0, 1): P.p(x0, yd + dy, K); P.p(x1, yd + dy, K)
        rows.append(y0)
    A = fx_art(110, 64, 3, P.image(), P.mask())
    fx_print(A, t, "y", dur=1.6)
    labs = ["development length", "lap splice", "hook embedment"]
    A.extra = lambda x, top: "".join(f'<text class="l sm" style="animation-delay:@T+{1.6*y0/64:.2f}@" x="{x + 31*3:.1f}" y="{top + y0*3 + 13:.1f}">{E(l)}</text>' for y0, l in zip(rows, labs))
    return A
def art_truss(t, th):
    # redrawn from his RISA-3D truss model (EGR 332 HW 1): same panels, diagonals, supports and loaded joints
    P = Plot(110, 46); G, K = t["gold"], t["ink"]; yb, yt = 31, 9
    X = [6 + i * 16 for i in range(7)]
    P.line(X[0], yb, X[6], yb, K)
    for i in range(7):
        P.line(X[i], yb, X[i], yt, K)
        if i < 6: P.line(*((X[i], yt, X[i+1], yb) if i % 2 == 0 else (X[i], yb, X[i+1], yt)), K)
    P.line(X[0], yt, X[6], yt, K)
    for i in range(7):
        for y in (yb, yt): P.rect(X[i] - 1, y - 1, X[i] + 1, y + 1, K)
    for x in (X[0], X[6]):                                     # supports
        for j in range(1, 5): P.line(x - j, yb + 1 + j, x + j, yb + 1 + j, t["mut"])
        P.line(x - 6, yb + 7, x + 6, yb + 7, t["mut"])
    for i in (1, 3, 5):                                        # loaded joints
        P.line(X[i] + 3, yt + 4, X[i] + 3, yb - 4, G, 2)
        for j in range(4): P.line(X[i] + 4 - j, yb - 3 - j, X[i] + 4 + j, yb - 3 - j, G)
    A = fx_art(110, 46, 3, P.image(), P.mask())
    return fx_layers(A, P.layers(46), step=0.045, fade=0.05)

# ---------------- blending: no hard rectangle, dithered fall-off to transparent, softer contrast
from scipy import ndimage as NDI
def bayer_at(H, Wd): return np.tile(BAYER, (H // 8 + 1, Wd // 8 + 1))[:H, :Wd]
def edge_ramp(mask, R):
    """0 at the outline of the mask (the frame counts as outline), rising to 1 at R cells inside."""
    d = NDI.distance_transform_edt(np.pad(mask, 1))[1:-1, 1:-1]
    return np.clip((d - 0.5) / R, 0, 1)
def feather(mask, R, extra=None):
    """Keep a cell where the ramp beats the Bayer threshold: an ordered-dither fade at every edge."""
    p = edge_ramp(mask, R)
    if extra is not None: p = p * extra
    return mask & (p > bayer_at(*mask.shape) * 0.985)
def soften(rgb, t, k=0.14, con=0.88):
    """Pull colours toward the page: lower contrast, then mix a little of the page colour in."""
    m = rgb.mean(axis=(0, 1), keepdims=True)
    rgb = m + (rgb - m) * con
    return (rgb * (1 - k) + np.array(hexrgb(t["bg"]), float) * k).clip(0, 255)
def down(rgb, fg, wpx, hpx=None):
    """Coverage-weighted average colour of the foreground per cell, and the coverage."""
    H, Wd = fg.shape; hpx = hpx or max(1, int(round(wpx * H / Wd)))
    cov = np.asarray(Image.fromarray((fg * 255).astype(np.uint8)).resize((wpx, hpx), Image.BOX)).astype(float) / 255
    pre = np.asarray(Image.fromarray((rgb * fg[..., None]).astype(np.uint8)).resize((wpx, hpx), Image.BOX)).astype(float)
    return (pre / np.maximum(cov, 1e-3)[..., None]).clip(0, 255), cov
def quant(rgb, mask, colors):
    q = np.asarray(Image.fromarray(rgb.astype(np.uint8)).quantize(colors=colors, method=Image.MEDIANCUT, dither=Image.NONE).convert("RGB"))
    arr = np.zeros(mask.shape + (4,), np.uint8); arr[..., :3] = q; arr[..., 3] = mask * 255
    return Image.fromarray(arr)
def bbox_crop(rgb, fg):
    ys, xs = np.where(fg); return rgb[ys.min():ys.max()+1, xs.min():xs.max()+1], fg[ys.min():ys.max()+1, xs.min():xs.max()+1]
def pix_art(img, mask, scale):
    A = Art(); A.img = img; A.scale = A.cw = A.ch = scale; A.mask = mask
    A.w, A.h = img.width * scale, img.height * scale; A.rows_n = img.height
    return A
def art_tower(t, th, wpx=92, scale=2):
    # true-colour point cloud from his research website: white keyed out, steel greys, shading and the "64" kept
    a = np.asarray(open_src("research/tower_true_colour.webp").convert("RGBA")).astype(float)
    rgb, al = a[..., :3], a[..., 3] / 255
    fg = (al > 0.25) & (np.linalg.norm(255 - rgb, axis=-1) > 10)
    rgb, fg = bbox_crop(rgb, fg)
    small, cov = down(rgb, fg, wpx)
    lum = small.mean(-1, keepdims=True)
    if th == "light":     # pale steel would vanish on white: stretch the greys down, keep their order
        small = 20 + 190 * (small / 255) ** 1.6
    else:                 # dark shading would vanish on near-black: lift the floor
        small = 62 + small * 0.76
    small = soften(small, t, k=0.06, con=1.0)
    H = cov.shape[0]; foot = np.clip((H - 1 - np.arange(H)) / (H * 0.07), 0, 1)[:, None]   # the ground pad fades out
    mask = (cov * 1.9 * foot) > (bayer_at(*cov.shape) * 0.9 + 0.08)
    return pix_art(quant(small, mask, 14), mask, scale)
def art_highway(t, th, wpx=112, scale=3):
    # the overpass scan from his research website: black scan holes become transparent, edges dither away
    a = np.asarray(open_src("research/highway_overpass_scan.webp", (0, 90, 2000, 960)).convert("RGB")).astype(float)
    fg = a.max(-1) > 34
    small, cov = down(a, fg, wpx)
    mask = NDI.binary_opening(cov > 0.5, np.ones((2, 2)))
    body = NDI.binary_fill_holes(NDI.binary_closing(mask, iterations=3))   # the scan's outline, small holes ignored
    body = NDI.binary_opening(body, iterations=2)
    H, Wd = mask.shape; yy, xx = np.mgrid[0:H, 0:Wd]
    r = np.hypot((xx - Wd / 2 + 0.5) / (Wd / 2), (yy - H / 2 + 0.5) / (H / 2))
    p = edge_ramp(body, 7) * np.clip((1.12 - r) / 0.42, 0, 1)                # soft oval, dithered to nothing
    p = p * np.clip(edge_ramp(mask, 1.5) + 0.45, 0, 1)                       # scan holes get a short fringe
    mask = mask & body & (p > bayer_at(*mask.shape) * 0.985)
    small = soften(small, t, k=0.10 if th == "light" else 0.16, con=0.9)
    img = quant(small, mask, 40)
    A = fx_art(img.width, img.height, scale, img, mask); A.envelope = True
    return fx_layers(A, split_random(img, 14, seed=11), step=0.07, fade=0.18)
def art_render(t, th, wpx=150, scale=3):
    # the Alliance Plainfield rendering with the sky keyed out and every outer edge dithered away
    if not have(IMGS["render"][0]):
        img = frozen("render", th); mask = np.asarray(img)[..., 3] > 0
        A = fx_art(img.width, img.height, scale, img, mask); A.envelope = True
        return fx_seq(A, frozen("render_coarse", th, 4), slot=0.22)
    a = np.asarray(open_src(IMGS["render"][0]).convert("RGB")).astype(float)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    sky = (b > r + 18) & (b > 150)
    lab, n = NDI.label(sky); top = set(np.unique(lab[:3])) - {0}
    sky = np.isin(lab, list(top))
    fg = ~NDI.binary_dilation(sky, iterations=2)
    small, cov = down(a, fg, wpx)
    m = cov > 0.55
    lab, n = NDI.label(m); sz = NDI.sum(m, lab, range(1, n + 1))
    m = np.isin(lab, [i + 1 for i, v in enumerate(sz) if v > 60])            # drop stray cloud specks
    H, Wd = m.shape; yy, xx = np.mgrid[0:H, 0:Wd]
    ramp = np.clip((H - 1 - yy) / (0.2 * H), 0, 1) * np.clip(np.minimum(xx, Wd - 1 - xx) / (0.14 * Wd), 0, 1)
    mask = feather(m, 4, ramp)
    small = soften(small * (1.0 if th == "light" else 0.9), t, k=0.12, con=0.9)
    img = quant(small, mask, 24)
    A = fx_art(img.width, img.height, scale, img, mask); A.envelope = True
    return fx_seq(A, coarse_color(img, (16, 8, 4, 2)), slot=0.22)
def art_logo(t, th, wpx=124, scale=2, crop=(0, 0, 325, 186)):
    # the ARCO/Murray mark: anti-aliased edges become an ordered dither, colours pulled toward the page
    if not have(IMGS["logo"][0]):
        img = frozen("logo", th); return pix_art(img, np.asarray(img)[..., 3] > 0, scale)
    a = np.asarray(open_src(IMGS["logo"][0], crop).convert("RGB")).astype(float)
    fg = np.linalg.norm(255 - a, axis=-1) > 30
    a, fg = bbox_crop(a, fg)
    small, cov = down(a, fg, wpx)
    if th == "dark": small = small + (255 - small) * 0.5
    small = soften(small, t, k=0.12, con=0.95)
    mask = cov > (bayer_at(*cov.shape) * 0.7 + 0.15)
    return pix_art(quant(small, mask, 6), mask, scale)
def fade_mask(m, R):
    """One-bit picture whose outer frame dithers away."""
    return m & (edge_ramp(np.ones_like(m), R) > bayer_at(*m.shape) * 0.985)
# ---------------- his site photos: a limited palette with an ordered dither, so the scene stays recognisable
def photo_cells(path, wpx, crop, t, th, sat=1.1, con=1.05, k=0.10, lift=0.0, gamma=1.0, ref_w=None):
    """A photo averaged onto the cell grid, colours pulled toward the page (k), lifted on dark pages."""
    im = open_src(path, crop, ref_w).convert("RGB")
    hpx = max(1, int(round(wpx * im.height / im.width)))
    im = ImageOps.autocontrast(im, cutoff=0.5).resize((wpx, hpx), Image.LANCZOS)
    im = ImageEnhance.Color(im).enhance(sat); im = ImageEnhance.Contrast(im).enhance(con)
    rgb = np.asarray(im).astype(float)
    rgb = 255 * (rgb / 255) ** gamma
    if th == "dark" and lift: rgb = rgb * (1 - lift) + 255 * lift * (rgb / 255) ** 0.5
    return soften(rgb, t, k=k, con=1.0)
def palette_of(rgb, n):
    q = Image.fromarray(rgb.clip(0, 255).astype(np.uint8)).quantize(colors=n, method=Image.MEDIANCUT, dither=Image.NONE)
    return np.array(q.getpalette()[:3 * n], float).reshape(-1, 3)
def odither(rgb, pal, spread=28.0):
    """Ordered (Bayer) dither in colour: a small threshold offset per cell, then the nearest palette colour."""
    H, Wd = rgb.shape[:2]
    v = rgb + (bayer_at(H, Wd)[..., None] - 0.5) * spread
    d = ((v[:, :, None, :] - pal[None, None]) ** 2).sum(-1)
    return pal[d.argmin(-1)]
def rgba(rgb, mask):
    arr = np.zeros(mask.shape + (4,), np.uint8); arr[..., :3] = rgb.clip(0, 255).astype(np.uint8); arr[..., 3] = mask * 255
    return Image.fromarray(arr)
def soft_frame(H, Wd, R):
    """Feather every outer edge with an ordered-dither fall-off R cells deep; the corners round off."""
    yy, xx = np.mgrid[0:H, 0:Wd]
    e = np.clip(np.minimum(np.minimum(xx, Wd - 1 - xx), np.minimum(yy, H - 1 - yy)) / R, 0, 1)
    r = np.hypot((xx - (Wd - 1) / 2) / (Wd / 2), (yy - (H - 1) / 2) / (H / 2))
    return e * np.clip((1.22 - r) / 0.35, 0, 1) > bayer_at(H, Wd) * 0.985

def art_reservoir(t, th):
    # his own site-visit photo of the Blenheim-Gilboa reservoir (hand at the left edge cropped out):
    # a 24-colour palette with an ordered dither, resolving coarse to fine
    path = "nypa/blenheim_gilboa_reservoir_2025-06-25.jpeg"
    crop = (170, 140, 1024, 640)
    rgb = photo_cells(path, 160, crop, t, th, sat=1.1, con=1.0, k=0.06 if th == "light" else 0.12, gamma=0.95 if th == "light" else 0.85)
    H, Wd = rgb.shape[:2]; mask = soft_frame(H, Wd, 12)
    pal = palette_of(rgb, 24)
    fin = rgba(odither(rgb, pal, 22), mask)
    frames = []
    for f in (8, 4, 2):
        h2, w2 = max(1, H // f), max(1, Wd // f)
        sm = np.asarray(Image.fromarray(rgb.astype(np.uint8)).resize((w2, h2), Image.BOX)).astype(float)
        im = Image.fromarray(odither(sm, pal, 22).astype(np.uint8)).resize((Wd, H), Image.NEAREST)
        frames.append(rgba(np.asarray(im).astype(float), mask))
    A = fx_art(Wd, H, 2, fin, mask); A.envelope = True
    return fx_seq(A, frames, slot=0.3)

def art_dam(t, th):
    # his own site-visit photo at Massena, cropped to the curved spillway dam: a 10-colour ordered dither,
    # wiped in left to right, then crossed by a gold scan band
    path = "nypa/massena_long_sault_dam_2025-06-27.jpeg"
    crop = (760, 840, 2400, 1800)   # written for the 2400 x 1800 copy; open_src scales it to the 1024 px copy on this PC
    rgb = photo_cells(path, 160, crop, t, th, sat=1.2, con=1.1, k=0.08 if th == "light" else 0.16, ref_w=2400)
    H, Wd = rgb.shape[:2]; mask = soft_frame(H, Wd, 12)
    pal = palette_of(rgb, 10)
    q = odither(rgb, pal, 30); fin = rgba(q, mask)
    lum = (q @ [0.299, 0.587, 0.114]) / 255
    ink = (lum < 0.55) if th == "light" else (lum > 0.6)
    A = fx_art(Wd, H, 2, fin, mask); A.envelope = True
    return fx_print(A, t, "x", dur=1.4, loop_img=mono_img(mask & ink, t["gold"]))

def art_deacon(t, th, scale=3):
    # the Demon Deacon statue as a gold silhouette (sky keyed out, trees and plinth dropped);
    # every edge falls off in an ordered dither, and the columns start sorted and fall into place
    src = "wfu/wfu_demon_deacon_statue_desktop_deacon.jpg"
    if not have(src):
        m = np.asarray(frozen("deacon", th))[..., 3] > 0; H, wpx = m.shape
        A = fx_art(wpx, H, scale, mono_img(m, t["gold"]), m)
        return fx_seq(A, sort_frames(m, t["gold"], (H, H // 2 + 1, H // 4 + 1, H // 8 + 1, 6)), slot=0.26)
    a = np.asarray(open_src(src, (540, 40, 1620, 1050)).convert("RGB")).astype(float)
    lum = a.mean(-1) / 255; sky = (a[..., 2] > a[..., 0] + 22) | (lum > 0.5)
    fg = (~sky).astype(float) * np.clip((0.42 - lum) / 0.2, 0, 1)
    wpx = 100; hpx = int(round(wpx * a.shape[0] / a.shape[1]))
    cov = np.asarray(Image.fromarray((fg * 255).astype(np.uint8)).resize((wpx, hpx), Image.BOX)).astype(float) / 255
    H = hpx; yy, xx = np.mgrid[0:H, 0:wpx]
    side = np.clip(np.minimum(xx + 0.5, wpx - 0.5 - xx) / (0.10 * wpx), 0, 1)
    foot = np.clip((0.95 * H - yy) / (0.2 * H), 0, 1)                          # the legs fade out toward the boots
    solid = NDI.binary_opening((cov > 0.7) & (yy < 0.9 * H), iterations=2)   # keep the statue, drop the plinth and tree line
    lab, n = NDI.label(solid)
    body = NDI.binary_dilation(lab == np.bincount(lab[: H // 2].ravel(), minlength=n + 1)[1:].argmax() + 1, iterations=1)
    m = (cov * body * side * foot) > (bayer_at(H, wpx) * 0.85 + 0.08)
    A = fx_art(wpx, H, scale, mono_img(m, t["gold"]), m)
    return fx_seq(A, sort_frames(m, t["gold"], (H, H // 2 + 1, H // 4 + 1, H // 8 + 1, 6)), slot=0.26)

def art_reynolds(t, th, wpx=120, scale=2):
    # his capstone team's Reynolds Railway badge, resolving from coarse blocks to the final pixels
    a = np.asarray(open_src("reynolds/reynolds_railway_logo_transparent_844.png").convert("RGBA")).astype(float)
    fg = a[..., 3] > 100; rgb = a[..., :3]
    rgb, fg = bbox_crop(rgb, fg)
    small, cov = down(rgb, fg, wpx)
    if th == "dark": small = small + (255 - small) * 0.18
    small = soften(small, t, k=0.06, con=1.0)
    mask = cov > 0.5
    img = quant(small, mask, 16)
    A = fx_art(img.width, img.height, scale, img, mask)
    return fx_seq(A, coarse_color(img, (13, 8, 4, 2)), slot=0.24)

def art_nypa(t, th, wpx, scale, mark_only=False):
    # the New York Power Authority logo (Wikimedia Commons, public domain; see sources/manifest.md), as flat pixel art.
    # mark_only keeps just the round mark at the left of the logo.
    a = np.asarray(open_src("nypa/nypa_logo_commons_2000.png").convert("RGB")).astype(float)
    if mark_only: a = a[:, :420]
    fg = np.linalg.norm(255 - a, axis=-1) > 40
    a, fg = bbox_crop(a, fg)
    small, cov = down(a, fg, wpx)
    if th == "dark": small = small + (255 - small) * 0.35
    small = soften(small, t, k=0.06, con=1.0)
    mask = cov > 0.45
    return pix_art(quant(small, mask, 3), mask, scale)

# Google Maps style colours: pale land, white roads with a grey casing, yellow major roads, blue streams, a red pin.
# The dark set follows the Google Maps night style, a little brighter so thin lines read on the dark page.
MAPC = {"light": dict(land="#efe9dc", edge="#d3cbb9", case="#c4bcab", road="#ffffff", mcase="#d9d2c3", minor="#faf8f3",
                      jcase="#d99a2b", major="#fcd35f", water="#4f93d6", pin="#ea4335", pinb="#a50e0e", dot="#ffffff"),
        "dark":  dict(land="#242f3e", edge="#3a4658", case="#151b25", road="#5a6a80", mcase="#1a212c", minor="#3e4a5a",
                      jcase="#3b2f1c", major="#b39556", water="#4a8ad8", pin="#ea4335", pinb="#7a0b0b", dot="#242f3e")}
PIN = ["..XXX..", ".XXXXX.", "XXXoXXX", "XXoooXX", "XXXoXXX", ".XXXXX.", "..XXX..", "..XXX..", "...X..."]
def long_parts(m, L=70):
    """Keep connected marks longer than L source pixels: roads and streams are long, lettering is not."""
    lab, n = NDI.label(m, np.ones((3, 3))); keep = np.zeros(n + 1, bool)
    for i, sl in enumerate(NDI.find_objects(lab)):
        if max(sl[0].stop - sl[0].start, sl[1].stop - sl[1].start) > L: keep[i + 1] = True
    return keep[lab]
def _shift(a, dy, dx):
    out = np.zeros_like(a); H, Wd = a.shape
    out[max(dy, 0):H + min(dy, 0), max(dx, 0):Wd + min(dx, 0)] = a[max(-dy, 0):H + min(-dy, 0), max(-dx, 0):Wd + min(-dx, 0)]
    return out
def map_layers(wpx):
    """Road, major road, private road and stream masks on the cell grid, from the township map he worked from."""
    src = "mccarthy/lower_pottsgrove_ms4_outfall_map_150dpi.png"
    a = np.asarray(open_src(src, (1100, 1300, 2950, 2650)).convert("RGB")).astype(float)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; lum = a.mean(-1)
    road = long_parts(lum < 110)                                                    # black road lines, lettering dropped
    minor = long_parts((lum > 140) & (lum < 215) & (np.abs(r - b) < 12) & ~NDI.binary_dilation(road, iterations=2))   # grey private roads
    between = np.zeros_like(road)                                                   # the white strip inside a double-line (state) road
    for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
        p = np.zeros_like(road); q = np.zeros_like(road)
        for k in range(1, 6): p |= _shift(road, k * dy, k * dx); q |= _shift(road, -k * dy, -k * dx)
        between |= p & q
    core = long_parts(NDI.binary_opening(between & ~road, np.ones((2, 2))), 100)
    major = NDI.binary_dilation(core, iterations=3) & (road | between)
    water = long_parts((b > r + 50) & (g > r + 30), 90)                             # streams; their cyan names are short marks
    H, Wd = road.shape; hpx = int(round(wpx * H / Wd))
    pool = lambda m: np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((wpx, hpx), Image.BOX)).astype(float) / 255
    MJ = pool(major) > 0.12; R = (pool(road) > 0.07) & ~MJ
    MI = (pool(minor) > 0.07) & ~R & ~MJ; WT = pool(water) > 0.05
    return MJ, R, MI, WT
def round_card(H, Wd, rad):
    yy, xx = np.mgrid[0:H, 0:Wd]
    cx = np.clip(xx, rad, Wd - 1 - rad); cy = np.clip(yy, rad, H - 1 - rad)
    return np.hypot(xx - cx, yy - cy) <= rad
def map_stages(th, wpx=184):
    """The map in build order: land, streams, roads, major roads, pin. Each stage is one finished image."""
    P = MAPC[th]; MJ, R, MI, WT = map_layers(wpx); hpx, wpx = R.shape
    card = round_card(hpx, wpx, 6); inner = card & NDI.binary_erosion(card, iterations=1)
    def lay(parts):
        arr = np.zeros((hpx, wpx, 4), np.uint8)
        for m, c in parts: arr[m & inner] = hexrgb(c) + (255,)
        return Image.fromarray(arr)
    land = np.zeros((hpx, wpx, 4), np.uint8); land[card] = hexrgb(P["edge"]) + (255,); land[inner] = hexrgb(P["land"]) + (255,)
    allr = R | MI | MJ; mj = NDI.binary_dilation(MJ)
    roads = lay([(NDI.binary_dilation(MI) & ~allr, P["mcase"]), (MI, P["minor"]), (NDI.binary_dilation(R) & ~allr, P["case"]), (R, P["road"])])
    majors = lay([(NDI.binary_dilation(mj) & ~mj, P["jcase"]), (mj, P["major"])])
    pin = np.zeros((hpx, wpx, 4), np.uint8); px0, py0 = round(1125 / 1850 * wpx) - 3, round(525 / 1350 * hpx) - 8   # tip on the crossing of two state roads
    for j, row in enumerate(PIN):
        for i, ch in enumerate(row):
            if ch == ".": continue
            edge = any(not (0 <= j + dj < len(PIN) and 0 <= i + di < len(row)) or PIN[j + dj][i + di] == "." for dj, di in ((0, 1), (0, -1), (1, 0), (-1, 0)))
            pin[py0 + j, px0 + i] = hexrgb(P["dot"] if ch == "o" else P["pinb"] if edge else P["pin"]) + (255,)
    return [Image.fromarray(land), lay([(WT, P["water"])]), roads, majors, Image.fromarray(pin)]
def flatten(layers):
    out = Image.new("RGBA", layers[0].size, (0, 0, 0, 0))
    for l in layers: out.alpha_composite(l)
    return out
def art_drainage(t, th, wpx=184, scale=2):
    # a township road and stream map from his McCarthy work (a PennDOT base map he used as a working MS4 outfall map),
    # redrawn as a Google Maps style pixel map: land, white roads, yellow state roads, blue streams. No labels or outfall IDs
    # survive: lettering is dropped as short marks before the map is pooled onto the cell grid.
    land, water, roads, majors, pin = map_stages(th, wpx)
    img = flatten([land, water, roads, majors, pin]); mask = np.asarray(img)[..., 3] > 0; hpx = img.height
    band = np.arange(hpx)[:, None] * np.ones((1, wpx), int) * 6 // hpx
    def keep(im, m): a = np.asarray(im).copy(); a[..., 3] = np.where(m, a[..., 3], 0); return Image.fromarray(a)
    layers = [land] + [keep(water, band == i) for i in range(6)] + split_random(roads, 6, seed=4) + split_random(majors, 3, seed=6) + [pin]
    A = fx_art(wpx, hpx, scale, img, mask); A.envelope = True
    return fx_layers(A, layers, step=0.09, fade=0.14)

def lum_of(c):
    v = [x / 255 for x in hexrgb(c)]; v = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]
def legible(c, t, th, need=4.5):
    """A brand colour, mixed toward white (dark page) or black (light page) until it reads against the page."""
    if lum_of(c) < 0.03: return t["ink"]            # black marks take the page's ink colour in both themes
    bg = lum_of(t["bg"]); rgb = np.array(hexrgb(c), float); tgt = 255.0 if th == "dark" else 0.0
    for k in np.linspace(0, 1, 41):
        cc = "#%02x%02x%02x" % tuple(int(round(v)) for v in rgb * (1 - k) + tgt * k)
        l = lum_of(cc); ratio = (max(l, bg) + 0.05) / (min(l, bg) + 0.05)
        if ratio >= need: return cc
    return t["ink"]

# Simple Icons 16.40.0 (CC0): brand colour per slug, from the Simple Icons data file. Paths are read from sources/logos.
SI_HEX = {"python": "#3776AB", "rstudioide": "#75AADB", "autodeskrevit": "#186BFF", "dji": "#000000",
          "anthropic": "#191919", "claude": "#D97757", "modelcontextprotocol": "#000000"}
import re as _re0
def si_path(slug):
    raw = open(S(f"logos/{slug}.svg"), encoding="utf-8").read()
    return _re0.search(r'<path d="([^"]+)"', raw).group(1)
_IMG_CACHE = {}
def img_logo_uri(slug, th):
    """A downloaded product logo (sources/logos/downloaded/<slug>.png, or <slug>_dark.png in dark mode), as a small PNG data URI."""
    key = (slug, th)
    if key not in _IMG_CACHE:
        f = S(f"logos/downloaded/{slug}_dark.png") if th == "dark" else None
        if not (f and os.path.exists(f)): f = S(f"logos/downloaded/{slug}.png")
        im = Image.open(f).convert("RGBA").resize((96, 96), Image.LANCZOS)
        b = io.BytesIO(); im.save(b, "PNG", optimize=True)
        _IMG_CACHE[key] = "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()
    return _IMG_CACHE[key]
def logo_mark(t, th, mark, x, y, size):
    """A Simple Icons logo ('si:slug'), a downloaded logo ('img:slug'), or a monospace tile with a short code."""
    if mark.startswith("img:"):
        return f'<image x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" href="{img_logo_uri(mark[4:], th)}"/>'
    if mark.startswith("si:"):
        slug = mark[3:]; c = legible(SI_HEX[slug], t, th)
        return f'<svg x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" viewBox="0 0 24 24"><path fill="{c}" d="{si_path(slug)}"/></svg>'
    fs = {1: 20, 2: 17, 3: 14.5, 4: 12.5}[len(mark)]
    return (f'<rect x="{x+1:.1f}" y="{y+1:.1f}" width="{size-2}" height="{size-2}" rx="7" fill="none" stroke="{t["gold"]}" stroke-width="1.6"/>'
            f'<text class="mono" x="{x+size/2:.1f}" y="{y+size/2+fs*0.36:.1f}" text-anchor="middle" style="font-size:{fs}px">{E(mark)}</text>')

SKILLS = [   # (category, [(name under the tile, mark)]); names and grouping from the CV skills list
 ("Data and modeling", 0, [("Python", "si:python"), ("MATLAB", "img:matlab"), ("RStudio", "si:rstudioide"), ("Microsoft Excel", "img:excel")]),
 ("Construction management", 5, [("Procore", "img:procore"), ("Bluebeam Revu", "img:bluebeam"), ("Microsoft Project", "img:msproject")]),
 ("Engineering and BIM", 0, [("STAAD.Pro", "STD"), ("RISA-3D", "img:risa3d"), ("Civil 3D", "C3D"), ("Revit", "si:autodeskrevit"),
                             ("SOLIDWORKS", "SW"), ("Fusion 360", "img:fusion360"), ("Mathcad", "img:mathcad"), ("Hydraflow", "HYD")]),
 ("Reality capture", 0, [("Flyability Inspector 5 LiDAR", "img:flyability"), ("Pix4D", "img:pix4d"), ("DJI drone photogrammetry", "si:dji")]),
]
CERTS = [("Procore Certified Project Manager (3 courses)", "img:procore"), ("Anthropic: MCP", "si:modelcontextprotocol"),
         ("Anthropic: Claude API", "si:claude"), ("Anthropic: AI Fluency", "si:anthropic")]
def skills_grid(sec, t, th):
    """Skills as a grid of tool tiles grouped by the CV categories; certifications as small badges."""
    COLS, G = 8, 8; tw = (W - 2 * X0 - (COLS - 1) * G) / COLS; TH, IC = 112, 38; NF = 11.5
    rows = [[SKILLS[0], SKILLS[1]], [SKILLS[2]], [SKILLS[3]]]
    k = 0
    for ri, row in enumerate(rows):
        y = sec.y
        for cat, slot0, tools in row:
            gx = X0 + slot0 * (tw + G)
            sec.add(y - 1, f'<g class="l" @D@><text class="gk" x="{gx+2:.1f}" y="{y:.1f}">{E(cat)}</text></g>')
            for j, (name, mark) in enumerate(tools):
                x = gx + j * (tw + G); ty = y + 12
                lines = wrap(name, int((tw - 8) / (NF * 0.6)))
                o = [f'<rect class="tile" x="{x:.1f}" y="{ty:.1f}" width="{tw:.1f}" height="{TH}" rx="10"/>',
                     logo_mark(t, th, mark, x + tw / 2 - IC / 2, ty + 12, IC)]
                ly = ty + 12 + IC + 20 + (3 - len(lines)) * 7
                for ln in lines:
                    o.append(f'<text class="tn" x="{x+tw/2:.1f}" y="{ly:.1f}" text-anchor="middle">{E(ln)}</text>'); ly += 14
                sec.add(ty + 2 + j * 0.001, f'<g class="pop fx" style="animation-delay:@T+{0.05*j:.2f}@">' + "".join(o) + '</g>')
                k += 1
        if ri == 2:     # certifications sit to the right of reality capture
            cx = X0 + 4 * (tw + G) - tw / 2
            sec.add(y - 1, f'<g class="l" @D@><text class="gk" x="{cx+2:.1f}" y="{y:.1f}">Certifications</text></g>')
            for j, (name, mark) in enumerate(CERTS):
                by = y + 12 + j * 28.5; bw = 36 + len(name) * 12.5 * 0.61 + 14
                o = (f'<rect class="badge" x="{cx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="24" rx="12"/>'
                     + (logo_mark(t, th, mark, cx + 9, by + 4, 16) if mark.startswith(("si:", "img:")) else
                        f'<text class="mono" x="{cx+18:.1f}" y="{by+16.5:.1f}" text-anchor="middle" style="font-size:10px">{E(mark)}</text>')
                     + f'<text class="bt" x="{cx+34:.1f}" y="{by+16.5:.1f}">{E(name)}</text>')
                sec.add(by + 2 + j * 0.001, f'<g class="pop fx" style="animation-delay:@T+{0.25+0.08*j:.2f}@">{o}</g>')
        sec.y = y + 12 + TH + 34
    sec.y -= 8
    sec.xcss = getattr(sec, "xcss", "") + (f'.tile{{fill:none;stroke:{t["rule"]};stroke-width:1.5}}.gk{{font-size:13px;font-weight:700;fill:{t["key"]}}}'
      f'.tn{{font-size:{NF}px;fill:{t["ink"]}}}.mono{{font-weight:800;fill:{t["val"]}}}.badge{{fill:none;stroke:{t["gold"]};stroke-width:1.4}}.bt{{font-size:12.5px;fill:{t["ink"]}}}'
      '.pop{transform-box:fill-box;transform-origin:50% 60%;animation:pop .45s cubic-bezier(.2,.9,.3,1.2) both}'
      '@keyframes pop{0%{opacity:0;transform:translateY(10px) scale(.85)}60%{opacity:1}100%{opacity:1;transform:none}}')

def hdr(s, name, role, where, logo=None, gap=34):
    """Organisation header: name, role, place and dates, with an optional logo at the right."""
    if logo is not None:
        if hasattr(logo, "frag"): place_fx(s, logo, W - X0 - logo.w - 4, s.y - 22)
        else: place_pix(s, logo, W - X0 - logo.w - 4, s.y - 22)
    s.t(X0, name, "org"); s.y += 26
    s.t(X0, role, "v b"); s.y += 24
    s.t(X0, where, "mu"); s.y += gap
    if logo is not None: s.y = max(s.y, logo.bottom + 14)

def stage_imgs(t):
    random.seed(7)
    N = {0:(62,188),1:(230,188),2:(398,188),3:(62,78),4:(230,78),5:(398,78)}   # test truss of the report, Fig. 8
    M = [(0,2),(3,5),(0,3),(1,4),(2,5),(0,4),(3,1),(1,5),(4,2)]   # 2 full chords, 3 verticals, 4 diagonals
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
    N = {0:(62,188),1:(230,188),2:(398,188),3:(62,78),4:(230,78),5:(398,78)}   # test truss of the report, Fig. 8
    M = [(0,2),(3,5),(0,3),(1,4),(2,5),(0,4),(3,1),(1,5),(4,2)]   # 2 full chords, 3 verticals, 4 diagonals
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

def wrap_even(text, n):
    """Wrap to at most n characters a line in as few lines as possible, never leaving one word alone on the
    last line when the text has three or more words, and with the line lengths as even as possible."""
    words = text.split(); best = None
    for cut in range(1 << (len(words) - 1)):
        lines, cur = [], [words[0]]
        for i, w in enumerate(words[1:]):
            if cut >> i & 1: lines.append(" ".join(cur)); cur = [w]
            else: cur.append(w)
        lines.append(" ".join(cur))
        if max(map(len, lines)) > n: continue
        lone = len(words) >= 3 and len(lines) > 1 and " " not in lines[-1]
        score = (len(lines) + (2 if lone else 0), max(map(len, lines)) - min(map(len, lines)))
        if best is None or score < best[0]: best = (score, lines, lone)
    return (best[1], best[2]) if best else (textwrap.wrap(text, n), True)
def tiles(sec, t, th):
    """Header row: one tile per role, newest first. Each tile pops in after the one before it.
    Each tile is as wide as its role needs to fit in three lines without a word alone on the last; all tiles share the
    height of the tallest, and the mark and text of shorter tiles sit centred in it."""
    GOLD = t["gold"]
    truss_uri = stage_imgs(t)[4]
    logo = make_pix("logo", 62, 2, th, crop=(0, 60, 325, 186), colors=4, thr=0.45, dither=False, sat=1.0, con=1.0, dark_mode="lighten")
    seal = make_mono("seal", 64, 1, GOLD)
    nypa = art_nypa(t, th, 56, 1, mark_only=True)      # the round mark of the NYPA logo (Wikimedia Commons, public domain)
    mcc = make_pix("mcc", 110, 1, th, crop=(0, 0, 2550, 1017), colors=4, thr=0.45, dither=False, sat=1.0, con=1.0, dark_mode="lighten")
    items = [
      ("2025 TO PRESENT", ("img", truss_uri, 148, 64), "Clayton Lab", "Undergraduate Researcher"),
      ("2026", ("img", png_uri(logo.img), logo.w, logo.h), "ARCO/Murray", "Project Management Intern, Industrial Team"),
      ("2025", ("img", png_uri(nypa.img), nypa.w, nypa.h), "New York Power Authority", "Civil/Structural Engineering Developmental Intern"),
      ("2024", ("img", png_uri(mcc.img), mcc.w, mcc.h), "McCarthy Engineering", "Civil Engineering Intern"),
      ("2023 TO 2026", ("img", png_uri(seal.img), seal.w, seal.h), "Wake Forest Football", "Student Manager, then Defensive Student Assistant"),
    ]
    RS, RLS, RLH = 14.0, -0.3, 17.5      # role text: 14 px in the 920 px SVG is 12.9 px when GitHub draws it 846 px wide
    OS, OLH = 14.5, 18.5                 # organisation name, bold
    YS, YLS = 12.0, 1.2                  # year label
    rcw, ocw, ycw = RS * 0.612 + RLS, OS * 0.612, YS * 0.612 + YLS   # a little over the 0.6 em monospace advance, for slack
    PAD, G = 10, 10
    need = []
    for yr, mark, orgname, role in items:
        n = next(n for n in range(8, 60) if not wrap_even(role, n)[1] and len(wrap_even(role, n)[0]) <= 3)   # three lines at most
        need.append(max(n * rcw, mark[2] if mark[0] == "img" else 0, 16 + len(yr) * ycw) + 2 * PAD)
    spare = (W - 2 * X0 - G * (len(items) - 1) - sum(need)) / len(items)
    assert spare >= 0, "header tiles do not fit"
    widths = [w + spare for w in need]
    lay = []
    for (yr, mark, orgname, role), tw in zip(items, widths):
        o_lines = wrap(orgname, int((tw - 2 * PAD) / ocw))
        r_lines, lone = wrap_even(role, int((tw - 2 * PAD) / rcw)); assert not lone, role
        ch = 64 + 24 + OLH * (len(o_lines) - 1) + 4 + RLH * len(r_lines)
        lay.append((o_lines, r_lines, ch))
    TOP, BOT = 30, 12
    TH = TOP + max(c for _, _, c in lay) + BOT; y0 = sec.y; x = X0
    for i, ((yr, mark, orgname, role), tw, (o_lines, r_lines, ch)) in enumerate(zip(items, widths, lay)):
        cx = x + tw / 2; ct = y0 + TOP + (TH - TOP - BOT - ch) / 2        # content top, centred in the tile
        o = [f'<rect class="tile" x="{x:.1f}" y="{y0}" width="{tw:.1f}" height="{TH:.1f}" rx="10"/>',
             f'<rect x="{x+PAD+1:.1f}" y="{y0+13}" width="7" height="7" fill="{GOLD}"/>',
             f'<text class="yr" x="{x+PAD+15:.1f}" y="{y0+20.8}">{yr}</text>']
        if mark[0] == "img":
            _, uri, mw, mh = mark
            o.append(f'<image class="pxi" x="{cx-mw/2:.1f}" y="{ct+(64-mh)/2:.1f}" width="{mw}" height="{mh}" href="{uri}"/>')
        else:
            _, word, fs = mark
            o.append(f'<text class="wm" x="{cx:.1f}" y="{ct+32+fs*0.34:.1f}" text-anchor="middle" style="font-size:{fs}px">{E(word)}</text>')
            o.append(f'<rect x="{cx-22:.1f}" y="{ct+56:.1f}" width="44" height="3" fill="{GOLD}"/>')
        yy = ct + 64 + 24
        for ln in o_lines: o.append(f'<text class="to" x="{x+PAD+1:.1f}" y="{yy:.1f}">{E(ln)}</text>'); yy += OLH
        yy += 4 - OLH + RLH
        for ln in r_lines: o.append(f'<text class="tr" x="{x+PAD+1:.1f}" y="{yy:.1f}">{E(ln)}</text>'); yy += RLH
        sec.el.append((y0 + 10 + i * 0.001, f'<g class="pop" style="animation-delay:{0.25 + i*0.11:.2f}s">' + "".join(o) + '</g>'))
        x += tw + G
    sec.xcss = getattr(sec, "xcss", "") + (f'.tile{{fill:none;stroke:{t["rule"]};stroke-width:1.5}}.yr{{font-size:{YS}px;font-weight:700;letter-spacing:{YLS}px;fill:{GOLD}}}'
      f'.wm{{font-weight:800;letter-spacing:1px}}.to{{font-size:{OS}px;font-weight:700}}.tr{{font-size:{RS}px;letter-spacing:{RLS}px;fill:{t["val"]}}}'
      '.pop{transform-box:fill-box;transform-origin:50% 60%;animation:pop .5s cubic-bezier(.2,.9,.3,1.2) both}'
      '@keyframes pop{0%{opacity:0;transform:translateY(14px) scale(.82)}60%{opacity:1}100%{opacity:1;transform:none}}'
      '@media (prefers-reduced-motion:reduce){.pop{animation:none}}')
    sec.y = y0 + TH + 14

REPO = "https://github.com/benzechman/"
def repo_tag(sec, t, name):
    """A small boxed marker at the foot of a section whose image links to its repo: gold 'repo >', then the address."""
    y = sec.y; lab = "repo >"; url = "github.com/benzechman/" + name; fs = 13.0; cw = fs * 0.602
    w = 14 + len(lab) * cw + 10 + len(url) * cw + 14
    sec.add(y, f'<g class="l" @D@><rect class="rtag" x="{X0 + 1}" y="{y - 19:.1f}" width="{w:.1f}" height="28" rx="8"/>'
               f'<text class="rtl" x="{X0 + 15}" y="{y:.1f}">{E(lab)}</text>'
               f'<text class="rtu" x="{X0 + 15 + len(lab) * cw + 10:.1f}" y="{y:.1f}">{E(url)}</text></g>')
    sec.xcss = getattr(sec, "xcss", "") + (f'.rtag{{fill:none;stroke:{t["gold"]};stroke-width:1.5}}'
      f'.rtl{{font-size:{fs}px;font-weight:800;fill:{t["gold"]}}}.rtu{{font-size:{fs}px;font-weight:700;fill:{t["val"]}}}')
    sec.y = y + 30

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
    (place_ph if isinstance(art, str) else place_fx if hasattr(A, "frag") else place_pix)(sec, A, x, sec.y + dy)
    flow(sec, A, side, items, n_full)
def md_items(sec, items):
    for kind, text in items:
        if kind == "gap": continue
        sec.md.append({"p": text, "b": "- " + text, "sub": "**" + text + "**", "mu": "*" + text + "*"}[kind])
        if kind != "b": sec.md.append("")

def content(t, th):
    """The short page. Every line of text is selected or shortened from the CV (tools/cv.md); the full CV is the
    collapsed written version in the README."""
    S = []; FXN[0] = 0
    def new(name, alt, href=None):
        s = Sec(name, alt, href); S.append(s); return s
    def fl(s, side, art, items, n_full=FULL, dy=-18):
        block(s, side, art, items, n_full, dy)
    def plain(s, items):
        A = Art(); A.ext = []; A.top = 0; A.ch = 1; A.bottom = 0
        flow(s, A, "R", items); s.y -= 26

    # ---------------- hero: name, school, role tiles
    s = new("01_hero", "Benjamin D. Zechman. Wake Forest University, B.S. in Engineering, Civil and Environmental Concentration, Minor in Mathematics. Spring 2027. Larry D. Smith Scholarship, all four years. Dean's List, all six semesters. 3.53 cumulative GPA, 3.81 GPA in Engineering. 2025 to present: Clayton Lab, Undergraduate Researcher. 2026: ARCO/Murray, Project Management Intern, Industrial Team. 2025: New York Power Authority, Civil/Structural Engineering Developmental Intern. 2024: McCarthy Engineering, Civil Engineering Intern. 2023 to 2026: Wake Forest Football, Student Manager, then Defensive Student Assistant.")
    s.y = 52; s.t(X0, "BENJAMIN D. ZECHMAN", "name"); s.y += 38
    A = make_mono("seal", 72, 2, t["gold"])
    place_pix(s, A, W - X0 - A.w - 2, 4, grow=0.7)
    s.t(X0, "Wake Forest University", "org"); s.y += 26
    s.t(X0, "B.S. in Engineering, Civil & Environmental Concentration", "v b"); s.y += 24
    s.t(X0, "Minor in Mathematics", "v b"); s.y += 30
    s.t(X0, "Spring 2027  |  Larry D. Smith Scholarship, all four years", "mu"); s.y += 22
    s.t(X0, "Dean's List, all six semesters  |  3.53 cumulative GPA  |  3.81 GPA in Engineering", "mu"); s.y += 34
    s.y = max(s.y, A.bottom + 22)
    tiles(s, t, th)

    # ---------------- research
    s = new("02_research", "Research Experience: Clayton Lab, Wake Forest University Department of Engineering, Undergraduate Researcher, Winston-Salem, NC, August 2025 to present. A UAV-based structural measurement pipeline in five MATLAB scripts, S1 Clean, S2 Segment, S3 Patches, S4 Members, S5 Verify, shown with point cloud scans of a water tower and a highway overpass. Full method, code and results: github.com/benzechman/uav-photogrammetry-structural-measurement", "https://github.com/benzechman/uav-photogrammetry-structural-measurement")
    s.label("RESEARCH EXPERIENCE")
    s.org("Clayton Lab, Wake Forest University Department of Engineering", "Winston-Salem, NC", "Undergraduate Researcher", "August 2025 to Present")
    strip(s, t)
    TW_ = art_tower(t, th)
    place_pix(s, TW_, W - X0 - TW_.w - 4, s.y - 22)
    flow(s, None, None, [("p", "A UAV-based structural measurement pipeline that turns drone photogrammetry into usable engineering measurements, as a low-cost alternative to LiDAR inspection.")], 80, multi=[(TW_, "R")])
    HW = art_highway(t, th)
    place_fx(s, HW, X0 - 6, s.y - 14)
    flow(s, None, None, [("b", "For each structure, only a DJI Mini 4 Pro and a handheld Sony a7 III, then Pix4Dmatic to generate the point cloud.")], 80, multi=[(TW_, "R"), (HW, "L")])
    s.y = max(s.y, HW.bottom + 18)
    flow(s, None, None, [("b", "Five scripts in base MATLAB with no toolboxes: noise filtering, surface segmentation, and geometric primitive fitting."),
                         ("b", "On four of five synthetic point clouds it matched nine of nine members with a median length error under 0.7%.")], 80, multi=[(TW_, "R")])
    s.y = max(s.y, TW_.bottom) + 18

    # ---------------- ARCO/Murray
    s = new("03_arco", "Professional Experience: ARCO/Murray National Construction (Design-Build), Project Management Intern, Industrial Team, Chicago, IL, May 2026 to August 2026. Three projects in one summer, from buyout to closeout: Alliance Plainfield trade buyout, TLP Gateway 65 closeout, a bollard cost calculator and dewatering comparison sheets. Shown with the ARCO Murray logo, a rendering of the cross-dock warehouse, a pixel drawing of a logistics warehouse with trailers at its dock doors and a checked punch list, and a drawing of three steel pipe bollards. Repo: github.com/benzechman/arco-murray-pm-internship", REPO + "arco-murray-pm-internship")
    s.label("PROFESSIONAL EXPERIENCE")
    hdr(s, "ARCO/Murray National Construction (Design-Build)", "Project Management Intern, Industrial Team", "Chicago, IL  |  May 2026 to August 2026", art_logo(t, th), gap=30)
    s.t(X0, "Three projects in one summer, from buyout to closeout.", ""); s.y += 34
    fl(s, "L", art_render(t, th), [
      ("sub", "Alliance Plainfield: Trade Buyout"), ("mu", "728k SF cross-dock warehouse, Plainfield, IL"),
      ("p", "Carried the buyout for seven trades, from first bid package through leveling to an award recommendation, for $1.4M in total."),
      ("b", "Contacted 4 viable subcontractors per package; leveled bids over a 6-day review period."),
      ("b", "Value engineering options recovered about $200k of the gap to the agreed GMP."),
      ])
    fl(s, "R", art_tlp(t, th), [
      ("sub", "TLP Gateway 65: Closeout"), ("mu", "Two 210k SF logistics centers, Merrillville, IN"),
      ("p", "Took on the punch list and carried the project through to its substantial completion date."),
      ("b", "Coordinated outstanding work to closure across 6+ subcontractors."),
      ("b", "Organized as-built drawings and warranty documentation for owner turnover."),
      ])
    fl(s, "L", art_bollards(t, th), [
      ("sub", "Bollard Cost Calculator"), ("mu", "Lifecycle Cost Model"),
      ("p", "A parametric Excel lifecycle cost model that compares three procurement methods across six U.S. markets, identifying $5 to 20k in potential savings per project."),
      ])
    plain(s, [("sub", "Dewatering and Cost Comparison Sheets"), ("mu", "Vendor comparison model, Port Hendry"),
      ("p", "A 14-version model that normalizes two dewatering vendors onto one adjustable scenario and picks the cheaper vendor.")])
    s.y += 34; repo_tag(s, t, "arco-murray-pm-internship")

    # ---------------- NYPA
    s = new("04_nypa", "Professional Experience: New York Power Authority (NYPA), Civil/Structural Engineering Developmental Intern, White Plains, NY, June 2025 to August 2025. Shown with the NYPA logo, a drawing of the three ACI 318 checks, a photo of the Blenheim-Gilboa reservoir and a photo of the dam at Massena. Repo: github.com/benzechman/nypa-civil-structural-internship", REPO + "nypa-civil-structural-internship")
    s.y += 10
    hdr(s, "New York Power Authority (NYPA)", "Civil/Structural Engineering Developmental Intern", "White Plains, NY  |  June 2025 to August 2025", art_nypa(t, th, 124, 2))
    fl(s, "R", art_aci(t, th), [
      ("sub", "ACI 318 Calculation Tool"),
      ("p", "An Excel calculation engine for ACI 318-14 sections 25.4 and 25.5: development lengths, lap splices, and hook embedments with pass or fail outputs."),
      ("b", "It cut a reinforcement check from hours to minutes."),
      ])
    fl(s, "L", art_reservoir(t, th), [
      ("sub", "Mine Kill Boat Launch Review"), ("mu", "Blenheim-Gilboa Hydroelectric Project"),
      ("p", "Reviewed structural shop drawings and IFC plans for a new boat ramp and slab-on-grade against ACI 318 and NYSDOT standards."),
      ("b", "Completed the concrete takeoffs, including the main launch slab."),
      ])
    fl(s, "R", art_dam(t, th), [
      ("sub", "Site Visits and Inspection"),
      ("p", "Visited the Mine Kill Boat Launch, the Niagara Bridge project, and St. Lawrence in Massena."),
      ("b", "Tagged defects in Inspector 5 drone data for the St. Lawrence-FDR Power Project eel ladder, then wrote repair narratives that contractors could execute."),
      ])
    s.y += 8; repo_tag(s, t, "nypa-civil-structural-internship"); s.y -= 6

    # ---------------- McCarthy
    s = new("05_mccarthy", "Professional Experience: McCarthy Engineering Associates, Inc., Civil Engineering Intern, Reading, PA, May 2024 to August 2024. Shown with the McCarthy logo and a pixel map of township roads and streams in map colours: pale land, white roads, yellow state roads, blue streams and a red pin. Repo: github.com/benzechman/mccarthy-civil-engineering-internship", REPO + "mccarthy-civil-engineering-internship")
    M = fx_pix(make_pix("mcc", 110, 2, th, crop=(0, 0, 2550, 1017), colors=4, thr=0.45, dither=False, sat=1.0, con=1.0, dark_mode="lighten"))
    hdr(s, "McCarthy Engineering Associates, Inc.", "Civil Engineering Intern", "Reading, PA  |  May 2024 to August 2024", fx_layers(M, split_random(M.img, 12), step=0.09, fade=0.2))
    s.y += 8
    fl(s, "L", art_drainage(t, th, wpx=140), [
      ("p", "Checked stormwater management plans, BMPs, and land development plans against local codes."),
      ("b", "Delineated drainage areas in AutoCAD Civil 3D and modeled runoff in Hydraflow Hydrographs."),
      ("b", "Logged over 85 hours of surveying."),
      ])
    s.y += 8; repo_tag(s, t, "mccarthy-civil-engineering-internship"); s.y -= 6

    # ---------------- football
    s = new("06_football", "Wake Forest University Football (ACC), Defensive Student Assistant (2025) with the responsibilities of a graduate assistant on a Division I athletics schedule; Student Manager (2023 to 2024). Winston-Salem, NC, August 2023 to January 2026. Signaled the defensive play calls from the sideline in every game and practice of the 2025 season.")
    s.y += 2
    D = art_deacon(t, th, scale=1)
    place_fx(s, D, X0, s.y - 18)
    tx = X0 + D.w + 26
    s.t(tx, "Wake Forest University Football (ACC)", "org"); s.y += 24
    s.t(tx, "Defensive Student Assistant (2025)", "v b"); s.y += 22
    for ln in wrap("With the responsibilities of a graduate assistant on a Division I athletics schedule", int((W - X0 - tx) / CW)):
        s.t(tx, ln, "k b"); s.y += LH
    s.y += 2
    s.t(tx, "Student Manager (2023 to 2024)  |  Winston-Salem, NC  |  August 2023 to January 2026", "mu"); s.y += 24
    for ln in wrap("Signaled the defensive play calls from the sideline in every game and practice of the 2025 season.", int((W - X0 - tx) / CW)):
        s.t(tx, ln); s.y += LH
    s.y = max(s.y, D.bottom + 8) + 14

    # ---------------- projects: one section each, so each can carry its own link
    s = new("07_reynolds", "Academic Projects: Reynolds Railway, Winston-Salem Streetcar Study, senior capstone, team of four, Fall 2026, shown with the Reynolds Railway badge. Links to the Reynolds Railway map.", "https://claude.ai/artifact/L5r66M8fBkwAvu2PuxXq3G")
    s.label("ACADEMIC PROJECTS")
    fl(s, "R", art_reynolds(t, th), [
      ("sub", "Reynolds Railway: Winston-Salem Streetcar Study"), ("mu", "Senior capstone, team of four  |  Fall 2026"),
      ("p", "Studying the feasibility of a five-station electric streetcar network, with the City of Winston-Salem's Department of Transportation as our primary stakeholder."),
      ("b", "Analyzed six University Parkway segments (4,212 m) with NCDOT counts."),
      ("b", "Busiest block at V/C 0.69 today, 1.38 with a lane removed, and 0.71 with the 2045 streetcar."),
      ])
    s = new("08_mcpherson", "McPherson Road Stormwater and Corridor Redesign, EGR 319 Environmental Engineering, April 2026, shown with a pixel drawing of the bioswale detail. Repo: github.com/benzechman/mcpherson-road-stormwater", REPO + "mcpherson-road-stormwater")
    s.y += 4
    B = fx_pix(make_pix("swale", 110, 3, th, crop=(85, 270, 1710, 940), colors=12, sat=1.15))
    fl(s, "L", fx_layers(B, split_random(B.img, 14, seed=5), step=0.08, fade=0.2), [
      ("sub", "McPherson Road Stormwater and Corridor Redesign"), ("mu", "EGR 319 Environmental Engineering  |  April 2026"),
      ("p", "Sampled three stormwater points: phosphorus at about 100 to 430 times and nitrate at about 8 to 23 times the limits used."),
      ("b", "Chose a one-way conversion to free a lane for a sidewalk and a 4 to 5-ft bioswale that filters runoff."),
      ])
    s.y += 8; repo_tag(s, t, "mcpherson-road-stormwater"); s.y -= 6
    s = new("09_egr332", "Engineering Coursework, EGR 332 Structural Engineering, 2025 to 2026, shown with a pixel drawing of a loaded truss. Repo: github.com/benzechman/egr-332-structural-coursework", REPO + "egr-332-structural-coursework")
    s.y += 4
    fl(s, "R", art_truss(t, th), [
      ("sub", "Engineering Coursework"), ("mu", "EGR 332 Structural Engineering  |  2025 to 2026"),
      ("p", "Modeled trusses and indeterminate frames in RISA-3D, calculating the ASCE 7 dead, live, and wind loads applied to each."),
      ("b", "Built a four-sheet Excel calculator that sizes sawn lumber beams to NDS 2018 and ASCE 7-22."),
      ("b", "Checked a 12 x 24 in reinforced concrete beam: 256.2 kip-ft capacity over 220.0 kip-ft demand."),
      ])
    s.y += 8; repo_tag(s, t, "egr-332-structural-coursework"); s.y -= 6

    # ---------------- skills
    s = new("10_skills", "Skills. Data and modeling: Python, MATLAB, RStudio, Microsoft Excel. Construction management: Procore, Bluebeam Revu, Microsoft Project. Engineering and BIM: STAAD.Pro, RISA-3D, Civil 3D, Revit, SOLIDWORKS, Fusion 360, Mathcad, Hydraflow. Reality capture: Flyability Inspector 5 LiDAR, Pix4D, DJI drone photogrammetry. Certifications: Procore Certified Project Manager (3 courses); Anthropic: MCP, Claude API, AI Fluency.")
    s.label("SKILLS")
    s.y += 6
    skills_grid(s, t, th)
    s.y += 8
    s.t(X0, "zechbd23@wfu.edu  |  linkedin.com/in/benjamin-zechman  |  github.com/benzechman  |  Winston-Salem, NC", "mu"); s.y += 34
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
    css += ('.fz{animation:in .12s linear both}.fo{opacity:0;animation:fo .24s steps(1,end) forwards}@keyframes fo{0%{opacity:1}100%{opacity:0}}'
            + getattr(sec, 'xcss', '') + '.art{font-weight:700}@media (prefers-reduced-motion:reduce){.fx{animation:none!important}}')
    body = []
    els = list(sec.el)
    if getattr(sec, "pending", None):
        ix, top, ch = sec.pending
        tc, tb, th = truss(t, ix, top + max(0, (ch - IMG_W*270/460) / 2) - 6, IMG_W)
        css += tc; els.append((top + 60, f'<g class="l" @D@>{tb}</g>'))
    import re as _re
    for y, frag in sorted(els, key=lambda e: e[0]):
        frag = _re.sub(r'@T\+([\d.]+)@', lambda m: f'{T(off + y) + float(m.group(1)):.2f}s', frag)
        if 'class="px"' in frag:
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

def write(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as fh: fh.write(text)
os.makedirs(os.path.join(OUT, "page"), exist_ok=True)
cta_meta = []
for i, (key, label, href, primary) in enumerate(CTAS):
    for th, t in THEMES.items():
        svg, w = cta_svg(key, label, t, primary, i)
        write(os.path.join(OUT, "page", f"cta_{key}_{th}.svg"), svg)
    cta_meta.append((key, label, href, w, CTA_H))
meta = []
for th, t in THEMES.items():
    off = 0
    secs = content(t, th); FOLD[0] = int(secs[0].y + 8)
    for sec in secs:
        svg, H = render(sec, t, off)
        write(os.path.join(OUT, "page", f"{sec.name}_{th}.svg"), svg)
        if th == "light": meta.append((sec.name, sec.alt, sec.href, H))
        off += H
print("total px", off, "fold", FOLD[0], "seconds", round(T(off), 1))
import json
write("meta.json", json.dumps(meta)); write("cta.json", json.dumps(cta_meta))
# the collapsed full written version is the CV itself (tools/cv.md, without the courses list), with each
# experience's repo linked beside its heading
REPO_HEADINGS = {
 "### ARCO/Murray National Construction (Design-Build)": "arco-murray-pm-internship",
 "### New York Power Authority (NYPA)": "nypa-civil-structural-internship",
 "### McCarthy Engineering Associates, Inc.": "mccarthy-civil-engineering-internship",
 "**McPherson Road Stormwater and Corridor Redesign**": "mcpherson-road-stormwater",
 "**Engineering Coursework and Presentations**": "egr-332-structural-coursework",
}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cv.md"), encoding="utf-8") as fh: cv = fh.read().split("\n")
for i, ln in enumerate(cv):
    if ln.rstrip() in REPO_HEADINGS:
        name = REPO_HEADINGS.pop(ln.rstrip()); cv[i] = ln.rstrip() + f" | [repo: {name}]({REPO}{name})"
assert not REPO_HEADINGS, f"headings not found in cv.md: {list(REPO_HEADINGS)}"
write("full.md", "\n".join(cv))

# ---------------- standalone art for the experience repos: static light and dark SVGs, no animation, transparent
def static_svg(path, img, scale, label):
    w, h = img.width * scale, img.height * scale
    write(path, f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{E(label)}">\n'
                f'<image style="image-rendering:pixelated" x="0" y="0" width="{w}" height="{h}" href="{png_uri(img)}"/>\n</svg>\n')
if "--art" in sys.argv:
    ART = sys.argv[sys.argv.index("--art") + 1]; os.makedirs(ART, exist_ok=True)
    for th, t in THEMES.items():
        FXN[0] = 0
        items = [
          ("tlp_gateway", tlp_stages(th)[-1], 3, "Pixel drawing of a logistics warehouse with dock doors, trailers at the docks and a checked punch list"),
          ("mccarthy_map", flatten(map_stages(th)), 3, "Pixel map of township roads and streams in map colours, with a red pin"),
          ("nypa_blenheim_gilboa_reservoir", art_reservoir(t, th).img, 3, "Pixel art of the Blenheim-Gilboa reservoir, from a site-visit photo"),
          ("nypa_st_lawrence_dam", art_dam(t, th).img, 3, "Pixel art of the dam at Massena, St. Lawrence, from a site-visit photo"),
          ("logo_arco_murray", art_logo(t, th).img, 2, "ARCO Murray logo, pixel art"),
          ("logo_nypa", art_nypa(t, th, 124, 2).img, 2, "New York Power Authority logo, pixel art"),
          ("logo_mccarthy", make_pix("mcc", 110, 2, th, crop=(0, 0, 2550, 1017), colors=4, thr=0.45, dither=False, sat=1.0, con=1.0, dark_mode="lighten").img, 2, "McCarthy Engineering logo, pixel art"),
        ]
        for name, img, scale, label in items: static_svg(os.path.join(ART, f"{name}_{th}.svg"), img, scale, label)
    print("art written to", ART)
