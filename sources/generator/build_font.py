"""Trica Neon — modular font generator.

Design rules:
  * every wide letter lives in an l x l square (l = cap height)
  * stroke = l/20 in the Light weight, letter spacing = l/4
  * the base module is the "pill" of the P: width l, height l/2, fully round ends
  * curves are always semicircles of the pill, or quarters of it:
    centerline radius r = (l/2 - stroke/2) / 2

Every glyph is a set of centerline skeletons (polylines with rounded vertices)
stroked at one weight, so changing the stroke regenerates a coherent family.
make_sources.py calls build_glyphs() once per weight and writes the UFO masters.
"""
import math
import geometry
from geometry import BUTT, SQUARE, Outline, circle, clip, rounded, union

UPM = 1000
H = 700                       # cap height = module side l
SB = H / 8                    # sidebearing -> gap between letters = l/4
XH = round(H * 0.72)          # x-height
AX = XH * 0.53                 # axis of the lowercase: dashes, math signs, guillemets (a little above half the x-height)

GLYPHS = {}         # glyph name -> (width, outline)
SKEL = {}           # glyph name -> (width, parts): skeletons, reused to build small figures
CHARS = {}          # glyph name -> characters it serves (filled by the builders below)
COMPONENTS = {}     # composite glyph name -> [(component glyph, x offset, y offset)]
ANCHORS = {}        # glyph name -> [(anchor name, x, y)]
MARKS = set()       # combining marks (zero-width glyphs)
CUT = set()         # glyphs whose skeleton runs on past their zone and is cut flat there (the small figures cut them too)


def setup(stroke):
    """Set the stroke width S and everything derived from it, and empty the glyph tables."""
    global S, h, r, T, MI, BT, XT, XM, DB
    S = stroke
    h = S / 2
    r = (H / 2 - h) / 2           # radius of the pill ends (half-height semicircle)
    T, MI, BT = H - h, H / 2, h   # centerline top / middle / bottom
    XT = XH - h                   # centerline top of lowercase
    XM = XH / 2                   # centerline middle of lowercase
    DB = -round(H * 0.28) + h     # centerline bottom of descenders
    for table in (GLYPHS, SKEL, CHARS, COMPONENTS, ANCHORS, MARKS):
        table.clear()


def stroke(path, cap=SQUARE, width=None):
    return geometry.stroke(path, cap, width or S)


def glyph(name, width, parts=(), extra=()):
    SKEL[name] = (width, list(parts))
    strokes = []
    for part in parts:
        pts, rad, closed = (part + (None, False))[:3] if len(part) < 3 else part
        strokes.append(stroke(rounded(pts, rad, closed)))
    GLYPHS[name] = (width, union(*strokes, *extra))


def pill(L, R, y0, y1):            # stadium between two horizontal centerlines
    return ([(L, y1), (R, y1), (R, y0), (L, y0)], [r, r, r, r], True)


