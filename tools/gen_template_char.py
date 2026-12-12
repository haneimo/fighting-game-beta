#!/usr/bin/env python3
"""Generate the placeholder 2-button (P/K) character `game/chars/template`.

Everything in here is a *bootstrap*: it writes the sprites (template.sff, SFF v1),
palettes (.act) and animations (template.air) from one table so poses, frame data
and hitboxes stay consistent.  The hand-written files (template.def/.cmd/.cns) are NOT
touched.  Once real art exists, edit/replace the generated files directly and stop
using this script.

    python3 tools/gen_template_char.py            # writes game/chars/template/*

Requires Pillow.
"""
import math
import os
import struct
import sys

from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "game", "chars", "template")
CW, CH = 160, 140          # working canvas
AX, AY = 80, 124           # axis (feet centre) inside the canvas

# ----------------------------------------------------------------------------
# palette: index 0 is transparent
OUTLINE, SKIN, SHIRT, PANTS, SHOES, HAIR, BELT = 1, 2, 3, 4, 5, 6, 7
PALETTES = [
    # outline,      skin,          shirt,         pants,         shoes,         hair,         belt
    [(20, 16, 24), (240, 190, 150), (235, 235, 240), (60, 70, 150), (40, 40, 50), (40, 30, 30), (200, 40, 40)],
    [(20, 16, 24), (240, 190, 150), (60, 150, 90),   (50, 50, 60),  (30, 30, 30), (200, 160, 40), (240, 240, 240)],
    [(20, 16, 24), (200, 140, 100), (200, 60, 60),   (40, 40, 40),  (30, 30, 30), (20, 20, 20), (240, 200, 40)],
    [(20, 16, 24), (250, 210, 180), (70, 90, 200),   (230, 230, 230), (90, 60, 40), (150, 80, 30), (30, 30, 30)],
]


def make_palette(p):
    pal = [(0, 0, 0)] * 256
    pal[0] = (255, 0, 255)
    for i, c in enumerate(p):
        pal[1 + i] = c
    return pal


# ----------------------------------------------------------------------------
# skeleton / rendering
THIGH = SHIN = 22.0
UARM = FARM = 14.0
TORSO = 26.0
HEAD_R = 8


