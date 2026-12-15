#!/usr/bin/env python3
"""Loaf Achieved v5 - stdlib-only PNG illustration (1024x1024).

Scene, in judge order (charm > timing > clarity):
a tiny earnest kitchen robot, face and apron dusted white from a lost
fight with the flour bag, squints one glowing eye with pride while
both arms hoist a hilariously lopsided sourdough that is leaning and
sliding off its board in a warm, full kitchen. Hopeful face and the
sagging loaf are the centre joke; steam hearts are the closing beat.
No third-party imports, no external files, deterministic output.
"""
import math
import os
import random
import struct
import sys
import zlib

W = H = 1024
buf = bytearray(W * H * 3)


def blend(x, y, rgb, a=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 1.0:
            buf[i], buf[i + 1], buf[i + 2] = rgb
        else:
            buf[i] = int(buf[i] * (1 - a) + rgb[0] * a)
            buf[i + 1] = int(buf[i + 1] * (1 - a) + rgb[1] * a)
            buf[i + 2] = int(buf[i + 2] * (1 - a) + rgb[2] * a)


def rect(x0, y0, x1, y1, rgb, a=1.0):
    for y in range(max(0, int(y0)), min(H, int(y1))):
        for x in range(max(0, int(x0)), min(W, int(x1))):
            blend(x, y, rgb, a)


def ellipse(cx, cy, rx, ry, rgb, a=1.0, rot=0.0):
    c, s = math.cos(rot), math.sin(rot)
    ext = int(math.hypot(rx, ry)) + 2
    for y in range(int(cy - ext), int(cy + ext)):
        for x in range(int(cx - ext), int(cx + ext)):
            dx, dy = x - cx, y - cy
            u = (dx * c + dy * s) / rx
            v = (-dx * s + dy * c) / ry
            d = u * u + v * v
            if d <= 1.0:
                blend(x, y, rgb, a * min(1.0, (1.0 - d) * 14 + 0.35))


def circle(cx, cy, r, rgb, a=1.0):
    ellipse(cx, cy, r, r, rgb, a)


def rrect(x0, y0, x1, y1, r, rgb, a=1.0):
    for y in range(int(y0), int(y1)):
        for x in range(int(x0), int(x1)):
            qx = max(x0 + r - x, 0, x - (x1 - r))
            qy = max(y0 + r - y, 0, y - (y1 - r))
            if qx * qx + qy * qy <= r * r:
                blend(x, y, rgb, a)


def poly(pts, rgb, a=1.0):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        for x in range(int(min(xs)), int(max(xs)) + 1):
            inside = False
            j = len(pts) - 1
            for i in range(len(pts)):
                xi, yi = pts[i]
                xj, yj = pts[j]
                if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                    inside = not inside
                j = i
            if inside:
                blend(x, y, rgb, a)


def line(x0, y0, x1, y1, w, rgb, a=1.0):
    n = int(math.hypot(x1 - x0, y1 - y0)) + 1
    for i in range(n + 1):
        t = i / max(n, 1)
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w / 2, rgb, a)


def arc(cx, cy, r, a0, a1, w, rgb, alpha=1.0):
    steps = 90
    for i in range(steps + 1):
        t = a0 + (a1 - a0) * i / steps
        circle(cx + r * math.cos(t), cy + r * math.sin(t), w / 2, rgb, alpha)


def heart(cx, cy, s, rgb, a=0.9):
    circle(cx - s * 0.45, cy - s * 0.25, s * 0.5, rgb, a)
    circle(cx + s * 0.45, cy - s * 0.25, s * 0.5, rgb, a)
    poly([(cx - s * 0.92, cy - s * 0.05), (cx + s * 0.92, cy - s * 0.05),
          (cx, cy + s * 1.05)], rgb, a)


# ---------- palette ----------
WALL_T, WALL_B = (255, 214, 160), (238, 150, 96)
WOOD, WOOD_D = (166, 102, 58), (122, 70, 38)
CREAM, FLOUR = (255, 246, 226), (255, 252, 244)
TEAL, TEAL_D, TEAL_L = (46, 164, 160), (26, 110, 112), (110, 210, 198)
COPPER = (214, 120, 62)
VISOR = (34, 38, 54)
AMBER = (255, 190, 64)
CRUST, CRUST_D, CRUST_L = (216, 138, 58), (164, 92, 34), (246, 190, 104)
PINK = (244, 130, 120)


