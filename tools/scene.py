#!/usr/bin/env python3
"""Draws the scene behind the top of the page, static/img/scene.svg: a ruined
keep in silhouettes under a red sky, in the mood of the launcher's Home. It is
the site's own drawing: like the launcher, the site ships none of the game's art.

    python3 tools/scene.py
"""
import math
import random
from pathlib import Path

rnd = random.Random(11)
n = lambda v: f"{v:.1f}".removesuffix(".0")


def poly(points):
    return "M" + "L".join(f"{n(x)} {n(y)}" for x, y in points) + "Z"


def turned(points, x, y, degrees):
    a = math.radians(degrees)
    return [(x + px * math.cos(a) - py * math.sin(a), y + px * math.sin(a) + py * math.cos(a)) for px, py in points]


def ground(y, rough, step):
    points, x = [(-20, 920)], -20
    while x < 1620:
        points.append((x, y + rnd.uniform(-rough, rough) - 46 * abs((x - 800) / 800) ** 2))
        x += rnd.uniform(step * 0.5, step * 1.5)
    return poly(points + [(1620, 920)])


def tower(x, w, top, base, teeth, broken=0):
    """A keep's tower: a wider crown with teeth, its right side fallen by `broken`."""
    crown, tooth = w * 0.1, (w * 1.2) / (teeth * 2 - 1)
    points = [(x - w / 2, base), (x - w / 2, top + 52), (x - w / 2 - crown, top + 34)]
    left = x - w / 2 - crown
    for i in range(teeth):
        drop = broken * max(0, i - teeth / 2 + 0.5) / teeth * 2
        jag = rnd.uniform(-5, 5) if broken else 0
        points += [(left + tooth * 2 * i, top + drop + jag), (left + tooth * (2 * i + 1), top + drop - jag)]
        if i < teeth - 1:
            points += [(left + tooth * (2 * i + 1), top + 18 + drop), (left + tooth * (2 * i + 2), top + 18 + drop)]
    points += [(x + w / 2 + crown, top + 34 + broken), (x + w / 2, top + 52 + broken), (x + w / 2, base)]
    return poly(points)


def window(x, y, w, h):
    return f"M{n(x-w/2)} {n(y+h)}V{n(y)}Q{n(x)} {n(y-w)} {n(x+w/2)} {n(y)}V{n(y+h)}Z"


def spear(x, y, length, lean):
    return poly(turned([(-3, 0), (-3, -length), (-10, -length - 12), (0, -length - 48), (10, -length - 12), (3, -length), (3, 0)], x, y, lean))


def sword(x, y, size, lean):
    s = size / 100
    shape = [(-7, 0), (-8, -62), (-26, -62), (-28, -71), (-5, -71), (-4, -92), (-8, -98), (0, -106), (8, -98), (4, -92), (5, -71), (28, -71), (26, -62), (8, -62), (7, 0)]
    return poly(turned([(px * s, py * s) for px, py in shape], x, y, lean))


def banner(x, y, height, width, lean):
    drop = height * 0.62
    pole = turned([(-4, 0), (-4, -height), (0, -height - 16), (4, -height), (4, 0)], x, y, lean)
    cloth = [(4, -height + 8), (width, -height + 16), (width - 6, -height + drop * 0.55), (width + 3, -height + drop * 0.9),
             (width * 0.74, -height + drop * 0.74), (width * 0.55, -height + drop), (width * 0.36, -height + drop * 0.8), (4, -height + drop * 0.94)]
    return poly(pole) + poly(turned(cloth, x, y, lean))


far = "".join([tower(70, 120, 470, 800, 4), tower(205, 80, 390, 800, 3, 20), tower(330, 150, 540, 800, 5, 60),
               tower(1255, 90, 500, 800, 3), tower(1395, 170, 420, 800, 5, 70), tower(1545, 90, 520, 800, 3),
               poly([(100, 800), (100, 600), (330, 610), (330, 800)]), poly([(1240, 800), (1240, 610), (1560, 600), (1560, 800)]), ground(720, 14, 70)])
lit = "".join([window(205, 480, 18, 34), window(60, 560, 20, 36), window(1370, 540, 22, 40), window(1545, 610, 16, 30)])
arch = ("M0 800V330L34 318L60 336L96 300L150 312L196 296L262 330L300 322L322 372L372 392L380 440L346 452L352 800H282V560"
        "Q276 446 176 440Q74 446 70 560V800Z")
mid = "".join([arch, tower(1500, 150, 360, 800, 4, 90), poly([(1180, 800), (1186, 560), (1172, 548), (1176, 524), (1206, 530), (1226, 508), (1252, 526), (1248, 552), (1240, 800)]),
               poly([(1310, 800), (1314, 640), (1332, 618), (1350, 632), (1372, 606), (1374, 800)]),
               banner(470, 800, 300, 92, -5), banner(1050, 790, 240, 80, 5), ground(752, 18, 60)])
near = "".join([sword(415, 812, 150, -14), spear(560, 830, 190, 9), spear(596, 832, 150, -7), sword(1140, 822, 130, 12), spear(1290, 800, 250, -10),
                spear(1330, 800, 210, 6), sword(1448, 790, 190, 16), spear(118, 790, 260, 8), spear(70, 780, 220, -6), sword(236, 800, 180, 10), ground(812, 16, 46)])
embers = "".join(f'<circle cx="{n(rnd.uniform(0, 1600))}" cy="{n(rnd.uniform(90, 760))}" r="{rnd.choice([1.5, 2, 2, 3])}"/>' for _ in range(46))

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMax slice">
<defs>
<linearGradient id="s" x2="0" y2="1"><stop stop-color="#1c0a0d"/><stop offset=".4" stop-color="#7c160e"/><stop offset=".8" stop-color="#c8421d"/></linearGradient>
<radialGradient id="g" cx="800" cy="400" r="640" gradientUnits="userSpaceOnUse"><stop stop-color="#e02a10" stop-opacity=".85"/><stop offset="1" stop-color="#e02a10" stop-opacity="0"/></radialGradient>
<linearGradient id="f" x2="0" y2="1"><stop stop-color="#0f1014" stop-opacity="0"/><stop offset="1" stop-color="#0f1014"/></linearGradient>
</defs>
<path fill="url(#s)" d="M0 0h1600v900H0z"/>
<path fill="url(#g)" d="M0 0h1600v900H0z"/>
<path fill="#2b0d0f" opacity=".5" d="M0 0H1600V120Q1480 210 1330 150Q1230 90 1120 170Q1040 226 960 150Q880 70 760 128Q640 200 560 130Q470 60 380 170Q300 260 190 196Q90 140 0 250Z"/>
<path fill="#f07a37" opacity=".16" d="M0 470Q180 360 360 430T760 400T1180 440T1600 360V900H0Z"/>
<path fill="#7d2012" d="{far}"/>
<path fill="#f7a04a" d="{lit}"/>
<path fill="#3c110f" d="{mid}"/>
<path fill="#190b0e" d="{near}"/>
<g fill="#ffb35c" opacity=".75">{embers}</g>
<path fill="url(#f)" d="M0 740h1600v160H0z"/>
</svg>
"""
out = Path(__file__).resolve().parent.parent / "static" / "img" / "scene.svg"
out.write_text(svg)
print(out.name, len(svg), "bytes")
