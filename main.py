#!/usr/bin/env python3
"""World's Worst Guard Dog: The Snack Heist.

Draws one original, completely wordless cartoon with PIL: a beaming guard
dog (cap, badge collar, wagging tail) proudly holding a snack bag open and
steadying a stool while a tiny masked raccoon on the kitchen counter stuffs
cookies into its sack. No text, letters or labels anywhere.

Writes /output/entry.png (1024x1024). Deterministic: fixed geometry, no
randomness, no clock. Rendered at 2x and downscaled for smooth edges.
"""
import os

from PIL import Image, ImageDraw

S = 2  # supersample factor
W = H = 1024

# palette
INK = (58, 38, 32)
WALL = (250, 231, 199)
WALL_SH = (240, 214, 175)
TEAL = (46, 128, 128)
TEAL_D = (32, 98, 102)
TEAL_L = (86, 160, 156)
WOOD = (196, 132, 82)
WOOD_D = (160, 100, 58)
CREAM = (255, 246, 226)
FLOOR = (222, 178, 140)
FLOOR_D = (198, 152, 112)
NIGHT = (38, 52, 96)
MOON = (250, 236, 180)
DOG = (232, 170, 96)
DOG_D = (196, 128, 64)
DOG_BELLY = (255, 238, 205)
EAR = (146, 88, 48)
PINK = (244, 130, 140)
TONGUE = (238, 102, 120)
CAP = (52, 84, 160)
CAP_D = (38, 62, 124)
GOLD = (250, 196, 64)
RAC = (150, 156, 168)
RAC_D = (96, 102, 118)
RAC_L = (216, 220, 228)
MASK = (52, 56, 72)
COOKIE = (214, 152, 84)
COOKIE_D = (150, 96, 48)
CHOC = (96, 56, 36)
RED = (214, 72, 72)
GREEN = (96, 176, 110)
WHITE = (255, 255, 255)


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


class Pen:
    def __init__(self, d):
        self.d = d

    def ell(self, x0, y0, x1, y1, fill, outline=INK, w=5):
        self.d.ellipse(box(x0, y0, x1, y1), fill=fill,
                       outline=outline, width=sc(w) if outline else 1)

    def rrect(self, x0, y0, x1, y1, r, fill, outline=INK, w=5):
        self.d.rounded_rectangle(box(x0, y0, x1, y1), radius=sc(r), fill=fill,
                                 outline=outline, width=sc(w) if outline else 1)

    def rect(self, x0, y0, x1, y1, fill, outline=None, w=4):
        self.d.rectangle(box(x0, y0, x1, y1), fill=fill,
                         outline=outline, width=sc(w) if outline else 1)

    def poly(self, seq, fill, outline=INK, w=5):
        self.d.polygon(pts(seq), fill=fill)
        if outline:
            self.d.line(pts(seq + [seq[0]]), fill=outline, width=sc(w), joint="curve")

    def line(self, seq, fill=INK, w=6):
        self.d.line(pts(seq), fill=fill, width=sc(w), joint="curve")
        for x, y in (seq[0], seq[-1]):  # round caps
            r = w / 2
            self.d.ellipse(box(x - r, y - r, x + r, y + r), fill=fill)

    def arc(self, x0, y0, x1, y1, a0, a1, fill=INK, w=6):
        self.d.arc(box(x0, y0, x1, y1), a0, a1, fill=fill, width=sc(w))

    def pieslice(self, x0, y0, x1, y1, a0, a1, fill, outline=INK, w=5):
        self.d.pieslice(box(x0, y0, x1, y1), a0, a1, fill=fill,
                        outline=outline, width=sc(w) if outline else 1)


def cookie(p, cx, cy, r=26, tilt=0):
    p.ell(cx - r, cy - r * 0.82, cx + r, cy + r * 0.82, COOKIE, w=4)
    for dx, dy in [(-0.45, -0.3), (0.1, -0.45), (0.5, 0.05), (-0.15, 0.3), (0.35, 0.45)]:
        p.ell(cx + dx * r - 5, cy + dy * r - 5, cx + dx * r + 5, cy + dy * r + 5,
              CHOC, outline=None)


def sparkle(p, cx, cy, r=20, fill=GOLD):
    p.poly([(cx, cy - r), (cx + r * 0.28, cy - r * 0.28), (cx + r, cy),
            (cx + r * 0.28, cy + r * 0.28), (cx, cy + r),
            (cx - r * 0.28, cy + r * 0.28), (cx - r, cy),
            (cx - r * 0.28, cy - r * 0.28)], fill, w=3)


