# Ozdoby świąteczne na dworze w tłach swieta_*_pion (v1.9.3): sanie z reniferami, choinki, lampki, prezenty.
# Wejście: dist/themes/swieta_*_pion/tlo_bez_ozdob.webp, choinki wycinane z swieta_*_szeroki/tlo.webp.
# Użycie: python3 tools/ozdoby_swieta.py <katalog_wyjścia>  (wymaga pillow, numpy, opencv-python-headless)
import sys, math, random
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter, ImageChops

SS = 4  # supersampling rysunków


def bez(p0, p1, p2, p3, n=24):
    pts = []
    for i in range(n + 1):
        t = i / n
        a = (1 - t) ** 3; b = 3 * (1 - t) ** 2 * t; c = 3 * (1 - t) * t * t; d = t ** 3
        pts.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return pts


def shade(img, mask_poly, color, alpha, blur=0):
    """półprzezroczyste cieniowanie przycięte do kształtu"""
    lay = Image.new("RGBA", img.size, color + (0,))
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).polygon(mask_poly, fill=int(255 * alpha))
    if blur:
        m = m.filter(ImageFilter.GaussianBlur(blur))
    lay.putalpha(m)
    return Image.alpha_composite(img, lay)


# ---------------- RENIFER ----------------
def reindeer(d, ox, oy, s=1.0, rudolph=False, dark=0.0, leg_phase=0):
    def P(x, y):
        return (ox + x * s, oy + y * s)
    def E(x0, y0, x1, y1, fill, outline=None, w=0):
        d.ellipse([P(x0, y0), P(x1, y1)], fill=fill, outline=outline, width=int(w * s) if w else 0)
    def mix(c):
        return tuple(int(v * (1 - dark)) for v in c)
    fur = mix((128, 82, 48)); fur_d = mix((92, 56, 32)); fur_l = mix((196, 156, 112)); hoof = mix((40, 28, 22))
    ant = mix((214, 186, 140)); red = mix((196, 26, 30)); gold = mix((236, 186, 60))
    # nogi (za ciałem)
    legs = [(-55, 0), (-35, 6), (45, 0), (62, 6)]
    for i, (lx, ly) in enumerate(legs):
        sw = 10 if (i + leg_phase) % 2 == 0 else -8
        c = fur_d if i % 2 else fur
        d.line([P(lx, 10), P(lx + sw * 0.6, 50), P(lx + sw, 88)], fill=c, width=int(13 * s), joint="curve")
        E(lx + sw - 8, 84, lx + sw + 8, 96, hoof)
    # ciało
    E(-82, -30, 82, 34, fur)
    E(-70, 6, 70, 36, fur_l)          # jasny brzuch
    E(-82, -30, 82, 34, None, fur_d, 3)
    E(70, -24, 92, -4, (245, 240, 230))  # ogonek
    # szyja
    d.polygon([P(-50, -22), P(-78, -78), P(-108, -82), P(-84, 0)], fill=fur)
    d.polygon([P(-84, -4), P(-102, -70), P(-92, -72), P(-70, 0)], fill=fur_l)  # jaśniejszy przód szyi
    # uprząż: obroża z dzwonkami i pas
    d.line([P(-96, -46), P(-62, -30)], fill=red, width=int(11 * s))
    for bx in (-88, -76, -64):
        E(bx - 5, -40, bx + 5, -30, gold)
    d.line([P(-40, -30), P(-30, 32)], fill=red, width=int(12 * s))
    d.line([P(-40, -30), P(-30, 32)], fill=gold, width=int(3 * s))
    # poroże
    for side, dx in ((0, 0), (1, 14)):
        c = ant if side == 0 else mix((190, 160, 118))
        base = (-92 + dx, -104)
        d.line([P(*base), P(-80 + dx, -138), P(-64 + dx, -160)], fill=c, width=int(7 * s), joint="curve")
        d.line([P(-82 + dx, -132), P(-100 + dx, -152)], fill=c, width=int(6 * s))
        d.line([P(-72 + dx, -148), P(-58 + dx, -142)], fill=c, width=int(5 * s))
        d.line([P(-80 + dx, -122), P(-62 + dx, -124)], fill=c, width=int(5 * s))
    # głowa
    E(-132, -108, -84, -76, fur)
    E(-150, -98, -112, -76, fur)     # pysk
    E(-150, -98, -112, -76, None, fur_d, 2)
    d.polygon([P(-96, -104), P(-80, -122), P(-84, -100)], fill=fur_d)  # ucho
    E(-118, -100, -110, -92, (20, 14, 10))  # oko
    E(-116, -99, -114, -97, (255, 255, 255))
    if rudolph:
        E(-160, -96, -144, -80, (235, 20, 24))
        E(-157, -94, -152, -89, (255, 160, 150))
    else:
        E(-157, -94, -145, -82, (30, 20, 18))


