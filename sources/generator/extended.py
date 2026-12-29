"""Trica Neon -- extended character set.

Latin-1 Supplement (complete), Latin Extended-A (complete), general punctuation,
currency, arrows and common math. Accented letters are composed from the existing
base glyphs plus marks, using Unicode decomposition data, so they always follow
whatever the base letters look like.
"""
import math, unicodedata


def install(bf, d, dot):
    H, S, h, r, T, MI, BT = bf.H, bf.S, bf.h, bf.r, bf.T, bf.MI, bf.BT
    XH, XT, XM, DB, AX = bf.XH, bf.XT, bf.XM, bf.DB, bf.AX
    G = bf.GLYPHS
    ln, union, put, reg, circle = bf.ln, bf.union, bf.put, bf.reg, bf.circle
    stroke, rounded = bf.stroke, bf.rounded
    BUTT = bf.BUTT
    W = H                      # caps box
    w = H * 0.8                # lowercase / figures box

    def shift(p, dx, dy=0):
        return p.transform(1, 0, 0, 1, dx, dy)

    def glyph_of(name):
        return G[name]

    def x_extent(name):            # leftmost and rightmost x of a glyph, which can pass its box
        xs = [p[0] for _, segs in G[name][1].contours for g in segs for p in g[1:]]
        return min(xs), max(xs)

    def x_right(name, y0, y1):     # rightmost x of a glyph between two heights (curves sampled)
        xs, n = [], 32
        for start, segs in G[name][1].contours:
            cur = start
            for g in segs:
                for i in range(n + 1):
                    t, u = i / n, 1 - i / n
                    if g[0] == "line":
                        p = (u * cur[0] + t * g[1][0], u * cur[1] + t * g[1][1])
                    else:
                        p = tuple(u ** 3 * cur[k] + 3 * u * u * t * g[1][k] + 3 * u * t * t * g[2][k] + t ** 3 * g[3][k] for k in (0, 1))
                    if y0 <= p[1] <= y1:
                        xs.append(p[0])
                cur = g[-1]
        return max(xs)

    def stem_x(name):              # axis of the stem of r, l and t: the middle of the glyph at half the x-height
        xs = []
        for start, segs in G[name][1].contours:
            cur = start
            for g in segs:
                p, q = cur, g[-1]
                if g[0] == "line" and (p[1] - XM) * (q[1] - XM) < 0:
                    xs.append(p[0] + (XM - p[1]) * (q[0] - p[0]) / (q[1] - p[1]))
                cur = q
        return (min(xs) + max(xs)) / 2

    def caron_x(name, ytop):       # the caron of ď ľ ť Ľ: 70 units right of what the letter has at its height, in every weight
        left = min(p[0] for _, segs in m_caronalt(0, 0).contours for g in segs for p in g[1:])
        return x_right(name, ytop - 175, ytop) + 70 - left

    # ------------------------------------------------------------------ marks
    # On the capitals (caps) the marks above are flatter and nearer to the letter, so that accented capitals
    # take less height in headlines.
    def up(o, foot, caps, least=0):          # height o over the letter, for a mark whose foot is at `foot`: on the
        if not caps:                         # capitals 3/4 of the rise from the foot, but not under `least` (heavy
            return o                         # strokes would close up), and a third of the acute's gap lower
        return foot - 0.35 * (80 - 0.4 * S) + max((o - foot) * 0.75, min(o - foot, least))
    def m_grave(cx, y, caps=False): return ln((cx - 70, y + up(215, 80, caps)), (cx + 70, y + up(80, 80, caps)), cap=BUTT)
    def m_acute(cx, y, caps=False): return ln((cx - 70, y + up(80, 80, caps)), (cx + 70, y + up(215, 80, caps)), cap=BUTT)
    def m_chevron(cx, y, down, caps):        # caron (point down) or circumflex: a small v cut flat at both ends, as the letter V
        y0, y1 = y + up(75, 75, caps), y + up(210, 75, caps, S * 1.3)   # bottom and top of the mark
        a = 110                                   # half width of the centreline at the top
        yv = y0 + h - S * 0.6                     # the point runs past the bottom too, so it is cut flat
        ye = y1 + 60 * (y1 - y0) / 135
        k = (ye - yv) / (y1 - yv)
        o = bf.clip(stroke(rounded([(cx - a * k, ye), (cx, yv), (cx + a * k, ye)])), cx - 2 * a, y0, cx + 2 * a, y1)
        return o if down else o.transform(1, 0, 0, -1, 0, y0 + y1)
    def m_circ(cx, y, caps=False): return m_chevron(cx, y, False, caps)
    def m_caron(cx, y, caps=False): return m_chevron(cx, y, True, caps)
    def m_tilde(cx, y, caps=False, a=150):    # a: half the width
        y0, y1, rr = y + up(105, 105, caps), y + up(185, 105, caps, S * 0.75), a * 0.3
        return ln((cx - a, y0), (cx - a, y1), (cx, y1), (cx, y0), (cx + a, y0), (cx + a, y1),
                  radii=[0, rr, rr, rr, rr, 0], cap=BUTT)
    def m_macron(cx, y, caps=False): return ln((cx - 100, y + up(140, 80, caps)), (cx + 100, y + up(140, 80, caps)), cap=BUTT)
    def m_breve(cx, y, caps=False, a=125):    # a: half the width
        y0, y1 = y + up(100, 100, caps), y + up(200, 100, caps, S * 0.9)
        return ln((cx - a, y1), (cx - a, y0), (cx + a, y0), (cx + a, y1), radii=[0, 45, 45, 0], cap=BUTT)
    def m_dot(cx, y, caps=False): return circle(cx, y + up(140, 80, caps), d / 2)
    def m_dier(cx, y, caps=False):
        sp = max(90, (d + S * 0.4) / 2)          # the two dots never touch
        return union(m_dot(cx - sp, y, caps), m_dot(cx + sp, y, caps))
    def m_ring(cx, y, caps=False):               # only lower on the capitals: a flatter ring would close up
        a, y0, y1 = 70, y + up(90, 90, caps), y + up(230, 90, caps, 140)
        return ln((cx - a, y1), (cx + a, y1), (cx + a, y0), (cx - a, y0), radii=[35] * 4, closed=True)
    def m_dblacute(cx, y, caps=False):       # the two acutes a clear gap apart, measured across their strokes
        rise = up(215, 80, caps) - up(80, 80, caps)
        off = (S + max(S * 0.6, 40)) * math.hypot(140, rise) / rise / 2
        return union(m_acute(cx - off, y, caps), m_acute(cx + off, y, caps))
    def m_cedilla(cx, y):                    # a short neck turning softly into a bowl open to the left, down to the descender
        y1 = -30; a = (y1 - DB) / 2; s = 30
        return ln((cx, BT), (cx, y1), (cx + s + a, y1), (cx + s + a, DB), (cx - 45, DB), radii=[0, s, a, a, 0], cap=BUTT)
    def m_ogonek(cx, y):                     # a hook leaving the letter slanted as the comma, round at the descender, out to the right
        k = 0.5 / 1.45
        return ln((cx, BT), (cx - (BT - DB) * k, DB), (cx + 60, DB), radii=[0, 60, 0], cap=BUTT)
    def ogonek_x(name, bw):        # where the ogonek hangs: as the end of the right stem of A and a, under the stem of I and i
        return bw - h if name in ("A", "a") else bw / 2 if name in ("I", "i", "dotlessi") else bw * 0.78
    def top_x(name, bw):           # marks above: centred, but on L and l they start over the stem (the acute rises from it)
        if name == "J":            # and on J they sit over the stem, the only part that reaches the cap height (as on ĵ)
            return x_right("J", H * 0.8, H) - h
        return stem_x(name) + 60 if name in "Ll" else bw / 2
    # comma below and turned comma above (ģ): the comma of "," scaled down; the one below hangs from the middle
    # of its top end at the attachment point (under the stem of r l t T it leaves from the stem), the turned one
    # is centred on it and slanted the other way as the opening quotes; at most to 3/4, less in the heavy
    # weights so that the comma below ends at the descenders
    cxs = [p[0] for _, segs in G["comma"][1].contours for g in segs for p in g[1:]]
    cys = [p[1] for _, segs in G["comma"][1].contours for g in segs for p in g[1:]]
    kc = min(0.75, (h - DB - 40) / (max(cys) - min(cys)))
    cm = (min(cxs) + max(cxs)) / 2
    tops = sorted(set(p for _, segs in G["comma"][1].contours for g in segs for p in g[1:]), key=lambda p: p[1])[-2:]
    ct = (tops[0][0] + tops[1][0]) / 2         # the middle of the top end of the comma
    def m_commabelow(cx, y): return G["comma"][1].transform(kc, 0, 0, kc, cx - kc * ct, -40 - kc * max(cys))
    def m_commaturned(cx, y): return G["comma"][1].transform(-kc, 0, 0, kc, cx + kc * cm, y + 90 - kc * min(cys))
    def m_caronalt(cx, y):                   # caron of ď ľ ť Ľ: a short straight stroke, about 10 degrees off upright,
        L, k = 150, 0.176                    # so that it does not read as the apostrophe (19 degrees, longer)
        return ln((cx + L / 2 * k, y), (cx - L / 2 * k, y - L), cap=BUTT)

    # Combining marks: zero-width glyphs drawn left of the origin, over the centre of the
    # previous lowercase letter (where renderers without mark positioning leave them).
    # Accented letters use them as components; their anchors drive the mark features.
    mx = -(w + 2 * bf.SB) / 2 - bf.SB          # centre of the marks, before the sidebearing shift
    def mark(name, outline, attach):
        ys = [p[1] for _, segs in outline.contours for g in segs for p in g[1:]]
        G[name] = (-2 * bf.SB, outline)                                       # zero advance
        bf.MARKS.add(name)
        bf.ANCHORS[name] = ([("_top", mx, 0), ("top", mx, max(ys))] if attach == "top" else
                            [("_bottom", mx, 0), ("bottom", mx, min(ys))] if attach == "bottom" else [("_ogonek", mx, 0)])
    ABOVE, BELOW = {}, {}
    for name, cp, fn, attach in [
            ("gravecomb", 0x300, m_grave, "top"), ("acutecomb", 0x301, m_acute, "top"),
            ("circumflexcomb", 0x302, m_circ, "top"), ("tildecomb", 0x303, m_tilde, "top"),
            ("macroncomb", 0x304, m_macron, "top"), ("brevecomb", 0x306, m_breve, "top"),
            ("dotaccentcomb", 0x307, m_dot, "top"), ("dieresiscomb", 0x308, m_dier, "top"),
            ("ringcomb", 0x30A, m_ring, "top"), ("hungarumlautcomb", 0x30B, m_dblacute, "top"),
            ("caroncomb", 0x30C, m_caron, "top"), ("commaturnedabovecomb", 0x312, m_commaturned, "top"),
            ("commaaccentcomb", 0x326, m_commabelow, "bottom"),
            ("cedillacomb", 0x327, m_cedilla, "bottom"), ("ogonekcomb", 0x328, m_ogonek, "ogonek")]:
        mark(name, fn(mx, 0), attach)
        reg(name, chr(cp))
        (ABOVE if attach == "top" else BELOW)[cp] = name
        if attach == "top" and cp != 0x312:                                   # ģ has no capital with a mark above
            mark(name + ".case", fn(mx, 0, caps=True), attach)
    G["caroncomb.alt"] = (-2 * bf.SB, m_caronalt(mx, 0))
    bf.MARKS.add("caroncomb.alt")
    # a narrower tilde and breve for the narrow letters (Ĩ ĩ Ĭ ĭ), so that a run of them does not touch
    for name, fn in [("tildecomb.narrow", m_tilde), ("brevecomb.narrow", m_breve)]:
        mark(name, fn(mx, 0, a=90), "top")
        mark(name + ".case", fn(mx, 0, caps=True, a=90), "top")

    # dotted circle: shapers show it under a combining mark that has no letter to sit on.
    # Twelve dots every 30 degrees (sqrt only, so the points are the same on every platform).
    rc, s3 = XH * 0.4, math.sqrt(3) / 2
    put("dottedcircle", w, *[circle(w / 2 + rc * cx, XH / 2 + rc * cy, S * 0.4)
                             for cx, cy in [(1, 0), (s3, 0.5), (0.5, s3), (0, 1), (-0.5, s3), (-s3, 0.5),
                                            (-1, 0), (-s3, -0.5), (-0.5, -s3), (0, -1), (0.5, -s3), (s3, -0.5)]],
        chars="◌")
    bf.ANCHORS["dottedcircle"] = [("top", w / 2, XH), ("bottom", w / 2, 0), ("ogonek", w * 0.78, 0)]

    ASCENDERS = set("bdfhklt")

    # dotless j, needed under marks: the skeleton of the j without the dot
    jw, (jpart,) = bf.SKEL["j"]
    G["dotlessj"] = (jw, union(stroke(rounded(*jpart))))
    reg("dotlessj", "ȷ")

    def base_name(ch):
        return {"i": "dotlessi", "j": "dotlessj"}.get(ch, ch)

    def compose(ch):
        dec = unicodedata.decomposition(ch).split()
        if not dec or dec[0].startswith("<"):
            return False
        base = chr(int(dec[0], 16))
        marks = [int(x, 16) for x in dec[1:]]
        if base not in G and base_name(base) not in G:
            return False
        # Latvian letters take a comma below instead of the cedilla of their decomposition,
        # and ģ a turned comma above
        if base in "GKLNRklnr":
            marks = [0x326 if m == 0x327 else m for m in marks]
        elif base == "g":
            marks = [0x312 if m == 0x327 else m for m in marks]
        # caron on d, l, t (and capital L) is drawn as a small vertical apostrophe on the right
        vertical_caron = 0x30C in marks and base in "dltL"
        above = any(m in ABOVE for m in marks)
        bname = base_name(base) if (above and not vertical_caron) else base
        if bname not in G:
            return False
        bw = G[bname][0]                               # as wide as the base: wider marks stick out
        top = H if base.isupper() else (T + h if base in ASCENDERS else XH)
        case = ".case" if base.isupper() else ""       # the capitals have their own marks above
        comps = [(bname, 0, 0)]                        # (glyph, x offset, y offset)
        for m in marks:
            if m == 0x30C and vertical_caron:
                ytop = T + h if base in "dlL" else XT + (T - XT) * 0.6 + h
                if base == "L":
                    ytop = T + h
                x = caron_x(bname, ytop)
                comps.append(("caroncomb.alt", x - mx, ytop))
                bw = max(bw, x)                        # half the caron sticks out into the sidebearing
            elif m in (0x303, 0x306) and bname in ("I", "dotlessi"):
                # the narrow tilde or breve, and room for it, so that a run of these letters does not touch
                need = 2 * 90 + S + max(S * 0.5, 30) - 2 * bf.SB
                if need > bw:
                    comps[0] = (bname, (need - bw) / 2, 0)
                    bw = need
                comps.append(({0x303: "tildecomb.narrow", 0x306: "brevecomb.narrow"}[m] + case, bw / 2 - mx, top))
            elif m in ABOVE:
                comps.append((ABOVE[m] + case, top_x(bname, bw) - mx, top))
            elif m in BELOW:
                cx = ogonek_x(bname, bw) if m == 0x328 else stem_x(bname) if m == 0x326 and bname in "rlt" else bw / 2
                comps.append((BELOW[m], cx - mx, 0))
            else:
                return False
        name = "uni%04X" % ord(ch)
        G[name] = (bw, bf.Outline())
        bf.COMPONENTS[name] = comps
        reg(name, ch)
        return True

    # every precomposed letter of Latin-1 Supplement and Latin Extended-A, Romanian S/T with
    # comma below, and the W and Y accents of GF Latin Core
    for cp in [*range(0xC0, 0x180), *range(0x218, 0x21C), *range(0x1E80, 0x1E86), 0x1EF2, 0x1EF3]:
        ch = chr(cp)
        if unicodedata.category(ch).startswith("L") and ch not in bf.CHARS_ALL():
            compose(ch)

    # anchors where the marks attach to the base letters (the positions compose() uses, but for the comma of
    # ŗ ļ ț under the stem: the bottom anchor stays in the centre, where the cedilla of l and t attaches)
    for b in [*"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz", "dotlessi", "dotlessj"]:
        bw = G[b][0]
        top = H if b.isupper() else (T + h if b in ASCENDERS else XH)
        bf.ANCHORS[b] = [("top", top_x(b, bw), top), ("bottom", bw / 2, 0), ("ogonek", ogonek_x(b, bw), 0)]
    # d l t L take the vertical caron on their right, where ď ľ ť Ľ have it (ccmp swaps the mark)
    for b in "dltL":
        ytop = XT + (T - XT) * 0.6 + h if b == "t" else T + h
        bf.ANCHORS[b].append(("caron", caron_x(b, ytop), ytop))
    bf.ANCHORS["caroncomb.alt"] = [("_caron", mx, 0)]

    # ------------------------------------------------------- special letters
    def put1(name, width, *paths, ch=""):
        put(name, width, *paths, chars=ch)

    Dw, Dp = G["D"]
    put1("Eth", Dw + 80, shift(Dp, 80), ln((h, MI), (80 + h + 160, MI)), ch="ÐĐ")
    dw, dp = G["d"]
    # đ and ħ: a bar never thicker than in Regular, so that it stays clear of the bowl and of the arch
    yb = XH + (T - XH) * 0.55
    bar = lambda x0, x1: bf.stroke(rounded([(x0 - h, yb), (x1 + h, yb)]), BUTT, min(S, 70))
    put1("dcroat", dw + 60, dp, bar(dw - h - 170, dw - h + 60), ch="đ")
    Hw, Hp = G["H"]
    yh = MI + (T - MI) * 0.55
    put1("Hbar", Hw + 120, shift(Hp, 60), ln((h, yh), (Hw + 120 - h, yh)), ch="Ħ")
    hw, hp = G["h"]
    put1("hbar", hw + 70, shift(hp, 70), bar(h, 70 + h + 170), ch="ħ")
    Iw, Ip = G["I"]; Jw, Jp = G["J"]
    put1("IJ", Iw + Jw + H / 8, Ip, shift(Jp, Iw + H / 8), ch="Ĳ")
    iw, ip = G["i"]; jw2, jp = G["j"]
    put1("ij", iw + jw2 + 2 * bf.SB, ip, shift(jp, iw + 2 * bf.SB), ch="ĳ")     # spaced as i followed by j
    kw = w
    put1("kgreenlandic", kw, ln((h, BT), (h, XT)), ln((h, XM), (kw - h, XM), (kw - h, XT), radii=[0, r, 0]),
         ln((kw - h - r, XM), (kw - h, XM), (kw - h, BT), radii=[0, r, 0]), ch="ĸ")
    Lw, Lp = G["L"]
    put1("Ldot", Lw, Lp, circle(Lw * 0.55, MI, d / 2), ch="Ŀ")
    lw, lp = G["l"]
    lx = S + max(S, 40) + d / 2                 # the dot of ŀ: half the height of the l, one stroke from the stem
    put1("ldot", max(lw, lx + d / 2), lp, circle(lx, MI, d / 2), ch="ŀ")
    put1("Lslash", Lw + 80, shift(Lp, 80), ln((h, MI - 90), (80 + h + 160, MI + 90)), ch="Ł")
    put1("lslash", lw + 80, shift(lp, 80), ln((h, yb - 90), (80 + h + 160, yb + 90)), ch="ł")
    nw, np_ = G["n"]; qw, qp = G["quoteright"]
    put1("napostrophe", nw + qw + 60, qp, shift(np_, qw + 60), ch="ŉ")
    L, R = h, W - h
    DBc = -round(H * 0.22) + h
    put1("Eng", W, ln((L, BT), (L, T), (R, T), (R, DBc), (W / 2, DBc), radii=[0, r, r, r, 0]), ch="Ŋ")
    lR = w - h
    put1("eng", w, ln((h, BT), (h, XT), (lR, XT), (lR, DB), (w / 2, DB), radii=[0, r, r, r, 0]), ch="ŋ")
    Tw, Tp = G["T"]
    put1("Tbar", Tw, Tp, ln((W * 0.3, MI), (W * 0.7, MI)), ch="Ŧ")
    tw, tp = G["t"]
    tx0, tx1 = x_extent("t")
    put1("tbar", tw, tp, ln((tx0 + h, XM), (tx1 - h, XM)), ch="ŧ")             # the bar as long as the crossbar
    fw = w * 0.6; sf = fw * 0.38
    put1("longs", fw, ln((fw - h, T), (sf, T), (sf, BT), radii=[0, r, 0]), ch="ſ")

    # ligatures and Nordic letters
    Wa = W * 0.62; W2 = W * 1.32
    put1("AE", W2, ln((L, BT), (L, T), (W2 - h, T), radii=[0, r, 0]), ln((Wa, T), (Wa, BT)),
         ln((L, MI), (W2 - h - 40, MI)), ln((Wa, BT), (W2 - h, BT)), ch="Æ")
    put1("OE", W2, ln((Wa, T), (L, T), (L, BT), (Wa, BT), radii=[0, r, r, 0]), ln((Wa, T), (Wa, BT)),
         ln((Wa, T), (W2 - h, T)), ln((Wa, MI), (W2 - h - 40, MI)), ln((Wa, BT), (W2 - h, BT)), ch="Œ")
    aw, ap = G["a"]; ew, ep = G["e"]; ow, op_ = G["o"]
    # æ: the a as it is and the e, the stem of the a and the left side of the e one stroke; the top and the
    # bottom run straight over the joint, so only the counters are round there. In the light weights that
    # corner is tighter than in the e: with the full radius a hole opens between the curve and the joint
    jx, je, rj = aw - h, aw - S + ew - h, min(r, 2 * S)     # shared stem, right end of the e, inner corner
    put1("ae", aw + ew - S, ap,
         ln((je, XM), (je, XT), (jx, XT), (jx, BT), (je, BT), radii=[0, r, rj, rj, 0]), ln((jx, XM), (je, XM)),
         ln((jx, XT), (jx + rj, XT), cap=BUTT), ln((jx, BT), (jx + rj, BT), cap=BUTT), ch="æ")
    put1("oe", ow + ew - S, op_, shift(ep, ow - S), ch="œ")
    put1("Thorn", W, ln((L, BT), (L, T)), ln((L, H * 0.8), (R, H * 0.8), (R, H * 0.25), (L, H * 0.25), radii=[0, r, r, 0], closed=True), ch="Þ")
    put1("thorn", w, ln((h, DB), (h, T)), ln((h, XT), (lR, XT), (lR, BT), (h, BT), radii=[0, r, r, 0], closed=True), ch="þ")
    # ð: the bowl of the o whose right side runs on as a straight ascender leaning to the left (a sharp
    # corner where they meet), trimmed flush with the cap height as in V, crossed by a short level bar,
    # never thicker than in Regular and low enough for the ascender to show above it
    eslope = (lR - w * 0.5) / (H + S - XT)
    eshift = h * (1 + eslope - math.hypot(1, eslope))       # so the edge of the ascender meets the corner
    ex0, ex1 = lR + eshift, w * 0.5 + eshift                # foot (the top right corner) and top of the ascender
    et = min(S, 70)
    eyb = min((XH + h + H) / 2, H - 46 - et / 2)
    exb = ex0 + (ex1 - ex0) * (eyb - XT) / (H + S - XT)    # where the bar crosses the ascender
    put1("eth", w, ln((h, XT), (lR, XT), (lR, BT), (h, BT), radii=[r, 0, r, r], closed=True),
         bf.clip(ln((ex0 + 2 * S * eslope, XT - 2 * S), (ex1, H + S)), -H, XT - h, lR + h, H),
         bf.stroke(rounded([(exb - w * 0.22 - h, eyb), (exb + w * 0.22 + h, eyb)]), BUTT, et), ch="ð")
    ym = (T + BT) * 0.55
    put1("germandbls", w, ln((h, BT), (h, T), (lR, T), (lR, ym), (w / 2, ym), radii=[0, r, r, r, 0]),
         ln((lR - r, ym), (lR, ym), (lR, BT), (w * 0.45, BT), radii=[0, r, r, 0]), ch="ß")
    # capital sharp s: the construction of the ß in the caps box
    put1("Germandbls", W, ln((L, BT), (L, T), (R, T), (R, ym), (W / 2, ym), radii=[0, r, r, r, 0]),
         ln((R - r, ym), (R, ym), (R, BT), (W * 0.45, BT), radii=[0, r, r, 0]), ch="ẞ")
    # anchors on these letters too, so that a combining mark typed after them sits in place (ǽ, ǿ ...)
    for b in ["AE", "Eth", "Oslash", "Thorn", "Germandbls", "Hbar", "Lslash", "Eng", "OE", "Tbar", "ae", "eth",
              "oslash", "thorn", "germandbls", "dcroat", "hbar", "kgreenlandic", "lslash", "eng", "oe", "tbar", "longs"]:
        bw = G[b][0]
        tall = b in ("eth", "thorn", "germandbls", "dcroat", "hbar", "lslash", "tbar", "longs")
        top = H if b[0].isupper() else (T + h if tall else XH)
        bf.ANCHORS[b] = [("top", bw / 2, top), ("bottom", bw / 2, 0), ("ogonek", bw * 0.78, 0)]

    # ------------------------------------------------- small figures (superscripts, fractions)
    def small(name, scale, dx, dy, sw):
        width, parts = bf.SKEL[name]
        res = []
        for part in parts:
            pts, rad, closed = (tuple(part) + (None, False))[:3] if len(part) < 3 else part
            pts2 = [(x * scale + dx, y * scale + dy) for x, y in pts]
            rad2 = [x * scale for x in rad] if rad else None
            res.append(stroke(rounded(pts2, rad2, closed), width=sw))
        return width * scale, union(*res)

    sw = S * 0.85                                # stroke of the small figures
    def fitted(name, y0, y1):                  # the figure scaled so that its outline fills y0..y1, its ink from x 0
        s = (y1 - y0 - sw) / (T - BT)
        dx, dy = sw / 2 - h * s, y0 + sw / 2 - BT * s
        wd, p = small(name, s, dx, dy, sw)
        if name in bf.CUT:                       # a skeleton run on past its zone is cut there, as at full size
            p = bf.clip(p, -10 * H, y0, 10 * H, y1)
        return wd + 2 * dx, p
    for nm, ch in [("one", "¹"), ("two", "²"), ("three", "³")]:
        wd, p = fitted(nm, MI, H)
        put1(nm + "superior", wd, p, ch=ch)
    for nm in ["zero", "four", "five", "six", "seven", "eight", "nine"]:
        wd, p = fitted(nm, MI, H)
        put1(nm + "superior", wd, p, ch={"zero": "⁰", "four": "⁴", "five": "⁵", "six": "⁶",
                                            "seven": "⁷", "eight": "⁸", "nine": "⁹"}[nm])
    # fractions: the slash of ⁄; numerator and denominator keep the same clear gap from it where they
    # meet, at half the height, so the whole is symmetric about the centre of the slash
    sl = W * 0.4 - 2 * h                                   # horizontal run of the slash
    hs = h * math.hypot(sl, H - S) / (H - S)               # half the slash thickness, measured horizontally
    gap = max(S * 1.5, 50)                                 # never below 50 units, for the light weights
    def xb(o):
        xs = [p[0] for _, segs in o.contours for g in segs for p in g[1:]]
        return min(xs), max(xs)
    for num, den, ch in [("one", "four", "¼"), ("one", "two", "½"), ("three", "four", "¾")]:
        npth = fitted(num, MI, H)[1]
        dpth = fitted(den, 0, MI)[1]
        (n0, n1), (d0, d1) = xb(npth), xb(dpth)
        xc = n1 - n0 + gap + hs                            # centre of the slash, from the left of the numerator
        slash = bf.flush((xc - sl / 2, BT), (xc + sl / 2, T))
        (s0, s1) = xb(slash)
        left = min(0, s0)                                  # the foot of the slash can pass the numerator
        right = max(xc + hs + gap + d1 - d0, s1)
        put1(num + "_" + den, right - left, shift(npth, -n0 - left), shift(dpth, xc + hs + gap - d0 - left),
             shift(slash, -left), ch=ch)
    # ⁄ itself: with the 40 unit sidebearings of the numerators and denominators (frac), the same gap
    tight_f = gap - 40 - bf.SB
    put1("fraction", 2 * (tight_f + hs), bf.flush((tight_f + hs - sl / 2, BT), (tight_f + hs + sl / 2, T)), ch="⁄")
    # ordinals
    aw2, ap2 = small("a", 0.55, 0, H * 0.42, sw)
    put1("ordfeminine", aw2, ap2, ln((h, H * 0.3), (aw2 - h, H * 0.3)), ch="ª")
    ow2, op2 = small("o", 0.55, 0, H * 0.42, sw)
    put1("ordmasculine", ow2, op2, ln((h, H * 0.3), (ow2 - h, H * 0.3)), ch="º")

    # figures for the OpenType features: numerators (the superiors) and denominators (the same
    # small figures on the baseline, as in ½ ¼ ¾) with a 40 unit sidebearing; tabular figures
    # all as wide as the zero, with the figure centred
    tight = 40 - bf.SB
    for nm in ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]:
        wd, p = fitted(nm, 0, MI)
        G[nm + ".dnom"] = (wd + 2 * tight, shift(p, tight))
        G[nm + ".numr"] = (wd + 2 * tight, bf.Outline())
        bf.COMPONENTS[nm + ".numr"] = [(nm + "superior", tight, 0)]
        x0, x1 = x_extent(nm)
        G[nm + ".tf"] = (G["zero"][0], bf.Outline())
        bf.COMPONENTS[nm + ".tf"] = [(nm, (G["zero"][0] - x0 - x1) / 2, 0)]

    # brackets for all-capital text (case): they reach below the baseline, so raise them
    # to sit centred on the capitals
    for nm in ["parenleft", "parenright", "bracketleft", "bracketright", "braceleft", "braceright"]:
        G[nm + ".case"] = (G[nm][0], bf.Outline())
        bf.COMPONENTS[nm + ".case"] = [(nm, 0, H * 0.06)]

    # i with ogonek and no dot, for a mark above it (ccmp)
    iw = G["dotlessi"][0]
    G["iogonek.dotless"] = (iw, bf.Outline())
    bf.COMPONENTS["iogonek.dotless"] = [("dotlessi", 0, 0), ("ogonekcomb", ogonek_x("dotlessi", iw) - mx, 0)]

    # ------------------------------------------------------- Latin-1 symbols
    cw, cp_ = G["c"]
    put1("cent", cw, cp_, ln((cw / 2, -80), (cw / 2, XH + 80), cap=BUTT), ch="¢")
    cx, cy, a = w / 2, MI, w * 0.22
    put1("currency", w, ln((cx - a, cy + a), (cx + a, cy + a), (cx + a, cy - a), (cx - a, cy - a), radii=[a * 0.5] * 4, closed=True),
         *[ln((cx + sx * a * 0.85, cy + sy * a * 0.85), (cx + sx * a * 1.6, cy + sy * a * 1.6), cap=BUTT)   # spokes from the ring
           for sx in (-1, 1) for sy in (-1, 1)], ch="¤")
    Yw, Yp = G["Y"]
    # ¥: under the arms of the Y there is no room for two full bars in the heavy weights: there they get a little
    # thinner, and stay at least 40 units apart
    yt = min(S, 82); y1 = MI * 0.62; y2 = min(MI * 0.3, y1 - yt - 40)
    put1("yen", Yw, Yp, *[stroke(rounded([(W * 0.25 - h, y), (W * 0.75 + h, y)]), BUTT, yt) for y in (y1, y2)], ch="¥")
    sw_ = W * 0.6; rs = r * 0.55; L1, R1 = h, sw_ - h
    y1, y2, y3, y4 = T, H * 0.62, H * 0.38, BT
    put1("section", sw_, ln((R1, y1), (L1, y1), (L1, y2), (R1, y2), (R1, y3 - 40), radii=[0, rs, rs, rs, 0]),
         ln((L1, y2 + 40), (L1, y3), (R1, y3), (R1, y4), (L1, y4), radii=[0, rs, rs, rs, 0]), ch="§")
    # spacing accents: the combining mark, centred in a 300 wide glyph
    for nm, mark, ch in [("dieresis", "dieresiscomb", "¨"), ("macron", "macroncomb", "¯"), ("acute", "acutecomb", "´"),
                         ("grave", "gravecomb", "`"),
                         ("cedilla", "cedillacomb", "¸"), ("breve", "brevecomb", "˘"), ("dotaccent", "dotaccentcomb", "˙"),
                         ("ring", "ringcomb", "˚"), ("ogonek", "ogonekcomb", "˛"), ("tilde", "tildecomb", "˜"),
                         ("hungarumlaut", "hungarumlautcomb", "˝"), ("caron", "caroncomb", "ˇ"),
                         ("circumflex", "circumflexcomb", "ˆ")]:
        G[nm] = (300, bf.Outline())
        bf.COMPONENTS[nm] = [(mark, 150 - mx, 0 if mark in BELOW.values() else H - 90)]
        reg(nm, ch)

    def framed(letter, name, ch):
        bw0, bp0 = G[letter]
        k = 0.5; inner = bp0.transform(k, 0, 0, k, (W - bw0 * k) / 2, H * 0.25)
        put1(name, W, ln((L, T), (R, T), (R, BT), (L, BT), radii=[r] * 4, closed=True), inner, ch=ch)
    framed("C", "copyright", "©")
    # ®: small and raised as ™, its top on the cap height
    fs = H * 0.55; fw = min(S * 0.85, fs * 0.13)    # a small sign: the weight stays light enough for the R to breathe
    frame = stroke(rounded([(fw / 2, H - fw / 2), (fs - fw / 2, H - fw / 2), (fs - fw / 2, H - fs + fw / 2),
                            (fw / 2, H - fs + fw / 2)], [r * 0.55] * 4, True), width=fw)
    rk = 0.55 * 0.55                               # the R inside, as the C in ©, lighter than the frame
    put1("registered", fs, frame, small("R", rk, (fs - W * rk) / 2, H - fs + (fs - H * rk) / 2, min(S * 0.5, fs * 0.09))[1], ch="®")
    na = w * 0.36                                  # ¬ as wide as the minus
    put1("logicalnot", w, ln((w / 2 - na, AX + 80), (w / 2 + na, AX + 80), (w / 2 + na, AX - 80)), ch="¬")
    # ±: a plus over a bar, the pair centred on the axis of the lowercase
    pw = w; pc = pw / 2; pa = pw * 0.28; pg = max(S * 0.8, 60)
    yp = AX + pg / 2 + h; yb = yp - pa - pg - S
    put1("plusminus", pw, ln((pc - pa, yp), (pc + pa, yp)), ln((pc, yp - pa), (pc, yp + pa)),
         ln((pc - pa, yb), (pc + pa, yb)), ch="±")
    uw, up = G["u"]
    put1("mu", uw, up, ln((h, DB), (h, BT + r)), ch="µμ")       # the descender ends inside the stem of the u
    # ¶: two stems and a filled bowl (the outer edge of the loop of the bowl)
    bowl = stroke(rounded([(W * 0.45, T), (h, T), (h, MI), (W * 0.45, MI)], [0, r * 0.7, r * 0.7, 0], True))
    outer = max(bowl.contours, key=lambda c: max(p[0] for g in c[1] for p in g[1:]) - min(p[0] for g in c[1] for p in g[1:]))
    put1("paragraph", W * 0.7, ln((W * 0.45, BT), (W * 0.45, T)), ln((W * 0.7 - h, BT), (W * 0.7 - h, T)),
         bf.Outline([outer]), ch="¶")
    reg("hyphen", "‐‑")             # hyphen, non-breaking hyphen; no soft hyphen (U+00AD)

    # --------------------------------------------------- general punctuation
    cmw, cmp = G["comma"]                       # low quotes: the comma, single and double
    put1("quotesinglbase", cmw, cmp, ch="‚")
    put1("quotedblbase", cmw * 2.5, cmp, shift(cmp, cmw * 1.5), ch="„")
    # † ‡: hung from the cap height down to near half the x-height, smaller than the letters
    dg = W * 0.42; d0 = XH * 0.45; dh = T - d0
    put1("dagger", dg, ln((dg / 2, d0), (dg / 2, T)), ln((h, d0 + dh * 0.68), (dg - h, d0 + dh * 0.68)), ch="†")
    put1("daggerdbl", dg, ln((dg / 2, d0), (dg / 2, T)), ln((h, d0 + dh * 0.75), (dg - h, d0 + dh * 0.75)),
         ln((h, d0 + dh * 0.3), (dg - h, d0 + dh * 0.3)), ch="‡")
    pcw, pcp = G["percent"]
    # ‰: the % with a copy of its lower zero on the right, a clear gap of one stroke (at least 40 units) away
    sq = H * 0.3
    dx = sq + h + max(S, 40)
    put1("perthousand", pcw + dx, pcp, ln((pcw - sq + dx, BT + sq), (pcw - h + dx, BT + sq), (pcw - h + dx, BT), (pcw - sq + dx, BT),
                                         radii=[r * 0.3] * 4, closed=True), ch="‰")
    put1("minute", 120, ln((90, T), (40, T - 200), cap=BUTT), ch="′")
    # ″: two ′ a clear gap apart, measured across their strokes as in the double acute
    po = max(100, (S + max(S * 0.6, 40)) * math.hypot(50, 200) / 200)
    put1("second", 120 + po, *[ln((x + 90, T), (x + 40, T - 200), cap=BUTT) for x in (0, po)], ch="″")
    # ™: the T and the M of the font scaled by the same factor, their tops on the cap height, spaced as the letters
    tmT, tmM = small("T", 0.42, 0, 0, S * 0.85)[1], small("M", 0.42, 0, 0, S * 0.85)[1]
    (t0, t1), (m0, m1) = xb(tmT), xb(tmM)
    tmy = H - max(p[1] for _, segs in tmT.contours for g in segs for p in g[1:])
    tmx = t1 - t0 + 2 * bf.SB * 0.42 - m0                  # x offset of the M
    put1("trademark", tmx + m1, shift(tmT, -t0, tmy), shift(tmM, tmx, tmy), ch="™")

    # spaces
    for nm, width, chs in [("enspace", 500, "  "), ("emspace", 1000, "  "), ("thinspace", 200, "  "),
                           ("hairspace", 100, " "), ("figurespace", w + 2 * bf.SB, " "), ("punctspace", d, " ")]:
        G[nm] = (width - 2 * bf.SB, bf.Outline()); reg(nm, chs)

    # ------------------------------------------------------------ arrows
    # 1.2 caps boxes long, the head reaching 0.33 of the box above and below the shaft: the letters are wide, so
    # arrows only as long as the cap height would look small beside them
    aw_ = W * 1.2; ac = aw_ / 2; hd = W * 0.33
    uw = 2 * hd + S                           # box of the vertical arrows, as wide as their head
    # the shaft ends flat at the point of the head, which covers it (a square end would stick out of the point)
    put1("arrowright", aw_, ln((0, MI), (aw_ - h, MI), cap=BUTT), ln((aw_ - h - hd, MI + hd), (aw_ - h, MI), (aw_ - h - hd, MI - hd)), ch="→")
    put1("arrowleft", aw_, ln((h, MI), (aw_, MI), cap=BUTT), ln((h + hd, MI + hd), (h, MI), (h + hd, MI - hd)), ch="←")
    put1("arrowup", uw, ln((uw / 2, 0), (uw / 2, T), cap=BUTT), ln((uw / 2 - hd, T - hd), (uw / 2, T), (uw / 2 + hd, T - hd)), ch="↑")
    put1("arrowdown", uw, ln((uw / 2, BT), (uw / 2, H), cap=BUTT), ln((uw / 2 - hd, BT + hd), (uw / 2, BT), (uw / 2 + hd, BT + hd)), ch="↓")
    put1("arrowboth", aw_, ln((h, MI), (aw_ - h, MI), cap=BUTT), ln((aw_ - h - hd, MI + hd), (aw_ - h, MI), (aw_ - h - hd, MI - hd)),
         ln((h + hd, MI + hd), (h, MI), (h + hd, MI - hd)), ch="↔")

    # ------------------------------------------------------------ math
    mw = w; mc = mw / 2; ma = mw * 0.36
    eqw, eqp = G["equal"]
    put1("notequal", eqw, eqp, ln((mc - ma * 0.5, AX - ma), (mc + ma * 0.5, AX + ma), cap=BUTT), ch="≠")
    lsw, lsp = G["less"]; gtw, gtp = G["greater"]
    put1("lessequal", lsw, lsp.transform(1, 0, 0, 1, 0, 70), ln((mc - ma, AX - ma - 40), (mc + ma, AX - ma - 40)), ch="≤")
    put1("greaterequal", gtw, gtp.transform(1, 0, 0, 1, 0, 70), ln((mc - ma, AX - ma - 40), (mc + ma, AX - ma - 40)), ch="≥")
    tlw, tlp = G["asciitilde"]
    # ≈: two flatter waves of the ~, one above the other with a clear gap
    wx, wa = tlw / 2, tlw * 0.36                # centre and half width of the ~
    tw2 = wa * 0.66 * 0.6; ra = min(r * 0.3, tw2 / 2)
    def wave(y):
        return ln((wx - wa, y - tw2 / 2), (wx - wa, y + tw2 / 2), (wx, y + tw2 / 2), (wx, y - tw2 / 2),
                  (wx + wa, y - tw2 / 2), (wx + wa, y + tw2 / 2), radii=[0, ra, ra, ra, ra, 0])
    ay = tw2 / 2 + h + max(S * 0.4, 28)
    put1("approxequal", tlw, wave(AX + ay), wave(AX - ay), ch="≈")
    # ∞: two loops rounded as the o, together as tall as 0.8 of the x-height, on the axis of the lowercase
    iq = XH * 0.8 - S                            # height of a loop between the centrelines
    iw = iq * 1.1; ir = min(r, iq / 2); ic = h + iw   # width of a loop, corner radius, the shared side
    put1("infinity", 2 * iw + S, ln((h, AX + iq / 2), (ic, AX + iq / 2), (ic, AX - iq / 2), (h, AX - iq / 2), radii=[ir] * 4, closed=True),
         ln((ic, AX), (ic, AX + iq / 2), (ic + iw, AX + iq / 2), (ic + iw, AX - iq / 2), (ic, AX - iq / 2), (ic, AX),
            radii=[0] + [ir] * 4 + [0]), ch="∞")           # right loop left open on the shared side
    # the point at the bottom is trimmed flush with the baseline, as in V
    put1("radical", W * 0.8, bf.clip(ln((h, MI), (W * 0.22, MI), (W * 0.38, BT - S * 0.6), (W * 0.52, T), (W * 0.8 - h, T)),
                                     -H, 0, 2 * H, 2 * H), ch="√")
    put1("partialdiff", w, ln((h, XT), (lR, XT), (lR, BT), (h, BT), radii=[r] * 4, closed=True),
         ln((lR, XM), (lR, T), (h + 40, T), radii=[0, r, 0]), ch="∂")
    put1("summation", W * 0.8, ln((W * 0.8 - h, T), (h, T), (W * 0.45, MI), (h, BT), (W * 0.8 - h, BT)), ch="∑")
    put1("product", W, ln((L, BT), (L, T), (R, T), (R, BT)), ch="∏")
    put1("increment", W, ln((W / 2, T), (L, BT), (R, BT), (W / 2, T)), ch="∆")
    put1("Omega", W, ln((L, BT), (W * 0.3, BT), (W * 0.3, H * 0.3), (L, H * 0.3), (L, T), (R, T), (R, H * 0.3), (W * 0.7, H * 0.3), (W * 0.7, BT), (R, BT),
                        radii=[0, 0, 0, r * 0.5, r, r, r * 0.5, 0, 0, 0]), ch="ΩΩ")
    put1("pi", w, ln((h, XT), (lR, XT)), ln((w * 0.28, XT), (w * 0.28, BT)), ln((w * 0.72, XT), (w * 0.72, BT)), ch="π")
    put1("lozenge", W * 0.8, ln((W * 0.4, T), (h, MI), (W * 0.4, BT), (W * 0.8 - h, MI), closed=True), ch="◊")
    put1("estimated", W, ln((L, MI), (R, MI), (R, T), (L, T), (L, BT), (R, BT), radii=[0, 0, r, r, r, 0]), ch="℮")
    # №: the small o with its top level with the top of the N, one stroke (at least 40) after it, over a bar as wide as it
    no = small("o", 0.6, 0, 0, S * 0.85)[1]
    o0, o1 = xb(no)
    nx, ny = W + max(S, 40) - o0, H - max(p[1] for _, segs in no.contours for g in segs for p in g[1:])
    put1("numero", nx + o1, G["N"][1], shift(no, nx, ny), ln((nx + o0 + h, ny - H * 0.12), (nx + o1 - h, ny - H * 0.12)), ch="№")
    # more currency: rupee, ruble, bitcoin, lira
    put1("lira", W * 0.8, *[G["sterling"][1]], ch="₤")
    # ₩: two bars, one stroke (at least 70 units) above and below the middle, that stick out 60 units on both sides of the W
    wy = max(70, S)
    put1("won", W + 120, shift(G["W"][1], 60), *[ln((h, y), (W + 120 - h, y)) for y in (MI - wy, MI + wy)], ch="₩")
    Pw, Pp = G["P"]
    # ₽: the P, its bowl closing to the left past the stem as the bar under it does
    put1("ruble", Pw + 60, shift(Pp, 60), ln((h, MI), (60 + h, MI)), ln((h, H * 0.25), (60 + h + 300, H * 0.25)), ch="₽")
    Bw, Bp = G["B"]
    # ₿: the B with two short ticks that stick out above and below it, from inside its top and bottom strokes
    put1("bitcoin", Bw, Bp, *[ln((x, T), (x, H + 80), cap=BUTT) for x in (W * 0.3, W * 0.55)],
         *[ln((x, BT), (x, -80), cap=BUTT) for x in (W * 0.3, W * 0.55)], ch="₿")
    rw = W * 0.75
    # ₹: a bowl as the P's, narrower than the glyph, the leg leaving from its end; the top bar and a second bar
    # halving the bowl run past it to the right
    xb = rw * 0.62
    put1("rupee", rw, ln((h, T), (xb, T), (xb, MI), (h, MI), (rw - h, BT), radii=[0, r, r, 0, 0]),
         ln((h, T), (rw - h, T)), ln((h, (T + MI) / 2), (rw - h, (T + MI) / 2)), ch="₹")