def heart(p, cx, cy, r=18, fill=PINK):
    p.ell(cx - r, cy - r * 0.75, cx, cy + r * 0.25, fill, w=3)
    p.ell(cx, cy - r * 0.75, cx + r, cy + r * 0.25, fill, w=3)
    p.poly([(cx - r * 0.92, cy - r * 0.05), (cx + r * 0.92, cy - r * 0.05),
            (cx, cy + r)], fill, outline=None)
    p.line([(cx - r * 0.92, cy - r * 0.02), (cx, cy + r),
            (cx + r * 0.92, cy - r * 0.02)], INK, 3)


def kitchen(p):
    p.rect(0, 0, W, H, WALL)
    # wall tiles behind counter
    for i in range(9):
        p.line([(i * 128, 330), (i * 128, 585)], WALL_SH, 3)
    for y in (395, 460, 525):
        p.line([(0, y), (W, y)], WALL_SH, 3)
    # window, top-left, night outside
    p.rrect(56, 64, 330, 330, 18, NIGHT, w=8)
    p.ell(238, 92, 302, 156, MOON, outline=None)
    p.ell(222, 84, 282, 148, NIGHT, outline=None)
    for x, y, r in [(100, 120, 5), (160, 90, 4), (120, 200, 4), (270, 220, 5), (190, 260, 4)]:
        p.ell(x - r, y - r, x + r, y + r, WHITE, outline=None)
    p.line([(193, 64), (193, 330)], WOOD_D, 10)
    p.line([(56, 197), (330, 197)], WOOD_D, 10)
    p.rrect(56, 64, 330, 330, 18, None, w=8)
    p.rect(40, 330, 346, 352, WOOD, INK, 5)  # sill
    # little plant on sill
    p.poly([(96, 330), (108, 296), (150, 296), (162, 330)], RED, w=4)
    for dx, dy in [(-18, -34), (0, -46), (18, -34)]:
        p.ell(129 + dx - 15, 296 + dy - 12, 129 + dx + 15, 296 + dy + 14, GREEN, w=3)
    # upper cabinets, right
    p.rrect(560, 58, 978, 262, 14, TEAL, w=7)
    p.line([(769, 58), (769, 262)], TEAL_D, 6)
    p.rrect(586, 84, 743, 236, 10, TEAL_L, TEAL_D, 4)
    p.rrect(795, 84, 952, 236, 10, TEAL_L, TEAL_D, 4)
    p.ell(724, 150, 742, 168, GOLD, w=3)
    p.ell(800, 150, 818, 168, GOLD, w=3)
    # hanging lamp
    p.line([(445, 0), (445, 78)], INK, 6)
    p.poly([(388, 150), (502, 150), (474, 78), (416, 78)], RED, w=6)
    p.ell(422, 140, 468, 176, MOON, w=4)
    # fridge, far right edge
    p.rrect(884, 300, 1024, 880, 16, (196, 214, 222), w=7)
    p.line([(884, 470), (1024, 470)], (150, 172, 184), 6)
    p.line([(902, 500), (902, 590)], INK, 8)
    p.line([(902, 380), (902, 440)], INK, 8)
    # counter top + cabinets below
    p.rect(0, 585, 900, 632, WOOD, INK, 6)
    p.rect(0, 585, 900, 600, (222, 166, 110))
    p.rect(0, 632, 900, 884, TEAL, INK, 6)
    for x in (150, 380, 610):
        p.line([(x, 632), (x, 884)], TEAL_D, 6)
    for x0 in (24, 174, 404, 634):
        p.rrect(x0, 660, x0 + 108, 856, 10, TEAL_L, TEAL_D, 4)
        p.ell(x0 + 45, 690, x0 + 63, 708, GOLD, w=3)
    # floor tiles
    p.rect(0, 884, W, H, FLOOR)
    p.line([(0, 884), (W, 884)], INK, 6)
    for i in range(7):
        p.line([(i * 170 - 60, H), (i * 150 + 40, 884)], FLOOR_D, 5)
    p.line([(0, 954), (W, 954)], FLOOR_D, 5)


def stool(p):
    # step stool the dog is helpfully steadying, left of counter front
    p.rrect(96, 742, 300, 776, 10, RED, w=6)
    p.rrect(126, 664, 272, 696, 10, (226, 96, 96), w=6)
    p.line([(128, 776), (112, 920)], WOOD_D, 16)
    p.line([(268, 776), (284, 920)], WOOD_D, 16)
    p.line([(150, 696), (140, 742)], WOOD_D, 14)
    p.line([(248, 696), (258, 742)], WOOD_D, 14)