# ---------------- SANIE Z MIKOŁAJEM ----------------
def sleigh_sprite(night=False):
    W, H = 300, 130
    img = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = SS * 0.30
    dark = 0.18 if night else 0.0
    fy = 89  # stopy na y=118
    # tylny rząd (druga strona zaprzęgu): wyżej i ciemniej
    reindeer(d, 134 * SS, (fy - 8) * SS, s, dark=dark + 0.25, leg_phase=1)
    reindeer(d, 64 * SS, (fy - 8) * SS, s, dark=dark + 0.25, leg_phase=0)
    rein = (70, 30, 20) if not night else (50, 22, 16)
    def S(x, y):
        return (x * SS, y * SS)
    # lejce do obu rzędów
    d.line(bez(S(205, 74), S(180, 70), S(150, 66), S(108, 72)), fill=rein, width=int(1.4 * SS))
    d.line(bez(S(205, 74), S(170, 76), S(110, 76), S(38, 76)), fill=rein, width=int(1.4 * SS))
    # przedni rząd
    reindeer(d, 126 * SS, fy * SS, s, dark=dark, leg_phase=0)
    reindeer(d, 56 * SS, fy * SS, s, rudolph=True, dark=dark, leg_phase=1)
    d.line(bez(S(205, 76), S(175, 80), S(140, 80), S(116, 80)), fill=rein, width=int(1.4 * SS))
    # sanie
    red = (190, 22, 28); red_d = (120, 10, 16); gold = (232, 182, 58); gold_d = (168, 118, 30)
    if night:
        red = tuple(int(c * 0.85) for c in red); gold = tuple(int(c * 0.9) for c in gold)
    # płozy
    run = bez(S(190, 118), S(150, 118), S(148, 100), S(162, 96))
    d.line([S(290, 118), S(190, 118)] + run, fill=gold, width=int(3.2 * SS), joint="curve")
    for x in (205, 235, 265, 285):
        d.line([S(x, 118), S(x - 2, 104)], fill=gold_d, width=int(2.4 * SS))
    # worek z prezentami (za Mikołajem)
    d.ellipse([S(252, 38), S(292, 86)], fill=(140, 96, 56))
    d.ellipse([S(258, 42), S(280, 64)], fill=(166, 118, 72))
    d.rectangle([S(256, 30), S(272, 46)], fill=(30, 120, 60)); d.line([S(264, 30), S(264, 46)], fill=gold, width=SS * 2)
    d.rectangle([S(272, 26), S(286, 42)], fill=(40, 90, 190)); d.line([S(272, 34), S(286, 34)], fill=(240, 240, 240), width=SS * 2)
    d.polygon([S(262, 30), S(258, 24), S(266, 28), S(270, 24), S(266, 30)], fill=gold)
    # Mikołaj
    d.ellipse([S(214, 46), S(252, 92)], fill=(200, 20, 26))                 # tułów
    d.rectangle([S(214, 74), S(252, 80)], fill=(30, 22, 20))                # pas
    d.rectangle([S(229, 73), S(237, 81)], fill=gold)
    d.ellipse([S(220, 28), S(244, 52)], fill=(244, 200, 170))               # twarz
    d.ellipse([S(216, 38), S(248, 66)], fill=(250, 250, 250))               # broda
    d.ellipse([S(222, 38), S(232, 44)], fill=(250, 250, 250)); d.ellipse([S(232, 38), S(242, 44)], fill=(250, 250, 250))
    d.ellipse([S(229, 35), S(235, 41)], fill=(230, 150, 140))               # nos
    d.ellipse([S(224, 33), S(227, 36)], fill=(30, 20, 20)); d.ellipse([S(237, 33), S(240, 36)], fill=(30, 20, 20))
    d.polygon([S(218, 30), S(246, 30), S(240, 12), S(226, 8), S(212, 20)], fill=(200, 20, 26))  # czapka
    d.rounded_rectangle([S(216, 26), S(248, 33)], radius=SS * 3, fill=(250, 250, 250))
    d.ellipse([S(206, 16), S(216, 26)], fill=(250, 250, 250))
    d.line([S(220, 60), S(207, 72)], fill=(200, 20, 26), width=SS * 7)    # ręka z lejcami
    d.ellipse([S(201, 68), S(211, 78)], fill=(30, 22, 20))
    # kadłub sań
    body = bez(S(168, 98), S(168, 74), S(186, 68), S(200, 76)) + bez(S(200, 76), S(222, 86), S(250, 84), S(262, 64)) \
        + bez(S(262, 64), S(270, 48), S(290, 46), S(294, 60)) + [S(292, 104), S(180, 106)]
    d.polygon(body, fill=red)
    img = shade(img, body, (60, 0, 0), 0.0)
    d = ImageDraw.Draw(img)
    low = [S(170, 96), S(292, 92), S(292, 104), S(180, 106)]
    d.polygon(low, fill=red_d)
    d.line(bez(S(168, 98), S(168, 74), S(186, 68), S(200, 76)) + bez(S(200, 76), S(222, 86), S(250, 84), S(262, 64))
           + bez(S(262, 64), S(270, 48), S(290, 46), S(294, 60)), fill=gold, width=int(2.6 * SS), joint="curve")
    # zawijas z przodu i ornament
    d.arc([S(162, 70), S(182, 90)], 120, 420, fill=gold, width=int(2.4 * SS))
    d.arc([S(222, 90), S(244, 102)], 180, 360, fill=gold, width=int(1.6 * SS))
    d.arc([S(246, 88), S(268, 100)], 180, 360, fill=gold, width=int(1.6 * SS))
    # połysk
    d.line(bez(S(205, 84), S(225, 92), S(250, 90), S(268, 74)), fill=(235, 90, 90), width=int(1.2 * SS))
    img = img.resize((W, H), Image.LANCZOS)
    return img