def build():
    W = H; L, R, C = h, W - h, W / 2
    q = 2 * r                          # big radius: semicircle spanning the full width

    # -------- letters --------------------------------------------------------------
    top = pill(L, R, MI, T); bot = pill(L, R, BT, MI)
    # A, B: outer corners rounded with r, inner joints sharp (as in the ABEF sketch)
    glyph("A", W, [([(L, BT), (L, T), (R, T), (R, BT)], [0, r, r, 0]), ([(L, MI), (R, MI)],)])
    glyph("B", W, [([(L, BT), (L, T)],),
                   ([(L, T), (R, T), (R, MI), (L, MI)], [0, r, r, 0], True),
                   ([(L, MI), (R, MI), (R, BT), (L, BT)], [0, r, r, 0], True)])
    glyph("C", W, [([(R, T), (L, T), (L, BT), (R, BT)], [0, r, r, 0])])
    glyph("D", W, [([(L, T), (R, T), (R, BT), (L, BT)], [0, r, r, 0], True)])
    glyph("E", W, [([(R, T), (L, T), (L, BT), (R, BT)], [0, r, r, 0]), ([(L, MI), (R, MI)],)])
    glyph("F", W, [([(R, T), (L, T), (L, BT)], [0, r, 0]), ([(L, MI), (R, MI)],)])
    glyph("G", W, [([(R, T), (L, T), (L, BT), (R, BT), (R, MI), (C, MI)], [0, r, r, r, 0, 0])])
    glyph("H", W, [([(L, BT), (L, T)],), ([(R, BT), (R, T)],), ([(L, MI), (R, MI)],)])  # plain, no fillets
    glyph("I", S, [([(h, BT), (h, T)],)])
    glyph("J", W, [([(R, T), (R, BT), (L, BT), (L, MI)], [0, r, r, 0])])
    # strokes that would run along the same edge start inside the stroke already drawn
    # there (same outline, no duplicated path segments in the variable font)
    glyph("K", W, [([(L, BT), (L, T)],),
                   ([(L, MI), (R, MI), (R, T)], [0, r, 0]),
                   ([(R - r, MI), (R, MI), (R, BT)], [0, r, 0])])
    glyph("L", W, [([(L, T), (L, BT), (R, BT)], [0, r, 0])])
    glyph("M", W, [([(L, BT), (L, T), (C, T), (C, BT)], [0, r, r, 0]),
                   ([(C, T - r), (C, T), (R, T), (R, BT)], [0, r, r, 0])])
    glyph("N", W, [([(L, BT), (L, T), (R, T), (R, BT)], [0, r, r, 0])])
    glyph("O", W, [([(L, T), (R, T), (R, BT), (L, BT)], [r, r, r, r], True)])
    glyph("P", W, [([(L, BT), (L, T)],), ([(L, T), (R, T), (R, MI), (L, MI)], [0, r, r, 0], True)])      # sharp where the bowl meets the stem
    # Q: the O with a short diagonal mark crossing the bottom stroke
    qtail = stroke(rounded([(W * 0.60, H * 0.20), (W * 0.84, -H * 0.13)]), BUTT)
    glyph("Q", W, [([(L, T), (R, T), (R, BT), (L, BT)], [r, r, r, r], True)], extra=[qtail])
    glyph("R", W, [([(L, BT), (L, T)],), ([(L, T), (R, T), (R, MI), (L, MI)], [0, r, r, 0], True), ([(R - r, MI), (R, MI), (R, BT)], [0, r, 0])])
    glyph("S", W, [([(R, T), (L, T), (L, MI), (R, MI), (R, BT), (L, BT)], [0, r, r, r, r, 0])])
    glyph("T", W, [([(L, T), (R, T)],), ([(C, T), (C, BT)],)])
    glyph("U", W, [([(L, T), (L, BT), (R, BT), (R, T)], [0, r, r, 0])])
    # V: hard straight diagonals like the Z (temporary), clipped flush to the module box
    vpath = stroke(rounded([(L, T + 2 * S), (C, BT - S * 0.6), (R, T + 2 * S)]))
    glyph("V", W, extra=[clip(vpath, 0, 0, W, H)])
    glyph("W", W, [([(L, T), (L, BT), (C, BT), (C, T)], [0, r, r, 0]),
                   ([(C, BT + r), (C, BT), (R, BT), (R, T)], [0, r, r, 0])])
    xpath = union(stroke(rounded([(L, T + 2 * S), (R, BT - 2 * S)])), stroke(rounded([(L, BT - 2 * S), (R, T + 2 * S)])))
    glyph("X", W, extra=[clip(xpath, 0, 0, W, H)])   # standard X
    glyph("Y", W, [([(L, T), (L, MI), (R, MI), (R, T)], [0, r, r, 0]), ([(C, MI), (C, BT)],)])
    glyph("Z", W, [([(L, T), (R, T), (L, BT), (R, BT)],)])                           # standard Z

    # -------- digits (narrower box, same radii) -------------------------------------
    Wd = H * 0.8; L2, R2, C2 = h, Wd - h, Wd / 2
    glyph("zero", Wd, [([(L2, T), (R2, T), (R2, BT), (L2, BT)], [r, r, r, r], True)])
    # 1 and 7 are open on the left: the flag of the 1 reaches o1 units into the left sidebearing,
    # the bar of the 7 all of it
    Wone, o1, o7 = H * 0.4, 50, SB
    glyph("one", Wone - o1, [([(h - o1, T), (Wone - h - o1, T), (Wone - h - o1, BT)],)])
    glyph("two", Wd, [([(L2, T), (R2, T), (R2, MI), (L2, MI), (L2, BT), (R2, BT)], [0, r, r, r, 0, 0])])
    glyph("three", Wd, [([(L2, T), (R2, T), (R2, MI), (L2, MI)], [0, r, r, 0]),
                        ([(R2 - r, MI), (R2, MI), (R2, BT), (L2, BT)], [0, r, r, 0])])
    glyph("four", Wd, [([(L2, T), (L2, MI), (R2, MI)], [0, r, 0]), ([(R2, T), (R2, BT)],)])
    glyph("five", Wd, [([(R2, T), (L2, T), (L2, MI), (R2, MI), (R2, BT), (L2, BT)], [0, 0, 0, r, r, 0])])
    glyph("six", Wd, [([(R2, T), (L2, T), (L2, BT), (R2, BT), (R2, MI), (L2, MI)], [0, r, r, r, r, 0])])
    # 7: the bar and a straight slanted stem from its end to a third of the width, run on below the baseline and
    # cut flat there, as the Z and the V, so that it reads apart from the 1
    x7, xf = R2 - o7, L2 + (R2 - L2) * 0.3 - o7
    k7 = (T + S) / (T - BT)
    glyph("seven", Wd - o7, [([(L2 - o7, T), (x7, T), (x7 + (xf - x7) * k7, T - (T - BT) * k7)],)])
    GLYPHS["seven"] = (GLYPHS["seven"][0], clip(GLYPHS["seven"][1], -H, 0, 2 * H, H))
    CUT.add("seven")
    glyph("eight", Wd, [pill(L2, R2, MI, T), pill(L2, R2, BT, MI)])
    glyph("nine", Wd, [([(L2, BT), (R2, BT), (R2, T), (L2, T), (L2, MI), (R2, MI)], [0, r, r, r, r, 0])])

    # -------- punctuation ---------------------------------------------------------------
    d = max(min(S * 1.6, S + 42), 48)  # dot diameter: 1.6 times the stroke up to the Regular, then it grows with it
    dot = lambda cx, cy: circle(cx, cy, d / 2)
    glyph("period", d, extra=[dot(d / 2, d / 2)])
    glyph("comma", d, [([(d / 2, d / 2), (d / 2, -d * 1.6)],)], extra=[dot(d / 2, d / 2)])
    y_colon = XH - d / 2                       # upper dot of : and ; at the x-height
    glyph("colon", d, extra=[dot(d / 2, d / 2), dot(d / 2, y_colon)])
    ye = d + max(d * 1.25, 100) + h              # bottom of the stem of ! and ?: a clear gap above the dot
    glyph("exclam", S, [([(h, ye), (h, T)],)], extra=[dot(h, d / 2)])     # spaced on the stem, as the i
    glyph("quotesingle", S, [([(h, T - 2 * r), (h, T)],)])
    glyph("hyphen", W / 2, [([(h, AX), (W / 2 - h, AX)],)])
    Wq = Wd
    yq = max(MI, ye + h)                         # the hook rises when its stem would get shorter than half a stroke
    glyph("question", Wq, [([(L2, yq), (L2, T), (R2, T), (R2, yq), (C2, yq), (C2, ye)],
                            [0, r, r, r, 0, 0])], extra=[dot(C2, d / 2)])
    put("slash", W / 2, flush((h, BT), (W / 2 - h, T)))
    GLYPHS["space"] = (350 - 2 * SB, Outline())     # word space: 350 units

    build_symbols(d, dot)
    build_lowercase(d, dot)
    build_accents(d)
    build_extended(d, dot)


