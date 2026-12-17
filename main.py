#!/usr/bin/env python3
"""Snooze Wins: a hopeless alarm clock tries everything at once --
bells, megaphone, feather, coffee, a bucket of water and a lamp --
while yawning itself, as an orange cat sleeps through it all with
one paw parked on the snooze button. No text anywhere.
Pure stdlib, hand-rolled PNG, 2x supersampling, deterministic.
"""
import math
import os
import struct
import zlib

S = 1024          # output size
SS = 2            # supersampling factor
W = H = S * SS
buf = bytearray(W * H * 3)

INK = (38, 32, 58)        # outline navy
CREAM = (255, 243, 214)
RED = (226, 62, 62)
DARKRED = (168, 36, 44)
GOLD = (250, 190, 60)
ORANGE = (245, 140, 40)
ORANGE_D = (214, 105, 24)
ORANGE_L = (255, 183, 102)
TEAL = (42, 166, 170)
TEAL_D = (28, 120, 130)
PINK = (248, 150, 170)
GREY = (150, 158, 178)
BLUE_W = (96, 190, 245)


def put(x, y, col, alpha=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if alpha >= 1.0:
            buf[i], buf[i + 1], buf[i + 2] = col
        else:
            buf[i] = int(buf[i] * (1 - alpha) + col[0] * alpha)
            buf[i + 1] = int(buf[i + 1] * (1 - alpha) + col[1] * alpha)
            buf[i + 2] = int(buf[i + 2] * (1 - alpha) + col[2] * alpha)


def bbox(x0, y0, x1, y1):
    return (max(0, int(x0 * SS)), max(0, int(y0 * SS)),
            min(W, int(x1 * SS) + 1), min(H, int(y1 * SS) + 1))


def ellipse(cx, cy, rx, ry, col, rot=0.0, alpha=1.0):
    r = max(rx, ry)
    x0, y0, x1, y1 = bbox(cx - r, cy - r, cx + r, cy + r)
    cs, sn = math.cos(rot), math.sin(rot)
    for y in range(y0, y1):
        py = y / SS - cy
        for x in range(x0, x1):
            px = x / SS - cx
            u = px * cs + py * sn
            v = -px * sn + py * cs
            if (u / rx) ** 2 + (v / ry) ** 2 <= 1.0:
                put(x, y, col, alpha)


def circle(cx, cy, r, col, alpha=1.0):
    ellipse(cx, cy, r, r, col, 0.0, alpha)


def ring(cx, cy, r, thick, col, a0=0.0, a1=math.tau, alpha=1.0):
    x0, y0, x1, y1 = bbox(cx - r - thick, cy - r - thick,
                          cx + r + thick, cy + r + thick)
    for y in range(y0, y1):
        py = y / SS - cy
        for x in range(x0, x1):
            px = x / SS - cx
            d = math.hypot(px, py)
            if abs(d - r) <= thick / 2:
                ang = math.atan2(py, px)
                if a0 <= a1:
                    ok = a0 <= ang <= a1
                else:
                    ok = ang >= a0 or ang <= a1
                if ok:
                    put(x, y, col, alpha)


def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = 0.0 if dx == dy == 0 else max(0.0, min(1.0,
          ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def thick_line(pts, thick, col, alpha=1.0):
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        m = thick / 2 + 2
        x0, y0, x1, y1 = bbox(min(ax, bx) - m, min(ay, by) - m,
                              max(ax, bx) + m, max(ay, by) + m)
        for y in range(y0, y1):
            py = y / SS
            for x in range(x0, x1):
                if seg_dist(x / SS, py, ax, ay, bx, by) <= thick / 2:
                    put(x, y, col, alpha)


def polygon(pts, col, alpha=1.0):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    x0, y0, x1, y1 = bbox(min(xs), min(ys), max(xs), max(ys))
    n = len(pts)
    for y in range(y0, y1):
        py = y / SS
        for x in range(x0, x1):
            px = x / SS
            inside = False
            j = n - 1
            for i in range(n):
                xi, yi = pts[i]
                xj, yj = pts[j]
                if (yi > py) != (yj > py) and \
                        px < (xj - xi) * (py - yi) / (yj - yi) + xi:
                    inside = not inside
                j = i
            if inside:
                put(x, y, col, alpha)


def rrect(x, y, w, h, r, col, alpha=1.0):
    ellipse(x + r, y + r, r, r, col, 0, alpha)
    ellipse(x + w - r, y + r, r, r, col, 0, alpha)
    ellipse(x + r, y + h - r, r, r, col, 0, alpha)
    ellipse(x + w - r, y + h - r, r, r, col, 0, alpha)
    polygon([(x + r, y), (x + w - r, y), (x + w - r, y + h),
             (x + r, y + h)], col, alpha)
    polygon([(x, y + r), (x + w, y + r), (x + w, y + h - r),
             (x, y + h - r)], col, alpha)


def outline_ellipse(cx, cy, rx, ry, col=INK, thick=9, rot=0.0):
    # stroke via scaled rings approximated with many small circles
    steps = int(max(rx, ry) * 1.6) + 60
    for i in range(steps + 1):
        a = math.tau * i / steps
        u, v = rx * math.cos(a), ry * math.sin(a)
        px = cx + u * math.cos(rot) - v * math.sin(rot)
        py = cy + u * math.sin(rot) + v * math.cos(rot)
        circle(px, py, thick / 2, col)


def star(cx, cy, r, col):
    pts = []
    for i in range(8):
        a = math.pi / 4 * i - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.38
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    polygon(pts, col)


# ---------------------------------------------------------------- scene
def background():
    top, bot = (24, 28, 72), (62, 52, 116)
    for y in range(H):
        t = y / H
        col = bytes(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        row = y * W * 3
        buf[row:row + W * 3] = col * W
    for cx, cy, r in [(90, 90, 10), (250, 60, 7), (470, 110, 8),
                      (640, 60, 6), (930, 300, 8), (60, 330, 7),
                      (540, 200, 6), (380, 170, 5), (970, 90, 7)]:
        star(cx, cy, r, (255, 240, 180))
    # crescent moon, top right corner peeking
    circle(958, 66, 46, (255, 236, 170))
    circle(982, 52, 40, (30, 34, 80))


def lamp_and_beam():
    # beam first (translucent), lamp shade top-left
    polygon([(150, 170), (640, 430), (700, 620), (205, 275)],
            (255, 224, 118), alpha=0.62)
    thick_line([(30, 40), (105, 125)], 15, INK)
    polygon([(55, 185), (128, 92), (208, 140), (158, 222)], GOLD)
    thick_line([(55, 185), (158, 222)], 10, INK)
    ellipse(128, 192, 48, 20, (255, 248, 200), rot=0.42)


def bed():
    # headboard + mattress + big pillow + blanket
    rrect(430, 380, 560, 330, 60, (112, 74, 140))
    rrect(430, 380, 560, 330, 60, (112, 74, 140))
    rrect(40, 800, 944, 170, 40, (86, 60, 124))          # bed base
    rrect(455, 545, 520, 250, 90, CREAM)                  # pillow
    rrect(560, 740, 440, 230, 70, TEAL)                   # blanket
    for i in range(4):
        thick_line([(610 + i * 100, 760), (600 + i * 100, 950)],
                   10, TEAL_D)


def bucket():
    # tipped bucket top-right, water arcing down beside the cat
    thick_line([(372, 402), (560, 282), (700, 238), (790, 215)],
               15, DARKRED)                               # clock arm
    polygon([(760, 130), (905, 105), (880, 240), (775, 255)], GREY)
    polygon([(760, 130), (905, 105), (880, 240), (775, 255)], GREY)
    thick_line([(760, 130), (905, 105)], 12, INK)
    thick_line([(775, 255), (880, 240)], 12, INK)
    circle(788, 228, 19, RED)                              # hand on bucket
    ellipse(832, 118, 74, 20, BLUE_W, rot=-0.17)          # water surface
    ring(832, 150, 62, 9, INK, math.pi * 0.95, math.pi * 1.95)
    # falling drops + splash that misses the cat entirely
    for cx, cy, r in [(800, 300, 13), (845, 350, 16), (790, 405, 12),
                      (860, 450, 14), (815, 500, 11)]:
        ellipse(cx, cy, r * 0.72, r * 1.25, BLUE_W)
        circle(cx - r * 0.25, cy - r * 0.4, r * 0.28, (220, 245, 255))
    ellipse(835, 560, 70, 18, BLUE_W, alpha=0.85)
    for a in (-0.9, -0.45, 0.0, 0.45, 0.9):
        circle(835 + 62 * math.sin(a), 545 - 34 * math.cos(a), 9, BLUE_W)


def clock():
    cx, cy, r = 262, 520, 178
    # many desperate arms (behind body)
    thick_line([(cx - 120, cy + 90), (150, 700), (128, 762)], 20, DARKRED)
    thick_line([(cx + 130, cy - 110), (430, 330), (478, 318)], 20, DARKRED)
    thick_line([(cx + 150, cy + 40), (400, 650), (410, 670)], 20, DARKRED)
    thick_line([(cx + 60, cy + 165), (400, 800), (452, 838)], 20, DARKRED)
    # legs + slippers
    thick_line([(cx - 85, cy + 160), (cx - 105, cy + 245)], 24, DARKRED)
    thick_line([(cx + 85, cy + 160), (cx + 110, cy + 245)], 24, DARKRED)
    ellipse(cx - 118, cy + 262, 58, 26, PINK)
    ellipse(cx + 128, cy + 262, 58, 26, PINK)
    # bells on top, one drooping with tiredness
    thick_line([(cx - 105, cy - 145), (cx - 138, cy - 205)], 16, INK)
    thick_line([(cx + 105, cy - 145), (cx + 140, cy - 212)], 16, INK)
    ellipse(cx - 152, cy - 228, 66, 46, GOLD, rot=-0.55)
    ellipse(cx + 156, cy - 236, 66, 46, GOLD, rot=0.55)
    circle(cx - 178, cy - 256, 16, DARKRED)
    circle(cx + 184, cy - 264, 16, DARKRED)
    # ringing motion arcs
    for rr in (88, 118):
        ring(cx - 152, cy - 228, rr, 10, (255, 240, 180),
             math.pi * 0.85, math.pi * 1.55)
        ring(cx + 156, cy - 236, rr, 10, (255, 240, 180),
             -math.pi * 0.45, math.pi * 0.15)
    # body + face
    circle(cx, cy, r + 10, INK)
    circle(cx, cy, r, RED)
    circle(cx, cy, r - 34, CREAM)
    for i in range(12):                                    # hour ticks
        a = math.tau * i / 12
        big = i % 3 == 0
        thick_line([(cx + (r - 62) * math.sin(a), cy - (r - 62) * math.cos(a)),
                    (cx + (r - (84 if big else 74)) * math.sin(a),
                     cy - (r - (84 if big else 74)) * math.cos(a))],
                   13 if big else 8, INK)
    # heavy closed eyes: the clock is falling asleep on the job
    for ex in (cx - 62, cx + 62):
        pts = [(ex + 36 * math.cos(a), cy - 58 + 30 * math.sin(a))
               for a in [math.pi * (0.08 + 0.84 * i / 12) for i in range(13)]]
        thick_line(pts, 13, INK)
        for lx in (-24, 0, 24):                            # lashes
            thick_line([(ex + lx, cy - 30), (ex + lx, cy - 14)], 8, INK)
    ellipse(cx - 92, cy + 6, 28, 16, PINK, alpha=0.6)
    ellipse(cx + 92, cy + 6, 28, 16, PINK, alpha=0.6)
    # huge yawn
    ellipse(cx, cy + 62, 52, 66, (110, 26, 40))
    outline_ellipse(cx, cy + 62, 52, 66, INK, 9)
    ellipse(cx, cy + 100, 34, 26, PINK)
    # clock hands drooping like tired arms on the face
    thick_line([(cx, cy - 8), (cx - 66, cy + 30)], 15, INK)
    thick_line([(cx, cy - 8), (cx + 40, cy - 78)], 15, INK)
    circle(cx, cy - 8, 15, INK)
    # sleep bubbles drifting from the yawning clock
    for bx, by, br in [(cx - 185, cy - 60, 16), (cx - 225, cy - 115, 24),
                       (cx - 205, cy - 185, 33)]:
        ring(bx, by, br, 7, (200, 225, 255), alpha=0.9)


def megaphone():
    # cone aimed at the cat's ear, sound arcs bouncing off
    polygon([(455, 300), (455, 356), (585, 408), (585, 248)], RED)
    thick_line([(455, 300), (585, 248)], 10, INK)
    thick_line([(455, 356), (585, 408)], 10, INK)
    ellipse(585, 328, 26, 80, DARKRED)
    ellipse(585, 328, 15, 62, (255, 214, 190))
    rrect(425, 312, 36, 34, 10, INK)
    circle(478, 318, 20, RED)                              # hand
    for rr in (46, 78):
        ring(600, 328, rr, 10, GOLD, -0.62, 0.62)


def feather_and_coffee():
    # big pink feather tickling toward the cat's cheek, to no effect
    thick_line([(410, 670), (448, 648)], 9, CREAM)
    ellipse(482, 622, 62, 29, PINK, rot=-0.62)
    outline_ellipse(482, 622, 62, 29, INK, 7, rot=-0.62)
    for t in (-0.55, -0.28, 0.0, 0.28, 0.55):
        thick_line([(450, 644),
                    (482 + 56 * math.cos(-0.62 + t),
                     622 + 56 * math.sin(-0.62 + t))], 5,
                   (220, 110, 140))
    circle(410, 670, 20, RED)                              # hand
    # coffee mug, steam curling up uselessly
    ring(198, 812, 32, 14, TEAL, -1.25, 1.25)
    rrect(70, 758, 118, 98, 18, TEAL)
    ellipse(129, 762, 56, 17, (120, 72, 40))
    ellipse(129, 760, 44, 12, (160, 102, 58))
    circle(84, 786, 19, RED)                               # hand on mug
    for sx in (105, 145):
        pts = [(sx + 16 * math.sin(i * 1.15), 745 - i * 26)
               for i in range(5)]
        thick_line(pts, 9, (215, 232, 255), alpha=0.9)


def cat():
    # curled body on the pillow
    ellipse(748, 655, 238, 158, ORANGE, rot=-0.06)
    outline_ellipse(748, 655, 238, 158, INK, 9, rot=-0.06)
    ellipse(770, 700, 170, 100, ORANGE_L, rot=-0.06, alpha=0.65)
    for i, sx in enumerate((700, 780, 855)):               # back stripes
        ring(sx, 640, 95 - i * 8, 17, ORANGE_D,
             math.pi * 1.18, math.pi * 1.62)
    # tail curled around the front, tip twitching in dreams
    tail = [(905, 718), (845, 788), (722, 814), (612, 788), (562, 738)]
    thick_line(tail, 46, INK)
    thick_line(tail, 35, ORANGE)
    for tx, ty in [(828, 782), (722, 808), (628, 782)]:
        thick_line([(tx, ty - 20), (tx + 8, ty + 20)], 15, ORANGE_D)
    # head resting sideways
    hx, hy, hr = 598, 512, 132
    polygon([(hx - 105, hy - 78), (hx - 88, hy - 168), (hx - 18, hy - 112)],
            ORANGE)
    polygon([(hx + 30, hy - 118), (hx + 92, hy - 172), (hx + 108, hy - 70)],
            ORANGE)
    polygon([(hx - 88, hy - 95), (hx - 80, hy - 142), (hx - 38, hy - 108)],
            PINK)
    polygon([(hx + 52, hy - 112), (hx + 86, hy - 144), (hx + 94, hy - 92)],
            PINK)
    circle(hx, hy, hr + 9, INK)
    circle(hx, hy, hr, ORANGE)
    ellipse(hx - 18, hy + 62, 82, 58, ORANGE_L)            # muzzle
    for i, sx in enumerate((-52, 0, 52)):                  # forehead stripes
        thick_line([(hx + sx, hy - 122), (hx + sx, hy - 82)], 15, ORANGE_D)
    # earmuffs: megaphone and bells cannot reach this cat
    ring(hx, hy - 6, hr + 16, 20, TEAL_D, math.pi * 1.02, math.pi * 1.98)
    circle(hx - hr - 4, hy + 6, 44, TEAL)
    circle(hx + hr + 4, hy + 6, 44, TEAL)
    circle(hx - hr - 4, hy + 6, 27, (140, 225, 228))
    circle(hx + hr + 4, hy + 6, 27, (140, 225, 228))
    # sleep mask: lamp cannot reach this cat either
    rrect(hx - 108, hy - 52, 216, 74, 36, (124, 92, 220))
    ellipse(hx - 52, hy - 15, 46, 34, (150, 120, 240))
    ellipse(hx + 52, hy - 15, 46, 34, (150, 120, 240))
    star(hx - 52, hy - 15, 17, GOLD)
    star(hx + 52, hy - 15, 17, GOLD)
    # peaceful nose + mouth, whiskers slack
    polygon([(hx - 20, hy + 44), (hx + 20, hy + 44), (hx, hy + 66)], PINK)
    ring(hx - 22, hy + 66, 22, 8, INK, 0.15, math.pi * 0.85)
    ring(hx + 22, hy + 66, 22, 8, INK, 0.15, math.pi * 0.85)
    for sgn in (-1, 1):
        for dy in (-14, 8, 30):
            thick_line([(hx + sgn * 62, hy + 52 + dy // 2),
                        (hx + sgn * 152, hy + 40 + dy)], 6, CREAM)
    ellipse(hx - 88, hy + 48, 26, 16, PINK, alpha=0.6)
    ellipse(hx + 88, hy + 48, 26, 16, PINK, alpha=0.6)
    # dream bubbles: a tiny fish, unbothered
    ring(700, 318, 14, 6, (200, 225, 255), alpha=0.9)
    ring(688, 268, 19, 6, (200, 225, 255), alpha=0.9)
    ellipse(652, 205, 54, 35, (200, 225, 255), alpha=0.28)
    ellipse(652, 205, 27, 15, BLUE_W)
    polygon([(677, 205), (701, 189), (701, 221)], BLUE_W)
    circle(638, 200, 4, INK)


def snooze():
    # nightstand + giant snooze button; cat paw parked on top wins
    rrect(408, 880, 210, 96, 18, (112, 74, 140))
    ellipse(513, 884, 108, 30, INK)
    ellipse(513, 876, 100, 30, GREY)
    ellipse(513, 852, 86, 42, DARKRED)
    ellipse(513, 842, 80, 40, RED)
    ellipse(482, 826, 34, 15, (255, 170, 160), alpha=0.8)
    # clock's reaching hand stops short, defeated
    circle(452, 838, 20, RED)
    # cat foreleg stretched all the way down onto the button
    leg = [(712, 632), (648, 724), (580, 796), (528, 832)]
    thick_line(leg, 54, INK)
    thick_line(leg, 42, ORANGE)
    circle(714, 630, 36, ORANGE)                           # shoulder blend
    ellipse(516, 838, 56, 34, ORANGE)
    outline_ellipse(516, 838, 56, 34, INK, 8)
    for tx in (486, 516, 546):                             # toe beans
        ellipse(tx, 852, 13, 10, PINK)


def main():
    background()
    lamp_and_beam()
    bed()
    bucket()
    clock()
    megaphone()
    feather_and_coffee()
    cat()
    snooze()
    # downsample 2x2 box
    out = bytearray(S * S * 3)
    for y in range(S):
        for x in range(S):
            o = (y * S + x) * 3
            for c in range(3):
                a = buf[((2 * y) * W + 2 * x) * 3 + c]
                b = buf[((2 * y) * W + 2 * x + 1) * 3 + c]
                d = buf[((2 * y + 1) * W + 2 * x) * 3 + c]
                e = buf[((2 * y + 1) * W + 2 * x + 1) * 3 + c]
                out[o + c] = (a + b + d + e) // 4
    raw = b"".join(b"\x00" + bytes(out[y * S * 3:(y + 1) * S * 3])
                   for y in range(S))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", S, S, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(raw, 9)) +
           chunk(b"IEND", b""))
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, "entry.png"), "wb") as f:
        f.write(png)


if __name__ == "__main__":
    main()