# ---------------- PREZENTY ----------------
def gift(d, x, y, w, h, dep, col, rib, s=SS):
    # x,y = lewy dolny róg frontu; dep = głębokość (górna ściana w perspektywie)
    def S(a, b):
        return (a * s, b * s)
    top = [S(x, y - h), S(x + w, y - h), S(x + w + dep, y - h - dep * 0.6), S(x + dep, y - h - dep * 0.6)]
    side = [S(x + w, y), S(x + w + dep, y - dep * 0.6), S(x + w + dep, y - h - dep * 0.6), S(x + w, y - h)]
    light = tuple(min(255, int(c * 1.25 + 20)) for c in col); darkc = tuple(int(c * 0.62) for c in col)
    d.rectangle([S(x, y - h), S(x + w, y)], fill=col)
    d.polygon(top, fill=light)
    d.polygon(side, fill=darkc)
    rw = max(1.2, w * 0.14)
    cx = x + w / 2
    d.rectangle([S(cx - rw / 2, y - h), S(cx + rw / 2, y)], fill=rib)
    d.polygon([S(cx - rw / 2, y - h), S(cx + rw / 2, y - h), S(cx + rw / 2 + dep, y - h - dep * 0.6), S(cx - rw / 2 + dep, y - h - dep * 0.6)], fill=rib)
    my = y - h - dep * 0.3
    d.polygon([S(x, my + dep * 0.3), S(x + dep, my - dep * 0.3), S(x + w + dep, my - dep * 0.3), S(x + w, my + dep * 0.3)], fill=rib)
    d.line([S(x + w + dep / 2, y - h / 2 - dep * 0.3 + h / 2), S(x + w + dep / 2, y - h - dep * 0.3)], fill=tuple(int(c * 0.8) for c in rib), width=int(rw * s))
    bx, by = cx + dep / 2, y - h - dep * 0.3
    d.ellipse([S(bx - w * 0.28, by - h * 0.22), S(bx, by)], outline=rib, width=int(rw * 0.8 * s))
    d.ellipse([S(bx, by - h * 0.22), S(bx + w * 0.28, by)], outline=rib, width=int(rw * 0.8 * s))