def reg(name, chars):
    CHARS[name] = CHARS.get(name, "") + chars


def ln(*pts, cap=SQUARE, radii=None, closed=False):
    """stroked polyline (helper for symbols)"""
    return stroke(rounded(list(pts), radii, closed), cap)


def flush(p0, p1, y0=0, y1=None):
    """A straight stroke along p0 -> p1, run on past both ends and cut level with y0 and y1 (the baseline and the
    cap height unless given), as the V: no corner of a slanted end sticks out of the zone."""
    y1 = H if y1 is None else y1
    (xa, ya), (xb, yb) = p0, p1
    k = (xb - xa) / (yb - ya)
    lo, hi = y0 - S, y1 + S
    return clip(ln((xa + (lo - ya) * k, lo), (xa + (hi - ya) * k, hi), cap=BUTT), -10 * H, y0, 10 * H, y1)


def put(name, width, *paths, chars=""):
    GLYPHS[name] = (width, union(*paths))
    if chars:
        reg(name, chars)


def build_symbols(d, dot):
    W = H; Wn = H * 0.4                   # narrow box for brackets
    rs = r * 0.5                           # small radius for small shapes
    top_q, bot_q = T, T - 2 * r            # vertical span used by quote marks

    # the comma: a straight stroke, as the acute, from the top of the dot of the period down to the left;
    # the semicolon and the typographic quotes are made of it
    tl = max(d * 1.45, 150)                    # drop below the centre of the dot: never too short in the light weights
    comma = lambda x, y: ln((x + (d / 2) * 0.5 / 1.45, y + d / 2), (x - tl * 0.5 / 1.45, y - tl), cap=BUTT)
    put("comma", d, comma(d / 2, d / 2))
    y_colon = XH - d / 2                       # upper dot, as in the colon
    put("semicolon", d, dot(d / 2, y_colon), comma(d / 2, d / 2))
    put("quotedbl", S * 3, ln((h, bot_q), (h, top_q)), ln((S * 3 - h, bot_q), (S * 3 - h, top_q)))
    # typographic quotes: the comma raised to the cap height, the opening ones slanted the other way (as the
    # grave) so that they read apart from the closing ones; ' and " stay straight
    qr = lambda x: comma(x + d / 2, H - d / 2)
    ql = lambda x: qr(x).transform(-1, 0, 0, 1, 2 * x + d, 0)
    put("quoteright", d, qr(0))
    put("quoteleft", d, ql(0))
    put("quotedblright", d * 2.5, qr(0), qr(d * 1.5))
    put("quotedblleft", d * 2.5, ql(0), ql(d * 1.5))

    # brackets: same rule as the rest -- outer corners rounded for (), sharp for []
    yb, yt = -H * 0.12 + h, H * 1.0 - h
    put("parenleft", Wn, ln((Wn - h, yt), (h, yt), (h, yb), (Wn - h, yb), radii=[0, Wn, Wn, 0]))
    put("parenright", Wn, ln((h, yt), (Wn - h, yt), (Wn - h, yb), (h, yb), radii=[0, Wn, Wn, 0]))
    put("bracketleft", Wn, ln((Wn - h, yt), (h, yt), (h, yb), (Wn - h, yb)))
    put("bracketright", Wn, ln((h, yt), (Wn - h, yt), (Wn - h, yb), (h, yb)))
    cy = (yt + yb) / 2; nib = Wn * 0.35
    put("braceleft", Wn, ln((Wn - h, yt), (nib, yt), (nib, yb), (Wn - h, yb), radii=[0, rs, rs, 0]),
        ln((h, cy), (nib, cy)))
    put("braceright", Wn, ln((h, yt), (Wn - nib, yt), (Wn - nib, yb), (h, yb), radii=[0, rs, rs, 0]),
        ln((Wn - nib, cy), (Wn - h, cy)))
    put("bar", S, ln((h, yb), (h, yt)))
    gb = (max(S * 1.5, 90) + S) / 2                 # ¦: the bar with a clear break in the middle
    put("brokenbar", S, ln((h, yb), (h, (yb + yt) / 2 - gb)), ln((h, (yb + yt) / 2 + gb), (h, yt)))
    put("backslash", W / 2, flush((h, T), (W / 2 - h, BT)))
    # the underscore fills its advance, flat at both ends, so repeated underscores form one line
    put("underscore", W * 0.8, ln((-SB, -H * 0.12), (W * 0.8 + SB, -H * 0.12), cap=BUTT))

    # math, same width as the digits
    Wm = H * 0.8; cx = Wm / 2; a = Wm * 0.36; my = AX
    put("plus", Wm, ln((cx - a, my), (cx + a, my)), ln((cx, my - a), (cx, my + a)))
    put("minus", Wm, ln((cx - a, my), (cx + a, my)))
    put("equal", Wm, ln((cx - a, my + a * 0.45), (cx + a, my + a * 0.45)), ln((cx - a, my - a * 0.45), (cx + a, my - a * 0.45)))
    put("less", Wm, ln((cx + a, my + a), (cx - a, my), (cx + a, my - a)))
    put("greater", Wm, ln((cx - a, my + a), (cx + a, my), (cx - a, my - a)))
    k = a * 0.75
    put("multiply", Wm, ln((cx - k, my - k), (cx + k, my + k)), ln((cx - k, my + k), (cx + k, my - k)))
    dy = max(a * 0.75, h + d / 2 + H * 0.066)          # the dots never touch the bar
    put("divide", Wm, ln((cx - a, my), (cx + a, my)), dot(cx, my + dy), dot(cx, my - dy))
    put("asciicircum", Wm, ln((cx - a, T - a * 1.1), (cx, T), (cx + a, T - a * 1.1)))
    tw = a * 0.42                                   # a long, low wave
    put("asciitilde", Wm, ln((cx - a, my - tw / 2), (cx - a, my + tw / 2), (cx, my + tw / 2), (cx, my - tw / 2),
                             (cx + a, my - tw / 2), (cx + a, my + tw / 2), radii=[0, rs * 0.6, rs * 0.6, rs * 0.6, rs * 0.6, 0]))
    ay = T - a * 0.9
    put("asterisk", Wm, ln((cx, ay - a * 0.8), (cx, ay + a * 0.8)),
        ln((cx - a * 0.7, ay - a * 0.4), (cx + a * 0.7, ay + a * 0.4)),
        ln((cx - a * 0.7, ay + a * 0.4), (cx + a * 0.7, ay - a * 0.4)))

    # dashes and dots
    # – and —: one and a half and two and a half hyphens long, so that they read apart from it
    put("endash", 525, ln((h, AX), (525 - h, AX)))
    put("emdash", 875, ln((h, AX), (875 - h, AX)))
    put("periodcentered", d, dot(d / 2, AX))
    put("bullet", d * 2, circle(d, AX, d))
    put("ellipsis", d * 5, dot(d / 2, d / 2), dot(d * 2.5, d / 2), dot(d * 4.5, d / 2))
    GLYPHS["exclamdown"] = (S, GLYPHS["exclam"][1].transform(-1, 0, 0, -1, S, XH))   # ! turned, hanging from the x-height

    # degree, guillemets
    ds = H * 0.32
    put("degree", ds, ln((h, T), (ds - h, T), (ds - h, T - ds + S), (h, T - ds + S), radii=[rs * 0.6] * 4, closed=True))
    g = a * 0.6; gx = g * 1.1
    gy = AX                                      # guillemets centred on the lowercase
    put("guilsinglleft", gx * 1.2, ln((gx, gy + g), (h, gy), (gx, gy - g)))
    put("guilsinglright", gx * 1.2, ln((h, gy + g), (gx, gy), (h, gy - g)))
    # « »: two identical chevrons, the second shifted so that a clear gap of 0.8 S stays between them
    span = gx - h                                                   # horizontal reach of a chevron
    off = max(gx * 0.9, S * math.hypot(g, span) / g + S * 0.8)
    chev_l = lambda x: ln((x + span, gy + g), (x, gy), (x + span, gy - g))
    chev_r = lambda x: ln((x, gy + g), (x + span, gy), (x, gy - g))
    put("guillemotleft", h + off + span + gx * 0.2, chev_l(h), chev_l(h + off))
    put("guillemotright", h + off + span + gx * 0.2, chev_r(h), chev_r(h + off))

    # # % & @ $ euro
    put("numbersign", Wm, ln((Wm * 0.33, 0), (Wm * 0.33, H), cap=BUTT), ln((Wm * 0.67, 0), (Wm * 0.67, H), cap=BUTT),   # as tall as a capital
        ln((h, H * 0.34), (Wm - h, H * 0.34)), ln((h, H * 0.66), (Wm - h, H * 0.66)))
    pc = H * 0.3
    put("percent", W, ln((h, T), (pc, T), (pc, T - pc), (h, T - pc), radii=[rs * 0.6] * 4, closed=True),
        ln((W - pc, BT + pc), (W - h, BT + pc), (W - h, BT), (W - pc, BT), radii=[rs * 0.6] * 4, closed=True),
        flush((W * 0.2, BT), (W * 0.8, T)))
    Sw = GLYPHS["S"][1]
    put("dollar", W, Sw, ln((W / 2, -H * 0.1), (W / 2, H * 1.1), cap=BUTT))
    ew = W
    put("Euro", ew, ln((ew - h, T), (h + 80, T), (h + 80, BT), (ew - h, BT), radii=[0, r, r, 0]),
        ln((h, MI + 90), (ew * 0.7, MI + 90)), ln((h, MI - 90), (ew * 0.7, MI - 90)))
    # & : the top pill of the 8; below it a bowl whose right side ends in a straight leg that
    # runs from the pill to the bottom right, trimmed flush with the baseline as in V
    bw = H * 0.8; Rb = bw - h; e = r * 0.6
    yq = BT + r * 1.1                                       # where the bowl meets the leg, just above its corner
    lx0, lx1 = Rb - r, bw + e * 0.75                        # top and foot of the leg
    lk = (lx1 - lx0) / (MI + S - BT + S * 0.6)              # its slant
    ld = bw - (lx0 + (MI + S - yq) * lk + h * math.hypot(1, lk))     # the shift that puts its right edge there
    ye = yq - h * (math.hypot(1, lk) - 1) / lk              # the end of the bowl, well inside the leg: no points on its edge
    put("ampersand", bw + e + max(ld, 0),
        stroke(rounded([(h, MI), (Rb, MI), (Rb, T), (h, T)], [r, r, r, r], True)),      # top pill
        ln((h + r, MI), (h, MI), (h, BT), (Rb, BT), (Rb, ye), radii=[0, r, r, r, 0], cap=BUTT),       # bowl
        clip(ln((lx0 + ld, MI + S), (lx1 + ld, BT - S * 0.6)), -H, 0, 2 * H, MI + h * 0.4))    # leg, up into the pill
    # @ : the O with a smaller rounded square inside, open at the right
    i0, i1 = W * 0.3, W * 0.7
    put("at", W, ln((W - h, BT + r), (W - h, T), (h, T), (h, BT), (W - h, BT), radii=[0, r, r, r, 0]),
        ln((i1, H * 0.28), (i1, H * 0.66), (i0, H * 0.66), (i0, H * 0.28), (W - h, H * 0.28), radii=[0, rs, rs, rs, 0]))
    put("sterling", W * 0.8, ln((W * 0.8 - h, T), (W * 0.25 + h, T), (W * 0.25 + h, BT), radii=[0, r, 0]),
        ln((h, MI), (W * 0.6, MI)), ln((h, BT), (W * 0.8 - h, BT)))

    # inverted question mark: the ? rotated 180 degrees, hanging from the x-height as the ¡
    qw, qp = GLYPHS["question"]
    q = qp.transform(-1, 0, 0, -1, qw, XH)
    GLYPHS["questiondown"] = (qw, q)

    for n, c in {"semicolon": ";", "quotedbl": '"', "quoteleft": "\u2018", "quotedblleft": "\u201c", "quoteright": "\u2019", "quotedblright": "\u201d",
                 "parenleft": "(", "parenright": ")", "bracketleft": "[", "bracketright": "]",
                 "braceleft": "{", "braceright": "}", "bar": "|", "brokenbar": "\u00a6", "backslash": "\\", "underscore": "_",
                 "plus": "+", "minus": "\u2212", "equal": "=", "less": "<", "greater": ">", "multiply": "\u00d7",
                 "divide": "\u00f7", "asciicircum": "^", "asciitilde": "~", "asterisk": "*", "endash": "\u2013",
                 "emdash": "\u2014", "periodcentered": "\u00b7", "bullet": "\u2022", "ellipsis": "\u2026", "exclamdown": "\u00a1",
                 "questiondown": "\u00bf", "degree": "\u00b0", "guilsinglleft": "\u2039", "guilsinglright": "\u203a",
                 "guillemotleft": "\u00ab", "guillemotright": "\u00bb", "numbersign": "#", "percent": "%",
                 "dollar": "$", "Euro": "\u20ac", "ampersand": "&", "at": "@", "sterling": "\u00a3"}.items():
        reg(n, c)