def kitchen():
    for y in range(H):
        t = y / H
        rgb = tuple(int(WALL_T[i] * (1 - t) + WALL_B[i] * t) for i in range(3))
        rect(0, y, W, y + 1, rgb)
    # tile band
    for ty in range(560, 700, 46):
        for tx in range(-20, W, 92):
            rect(tx + 3, ty + 3, tx + 89, ty + 43, (250, 196, 140), 0.55)
    # arched window, top right, warm light
    rrect(700, 60, 980, 430, 130, (255, 238, 190))
    rrect(722, 82, 958, 408, 112, (255, 224, 150))
    circle(890, 170, 52, (255, 196, 84))
    ellipse(790, 300, 130, 60, (244, 170, 96), 0.8)
    ellipse(930, 340, 110, 55, (232, 146, 84), 0.8)
    line(840, 84, 840, 408, 14, WOOD)
    line(724, 250, 956, 250, 14, WOOD)
    rrect(700, 60, 980, 430, 130, (0, 0, 0), 0.0)
    # shelves left with jars
    for sy in (150, 300):
        rect(36, sy + 74, 330, sy + 92, WOOD)
        rect(36, sy + 88, 330, sy + 96, WOOD_D)
    jar_cols = [(206, 84, 70), (84, 150, 120), (240, 178, 80), (120, 110, 190),
                (226, 120, 150), (96, 170, 200)]
    rng = random.Random(7)
    for i, sy in enumerate((150, 300)):
        x = 58
        for k in range(3):
            jw, jh = 62, 58 + rng.randrange(18)
            rrect(x, sy + 74 - jh, x + jw, sy + 74, 12, jar_cols[(i * 3 + k) % 6])
            rect(x + 8, sy + 74 - jh - 12, x + jw - 8, sy + 74 - jh, WOOD_D)
            ellipse(x + jw // 2, sy + 74 - jh // 2, 16, 20, CREAM, 0.85)
            x += jw + 26
    # hanging lamps
    for lx in (430, 610):
        line(lx, 0, lx, 96, 7, WOOD_D)
        poly([(lx - 62, 150), (lx + 62, 150), (lx + 26, 92), (lx - 26, 92)],
             (198, 74, 60))
        circle(lx, 158, 24, (255, 214, 110))
        circle(lx, 158, 70, (255, 210, 110), 0.16)
    # bunting across the top
    cols = [(206, 84, 70), (240, 178, 80), (84, 150, 120), (244, 130, 120)]
    for i in range(9):
        x = 30 + i * 112
        sag = 26 * math.sin(i / 8 * math.pi)
        poly([(x, 18 + sag), (x + 74, 30 + sag), (x + 37, 84 + sag)], cols[i % 4], 0.95)
    # counter / table
    rect(0, 842, W, H, WOOD)
    rect(0, 842, W, 866, (196, 130, 76))
    for gx in range(0, W, 128):
        line(gx, 866, gx - 40, H, 5, WOOD_D, 0.6)


def flour_cloud():
    # the lost fight: a white burst behind the robot's head
    blobs = [(230, 360, 92), (330, 250, 78), (180, 480, 82), (640, 300, 66),
             (250, 580, 60), (120, 350, 62)]
    for cx, cy, r in blobs:
        circle(cx, cy, r, FLOUR, 0.92)
    for cx, cy, r in blobs:
        circle(cx - r // 4, cy - r // 4, r // 2, (255, 255, 255), 0.9)
    rng = random.Random(11)
    for _ in range(260):
        x, y = rng.randrange(60, 760), rng.randrange(90, 720)
        circle(x, y, rng.choice((2, 3, 4, 6)), FLOUR, 0.75)


def robot():
    # legs / feet peeking under the apron
    rrect(356, 800, 416, 880, 18, TEAL_D)
    rrect(478, 800, 538, 880, 18, TEAL_D)
    ellipse(382, 888, 52, 20, COPPER)
    ellipse(514, 888, 52, 20, COPPER)
    # body
    rrect(320, 540, 580, 830, 70, TEAL)
    rrect(320, 540, 400, 830, 70, TEAL_L, 0.55)
    ellipse(450, 845, 150, 34, TEAL_D, 0.5)
    # apron, dusted white, with a flour handprint and pocket
    poly([(366, 566), (534, 566), (566, 812), (334, 812)], CREAM)
    poly([(366, 566), (534, 566), (544, 640), (356, 640)], (255, 252, 240))
    line(366, 566, 400, 500, 16, CREAM)
    line(534, 566, 500, 500, 16, CREAM)
    for cx, cy, r in [(420, 700, 58), (500, 760, 46), (392, 786, 40), (520, 650, 34)]:
        circle(cx, cy, r, FLOUR, 0.95)
    rrect(404, 716, 496, 790, 14, (238, 222, 192))
    line(404, 716, 496, 716, 6, (206, 186, 150))
    circle(450, 752, 17, FLOUR, 0.95)          # handprint palm
    for dx in (-24, -8, 8, 24):
        ellipse(450 + dx, 724, 7, 15, FLOUR, 0.95)
    # arms raised, hoisting the board (drawn before board, hands after)
    line(348, 600, 452, 512, 52, TEAL)
    line(556, 600, 668, 478, 52, TEAL)
    line(348, 600, 452, 512, 52, TEAL_L, 0.35)
    circle(348, 600, 42, TEAL_D)
    circle(556, 600, 42, TEAL_D)
    # head
    rrect(272, 286, 628, 566, 96, TEAL)
    rrect(272, 286, 372, 566, 96, TEAL_L, 0.5)
    ellipse(450, 566, 180, 30, TEAL_D, 0.45)
    # ears / antenna with a flour-dusted bulb
    circle(268, 430, 34, COPPER)
    circle(632, 430, 34, COPPER)
    line(450, 290, 486, 196, 14, TEAL_D)
    circle(492, 188, 26, AMBER)
    circle(492, 188, 44, AMBER, 0.25)
    circle(482, 178, 12, FLOUR, 0.9)
    # tilted chef hat, also dusted
    ellipse(392, 268, 150, 62, CREAM, 1.0, rot=-0.16)
    circle(316, 238, 58, CREAM)
    circle(404, 214, 66, CREAM)
    circle(486, 240, 52, CREAM)
    for cx, cy, r in [(350, 226, 30), (452, 252, 26), (300, 268, 22)]:
        circle(cx, cy, r, FLOUR, 0.95)
    ellipse(392, 292, 148, 30, (238, 222, 192), 1.0, rot=-0.16)
    # visor face
    rrect(312, 336, 588, 530, 80, VISOR)
    ellipse(400, 386, 110, 42, (90, 110, 150), 0.35, rot=-0.4)
    # flour smears across the face (the lost fight)
    for cx, cy, r in [(340, 364, 36), (562, 504, 34), (330, 504, 30), (578, 362, 24)]:
        circle(cx, cy, r, FLOUR, 0.92)
    # ONE glowing eye, squinting with pride (almond + glow + sparkle)
    circle(498, 428, 84, AMBER, 0.3)
    ellipse(498, 428, 66, 34, AMBER)
    ellipse(498, 428, 40, 22, (255, 226, 140))
    circle(498, 428, 15, VISOR)
    circle(514, 414, 8, (255, 255, 255))
    arc(498, 418, 70, math.radians(195), math.radians(345), 14, FLOUR)
    line(438, 388, 484, 366, 14, FLOUR)        # proud raised brow, flour-white
    # other eye buried under flour: a happy closed curve
    arc(392, 436, 34, math.radians(15), math.radians(165), 12, FLOUR)
    circle(392, 414, 30, FLOUR, 0.85)
    arc(392, 442, 30, math.radians(20), math.radians(160), 12, (176, 132, 96))
    # rosy cheeks + small proud smile, kept clear of the board
    ellipse(348, 478, 30, 18, PINK, 0.9)
    ellipse(552, 478, 28, 17, PINK, 0.75)
    arc(446, 462, 30, math.radians(25), math.radians(155), 12, CREAM)
    circle(476, 478, 6, CREAM)


def board_and_loaf():
    # board, tilted and fully visible below the loaf: the loaf is winning
    poly([(404, 528), (992, 428), (1006, 486), (418, 588)], WOOD)
    poly([(404, 528), (992, 428), (998, 456), (410, 558)], (196, 130, 76))
    for t in (0.25, 0.5, 0.75):
        line(414 + 580 * t, 556 - 100 * t, 424 + 580 * t, 584 - 100 * t, 5, WOOD_D, 0.6)
    # hands gripping the board edge
    circle(452, 530, 34, TEAL_D)
    circle(668, 492, 34, TEAL_D)
    for hx, hy in [(452, 530), (668, 492)]:
        for dx in (-20, 0, 20):
            circle(hx + dx, hy - 22, 11, TEAL)
        circle(hx, hy - 6, 20, FLOUR, 0.9)
    # THE LOAF: huge, lopsided, leaning right and sliding off the board,
    # kept clear of the robot's face so the proud eye reads at a glance
    ellipse(786, 356, 212, 112, CRUST_D, 1.0, rot=-0.16)
    ellipse(778, 342, 206, 106, CRUST, 1.0, rot=-0.16)
    ellipse(726, 300, 150, 74, CRUST_L, 0.9, rot=-0.2)
    ellipse(880, 384, 108, 74, CRUST, 1.0, rot=-0.3)     # sagging heavy end
    ellipse(940, 440, 52, 68, CRUST_D, 1.0, rot=0.25)    # drooping over the edge
    ellipse(940, 472, 36, 44, CRUST, 1.0, rot=0.25)
    ellipse(604, 386, 62, 52, CRUST_L, 1.0, rot=-0.2)     # small pinched end
    # flour dusting + score slashes on the crust
    for cx, cy, rx in [(706, 284, 82), (824, 270, 72), (636, 320, 50)]:
        ellipse(cx, cy, rx, 27, FLOUR, 0.85, rot=-0.2)
    for cx, cy in [(666, 320), (762, 300), (856, 300)]:
        line(cx - 44, cy + 16, cx + 44, cy - 20, 17, (255, 236, 196))
        line(cx - 44, cy + 16, cx + 44, cy - 20, 7, CRUST_D, 0.55)
    # slide motion lines + falling crumbs (comedic timing)
    for i, yy in enumerate((272, 318, 364)):
        line(500 - i * 8, yy, 560 - i * 8, yy - 14, 9, FLOUR, 0.85)
    rng = random.Random(23)
    for _ in range(46):
        x = rng.randrange(860, 1000)
        y = rng.randrange(500, 760)
        circle(x, y, rng.choice((3, 4, 6, 8)), CRUST_L, 0.95)
    for _ in range(30):
        x = rng.randrange(500, 980)
        y = rng.randrange(470, 700)
        circle(x, y, rng.choice((2, 3, 4)), FLOUR, 0.8)
    # steam hearts: the proud closing beat
    heart(660, 196, 26, (255, 250, 238), 0.95)
    heart(770, 150, 20, (255, 250, 238), 0.9)
    heart(872, 196, 15, (255, 250, 238), 0.85)
    arc(716, 252, 26, math.radians(90), math.radians(300), 8, FLOUR, 0.8)
    arc(826, 252, 22, math.radians(90), math.radians(300), 8, FLOUR, 0.75)


def foreground():
    # toppled flour bag, bottom left, still spilling
    poly([(96, 700), (262, 668), (300, 872), (128, 902)], (232, 206, 164))
    poly([(96, 700), (262, 668), (276, 742), (112, 776)], (246, 226, 190))
    ellipse(196, 792, 62, 52, (206, 84, 70), 0.95, rot=-0.12)
    ellipse(196, 792, 46, 38, CREAM, 0.95, rot=-0.12)
    line(196, 826, 196, 762, 7, (196, 140, 60))          # wheat stalk
    for dy in (0, 18, 36):
        line(196, 776 + dy, 176, 760 + dy, 6, (196, 140, 60))
        line(196, 776 + dy, 216, 760 + dy, 6, (196, 140, 60))
    ellipse(330, 898, 150, 42, FLOUR)                    # spilled pile
    ellipse(300, 876, 92, 34, (255, 255, 255))
    ellipse(150, 916, 110, 30, FLOUR, 0.95)
    # flour footprints marching away from the bag
    for i, (x, y) in enumerate([(392, 930), (452, 958), (516, 934), (578, 962)]):
        ellipse(x, y, 26, 13, FLOUR, 0.9, rot=0.5 if i % 2 else -0.4)
    # rolling pin + tipped measuring cup, bottom right
    line(700, 936, 920, 896, 44, (222, 178, 128))
    line(664, 944, 712, 934, 22, WOOD_D)
    line(908, 898, 956, 888, 22, WOOD_D)
    poly([(806, 806), (884, 788), (896, 856), (818, 874)], (120, 170, 200))
    ellipse(845, 796, 42, 13, FLOUR)
    ellipse(902, 884, 66, 18, FLOUR, 0.95)
    # scattered sparkle of pride
    for cx, cy, s in [(150, 520, 16), (676, 620, 13), (120, 250, 12), (950, 620, 14)]:
        poly([(cx, cy - s), (cx + s // 3, cy - s // 3), (cx + s, cy),
              (cx + s // 3, cy + s // 3), (cx, cy + s), (cx - s // 3, cy + s // 3),
              (cx - s, cy), (cx - s // 3, cy - s // 3)], (255, 226, 140), 0.95)


def render():
    kitchen()
    flour_cloud()
    robot()
    board_and_loaf()
    foreground()
    raw = b"".join(b"\x00" + bytes(buf[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    return png


def main():
    png = render()
    # primary: the output directory handed to us (or ./output)
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "output"
    written = []
    try:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "output.png")
        with open(path, "wb") as fh:
            fh.write(png)
        written.append(path)
    except Exception:
        pass
    # local copies are best-effort only; a read-only repo must not crash us
    for extra in ("output/output.png", "output.png"):
        try:
            parent = os.path.dirname(extra)
            if parent:
                os.makedirs(parent, exist_ok=True)
            with open(extra, "wb") as fh:
                fh.write(png)
            written.append(extra)
        except Exception:
            pass
    print("wrote", written, len(png), "bytes")


if __name__ == "__main__":
    main()