def gifts_sprite(seed, n=4, night=False):
    random.seed(seed)
    W, H = 90, 50
    img = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cols = [(196, 24, 34), (30, 120, 64), (36, 84, 180), (230, 190, 60), (150, 40, 150), (240, 240, 240)]
    ribs = [(240, 200, 70), (245, 245, 245), (210, 20, 30), (40, 140, 70)]
    xs = [6, 30, 52, 20, 42][:n]
    sizes = [(22, 18), (18, 24), (24, 15), (16, 13), (14, 12)]
    order = list(range(n))
    for i in order:
        w, h = sizes[i]
        c = cols[(seed + i * 2) % len(cols)]; r = ribs[(seed + i) % len(ribs)]
        if c == r:
            r = (245, 245, 245)
        if night:
            c = tuple(int(v * 0.8) for v in c); r = tuple(int(v * 0.85) for v in r)
        y = 46 if i < 3 else 46 - 16
        gift(d, xs[i], y, w, h, 7, c, r)
    return img.resize((W, H), Image.LANCZOS)


# ---------------- CIEŃ ----------------
def drop_shadow(bg, box, strength=0.35, color=(60, 70, 110)):
    x0, y0, x1, y1 = box
    m = Image.new("L", bg.size, 0)
    ImageDraw.Draw(m).ellipse(box, fill=int(255 * strength))
    m = m.filter(ImageFilter.GaussianBlur(max(2, (y1 - y0) / 3)))
    lay = Image.new("RGBA", bg.size, color + (0,)); lay.putalpha(m)
    return Image.alpha_composite(bg, lay)


def paste_sprite(bg, spr, x, y, glow=None):
    """x, y = lewy górny róg"""
    if glow:
        a = spr.split()[3].filter(ImageFilter.GaussianBlur(6))
        g = Image.new("RGBA", spr.size, glow + (0,)); g.putalpha(a.point(lambda v: int(v * 0.35)))
        bg.alpha_composite(g, (int(x), int(y)))
    bg.alpha_composite(spr, (int(x), int(y)))
    return bg