def dog(p):
    # tail, wagging hard out to the left (motion arcs behind the tip)
    for r in (46, 72, 98):
        p.arc(196 - r, 700 - r, 196 + r, 700 + r, 130, 205, DOG_D, 7)
    p.line([(330, 790), (238, 724), (198, 688)], DOG, 42)
    p.ell(172, 660, 226, 714, DOG_D, w=5)
    # hind legs + big feet
    p.line([(392, 800), (372, 918)], DOG, 62)
    p.line([(512, 800), (536, 918)], DOG, 62)
    p.ell(296, 896, 448, 962, DOG, w=6)
    p.ell(472, 896, 624, 962, DOG, w=6)
    for x in (348, 392, 524, 568):  # toe beans lines
        p.arc(x - 16, 908, x + 16, 944, 300, 60, INK, 4)
    # body, leaning proudly toward the counter
    p.ell(316, 470, 596, 862, DOG, w=7)
    p.ell(388, 560, 540, 836, DOG_BELLY, outline=None)
    p.arc(388, 560, 540, 836, 20, 160, DOG_D, 4)
    # left arm down to the stool, steadying it
    p.line([(352, 580), (262, 676)], DOG, 54)
    p.ell(214, 644, 302, 712, DOG, w=6)  # paw gripping stool top step
    for x in (238, 262, 286):
        p.arc(x - 13, 652, x + 13, 686, 300, 70, INK, 4)
    # right arm up, holding the snack bag open toward the raccoon
    p.line([(556, 560), (668, 470)], DOG, 54)
    # head
    p.ell(318, 196, 612, 510, DOG, w=7)
    # floppy ears
    p.ell(300, 238, 392, 470, EAR, w=6)
    p.ell(540, 232, 634, 452, EAR, w=6)
    p.ell(322, 282, 368, 424, DOG_D, outline=None)
    # muzzle
    p.ell(398, 356, 572, 500, DOG_BELLY, w=5)
    # nose
    p.ell(452, 356, 522, 408, INK, outline=None)
    p.ell(466, 364, 492, 382, WHITE, outline=None)
    # huge grin + tongue lolling out
    p.arc(404, 372, 568, 512, 15, 165, INK, 8)
    p.rrect(456, 462, 530, 556, 30, TONGUE, w=5)
    p.line([(493, 486), (493, 536)], (204, 76, 96), 5)
    # one goofy buck tooth tucked under the grin
    p.rrect(424, 446, 448, 478, 6, WHITE, w=3)
    # eyes: squeezed happy, looking right at the raccoon
    p.arc(392, 292, 452, 348, 190, 350, INK, 9)
    p.arc(492, 292, 552, 348, 190, 350, INK, 9)
    # raised proud brows
    p.arc(388, 262, 456, 312, 200, 330, EAR, 8)
    p.arc(488, 262, 556, 312, 200, 330, EAR, 8)
    # rosy cheeks
    p.ell(352, 396, 404, 436, PINK, outline=None)
    p.ell(540, 396, 592, 436, PINK, outline=None)
    # guard cap, tilted jauntily
    p.pieslice(348, 128, 588, 320, 180, 360, CAP, w=6)
    p.poly([(470, 222), (618, 246), (612, 274), (466, 256)], CAP_D, w=5)  # brim
    p.ell(452, 140, 486, 168, GOLD, w=3)  # cap button
    # star badge on cap
    cx, cy, r = 468, 196, 26
    star = []
    for i in range(10):
        import math
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        star.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    p.poly(star, GOLD, w=3)
    # collar + badge tag
    p.arc(380, 452, 566, 580, 25, 155, RED, 26)
    p.ell(452, 536, 496, 580, GOLD, w=4)
    p.ell(466, 550, 482, 566, (214, 160, 40), outline=None)


def snack_bag(p):
    # big open bag in the dog's raised paw, tilted toward the raccoon
    p.poly([(566, 308), (736, 344), (704, 518), (560, 490)], (240, 168, 64), w=6)
    p.poly([(566, 308), (736, 344), (722, 398), (574, 366)], (252, 196, 96), w=4)
    # plain round label patch (no lettering) + stripe
    p.ell(600, 398, 676, 474, CREAM, w=4)
    cookie(p, 638, 436, 26)
    p.ell(558, 280, 744, 358, (252, 214, 140), w=6)  # open mouth of bag
    p.ell(582, 296, 720, 344, (170, 110, 56), outline=None)
    cookie(p, 624, 310, 30)
    cookie(p, 680, 320, 26)
    # paw gripping the bag
    p.ell(536, 420, 616, 496, DOG, w=6)
    for x in (560, 584, 606):
        p.arc(x - 12, 428, x + 12, 462, 300, 70, INK, 4)
    # cookies tumbling out toward the sack
    cookie(p, 800, 404, 22)