def CHARS_ALL():
    return set("".join(CHARS.values()))


def build_extended(d, dot):
    """Latin-1 + Latin Extended-A + punctuation, currency, arrows, math (see extended.py)."""
    import importlib, os, sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    ext = importlib.import_module("extended")
    ext.install(sys.modules[__name__], d, dot)


def build_accents(d):
    """Ø ø: the O with a slash. The accented letters are composed in extended.py."""
    ow, op_ = GLYPHS["O"]
    GLYPHS["Oslash"] = (ow, union(op_, ln((h, BT - 40), (ow - h, T + 40), cap=BUTT))); reg("Oslash", "\u00d8")
    lw, lp = GLYPHS["o"]
    GLYPHS["oslash"] = (lw, union(lp, ln((h, BT - 40), (lw - h, XT + 40), cap=BUTT))); reg("oslash", "\u00f8")


def build_lowercase(d, dot):
    """Lowercase on the same rules as the caps: stroke S, radius r, outer corners rounded,
    inner joints sharp. x-height 0.72 l, ascenders at cap height, descenders 0.28 l."""
    w = H * 0.8; L, R, C = h, w - h, w / 2
    AT = T
    idot = lambda cx: dot(cx, XH + 140)     # the dot of i and j as high in every weight as the dot accent and the dieresis

    bowl_r = ([(L, XT), (R, XT), (R, BT), (L, BT)], [0, r, r, 0], True)     # stem on the left
    bowl_l = ([(L, XT), (R, XT), (R, BT), (L, BT)], [r, 0, 0, r], True)     # stem on the right
    # a: the bowl of the o, closed on the right by a straight stem, so it is not a mirrored d
    glyph("a", w, [([(L, XT), (R, XT), (R, BT), (L, BT)], [r, r, r, r], True), ([(R, XT), (R, BT)],)])
    glyph("b", w, [([(L, BT), (L, AT)],), bowl_r])
    glyph("c", w, [([(R, XT), (L, XT), (L, BT), (R, BT)], [0, r, r, 0])])
    glyph("d", w, [([(R, BT), (R, AT)],), bowl_l])
    glyph("e", w, [([(R, XM), (R, XT), (L, XT), (L, BT), (R, BT)], [0, r, r, r, 0]), ([(L, XM), (R, XM)],)])
    # f and t: the crossbar reaches fl units into the left sidebearing and fr into the right one
    fl, fr = 50, SB / 2
    wf = w * 0.6; sf = wf * 0.38 - fl
    glyph("f", wf - fl - fr, [([(wf - h - fl, AT), (sf, AT), (sf, BT)], [0, r, 0]), ([(h - fl, XT), (wf - h - fl, XT)],)])
    glyph("g", w, [([(R, XT), (L, XT), (L, BT), (R, BT)], [0, r, r, 0]),
                   ([(R, XT), (R, DB), (L, DB)], [0, r, 0])])
    glyph("h", w, [([(L, BT), (L, AT)],), ([(L, XT), (R, XT), (R, BT)], [0, r, 0])])
    # i is spaced on the stem, as the l: the dot sticks out into the sidebearings
    glyph("dotlessi", S, [([(h, BT), (h, XT)],)])          # base for the accented i
    glyph("i", S, [([(h, BT), (h, XT)],)], extra=[idot(h)])
    # the hook of the j reaches 130 units under the previous letter
    wj = w * 0.45 - 130
    glyph("j", wj, [([(wj - h, XT), (wj - h, DB), (h - 130, DB)], [0, r, 0])], extra=[idot(wj - h)])
    glyph("k", w, [([(L, BT), (L, AT)],), ([(L, XM), (R, XM), (R, XT)], [0, r, 0]),
                   ([(R - r, XM), (R, XM), (R, BT)], [0, r, 0])])
    wl = w * 0.42
    glyph("l", wl, [([(h, AT), (h, BT), (wl - h, BT)], [0, r * 0.6, 0])])
    wm = w * 1.45; Cm = wm / 2
    glyph("m", wm, [([(L, BT), (L, XT), (Cm, XT), (Cm, BT)], [0, r, r, 0]),
                    ([(Cm, XT - r), (Cm, XT), (wm - h, XT), (wm - h, BT)], [0, r, r, 0])])
    glyph("n", w, [([(L, BT), (L, XT), (R, XT), (R, BT)], [0, r, r, 0])])
    glyph("o", w, [([(L, XT), (R, XT), (R, BT), (L, BT)], [r, r, r, r], True)])
    glyph("p", w, [([(L, DB), (L, XT)],), bowl_r])
    glyph("q", w, [([(R, DB), (R, XT)],), bowl_l])
    wr = w * 0.72
    glyph("r", wr - 70, [([(L, BT), (L, XT), (wr - h, XT)], [0, r, 0])])     # the arm reaches 70 units into the right sidebearing
    glyph("s", w, [([(R, XT), (L, XT), (L, XM), (R, XM), (R, BT), (L, BT)], [0, r, r, r, r, 0])])
    wt = w * 0.6; st = wt * 0.38 - fl
    glyph("t", wt - fl - fr, [([(st, XT + (AT - XT) * 0.6), (st, BT), (wt - h - fl, BT)], [0, r * 0.6, 0]), ([(h - fl, XT), (wt - h - fl, XT)],)])
    glyph("u", w, [([(L, XT), (L, BT), (R, BT), (R, XT)], [0, r, r, 0])])
    vp = stroke(rounded([(L, XT + 2 * S), (C, BT - S * 0.6), (R, XT + 2 * S)]))
    glyph("v", w, extra=[clip(vp, 0, 0, w, XH)])
    glyph("w", wm, [([(L, XT), (L, BT), (Cm, BT), (Cm, XT)], [0, r, r, 0]),
                    ([(Cm, BT + r), (Cm, BT), (wm - h, BT), (wm - h, XT)], [0, r, r, 0])])
    xp = union(stroke(rounded([(L, XT + 2 * S), (R, BT - 2 * S)])), stroke(rounded([(L, BT - 2 * S), (R, XT + 2 * S)])))
    glyph("x", w, extra=[clip(xp, 0, 0, w, XH)])
    glyph("y", w, [([(L, XT), (L, BT), (R, BT)], [0, r, 0]), ([(R, XT), (R, DB), (L, DB)], [0, r, 0])])
    glyph("z", w, [([(L, XT), (R, XT), (L, BT), (R, BT)],)])