# ---------------- CHOINKI ZE ŹRÓDŁA (seamlessClone) ----------------
def clone_tree(dst_bgr, src_bgr, box, scale, center):
    x0, y0, x1, y1 = box
    patch = src_bgr[y0:y1, x0:x1]
    patch = cv2.resize(patch, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    h, w = patch.shape[:2]
    mask = np.zeros((h, w), np.uint8)
    cv2.ellipse(mask, (w // 2, h // 2), (w // 2 - 2, h // 2 - 2), 0, 0, 360, 255, -1)
    return cv2.seamlessClone(patch, dst_bgr, mask, center, cv2.NORMAL_CLONE)


def tree_alpha_clone(dst, src, box, scale, pos, snow_thr):
    """choinka z wycięciem: piksele inne niż śnieg (ciemne/zielone/kolorowe), miękka krawędź"""
    x0, y0, x1, y1 = box
    p = src.crop(box).convert("RGB")
    p = p.resize((int(p.width * scale), int(p.height * scale)), Image.LANCZOS)
    a = np.asarray(p).astype(np.float32)
    hsv = cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
    lum = a.mean(axis=2)
    sat = hsv[..., 1]
    m = ((lum < snow_thr) | (sat > 90)).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n > 1:
        big = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); m = (lab == big).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    m = cv2.GaussianBlur(m, (5, 5), 0)
    spr = p.convert("RGBA"); spr.putalpha(Image.fromarray(m))
    dst.alpha_composite(spr, pos)
    return dst


# ---------------- GIRLANDA LAMPEK ----------------
BULBS = [(255, 60, 60), (60, 220, 90), (70, 140, 255), (255, 200, 40), (230, 80, 230), (60, 230, 230)]


def garland(bg, posts, sag, night, seed=1, spacing=14, r=2.6):
    random.seed(seed)
    W, H = bg.size
    wire = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0))
    dw = ImageDraw.Draw(wire)
    bulbs = []
    for (xa, ya), (xb, yb) in zip(posts[:-1], posts[1:]):
        L = math.hypot(xb - xa, yb - ya)
        n = max(2, int(L / 2))
        pts = []
        for i in range(n + 1):
            t = i / n
            x = xa + (xb - xa) * t; y = ya + (yb - ya) * t + sag * 4 * t * (1 - t)
            pts.append((x * 2, y * 2))
        dw.line(pts, fill=(25, 35, 25, 230), width=2)
        k = max(1, int(L / spacing))
        for i in range(k):
            t = (i + 0.5) / k
            x = xa + (xb - xa) * t; y = ya + (yb - ya) * t + sag * 4 * t * (1 - t)
            bulbs.append((x, y + r * 0.9))
    wire = wire.resize((W, H), Image.LANCZOS)
    bg.alpha_composite(wire)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dg = ImageDraw.Draw(glow)
    core = Image.new("RGBA", (W * 4, H * 4), (0, 0, 0, 0)); dc = ImageDraw.Draw(core)
    for i, (x, y) in enumerate(bulbs):
        c = BULBS[i % len(BULBS)]
        gr = r * (3.2 if night else 2.2)
        dg.ellipse([x - gr, y - gr, x + gr, y + gr], fill=c + (200 if night else 120,))
        dc.ellipse([(x - r * 0.8) * 4, (y - r) * 4, (x + r * 0.8) * 4, (y + r * 1.1) * 4], fill=c + (255,))
        dc.ellipse([(x - r * 0.35) * 4, (y - r * 0.6) * 4, (x + r * 0.15) * 4, (y - r * 0.1) * 4], fill=(255, 255, 255, 220))
    glow = glow.filter(ImageFilter.GaussianBlur(r * (2.2 if night else 1.6)))
    # świecenie addytywnie
    base = bg.convert("RGB")
    gl = Image.new("RGB", (W, H), (0, 0, 0)); gl.paste(glow.convert("RGB"), mask=glow.split()[3])
    base = ImageChops.add(base, gl.point(lambda v: int(v * (0.9 if night else 0.55))))
    out = base.convert("RGBA")
    out.alpha_composite(core.resize((W, H), Image.LANCZOS))
    return out


def tree_lights(bg, apex, base_y, half_w, night, seed=3, n=28, r=2.0):
    """kolorowe lampki na istniejącej ośnieżonej choince (trójkąt apex -> podstawa)"""
    random.seed(seed)
    W, H = bg.size
    ax, ay = apex
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dg = ImageDraw.Draw(glow)
    core = Image.new("RGBA", (W * 4, H * 4), (0, 0, 0, 0)); dc = ImageDraw.Draw(core)
    rows = 6
    k = 0
    for row in range(rows):
        t = (row + 0.7) / (rows + 0.2)
        y = ay + (base_y - ay) * t
        hw = half_w * t * 0.92
        cnt = 2 + row
        for j in range(cnt):
            u = (j + 0.5) / cnt
            x = ax - hw + 2 * hw * u + random.uniform(-2, 2)
            yy = y + (abs(u - 0.5) * -6) + random.uniform(-2, 2) + 4 * (u - 0.5)
            c = BULBS[k % len(BULBS)]; k += 1
            gr = r * (3.0 if night else 2.0)
            dg.ellipse([x - gr, yy - gr, x + gr, yy + gr], fill=c + (220 if night else 130,))
            dc.ellipse([(x - r) * 4, (yy - r) * 4, (x + r) * 4, (yy + r) * 4], fill=c + (255,))
            dc.ellipse([(x - r * 0.4) * 4, (yy - r * 0.6) * 4, (x + r * 0.1) * 4, (yy - r * 0.1) * 4], fill=(255, 255, 255, 220))
    # gwiazda na czubku
    st = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = (6 if i % 2 == 0 else 2.6)
        st.append(((ax + rr * math.cos(ang)) * 4, (ay - 3 + rr * math.sin(ang)) * 4))
    dc.polygon(st, fill=(255, 214, 70, 255))
    dg.ellipse([ax - 10, ay - 13, ax + 10, ay + 7], fill=(255, 210, 90, 200 if night else 110))
    glow = glow.filter(ImageFilter.GaussianBlur(r * 2.2))
    base = bg.convert("RGB")
    gl = Image.new("RGB", (W, H), (0, 0, 0)); gl.paste(glow.convert("RGB"), mask=glow.split()[3])
    base = ImageChops.add(base, gl.point(lambda v: int(v * (0.9 if night else 0.5))))
    out = base.convert("RGBA")
    out.alpha_composite(core.resize((W, H), Image.LANCZOS))
    return out