def raccoon(p):
    # striped tail curling up behind, ring bands across it
    p.line([(856, 566), (922, 512), (938, 428), (922, 372)], RAC, 42)
    for x, y in [(892, 536), (922, 486), (936, 434), (928, 390)]:
        p.line([(x - 20, y + 10), (x + 18, y - 12)], MASK, 13)
    p.ell(900, 348, 946, 394, RAC_D, w=4)
    # body on the counter, leaning over its sack
    p.ell(726, 438, 884, 600, RAC, w=6)
    p.ell(764, 492, 852, 592, RAC_L, outline=None)
    # feet on counter
    p.ell(736, 566, 800, 600, RAC_D, w=4)
    p.ell(822, 566, 886, 600, RAC_D, w=4)
    # sack stuffed with cookies, held open
    p.poly([(640, 512), (736, 512), (752, 606), (624, 606)], (168, 128, 88), w=6)
    p.ell(636, 488, 740, 532, (196, 158, 110), w=5)
    cookie(p, 672, 500, 24)
    cookie(p, 712, 496, 22)
    # arm into the sack, stuffing
    p.line([(770, 500), (712, 522)], RAC, 34)
    p.ell(688, 500, 736, 544, RAC_D, w=4)
    # other arm clutching a cookie to its chest
    p.line([(842, 506), (806, 548)], RAC, 34)
    cookie(p, 798, 556, 26)
    # head with mask, smug half-lidded eyes, puffed cheeks
    p.poly([(742, 372), (756, 316), (792, 356)], RAC, w=5)   # ear L
    p.poly([(830, 356), (864, 316), (876, 372)], RAC, w=5)   # ear R
    p.poly([(754, 358), (760, 332), (780, 354)], PINK, outline=None)
    p.poly([(842, 354), (860, 332), (864, 358)], PINK, outline=None)
    p.ell(722, 344, 896, 512, RAC, w=6)
    p.ell(758, 430, 862, 508, RAC_L, outline=None)  # muzzle/cheeks
    p.ell(742, 424, 792, 468, RAC_L, outline=None)  # puffed cheek L
    p.ell(830, 424, 880, 468, RAC_L, outline=None)  # puffed cheek R
    # bandit mask
    p.poly([(728, 384), (890, 384), (884, 436), (812, 420), (806, 436),
            (734, 436)], MASK, w=4)
    # smug eyes: half lids, looking sideways at viewer
    p.ell(756, 398, 792, 430, WHITE, outline=None)
    p.ell(826, 398, 862, 430, WHITE, outline=None)
    p.ell(766, 406, 786, 428, INK, outline=None)
    p.ell(836, 406, 856, 428, INK, outline=None)
    p.rect(752, 394, 796, 410, RAC, outline=None)  # heavy lids
    p.rect(822, 394, 866, 410, RAC, outline=None)
    p.line([(752, 410), (796, 410)], INK, 5)
    p.line([(822, 410), (866, 410)], INK, 5)
    # nose + smug little smirk, crumb on chin
    p.ell(796, 442, 824, 464, INK, outline=None)
    p.arc(782, 448, 846, 500, 20, 130, INK, 6)
    cookie(p, 852, 486, 12)


def counter_props(p):
    # open cookie jar left of the dog, lid off, cookies spilling toward the sack
    p.rrect(182, 466, 312, 588, 26, (170, 216, 228), w=6)
    p.ell(176, 444, 318, 496, (196, 232, 240), w=6)
    cookie(p, 226, 514, 26)
    cookie(p, 274, 542, 24)
    cookie(p, 248, 466, 22)
    p.ell(318, 552, 388, 592, RED, w=5)  # jar lid, rolled aside
    p.ell(342, 540, 366, 562, GOLD, w=3)
    # spill trail across the counter toward the raccoon
    cookie(p, 612, 578, 20)
    cookie(p, 884, 578, 20)
    for x, y in [(580, 596), (700, 596), (806, 596), (920, 592)]:
        p.ell(x - 6, y - 5, x + 6, y + 5, COOKIE_D, outline=None)
    # mug for kitchen read (no labels)
    p.rrect(64, 512, 136, 588, 12, GREEN, w=5)
    p.arc(126, 524, 172, 576, 270, 90, GREEN, 10)
    cookie(p, 420, 578, 20)


def draw():
    img = Image.new("RGB", (W * S, H * S), WALL)
    p = Pen(ImageDraw.Draw(img))
    kitchen(p)
    stool(p)
    counter_props(p)
    dog(p)
    snack_bag(p)
    raccoon(p)
    # pride sparkles + hearts around the dog, crumbs of joy
    sparkle(p, 352, 96, 20)
    sparkle(p, 240, 392, 16)
    heart(p, 656, 240, 20)
    heart(p, 120, 420, 16)
    return img.resize((W, H), Image.LANCZOS)


def main():
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    draw().save(out, "PNG", optimize=True)
    print(out)


if __name__ == "__main__":
    main()