def build_glyphs(stroke):
    """Every glyph at one stroke width, in font units with the sidebearings applied: a dict
    with the glyph order, {name: (advance, outline)}, {codepoint: name}, the components of
    the composite glyphs, the anchors and the set of combining marks."""
    setup(stroke)
    build()
    order = [".notdef"] + list(GLYPHS)
    cmap = {}
    for n in GLYPHS:
        if len(n) == 1:
            cmap[ord(n)] = n                                   # caps and lowercase each map to themselves
    chars = {"zero": "0", "one": "1", "two": "2", "three": "3", "four": "4", "five": "5",
             "six": "6", "seven": "7", "eight": "8", "nine": "9", "period": ".", "comma": ",",
             "colon": ":", "exclam": "!", "quotesingle": "'", "hyphen": "-", "question": "?",
             "slash": "/", "space": " \u00a0",
             }
    for n, cs in CHARS.items():
        chars[n] = chars.get(n, "") + cs
    chars["dotlessi"] = chars.get("dotlessi", "") + "\u0131"
    for n, cs in chars.items():
        for ch in cs:
            cmap[ord(ch)] = n

    notdef = Outline([((50, 0), [("line", (450, 0)), ("line", (450, H)), ("line", (50, H)), ("line", (50, 0))])])
    glyphs = {".notdef": (500, notdef)}
    for n, (w, p) in GLYPHS.items():
        glyphs[n] = (int(round(w + 2 * SB)), p.transform(1, 0, 0, 1, SB, 0))
    anchors = {n: [(a, x + SB, y) for a, x, y in v] for n, v in ANCHORS.items()}
    return {"order": order, "glyphs": glyphs, "cmap": cmap, "components": dict(COMPONENTS),
            "anchors": anchors, "marks": set(MARKS)}