def grab_tree(src_path, box, scale, pad=6):
    """wycięcie choinki z tła grabCut, zwraca sprite RGBA"""
    src = cv2.cvtColor(np.asarray(Image.open(src_path).convert('RGB')), cv2.COLOR_RGB2BGR)
    x0, y0, x1, y1 = box
    crop = src[y0 - pad:y1 + pad, x0 - pad:x1 + pad].copy()
    h, w = crop.shape[:2]
    mask = np.full((h, w), cv2.GC_BGD, np.uint8)
    mask[pad:h - pad, pad:w - pad] = cv2.GC_PR_BGD
    cx = w / 2
    def tri(f, top_off=0):
        ty = pad + top_off; by = h - pad - 2
        hw = (w - 2 * pad) / 2 * f
        return np.array([[cx, ty], [cx + hw, by], [cx - hw, by]], np.int32)
    cv2.fillPoly(mask, [tri(1.0)], cv2.GC_PR_FGD)
    cv2.fillPoly(mask, [tri(0.55, int((h - 2 * pad) * 0.12))], cv2.GC_FGD)
    bgd = np.zeros((1, 65), np.float64); fgd = np.zeros((1, 65), np.float64)
    cv2.grabCut(crop, mask, None, bgd, fgd, 8, cv2.GC_INIT_WITH_MASK)
    m = np.where((mask == 1) | (mask == 3), 255, 0).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n > 1:
        big = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); m = (lab == big).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    m = cv2.erode(m, np.ones((2, 2), np.uint8))
    m = cv2.GaussianBlur(m, (3, 3), 0)
    rgb = cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)
    spr = Image.fromarray(np.dstack([rgb, m]), 'RGBA')
    spr = spr.resize((int(spr.width * scale), int(spr.height * scale)), Image.LANCZOS)
    return spr

# ================= SKŁADANIE =================

REPO = __import__('os').path.join(__import__('os').path.dirname(__file__), '..', 'dist', 'themes')
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'


def posts_line(x0, y0, x1, y1, step=105):
    n = max(1, round((x1 - x0) / step))
    return [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n + 1)]


def clone(bg, src_path, box, scale, center):
    dst = cv2.cvtColor(np.asarray(bg.convert('RGB')), cv2.COLOR_RGB2BGR)
    src = cv2.cvtColor(np.asarray(Image.open(src_path).convert('RGB')), cv2.COLOR_RGB2BGR)
    out = clone_tree(dst, src, box, scale, center)
    return Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB)).convert('RGBA')


def night_grade(spr, k=(170, 160, 195)):
    a = spr.split()[3]
    rgb = ImageChops.multiply(spr.convert('RGB'), Image.new('RGB', spr.size, k))
    out = rgb.convert('RGBA'); out.putalpha(a)
    return out


def place_tree(bg, src_path, box, scale, cx, ground, night):
    spr = grab_tree(src_path, box, scale)
    x = int(cx - spr.width / 2); y = int(ground - spr.height + 3)
    bg = drop_shadow(bg, (x + spr.width * 0.1, ground - 6, x + spr.width * 1.05, ground + 7), 0.5 if not night else 0.55,
                     (70, 80, 120) if not night else (20, 18, 35))
    bg.alpha_composite(spr, (x, y))
    return bg