def ik(a, b, l1, l2, prefer):
    """Two-bone IK.  prefer(p) -> score, higher wins, used to choose the knee/elbow side."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy)
    d = max(abs(l1 - l2) + 0.01, min(l1 + l2 - 0.01, d))
    ux, uy = dx / (math.hypot(dx, dy) or 1), dy / (math.hypot(dx, dy) or 1)
    x = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    h = math.sqrt(max(0.0, l1 * l1 - x * x))
    mx, my = a[0] + ux * x, a[1] + uy * x
    c1 = (mx - uy * h, my + ux * h)
    c2 = (mx + uy * h, my - ux * h)
    mid = c1 if prefer(c1) >= prefer(c2) else c2
    end = (a[0] + ux * d, a[1] + uy * d)
    return mid, end


DEFAULT = dict(hip=(0, -42), lean=3, ff=(12, 0), bf=(-12, 0), fh=(15, 2), bh=(9, 7),
               head=(0, 0), tf=0, tb=0)


def render(pose, scale=1):
    p = dict(DEFAULT)
    p.update(pose)
    img = Image.new("P", (CW, CH), 0)
    d = ImageDraw.Draw(img)

    def pt(v):
        return (AX + v[0], AY + v[1])

    def line(points, w, col, outline=True):
        pts = [pt(q) for q in points]
        if outline:
            for a, b in zip(pts, pts[1:]):
                d.line([a, b], fill=OUTLINE, width=int(w + 4))
            for q in pts:
                r = (w + 4) / 2
                d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=OUTLINE)
        for a, b in zip(pts, pts[1:]):
            d.line([a, b], fill=col, width=int(w))
        for q in pts:
            r = w / 2
            d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=col)

    hip = p["hip"]
    lr = math.radians(p["lean"])
    sh = (hip[0] + TORSO * math.sin(lr), hip[1] - TORSO * math.cos(lr))
    head = (sh[0] + 10 * math.sin(lr) + p["head"][0] + 2, sh[1] - 10 * math.cos(lr) + p["head"][1])

    def leg(foot):
        knee, foot = ik(hip, foot, THIGH, SHIN, lambda q: q[0])
        return knee, foot

    def arm(hand):
        tgt = (sh[0] + hand[0], sh[1] + hand[1])
        elbow, hand = ik(sh, tgt, UARM, FARM, lambda q: q[1] - 0.2 * q[0])
        return elbow, hand

    def draw_leg(foot, toe):
        knee, f = leg(foot)
        line([hip, knee, f], 7, PANTS)
        ta = math.radians(toe)
        t = (f[0] + 8 * math.cos(ta), f[1] - 8 * math.sin(ta) + 1)
        line([f, t], 5, SHOES)

    def draw_arm(hand):
        elbow, h = arm(hand)
        line([sh, elbow], 6, SHIRT)
        line([elbow, h], 5, SKIN)
        line([h, h], 7, SKIN)

    # back arm, back leg, torso, head, front leg, front arm
    draw_arm(p["bh"])
    draw_leg(p["bf"], p["tb"])
    line([hip, sh], 14, SHIRT)
    line([hip, (hip[0] + (sh[0] - hip[0]) * 0.12, hip[1] + (sh[1] - hip[1]) * 0.12)], 15, BELT, outline=False)
    # head
    r = HEAD_R
    d.ellipse([pt(head)[0] - r - 2, pt(head)[1] - r - 2, pt(head)[0] + r + 2, pt(head)[1] + r + 2], fill=OUTLINE)
    d.ellipse([pt(head)[0] - r, pt(head)[1] - r, pt(head)[0] + r, pt(head)[1] + r], fill=SKIN)
    d.pieslice([pt(head)[0] - r, pt(head)[1] - r - 1, pt(head)[0] + r, pt(head)[1] + r - 1],
               start=150 - p["lean"], end=390 - p["lean"], fill=HAIR)
    ex, ey = pt(head)[0] + 4, pt(head)[1] + 1
    d.rectangle([ex, ey - 1, ex + 1, ey + 1], fill=OUTLINE)
    draw_leg(p["ff"], p["tf"])
    draw_arm(p["fh"])
    return img


def portrait(w, h, headscale):
    img = Image.new("P", (w, h), 0)
    d = ImageDraw.Draw(img)
    cx, cy, r = w // 2, int(h * 0.45), int(min(w, h) * headscale)
    d.rectangle([cx - r, h - int(h * .3), cx + r, h], fill=OUTLINE)
    d.rectangle([cx - r + 2, h - int(h * .3) + 2, cx + r - 2, h], fill=SHIRT)
    d.ellipse([cx - r - 2, cy - r - 2, cx + r + 2, cy + r + 2], fill=OUTLINE)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=SKIN)
    d.pieslice([cx - r, cy - r - 2, cx + r, cy + r - 2], start=180, end=360, fill=HAIR)
    e = max(1, r // 5)
    d.rectangle([cx - r // 2, cy, cx - r // 2 + e, cy + e], fill=OUTLINE)
    d.rectangle([cx + r // 3, cy, cx + r // 3 + e, cy + e], fill=OUTLINE)
    d.rectangle([cx - r // 3, cy + r // 2, cx + r // 3, cy + r // 2 + max(1, e // 2)], fill=OUTLINE)
    return img


# ----------------------------------------------------------------------------
# poses
def walk_poses(reverse=False):
    out = []
    for i in range(6):
        ph = 2 * math.pi * i / 6
        ff = (6 + 11 * math.cos(ph), -max(0.0, -math.sin(ph)) * 7)
        bf = (-6 - 11 * math.cos(ph), -max(0.0, math.sin(ph)) * 7)
        out.append(dict(hip=(0, -42 + 1.2 * abs(math.sin(ph))), ff=ff, bf=bf, lean=3))
    return out[::-1] if reverse else out


CROUCH = dict(hip=(0, -24), lean=14, ff=(16, 0), bf=(-14, 0), fh=(15, 4), bh=(9, 8))
AIR = dict(hip=(0, -40), lean=2, ff=(8, -6), bf=(-8, -4), fh=(14, 0), bh=(8, 6))

POSES = {
    "idle0": dict(),
    "idle1": dict(hip=(0, -41), lean=4, fh=(15, 4)),
    "idle2": dict(hip=(0, -40), lean=5, fh=(15, 6), bh=(9, 9)),
    "turn0": dict(lean=0, ff=(8, 0), bf=(-8, 0), fh=(6, 12), bh=(-6, 12)),
    "turn1": dict(lean=0, ff=(10, 0), bf=(-10, 0), fh=(10, 8), bh=(-2, 12)),
    "cturn0": dict(CROUCH, lean=10, fh=(8, 10), bh=(-4, 10)),
    "squat": dict(hip=(0, -32), lean=8, ff=(14, 0), bf=(-13, 0), fh=(15, 6), bh=(9, 10)),
    "crouch0": dict(CROUCH),
    "crouch1": dict(CROUCH, hip=(0, -23), lean=15, fh=(15, 6)),
    # jumps
    "jsquat": dict(hip=(0, -28), lean=12, ff=(12, 0), bf=(-12, 0), fh=(8, 12), bh=(0, 14)),
    "jup_rise": dict(hip=(0, -40), lean=0, ff=(6, -4), bf=(-6, -2), fh=(12, -8), bh=(6, -12)),
    "jup_top": dict(hip=(0, -39), lean=0, ff=(8, -8), bf=(-6, -10), fh=(14, -2), bh=(8, -6)),
    "jup_fall": dict(hip=(0, -42), lean=0, ff=(8, 0), bf=(-8, -2), fh=(16, -4), bh=(10, -8)),
    "jf_rise": dict(hip=(0, -38), lean=12, ff=(14, -14), bf=(-2, -8), fh=(18, 4), bh=(10, 8)),
    "jf_fall": dict(hip=(0, -40), lean=8, ff=(14, -8), bf=(-6, -2), fh=(18, 2), bh=(10, 6)),
    "jb_rise": dict(hip=(0, -38), lean=-8, ff=(8, -12), bf=(-10, -6), fh=(14, 6), bh=(6, 10)),
    "jb_fall": dict(hip=(0, -40), lean=-4, ff=(10, -4), bf=(-10, -2), fh=(14, 4), bh=(8, 8)),
    "land": dict(hip=(0, -34), lean=8, ff=(14, 0), bf=(-13, 0), fh=(15, 6), bh=(9, 10)),
    # attacks: punch
    "p_wind": dict(lean=6, hip=(1, -42), fh=(4, 10), bh=(9, 7)),
    "p_ext": dict(lean=10, hip=(3, -42), ff=(17, 0), bf=(-12, 0), fh=(30, 0), bh=(6, 10)),
    "p_back": dict(lean=5, hip=(1, -42), fh=(18, 2)),
    # attacks: kick
    "k_wind": dict(lean=-2, hip=(0, -42), ff=(14, -16), bf=(-12, 0), fh=(10, 6), bh=(2, 10)),
    "k_ext": dict(lean=-10, hip=(-2, -42), ff=(40, -34), bf=(-14, 0), fh=(10, 10), bh=(-4, 12), tf=-15),
    "k_back": dict(lean=-2, hip=(0, -42), ff=(16, -12), bf=(-12, 0), fh=(10, 8), bh=(2, 10)),
    # crouching punch / sweep
    "cp_wind": dict(CROUCH, fh=(6, 12)),
    "cp_ext": dict(CROUCH, lean=18, hip=(2, -24), fh=(30, 6), bh=(4, 10)),
    "cp_back": dict(CROUCH, fh=(14, 8)),
    "ck_wind": dict(CROUCH, ff=(10, -8), lean=10, hip=(-2, -22)),
    "ck_ext": dict(hip=(-3, -20), lean=-8, ff=(38, -4), bf=(-14, 0), fh=(10, 12), bh=(-2, 14)),
    "ck_back": dict(CROUCH, ff=(18, -4)),
    # jumping attacks
    "jp_wind": dict(AIR, fh=(4, 8), lean=4),
    "jp_ext": dict(AIR, lean=12, ff=(10, -12), bf=(-6, -8), fh=(30, 4), bh=(6, 8)),
    "jk_wind": dict(AIR, ff=(10, -16), bf=(-6, -8), lean=0),
    "jk_ext": dict(AIR, lean=-8, hip=(-2, -42), ff=(32, -14), bf=(-8, -10), fh=(10, 10), bh=(-4, 12), tf=-20),
    # guard
    "g_stand": dict(lean=0, hip=(-1, -42), fh=(16, -10), bh=(12, -6)),
    "g_crouch": dict(CROUCH, lean=8, fh=(16, -8), bh=(12, -4)),
    "g_air": dict(AIR, lean=0, fh=(16, -8), bh=(12, -4)),
    "gh_stand": dict(lean=-6, hip=(-3, -42), ff=(10, 0), bf=(-14, 0), fh=(16, -8), bh=(12, -4)),
    "gh_crouch": dict(CROUCH, lean=4, hip=(-3, -24), fh=(16, -6), bh=(12, -2)),
    "gh_air": dict(AIR, lean=-8, hip=(-3, -40), fh=(16, -6), bh=(12, -2)),
    # hit reactions
    "hit_h0": dict(lean=-8, hip=(-3, -42), ff=(10, 0), bf=(-15, 0), fh=(6, 14), bh=(0, 16), head=(-3, 0)),
    "hit_h1": dict(lean=-14, hip=(-5, -41), ff=(10, 0), bf=(-16, 0), fh=(2, 16), bh=(-4, 16), head=(-4, 1)),
    "hit_l0": dict(lean=16, hip=(2, -38), ff=(12, 0), bf=(-12, 0), fh=(8, 16), bh=(2, 16), head=(3, 2)),
    "hit_l1": dict(lean=24, hip=(3, -36), ff=(12, 0), bf=(-12, 0), fh=(8, 18), bh=(2, 18), head=(4, 3)),
    "hit_c0": dict(CROUCH, lean=-6, hip=(-3, -24), fh=(6, 14), bh=(0, 16), head=(-3, 0)),
    "hit_c1": dict(CROUCH, lean=-12, hip=(-5, -24), fh=(2, 16), bh=(-4, 16), head=(-4, 1)),
    "hit_air": dict(AIR, lean=-14, hip=(-2, -40), ff=(8, -10), bf=(-4, -6), fh=(6, 14), bh=(0, 16)),
    "fall_up": dict(hip=(0, -36), lean=-50, ff=(14, -22), bf=(8, -12), fh=(-4, 14), bh=(-10, 16), head=(-3, -1)),
    "fall_dn": dict(hip=(0, -36), lean=-35, ff=(10, -2), bf=(2, -8), fh=(-4, 14), bh=(-10, 16)),
    "fall_dn2": dict(hip=(0, -40), lean=-70, ff=(14, -6), bf=(10, -2), fh=(-6, 12), bh=(-12, 14)),
    "trip": dict(hip=(0, -30), lean=-80, ff=(30, -24), bf=(24, -14), fh=(-10, 10), bh=(-14, 12)),
    "lie": dict(hip=(0, -8), lean=-90, ff=(40, -6), bf=(36, -2), fh=(-6, 10), bh=(-10, 12), head=(0, 3)),
    "lie_hit": dict(hip=(0, -10), lean=-90, ff=(40, -8), bf=(36, -4), fh=(-6, 8), bh=(-10, 10), head=(0, 2)),
    "bounce": dict(hip=(0, -20), lean=-85, ff=(40, -16), bf=(34, -10), fh=(-6, 10), bh=(-10, 12)),
    "sit": dict(hip=(0, -12), lean=-40, ff=(24, 0), bf=(18, 0), fh=(8, 12), bh=(2, 14)),
    "getup": dict(hip=(0, -26), lean=10, ff=(14, 0), bf=(-10, 0), fh=(8, 14), bh=(2, 16)),
    "recover": dict(hip=(0, -38), lean=0, ff=(8, -10), bf=(-8, -8), fh=(14, 4), bh=(6, 8)),
    "dizzy": dict(lean=-6, hip=(-2, -41), ff=(10, 0), bf=(-14, 0), fh=(4, 16), bh=(-2, 18), head=(-2, 3)),
    # win / lose / intro
    "win": dict(lean=-2, hip=(0, -42), fh=(10, -30), bh=(2, 12)),
    "lose": dict(lean=22, hip=(2, -36), ff=(12, 0), bf=(-12, 0), fh=(8, 20), bh=(2, 20), head=(4, 4)),
}
for i, wp in enumerate(walk_poses()):
    POSES["walk%d" % i] = wp
for i, wp in enumerate(walk_poses(reverse=True)):
    POSES["walkb%d" % i] = wp

# ----------------------------------------------------------------------------
# collision boxes (x1, y1, x2, y2) relative to the axis, facing right, y up = negative
CLSN2 = {
    "stand": [(-14, -80, 14, 0)],
    "crouch": [(-16, -50, 18, 0)],
    "air": [(-12, -74, 12, -10)],
    "lie": [(-44, -22, 44, 0)],
}

# animation table:  no -> (clsn2 key, [ (pose, ticks, clsn1 or None) ... ], loopstart index or None)
A = {}


def anim(no, box, frames, loop=None):
    A[no] = (box, frames, loop)


def f(pose, t, atk=None):
    return (pose, t, atk)


anim(0, "stand", [f("idle0", 8), f("idle1", 8), f("idle2", 8), f("idle1", 8)])
anim(5, "stand", [f("turn0", 3), f("turn1", 3)])
anim(6, "crouch", [f("cturn0", 3), f("crouch0", 3)])
anim(10, "crouch", [f("squat", 3)])
anim(11, "crouch", [f("crouch0", 10), f("crouch1", 10)])
anim(12, "stand", [f("squat", 3)])
anim(20, "stand", [f("walk%d" % i, 5) for i in range(6)])
anim(21, "stand", [f("walkb%d" % i, 5) for i in range(6)])
anim(40, "stand", [f("jsquat", 4)])
anim(41, "air", [f("jup_rise", 4), f("jup_top", -1)])
anim(42, "air", [f("jf_rise", 4), f("jf_rise", -1)])
anim(43, "air", [f("jb_rise", 4), f("jb_rise", -1)])
anim(44, "air", [f("jup_fall", 4), f("jup_fall", -1)])
anim(45, "air", [f("jf_fall", 4), f("jf_fall", -1)])
anim(46, "air", [f("jb_fall", 4), f("jb_fall", -1)])
anim(47, "stand", [f("land", 3), f("squat", 3)])
anim(170, "stand", [f("lose", 8), f("lose", -1)])
anim(181, "stand", [f("win", 10), f("win", -1)])
anim(195, "stand", [f("g_stand", 10), f("win", 20), f("g_stand", 10)])

# normals --------------------------------------------------------------------
anim(200, "stand", [f("p_wind", 3), f("p_ext", 4, (0, -74, 44, -58)), f("p_back", 7)])
anim(230, "stand", [f("k_wind", 4), f("k_ext", 5, (6, -48, 52, -26)), f("k_back", 8)])
anim(400, "crouch", [f("cp_wind", 3), f("cp_ext", 4, (0, -44, 46, -26)), f("cp_back", 7)])
anim(430, "crouch", [f("ck_wind", 4), f("ck_ext", 6, (6, -16, 56, 0)), f("ck_back", 9)])
anim(600, "air", [f("jp_wind", 3), f("jp_ext", 8, (0, -62, 42, -38)), f("jp_ext", -1)])
anim(630, "air", [f("jk_wind", 3), f("jk_ext", 9, (4, -40, 50, -8)), f("jk_ext", -1)])

# guard ----------------------------------------------------------------------
anim(120, "stand", [f("g_stand", 3)])
anim(121, "crouch", [f("g_crouch", 3)])
anim(122, "air", [f("g_air", 3)])
anim(130, "stand", [f("g_stand", -1)])
anim(131, "crouch", [f("g_crouch", -1)])
anim(132, "air", [f("g_air", -1)])
anim(140, "stand", [f("g_stand", 3)])
anim(141, "crouch", [f("g_crouch", 3)])
anim(142, "air", [f("g_air", 3)])
anim(150, "stand", [f("gh_stand", 4), f("g_stand", 4), f("gh_stand", -1)], None)
anim(151, "crouch", [f("gh_crouch", 4), f("g_crouch", 4), f("gh_crouch", -1)])
anim(152, "air", [f("gh_air", 4), f("g_air", 4), f("gh_air", -1)])

# get hit ----------------------------------------------------------------------
for base, kind in ((5000, "h"), (5010, "l")):
    for k in range(3):
        anim(base + k, "stand", [f("hit_%s0" % kind, 2), f("hit_%s1" % kind, 3), f("hit_%s1" % kind, -1)])
    for k in range(3):
        anim(base + 5 + k, "stand", [f("hit_%s1" % kind, 4), f("hit_%s0" % kind, 4), f("idle0", 3)])
for k in range(3):
    anim(5020 + k, "crouch", [f("hit_c0", 2), f("hit_c1", 3), f("hit_c1", -1)])
    anim(5025 + k, "crouch", [f("hit_c1", 4), f("hit_c0", 4), f("crouch0", 3)])
anim(5030, "air", [f("hit_air", 3), f("hit_air", -1)])
anim(5035, "air", [f("hit_air", 3), f("fall_up", -1)])
anim(5040, "air", [f("fall_up", -1)])
anim(5050, "air", [f("fall_up", -1)])
anim(5051, "air", [f("fall_dn", 6), f("fall_dn2", -1)])
anim(5061, "air", [f("trip", -1)])
anim(5070, "lie", [f("lie_hit", 4), f("lie", -1)])
anim(5080, "air", [f("bounce", -1)])
anim(5090, "lie", [f("lie_hit", 3), f("lie", -1)])
anim(5100, "air", [f("bounce", 6), f("lie_hit", -1)])
anim(5101, "lie", [f("lie", -1)])
anim(5110, "stand", [f("lie", 4), f("sit", 6), f("getup", 6), f("squat", 4)])
anim(5120, "lie", [f("lie", -1)])
anim(5150, "stand", [f("getup", 4), f("squat", 6)])
anim(5160, "lie", [f("lie_hit", 3), f("lie", -1)])
anim(5170, "lie", [f("lie_hit", 3), f("lie", -1)])
anim(5200, "air", [f("recover", 6), f("recover", -1)])
anim(5210, "stand", [f("dizzy", 12), f("idle1", 12)])
anim(5300, "stand", [f("dizzy", 12), f("idle1", 12)])


# ----------------------------------------------------------------------------
# SFF v1 writer
def pcx_bytes(img, pal):
    w, h = img.size
    bpl = w + (w & 1)
    hdr = struct.pack("<BBBBHHHHHH", 10, 5, 1, 8, 0, 0, w - 1, h - 1, 72, 72)
    hdr += bytes(48) + bytes([0, 1]) + struct.pack("<HH", bpl, 1) + bytes(128 - len(hdr) - 48 - 2 - 4)
    # (header layout: ... colormap(48) reserved nplanes bpl palinfo filler)
    hdr = bytearray(128)
    hdr[0:4] = bytes([10, 5, 1, 8])
    struct.pack_into("<HHHHHH", hdr, 4, 0, 0, w - 1, h - 1, 72, 72)
    hdr[65] = 1
    struct.pack_into("<H", hdr, 66, bpl)
    struct.pack_into("<H", hdr, 68, 1)
    px = img.tobytes()
    out = bytearray(hdr)
    for y in range(h):
        row = px[y * w:(y + 1) * w] + (b"\x00" if w & 1 else b"")
        i = 0
        while i < len(row):
            v = row[i]
            n = 1
            while i + n < len(row) and row[i + n] == v and n < 63:
                n += 1
            if n > 1 or v >= 0xC0:
                out += bytes([0xC0 | n, v])
            else:
                out.append(v)
            i += n
    out.append(0x0C)
    for c in pal:
        out += bytes(c)
    return bytes(out)


def write_sff(path, sprites, pal):
    """sprites: list of (group, image, PIL image, axisx, axisy)"""
    data = bytearray()
    data += b"ElecbyteSpr\0" + bytes([0, 0, 0, 1])
    groups = len({s[0] for s in sprites})
    data += struct.pack("<IIII", groups, len(sprites), 512, 32)
    data += bytes([1, 0, 0, 0]) + bytes(476)
    assert len(data) == 512
    for n, (g, i, img, ax, ay) in enumerate(sprites):
        blob = pcx_bytes(img, pal)
        nxt = len(data) + 32 + len(blob) if n + 1 < len(sprites) else 0
        sub = struct.pack("<IIhhHHHB", nxt, len(blob), ax, ay, g, i, 0, 0 if n == 0 else 1) + bytes(13)
        assert len(sub) == 32
        data += sub + blob
    with open(path, "wb") as fh:
        fh.write(data)


def mask_of(img):
    return Image.frombytes("L", img.size, bytes(255 if b else 0 for b in img.tobytes()))


def crop(img):
    bbox = mask_of(img).getbbox()
    return img.crop(bbox), bbox


# ----------------------------------------------------------------------------
def main():
    os.makedirs(OUT, exist_ok=True)
    pal = make_palette(PALETTES[0])

    # assign sprite numbers: group = first anim using the pose, image = running index
    pose_spr = {}
    count = {}
    sprites = []
    for no in sorted(A):
        for pose, _, _ in A[no][1]:
            if pose in pose_spr:
                continue
            g = no
            i = count.get(g, 0)
            count[g] = i + 1
            pose_spr[pose] = (g, i)
            img, bbox = crop(render(POSES[pose]))
            sprites.append((g, i, img, AX - bbox[0], AY - bbox[1]))
    # portraits: 9000,0 select portrait; 9000,1 small face; 9000,2 vs-screen portrait
    for i, (w, h, s) in enumerate(((100, 100, .3), (25, 25, .34), (120, 140, .3))):
        sprites.append((9000, i, portrait(w, h, s), w // 2, h))
    sprites.sort(key=lambda s: (s[0], s[1]))
    # SFF v1: the first sprite carries the shared palette
    write_sff(os.path.join(OUT, "template.sff"), sprites, pal)

    # act palettes (MUGEN .act = reversed order)
    for n, p in enumerate(PALETTES, 1):
        full = make_palette(p)
        with open(os.path.join(OUT, "template_%d.act" % n), "wb") as fh:
            for c in reversed(full):
                fh.write(bytes(c))

    # air
    lines = ["; Generated by tools/gen_template_char.py -- hand-edit freely afterwards.",
             "; Sprite numbers: (group,image).  Clsn1 = attack boxes, Clsn2 = hurt boxes.", ""]
    for no in sorted(A):
        box, frames, loop = A[no]
        lines.append("[Begin Action %d]" % no)
        lines.append("Clsn2Default: %d" % len(CLSN2[box]))
        for k, b in enumerate(CLSN2[box]):
            lines.append("  Clsn2[%d] = %d,%d,%d,%d" % ((k,) + b))
        for idx, (pose, t, atk) in enumerate(frames):
            if loop is not None and idx == loop:
                lines.append("Loopstart")
            if atk:
                lines.append("Clsn1: 1")
                lines.append("  Clsn1[0] = %d,%d,%d,%d" % atk)
            g, i = pose_spr[pose]
            lines.append("%d,%d, 0,0, %d" % (g, i, t))
        lines.append("")
    with open(os.path.join(OUT, "template.air"), "w") as fh:
        fh.write("\n".join(lines))
    print("wrote %d sprites, %d animations -> %s" % (len(sprites), len(A), os.path.abspath(OUT)))

    if "--sheet" in sys.argv:
        names = list(POSES)
        cols = 10
        rows = (len(names) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * CW // 2, rows * CH // 2), (90, 110, 140))
        rp = make_palette(PALETTES[0])
        flat = [v for c in rp for v in c]
        for n, name in enumerate(names):
            im = render(POSES[name])
            im.putpalette(flat)
            im = im.convert("RGBA")
            mask = mask_of(render(POSES[name]))
            small = im.resize((CW // 2, CH // 2), Image.NEAREST).convert("RGB")
            sheet.paste(small, ((n % cols) * CW // 2, (n // cols) * CH // 2),
                        mask.resize((CW // 2, CH // 2), Image.NEAREST))
        sheet.save(sys.argv[sys.argv.index("--sheet") + 1])


if __name__ == "__main__":
    main()