def place_sleigh(bg, x, ground, scale, night):
    spr = sleigh_sprite(night)
    spr = spr.resize((int(spr.width * scale), int(spr.height * scale)), Image.LANCZOS)
    y = ground - int(118 * scale)
    if night:
        spr = night_grade(spr)
    bg = drop_shadow(bg, (x + 4, ground - 7, x + spr.width - 2, ground + 6), 0.45 if not night else 0.5,
                     (70, 80, 120) if not night else (20, 18, 35))
    if night:  # poświata nosa Rudolfa
        nx, ny = x + int(5 * scale), y + int(60 * scale)
        g = Image.new('RGBA', bg.size, (0, 0, 0, 0))
        ImageDraw.Draw(g).ellipse([nx - 9, ny - 9, nx + 9, ny + 9], fill=(255, 40, 40, 170))
        g = g.filter(ImageFilter.GaussianBlur(6))
        bg.alpha_composite(g)
    bg.alpha_composite(spr, (x, y))
    return bg


def place_gifts(bg, seed, n, x, ground, scale, night):
    spr = gifts_sprite(seed, n, night)
    if night:
        spr = night_grade(spr)
    spr = spr.resize((int(spr.width * scale), int(spr.height * scale)), Image.LANCZOS)
    bg = drop_shadow(bg, (x + 2, ground - 4, x + spr.width - 2, ground + 4), 0.4,
                     (70, 80, 120) if not night else (20, 18, 35))
    bg.alpha_composite(spr, (x, ground - int(47 * scale)))
    return bg


def dzien(src):
    bg = Image.open(src).convert('RGBA')
    sz = f'{REPO}/swieta_dzien_szeroki/tlo.webp'
    # lampki na istniejącej choince w górnym polu
    bg = tree_lights(bg, (372, 190), 278, 34, False, seed=2)
    # nowa ubrana choinka + prezenty w wolnym śniegu po lewej (nad kamerą „tył”)
    bg = place_tree(bg, sz, (712, 25, 862, 250), 0.55, 300, 412, False)
    bg = place_tree(bg, sz, (510, 1035, 650, 1205), 0.5, 440, 352, False)
    bg = place_gifts(bg, 1, 4, 330, 418, 0.85, False)
    # sanie z reniferami w wolnym śniegu po prawej (pod kartą EMS, nad plakietką alarmu)
    bg = place_sleigh(bg, 500, 585, 0.8, False)
    bg = place_gifts(bg, 4, 3, 690, 618, 0.7, False)
    # dolny pas nad płotem
    bg = place_gifts(bg, 2, 4, 285, 1480, 0.75, False)
    bg = place_gifts(bg, 5, 3, 600, 1480, 0.7, False)
    # girlandy na płocie
    bg = garland(bg, posts_line(22, 130, 900, 130), 9, False, seed=1)
    bg = garland(bg, posts_line(12, 1489, 905, 1489), 8, False, seed=2)
    return bg


def noc(src):
    bg = Image.open(src).convert('RGBA')
    sz = f'{REPO}/swieta_noc_szeroki/tlo.webp'
    # lampki na dużej choince w lewym górnym polu
    bg = tree_lights(bg, (247, 168), 380, 82, True, seed=5, r=2.4)
    bg = place_gifts(bg, 1, 4, 215, 402, 0.85, True)
    # ubrana choinka obok
    bg = place_tree(bg, sz, (62, 62, 198, 206), 0.6, 420, 262, True)
    # sanie po prawej
    bg = place_sleigh(bg, 495, 585, 0.8, True)
    bg = place_gifts(bg, 4, 3, 680, 612, 0.7, True)
    # dolny pas
    bg = place_gifts(bg, 2, 4, 380, 1484, 0.75, True)
    bg = place_gifts(bg, 5, 3, 470, 1486, 0.65, True)
    # girlandy na płocie
    bg = garland(bg, posts_line(15, 60, 893, 87), 6, True, seed=1)
    bg = garland(bg, posts_line(25, 1495, 880, 1481), 7, True, seed=2)
    return bg


if __name__ == '__main__':
    for key, fn in (('swieta_dzien_pion', dzien), ('swieta_noc_pion', noc)):
        out = fn(f'{REPO}/{key}/tlo_bez_ozdob.webp')
        out.convert('RGB').save(f'{OUT}/{key}_ozdoby.png')
        print('ok', key, out.size)
