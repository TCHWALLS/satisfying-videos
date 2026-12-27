"""Generates every crafting station (.glb). Usage: python3 generate_stations.py
The Assembler is shared with the automated machines and lives in ../machines."""
import os, sys
import numpy as np
OUT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(OUT, ".."))
from kit import *

def log(s, p, q, r=.3, m=8): s.rod(p, q, r, "dwood", m=m, end="pale")
def book(s, c, ry=0, cover="red", w=1.2):
    with s.at(*c, ry=ry): s.box((0, .06, 0), (w * 1.5, .12, w), cover, .03); [s.box((i * w * .36, .17, 0), (w * .68, .14, w * .9), "cloth", .04, rz=i * 6) for i in (-1, 1)]; [s.box((i * w * .36, .27, -.3 + k * .2), (w * .45, .03, .05), "dwood", 0, rz=i * 6) for i in (-1, 1) for k in range(4)]
def flask(s, c, r, liquid, h=1):
    s.lathe(c, [(0, r * .7), (r * .5, r), (r * 1.1, r * .8), (r * 1.4, r * .3)], liquid, 8); s.lathe(c, [(r * 1.4, r * .3), (r * 1.4 + h * .5, r * .28), (r * 1.4 + h * .55, r * .42), (r * 1.4 + h * .65, r * .42)], "glass", 8)
def hammer(s, c, ry, row="steel"):
    with s.at(*c, ry=ry): s.rod((0, 0, -.8), (0, 0, .7), .1, "wood"); s.box((0, 0, .8), (1.0, .4, .42), row, .06)
def rune(s, c, ry=0, row="purple", k=.5, rx=0):
    with s.at(*c, ry=ry, rx=rx): s.box((0, 0, 0), (.1, k * 1.4, .06), row, 0); s.box((k * .22, k * .35, 0), (.1, k * .7, .06), row, 0, rz=50); s.box((-k * .22, -.1, 0), (.1, k * .6, .06), row, 0, rz=-50)
def rock(s, c, r, row, L=1):
    s.lathe(c, [(-r * L, .05), (-r * L * .55, r * .7), (0, r), (r * .4, r * .85), (r * .55, r * .5)], row, 7, ph=s.rng.uniform(0, 3))
def anvil(s, y, k, row, top, x=0, z=0):
    with s.at(x, y, z):
        s.box((0, .2 * k, 0), (2.2 * k, .4 * k, 1.5 * k), row, .1 * k); s.box((0, .75 * k, 0), (1.2 * k, .8 * k, .9 * k), row, .1 * k); s.box((0, 1.4 * k, 0), (2.6 * k, .6 * k, 1.35 * k), row, .08 * k); s.box((0, 1.72 * k, 0), (2.5 * k, .1 * k, 1.25 * k), top, .03)
        s.lathe((1.25 * k, 1.45 * k, 0), [(0, .52 * k), (.6 * k, .36 * k), (1.15 * k, .05 * k)], row, 8, X); s.box((-1.55 * k, 1.48 * k, 0), (.7 * k, .36 * k, .9 * k), row, .06 * k)

# ---------------------------------------------------------------- tier 1
def workbench(s):  # 2x1
    for i in (-1, 1):
        for j in (-1, 1): log(s, (i * 3.3, 0, j * 1.3), (i * 3.3, 2.7, j * 1.3), .38)
        s.box((i * 3.3, 1, 0), (.35, .4, 2.6), "wood", .05)
    s.box((0, 1, 0), (6.6, .3, 2.4), "wood", .06); s.planks((0, 2.95, 0), (7.7, .5, 3.7), 4, "wood", "x"); s.box((0, 2.5, 0), (7.2, .4, 3.2), "dwood", .06)
    hammer(s, (-1.6, 3.42, .4), 60, "stone"); s.saw((1.0, 3.28, -.5), Y, .7, n=12, w=.08); s.box((2.9, 3.5, .7), (1.2, .7, .9), "dwood", .08); s.box((2.9, 3.6, 1.25), (1.2, .7, .3), "pale", .05); s.rod((2.9, 3.5, 1.4), (2.9, 3.5, 2.05), .09, "pale")
    [s.box((-3 + k * .3, 3.3 + .16 * (k % 2), -1.1), (.24, .16, 1.3), "pale", .03, ry=8 * k) for k in range(3)]; [s.rod((-1.6 + k * .5, 1.35, -.8), (-1.6 + k * .5, 1.35, .9), .22, "dwood", end="pale") for k in range(4)]; s.box((2.2, 1.5, 0), (1.5, .8, 1.4), "pale", .06)

def furnace(s):  # 1x1
    s.box((0, .2, 0), (3.95, .4, 3.95), "dstone", .1); s.bricks((0, 2.3, 0), (3.7, 3.9, 3.7), "stone", 5, 1.2); s.box((0, 4.35, 0), (3.95, .4, 3.95), "dstone", .1)
    s.lathe((0, 4.5, -.4), [(0, 1.35), (.5, 1.1), (1.6, .9), (1.65, 1.1), (2.0, 1.1)], "stone", 8, end="black")
    for i in (-1, 1): s.box((i * 1.05, 1.5, 1.95), (.5, 1.9, .5), "dstone", .08)
    for a in (-52, 0, 52): s.box((np.sin(np.radians(a)) * 1.0, 2.35 + np.cos(np.radians(a)) * .45, 1.95), (.95, .5, .5), "dstone", .08, rz=-a * .75)
    s.box((0, 1.5, 1.86), (1.7, 2, .15), "black", 0); s.flame((0, .75, 1.95), 1.4, .55); [s.rod((-.6 + k * .1, .75, 2.05), (.6 - k * .1, .75 + k * .12, 1.9), .14, "dwood") for k in range(2)]; s.box((0, .55, 2.0), (2.6, .3, .5), "dstone", .06)

def chest(s):  # 1x1
    s.planks((0, 1.0, 0), (3.5, 1.9, 2.6), 3, "wood", "h")
    for i in (-1, 1):
        s.box((i * 1.45, 1.0, 0), (.35, 2.05, 2.75), "dwood", .05); s.box((i * 1.45, .1, 0), (.45, .2, 2.85), "dwood", .04); s.torus((i * 1.79, 1.2, 0), X, .35, .07, "bronze", 8, a0=.5, a1=1)
    s.box((0, 1.85, 0), (3.55, .16, 2.68), "bronze", .03)
    with s.part("Lid"):
        A = np.radians(np.linspace(0, 180, 7))
        for x0, x1, r, k in ((-1.75, 1.75, "wood", 1), (-1.63, -1.27, "dwood", 1.06), (1.27, 1.63, "dwood", 1.06)): s.loft([[V(x, 1.95 + np.sin(a) * 1.0 * k, np.cos(a) * 1.3 * k) for a in A] for x in (x0, x1)], r)
        s.box((0, 2.0, 1.38), (.7, .8, .25), "bronze2", .06); s.box((0, 1.9, 1.52), (.16, .3, .06), "black", 0)

def cookpot(s):  # 1x1, pot hangs from a crossbar by its handle
    s.lathe((0, 0, 0), [(0, 1.98), (.16, 1.85)], "dirt", 12)
    for k in range(10): a = k * TAU / 10; rock(s, (1.45 * np.cos(a), .34, 1.45 * np.sin(a)), .4, "stone", .6)
    [log(s, (np.cos(a) * 1.0, .3, np.sin(a) * 1.0), (-np.cos(a) * .4, .6, -np.sin(a) * .4), .2, 6) for a in (0.3, 2.3, 4.4)]; s.flame((0, .4, 0), 1.25, .8)
    for i in (-1, 1): s.rod((i * 1.75, 0, 0), (i * 1.75, 5.1, 0), .17, "wood"); s.bar((i * 1.75, 4.4, 0), (i * 1.3, 4.95, 0), .2, .2, "wood"); s.torus((i * 1.75, 4.95, 0), Y, .2, .1, "cloth", 8)
    s.rod((-1.95, 4.95, 0), (1.95, 4.95, 0), .16, "dwood", end="pale")
    s.lathe((0, 1.6, 0), [(0, .55), (.35, 1.05), (.9, 1.2), (1.35, 1.05), (1.4, 1.2), (1.58, 1.2)], "copper", 12); s.lathe((0, 3.1, 0), [(0, 1.0), (.14, 1.0)], "orange", 12)
    s.torus((0, 3.05, 0), Z, 1.18, .08, "dsteel", 12, a0=.25 if 0 else 0, a1=.999); s.rod((0, 4.15, 0), (0, 4.9, 0), .1, "dsteel", m=6)
    for x, z, r in ((.5, .35, "red"), (-.45, .45, "leaf"), (-.1, -.55, "pale")): s.ball((x, 3.24, z), .2, r, 6)
    with s.part("Ladle"): s.rod((.35, 3.1, -.3), (.95, 4.2, -.95), .08, "dwood")

def loom(s):  # 2x1
    for i in (-1, 1):
        s.box((i * 3.4, 3.2, 0), (.5, 6.4, .6), "wood", .07); s.box((i * 3.4, .2, 0), (.6, .4, 3.6), "dwood", .07); s.bar((i * 3.4, .3, 1.5), (i * 3.4, 2.4, .1), .3, .3, "dwood"); s.bar((i * 3.4, .3, -1.5), (i * 3.4, 2.4, -.1), .3, .3, "dwood")
    s.rod((-3.9, 6.2, 0), (3.9, 6.2, 0), .32, "pale"); s.rod((-3.9, 1.3, 0), (3.9, 1.3, 0), .32, "pale"); s.box((0, 6.55, 0), (7.4, .35, .7), "dwood", .06)
    for k in range(20): s.box((-2.85 + k * .3, 3.75, 0), (.09, 4.9, .09), "cloth", 0)
    for k, r in enumerate(("blue", "cloth", "blue", "red", "volt", "red", "blue", "cloth")): s.box((0, 1.75 + k * .27, 0), (5.9, .26, .2), "gold" if r == "volt" else r, .02)
    with s.part("Shuttle"): s.box((0, 4.1, .1), (6.2, .3, .35), "wood", .05); s.box((1.2, 4.1, .4), (1.2, .22, .3), "dwood", .08)
    s.lathe((2.4, 0, 1.4), [(0, .55), (.6, .75), (.9, .7)], "pale", 9); [s.ball((2.4 + a, .95, 1.4 + b), .34, r, 8) for a, b, r in ((-.3, .1, "red"), (.3, .15, "blue"), (0, -.3, "cloth"))]

def sawmill(s):  # 2x1
    for i in (-1, 1): [s.box((i * 3.3, 1.2, j * 1.4), (.5, 2.4, .5), "dwood", .06) for j in (-1, 1)]; s.box((i * 3.3, .7, 0), (.35, .35, 2.8), "wood", .05)
    for i in (-1, 1): s.box((i * 3.3, 2.3, 0), (.5, .3, 3.5), "dwood", .05)
    for x in (.3, -1.5): [s.box((x, 1.9, z), (.36, 1.2, .3), "dwood", .04) for z in (-1.25, 1.35)]
    s.rod((.3, 2.45, -1.2), (.3, 2.45, 1.2), .16, "dsteel")
    s.planks((0, 2.6, -1.05), (7.7, .4, 1.6), 2, "wood", "x"); s.planks((0, 2.6, 1.05), (7.7, .4, 1.6), 2, "wood", "x")
    with s.part("Blade"): s.saw((.3, 2.7, 0), Z, 1.5, "copper", 18, .12)
    log(s, (-3.6, 3.45, 0), (-.9, 3.45, 0), .65); s.box((2.6, 2.88, .8), (2.2, .2, 1.2), "pale", .03); s.box((2.5, 3.07, .75), (2.2, .2, 1.2), "pale", .03, ry=6)
    with s.part("Gear"): s.gear((.3, 1.4, 1.75), Z, 1.05, .25, 10, "wood", "dwood")
    with s.part("Gear2"): s.gear((-1.5, 1.4, 1.75), Z, .75, .25, 8, "pale", "dwood")
    s.rod((.3, 1.4, -1.5), (.3, 1.4, 1.7), .14, "dwood"); s.rod((-1.5, 1.4, -1.5), (-1.5, 1.4, 1.7), .14, "dwood"); s.bar((-1.5, 1.4, 2.0), (-2.1, .75, 2.0), .12, .16, "dwood")

def grinder(s):  # 1x1
    s.bricks((0, .8, 0), (3.7, 1.6, 3.7), "stone", 2, 1.3); s.lathe((0, 1.6, 0), [(0, 1.75), (.2, 1.8), (.8, 1.8)], "dstone", 14); s.torus((0, 1.75, 0), Y, 1.75, .12, "copper", 16)
    with s.part("Millstone"):
        s.lathe((0, 2.38, 0), [(0, 1.5), (.97, 1.5), (1.05, 1.35)], "stone", 12); s.lathe((0, 3.4, 0), [(0, .5), (.07, .5)], "black", 10); s.box((1.0, 3.9, 0), (.22, .9, .22), "dwood", .04); s.ball((1.0, 4.4, 0), .22, "pale", 6)
        for k in range(4): a = k * TAU / 4 + .4; s.box((1.0 * np.cos(a), 3.44, 1.0 * np.sin(a)), (.75, .08, .1), "dstone", 0, ry=-np.degrees(a))
    s.bar((0, 1.9, 1.5), (0, 1.2, 2.0), .9, .16, "copper"); s.box((1.35, 1.85, 1.4), (.6, .5, .6), "stone", .1, ry=20)

# ---------------------------------------------------------------- tier 2
def smeltery(s):  # 3x3
    s.box((0, .3, 0), (11.9, .6, 11.9), "dstone", .15); s.box((0, .8, 0), (10.4, .5, 10.4), "stone", .15)
    s.lathe((0, 1, 0), [(0, 4.4), (1.2, 4.5), (5, 3.9), (7, 3.0), (7.4, 3.3), (8.0, 3.3)], ["brick", "brick", "brick", "dstone", "dstone"], 12); s.lathe((0, 9.0, 0), [(0, 2.7), (.12, 2.7)], "lava", 12)
    for y, r in ((2.3, 4.55), (4.2, 4.2), (6.1, 3.8)): s.torus((0, y, 0), Y, r, .22, "steel", 16)
    for k in range(4):
        a = k * TAU / 4 + TAU / 8; s.bar((5.0 * np.cos(a), .9, 5.0 * np.sin(a)), (3.5 * np.cos(a), 8, 3.5 * np.sin(a)), .7, .7, "dsteel")
    s.box((0, 2.5, 4.1), (3.2, 3, 1.4), "dstone", .15); s.box((0, 2.5, 4.78), (2.2, 2, .15), "black", 0); s.flame((0, 1.5, 4.8), 1.8, .8); s.box((0, 1.25, 4.9), (2.8, .4, .6), "steel", .06)
    for i, r in ((-1, "copper"), (1, "bronze2")):
        s.pipe([(i * 3.9, 3.6, 1), (i * 5, 3.6, 1), (i * 5, 2.8, 1)], .4, "dsteel", "steel"); s.box((i * 5, 1.3, 1), (1.4, .7, 2.6), "dsteel", .1); s.box((i * 5, 1.68, 1), (1, .1, 2.2), "lava", 0); [s.box((i * 5, 1.2 + k * .34, -2 - .1 * k), (1.1, .35, 1.7), r, .1, ry=k * 9) for k in range(3)]

def anvil_(s):
    with s.scaled(0.87, -0.05): anvil__big(s)
    
def anvil__big(s):  # 1x1
    s.lathe((0, 0, 0), [(0, 1.7), (.2, 1.55), (1.5, 1.45), (1.6, 1.4)], "dwood", 10, end="pale"); s.torus((0, .5, 0), Y, 1.55, .1, "steel", 14); s.torus((0, 1.2, 0), Y, 1.5, .1, "steel", 14)
    with s.at(-.15): anvil(s, 1.6, 1.05, "dsteel", "steel")
    hammer(s, (-.2, 3.65, .1), 70)

def machinist(s):  # 2x1
    s.box((0, 2.9, 0), (7.8, .4, 3.8), "steel", .08); s.box((0, 2.55, 0), (7.5, .35, 3.5), "bronze", .05)
    for i in (-1, 1): s.box((i * 2.7, 1.25, 0), (2.2, 2.5, 3.3), "dsteel", .1); [(s.box((i * 2.7, .55 + k * .75, 1.68), (1.9, .62, .12), "steel", .04), s.box((i * 2.7, .6 + k * .75, 1.8), (.6, .12, .14), "bronze2", .03)) for k in range(3)]
    s.box((0, 5.15, -1.65), (7.6, 4.2, .3), "dsteel", .06); s.box((0, 7.3, -1.6), (7.8, .3, .5), "bronze", .06)
    s.box((-2.1, 5.3, -1.45), (2.8, 2.4, .08), "blue", .02); [s.box((-2.1, 4.5 + k * .4, -1.39), (2.3 - .3 * (k % 3), .06, .04), "white", 0) for k in range(5)]; s.torus((-2.1, 5.4, -1.38), Z, .6, .04, "white", 12, 4)
    with s.part("Gear"): s.gear((1.2, 5.5, -1.3), Z, 1.0, .25, 12, "bronze")
    with s.part("Gear2"): s.gear((2.75, 5.0, -1.3), Z, .72, .25, 9, "copper")
    s.gear((-.6, 3.25, .8), Y, .6, .2, 9, "bronze2"); s.box((-2.6, 3.3, .6), (1.4, .4, 1.6), "dsteel", .06); s.arrow((-2.6, 3.55, .6), 0, 1.0, "bronze2", .6); s.box((.9, 3.16, 1.0), (.9, .16, .7), "green", .02); s.box((.9, 3.27, 1.0), (.3, .1, .3), "black", 0)
    s.lathe((3.2, 3.1, .6), [(0, .5), (.25, .4)], "bronze", 8)
    with s.part("Lamp"): s.bar((3.2, 3.3, .6), (3.4, 5.0, .2), .16, .16, "bronze"); s.bar((3.4, 5.0, .2), (2.5, 5.7, .9), .16, .16, "bronze"); s.lathe((2.4, 5.8, .95), [(0, .2), (.5, .55)], "red", 8, V(-.4, -1, .2)); s.ball((2.2, 5.3, 1.05), .28, "volt", 7)

# ---------------------------------------------------------------- tier 3
def altar(s):  # 2x2, crystal held in a gold ring behind the book
    for k, (w, r) in enumerate(((7.9, "dstone"), (6.4, "stone"), (4.8, "dstone"))): s.box((0, .3 + k * .58, 0), (w, .6, w), r, .12); s.box((0, .5 + k * .58, 0), (w + .06, .12, w + .06), "gold", .03)
    s.lathe((0, 1.7, .3), [(0, 1.5), (.4, 1.1), (1.7, .8), (2.1, 1.5), (2.4, 1.6)], ["gold", "dstone", "dstone", "gold"], 8); s.box((0, 4.2, .3), (3.4, .3, 2.4), "dstone", .06); book(s, (0, 4.34, .4), 0, "purple", 1.4)
    c = V(0, 6.9, -1.5)
    for i in (-1, 1): s.box((i * 1.75, 3.3, -1.5), (.5, 3.6, .5), "stone", .06); s.box((i * 1.75, 5.2, -1.5), (.66, .3, .66), "gold", .05); s.rod((i * 1.75, 5.3, -1.5), (i * 1.62, 6.6, -1.5), .17, "gold"); s.rod(c + X * i * 1.6, c + X * i * .5, .1, "gold", m=6)
    s.torus(c, Z, 1.62, .15, "gold", 22); s.gem(c + Y * 1.55, Y, .8, .3, "teal")
    with s.part("Crystal"): s.shard(c, 2.7, .72, "teal")
    for i in (-1, 1):
        for j in (-1, 1): s.box((i * 3.3, 1.9, j * 3.3), (1, 2.7, 1), "stone", .1); s.box((i * 3.3, 3.25, j * 3.3), (1.2, .25, 1.2), "gold", .05); [s.gem((i * 3.3 + a * .25, 3.3, j * 3.3 + b * .25), V(a * .35, 1, b * .35), L, .26, "teal") for a, b, L in ((0, 0, 1.6), (1, .3, .9), (-.6, .9, .8))]
    for a in (0, 90, 180, 270):
        with s.at(ry=a): [rune(s, (x, .85, 3.21), 0, "teal", .3) for x in (-1.4, 0, 1.4)]

def alchemy(s):  # 2x1
    for i in (-1, 1): s.box((i * 3.2, 1.35, 0), (.7, 2.7, 3), "verd", .1); s.box((i * 3.2, .15, 0), (.9, .3, 3.5), "gold", .05)
    s.box((0, .9, -.2), (6, .25, 2.6), "verd", .05); s.box((0, 2.9, 0), (7.8, .4, 3.8), "verd", .1); s.box((0, 2.9, 0), (7.9, .14, 3.9), "gold", .03)
    flask(s, (-2.8, 3.1, .6), .62, "purple", 1.2); flask(s, (-1.4, 3.1, 1.0), .42, "lime"); flask(s, (3.1, 3.1, .9), .5, "pink")
    s.lathe((.7, 3.1, -.2), [(0, .6), (.2, .7), (.3, .5)], "dsteel", 8); s.flame((.7, 3.35, -.2), .7, .32, 3); [s.rod((.7 + .75 * np.cos(a), 3.1, -.2 + .75 * np.sin(a)), (.7 + .5 * np.cos(a), 4.2, -.2 + .5 * np.sin(a)), .06, "gold", m=5) for a in (.5, 2.6, 4.7)]
    s.ball((.7, 4.8, -.2), .8, "cyan", 10); s.pipe([(.7, 5.5, -.2), (.7, 6.3, -.2), (2.1, 6.0, -.4), (3.0, 4.5, -.6)], .13, "glass", "gold"); flask(s, (3.0, 3.1, -.7), .5, "cyan", .5)
    s.box((-1.6, 4.2, -1.4), (3.6, .2, .8), "pale", .04); [s.box((-1.6 + i * 1.6, 3.6, -1.4), (.2, 1.2, .7), "verd", .04) for i in (-1, 1)]; [flask(s, (-3 + k * .7, 4.3, -1.4), .26, r, .6) for k, r in enumerate(("fire", "teal", "volt", "pink", "lime"))]; book(s, (-.3, 3.1, .8), 15, "green", .8)
    [(s.rod((x, 1.0, z), (x, 1.5, z), .1, "cloth"), s.lathe((x, 1.45, z), [(0, .35), (.12, .33), (.3, .1)], "teal", 7)) for x, z in ((-1.6, .3), (-1, -.3), (1.6, .2))]

def golem(s):  # 3x2
    s.base(3, 2, .5, "dsteel", "steel"); s.box((-1.2, .75, 0), (6, .5, 6), "steel", .12); s.torus((-1.2, 1.0, 0), Y, 2.4, .12, "cyan", 20, 4)
    x = -1.2  # half-built golem
    for i in (-1, 1): s.box((x + i * .85, 1.6, 0), (1.1, 1.3, 1.3), "stone", .15)
    s.box((x, 3.5, 0), (3.2, 2.6, 2.1), "stone", .3); s.box((x, 3.6, 1.06), (1.3, 1.3, .14), "dsteel", .06); s.ball((x, 3.6, 1.12), .42, "cyan", 8); s.box((x, 5.5, .1), (1.7, 1.3, 1.5), "stone", .2); [s.box((x + i * .4, 5.6, .88), (.34, .26, .1), "cyan", 0) for i in (-1, 1)]
    s.box((x - 2.1, 3.7, 0), (1, 1.5, 1.2), "stone", .18); s.box((x - 2.15, 2.2, .1), (1.15, 1.4, 1.35), "dstone", .2); s.box((x, 4.85, -.2), (3.3, .2, 1.9), "bronze", .05); s.ball((x + 1.65, 4.1, 0), .3, "dsteel", 7)
    for i in (-1, 1): s.box((x + i * 3.6 + (.0), 4.2, -2.6), (.6, 7.6, .6), "bronze", .08)
    s.box((x, 7.9, -2.6), (8, .6, .8), "bronze", .1); s.bar((x + 1.7, 7.7, -2.6), (x + 1.7, 7.7, .2), .4, .4, "bronze")
    with s.part("Hoist"): s.rod((x + 1.9, 7.6, 0), (x + 1.9, 6.3, 0), .06, "black", m=5); s.box((x + 1.9, 5.7, 0), (1, 1.2, 1.1), "stone", .18); s.box((x + 1.9, 4.7, 0), (1.15, .8, 1.25), "dstone", .2)
    s.box((4.3, 1.6, .5), (2.6, 2.2, 5.6), "dwood", .1); s.box((4.3, 2.8, .5), (2.9, .3, 6), "steel", .06); [s.ball((4.3, 3.3, z), .38, "cyan", 8) for z in (2.6, 1.6)]; s.box((4.3, 3.4, -.1), (1.4, .9, 1.2), "stone", .18); s.gear((4.2, 3.05, -1.5), Y, .65, .2, 9, "bronze2"); hammer(s, (3.8, 3.15, 1), 10)

# ---------------------------------------------------------------- tier 4
def bolt(s, p, q, n=5, j=.45, r=.09, row="cyan"):
    P = [V(*p) + (V(*q) - V(*p)) * t + (s.rng.uniform(-j, j, 3) if 0 < t < 1 else 0) for t in np.linspace(0, 1, n)]; [s.rod(a, b, r, row, m=5) for a, b in zip(P, P[1:])]
def stormforge(s):  # 3x3
    s.box((0, .3, 0), (11.9, .6, 11.9), "dsteel", .2); s.lathe((0, .6, 0), [(0, 4.8), (.5, 4.6)], "storm", 12); s.torus((0, 1.12, 0), Y, 3.9, .12, "cyan", 24, 4)
    s.lathe((0, 1.1, 0), [(0, 2.0), (.5, 1.6), (1.6, 1.3), (2.3, 2.3), (3.0, 2.6), (3.1, 2.3)], "storm", 10); s.lathe((0, 4.15, 0), [(0, 2.1), (.12, 2.1)], "cyan", 10); [s.torus((0, y, 0), Y, r, .12, "electrum", 14) for y, r in ((1.9, 1.55), (3.9, 2.6))]
    tops = []
    for i in (-1, 1):
        for j in (-1, 1):
            c = V(i * 4.4, .6, j * 4.4); s.box(c + Y * .5, (2, 1, 2), "storm", .15); s.lathe(c + Y, [(0, .7), (4.4, .4)], "dsteel", 8); [s.torus(c + Y * (1.7 + k * .5), Y, .74 - k * .04, .15, "copper", 12) for k in range(6)]; s.lathe(c + Y * 5.2, [(0, .5), (.3, .9), (.6, .9), (.8, .4)], "electrum", 10); s.ball(c + Y * 6.4, .55, "cyan", 8); tops.append(c + Y * 6.4)
    with s.part("Orb"): s.ball((0, 6.6, 0), .8, "cyan", 9)
    with s.part("Lightning"): [bolt(s, t, (0, 6.6, 0)) for t in tops]; bolt(s, (0, 6.2, 0), (0, 4.2, 0), 4, .3, .12)
    anvil(s, .6, .85, "storm", "electrum", 0, 4.7)

# ---------------------------------------------------------------- tier 5
def magma(s):  # 3x3
    s.box((0, .35, 0), (11.9, .7, 11.9), "obsid", .2)
    for a in range(4):
        with s.at(ry=a * 90): s.box((0, .72, 4.6), (.9, .1, 2.6), "lava", 0); s.box((2.9, .72, 5.2), (5.0, .1, .5), "lava", 0); s.box((-2.9, .72, 5.2), (5.0, .1, .5), "lava", 0)
    s.lathe((0, .7, -.6), [(0, 4.2), (1, 4.3), (3.5, 3.4), (5.4, 3.7), (6.6, 3.3), (6.8, 2.8)], "obsid", 9); s.lathe((0, 7.4, -.6), [(0, 2.7), (.15, 2.7)], "lava", 9)
    for k in range(9):
        a = k * TAU / 9 + .35; s.gem((3.5 * np.cos(a), 6.2, -.6 + 3.5 * np.sin(a)), V(np.cos(a) * .45, 1, np.sin(a) * .45), 2.1 + (k % 2) * .8, .55, "obsid", 5)
    for a in (0.2, 1.1, 2.0, 2.9, 4, 5.2): d = V(np.cos(a), 0, np.sin(a)); bolt(s, V(0, 1.2, -.6) + d * 4.2, V(0, 5.6, -.6) + d * 3.6, 6, .3, .13, "lava")
    s.box((0, 2.5, 3.1), (3.6, 3.4, 1.4), "hell", .2); s.box((0, 2.6, 3.8), (2.5, 2.3, .2), "lava", .03); [s.gem((x, 3.9, 3.95), -Y, .9, .22, "hell", 4) for x in (-.8, 0, .8)]; s.bar((0, 1.4, 3.8), (0, .8, 5.6), 1.6, .25, "hell"); s.bar((0, 1.56, 3.8), (0, .96, 5.6), 1.0, .1, "fire")
    for i in (-1, 1): s.pipe([(i * 5, .8, -4.5), (i * 5, 5, -4.5), (i * 3.1, 5, -2.6)], .45, "bronze2", "storm"); s.lathe((i * 5, .7, 1.4), [(0, .9), (.3, .8), (1.6, .8), (2, .5)], "bronze2", 8); s.dial((i * 5, 1.9, 2.1), Z, .45)

def titan(s):
    with s.scaled(0.85, -0.24): titan_big(s)
    s.box((0, .3, 0), (7.9, .6, 7.9), "obsid", .2)
def titan_big(s):  # 2x2
    s.box((0, .9, 0), (6.6, .5, 5.4), "hell", .15); anvil(s, 1.1, 2.15, "obsid", "hell", -.25)
    for z in (-1, 1):
        bolt(s, (-2.6, 3.9, z * 1.47), (2.2, 4.2, z * 1.47), 7, .12, .09, "lava"); s.box((-.25, 2.7, z * .99), (1.4, .9, .1), "lava", .03); [s.box((-.25 + k * .4, 2.7, z * 1.05), (.12, 1.1, .1), "obsid", 0) for k in (-1, 0, 1)]
    for i in (-1, 1):
        for j in (-1, 1):
            s.box((i * 3.3, 1.2, j * 3.3), (1.0, 1.6, 1.0), "hell", .12); s.gem((i * 3.3, 1.9, j * 3.3), V(i * .15, 1, j * .15), 1.3, .4, "obsid", 5)
            for k in range(12): t = (k + .3) / 12; p = V(i * 3.1, 1.7, j * 3.0) * (1 - t) + V(i * 1.6 - .2, 3.6, j * 1.4) * t - Y * np.sin(t * np.pi) * .5; s.torus(p, V(1, 0, 0) if k % 2 else V(0, .5, 1), .2, .075, "dsteel", 7, 4)
    with s.part("Hammer"), s.at(0, -.3, 0): s.rod((-.4, 5.3, .1), (-.4, 9.4, .1), .2, "dwood"); s.box((-.4, 5.9, .1), (2.6, 1.4, 1.5), "hell", .15); [s.box((-.4 + i * 1.2, 5.9, .1), (.3, 1.56, 1.66), "obsid", .06) for i in (-1, 1)]; s.box((-.4, 5.9, .1), (.9, .5, 1.6), "lava", .03)

def summon(s):  # 3x3
    s.lathe((0, 0, 0), [(0, 5.9), (.5, 5.8), (.6, 5.6)], "dstone", 16); s.lathe((0, .6, 0), [(0, 5), (.4, 4.8)], "obsid", 16); s.torus((0, 1.02, 0), Y, 4.2, .12, "red", 24, 4); s.torus((0, 1.02, 0), Y, 2.6, .1, "purple", 20, 4)
    P_ = [V(2.6 * np.cos(k * TAU / 5 + .3), 1.04, 2.6 * np.sin(k * TAU / 5 + .3)) for k in range(5)]; [s.bar(P_[k], P_[(k + 2) % 5], .16, .1, "purple") for k in range(5)]
    for k in range(6):
        a = k * TAU / 6 + TAU / 12; c = V(4.9 * np.cos(a), .6, 4.9 * np.sin(a)); inw = -unit(V(c[0], 0, c[2])); H = 5.4 if k % 2 else 4.4
        s.lathe(c, [(0, .75), (.4, .6), (H * .7, .5), (H, .1)], "obsid", 5, V(*(inw * .16 + Y))); s.lathe(c + Y * .1, [(0, .95), (.5, .8)], "hell", 6); [s.ball(c + (inw * .16 + Y) * y + inw * .52, .16, "purple", 6) for y in (1.4, 2.2, 3.0)]
        s.flame(c + (inw * .16 + Y) * H * .98, .9, .3, 2) if k % 2 == 0 else None
    s.lathe((0, 1, 0), [(0, 1.5), (.3, 1.2), (1.3, .9), (1.6, 1.5), (1.9, 1.5)], "hell", 8); s.lathe((0, 2.9, 0), [(0, 1.2), (.08, 1.2)], "purple", 8)
    s.lathe((0, 2.9, 0), [(0, .8), (.4, .45), (1.0, .4)], "hell", 8)
    with s.part("Skull"):
        s.box((0, 4.9, 0), (1.7, 1.5, 1.6), "cloth", .35); s.box((0, 4.0, .15), (1.1, .5, 1.1), "cloth", .1); [s.box((i * .42, 4.9, .82), (.42, .42, .1), "purple", .05) for i in (-1, 1)]; [s.box((k * .27, 3.95, .72), (.08, .4, .06), "black", 0) for k in (-1, 0, 1)]
        for i in (-1, 1): s.rod((i * .7, 5.3, 0), (i * 1.6, 5.8, 0), .28, "dstone", .2); s.rod((i * 1.6, 5.8, 0), (i * 1.75, 6.8, .2), .2, "dstone", .02)

# ---------------------------------------------------------------- tier 6
def riftforge(s):  # 3x3, four horns grip the rift orb
    s.lathe((0, 0, 0), [(0, 5.9), (.6, 5.7), (.7, 5.4)], "void", 8); s.lathe((0, .7, 0), [(0, 4.6), (.4, 4.4)], "hell", 8); s.torus((0, 1.1, 0), Y, 3.7, .14, "purple", 24, 4)
    for k in range(4):
        a = k * TAU / 4 + TAU / 8; d = V(np.cos(a), 0, np.sin(a)); q = [d * 4.9 + Y * .6, d * 5.1 + Y * 3.2, d * 4.1 + Y * 5.6, d * 2.4 + Y * 6.7, d * 1.0 + Y * 6.3]; w = (.8, .66, .5, .34, .1)
        for (p, r), (p2, r2) in zip(zip(q, w), zip(q[1:], w[1:])): s.rod(p, p2, r, "void", r2, 6)
        [s.ball(q[1] * (1 - t) + q[2] * t - d * .5, .24, "purple", 6) for t in (0, .4, .8)]; s.lathe(d * 4.9 + Y * .5, [(0, 1.15), (.7, .95)], "hell", 6)
    s.lathe((0, 1.1, 0), [(0, 1.8), (.6, 1.3), (1.6, 1.1), (2.4, 2.0), (2.8, 2.0)], ["hell", "void", "void", "hell"], 8); s.lathe((0, 3.85, 0), [(0, 1.7), (.12, 1.7)], "purple", 8)
    for k in range(4): a = k * TAU / 4; d = V(np.cos(a), 0, np.sin(a)); s.rod(d * 1.8 + Y * 3.7, d * 1.0 + Y * 5.2, .24, "hell", .12, 6)
    with s.part("Orb"): s.ball((0, 5.8, 0), 1.2, "purple", 12)
    for k in range(4):
        a = k * TAU / 4; c = V(3.3 * np.cos(a), 1.05, 3.3 * np.sin(a))
        if k != 1: [s.gem(c + V(x, 0, z), V(x * .5, 1, z * .5), L, .34, r) for x, z, L, r in ((0, 0, 1.9, "purple"), (.45, .2, 1.2, "pink"), (-.35, .4, 1.0, "purple"), (.1, -.45, 1.3, "void"))]
    s.box((0, 1.5, 4.4), (2.6, 1.4, 1.5), "void", .12); s.box((0, 2.25, 4.4), (2.8, .2, 1.7), "hell", .05); rune(s, (0, 1.5, 5.16), 0, "purple", .7)

def voidgate(s):  # 3x1
    s.box((0, .3, 0), (11.6, .6, 3.8), "void", .15); s.box((0, .75, 0), (9, .4, 3), "hell", .1); c = V(0, 5.6, 0)
    n = 14
    for k in range(n):
        a = k * TAU / n; p = c + V(np.cos(a), np.sin(a), 0) * 4.2
        with s.at(*p, rz=np.degrees(a)): s.box((0, 0, 0), (1.3, 1.72, 1.5), "void" if k % 2 else "obsid", .15); s.box((-.1, 0, 0), (.36, .8, 1.6), "purple" if k % 2 else "pink", .03)
    with s.part("Portal"):
        s.rod(c - Z * .08, c + Z * .08, 3.6, "purple", m=20)
        for arm in range(3):
            q = [c + V(np.cos(t), np.sin(t), 0) * (3.3 * (1 - i / 9)) for i, t in enumerate(arm * TAU / 3 + np.arange(9) * .38)]
            for z in (-.12, .12): [s.rod(a + Z * z, b + Z * z, .17 * (1 - i / 10), "pink", m=5) for i, (a, b) in enumerate(zip(q, q[1:]))]
    for i in (-1, 1): s.lathe((i * 4.9, .6, 0), [(0, 1.0), (.5, .8), (2.2, .6), (2.5, .9), (2.8, .9)], "void", 6); s.shard((i * 4.9, 3.95, 0), 1.5, .4, "purple")

def worldbench(s):  # 3x2
    s.box((0, .25, 0), (11.8, .5, 7.8), "void", .15)
    for i in (-1, 1):
        for j in (-1, 1): s.lathe((i * 4.9, .4, j * 2.9), [(0, .9), (.4, .6), (1.8, .5), (2.4, .85)], ["gold", "white", "gold"], 8)
    s.box((0, 3.0, 0), (11.6, .6, 7.6), "white", .15); s.box((0, 3.05, 0), (11.76, .22, 7.76), "gold", .04); s.box((0, 3.32, 0), (10.6, .12, 6.6), "void", .03); s.lathe((0, .5, 0), [(0, 2.2), (.5, 1.5), (2.3, 1.7)], "white", 8)
    for a in (0, 180):
        with s.at(ry=a): [rune(s, (x, 3.0, 3.84), 0, "cyan", .3) for x in (-4, -2, 0, 2, 4)]
    with s.part("Globe"):
        s.ball((0, 7.0, 0), 1.7, "water", 12)
        for k in range(8): t = k * 2.4; y = -.7 + k * .2; d = unit(V(np.cos(t), y, np.sin(t))); s.lathe(V(0, 7, 0) + d * 1.5, [(0, .75), (.22, .62), (.3, .3)], "leaf" if k % 3 else "pale", 6, d)
    s.torus((0, 7, 0), Z, 2.15, .14, "gold", 24, 5); s.torus((0, 7, 0), Y, 2.15, .1, "gold", 24, 5); s.rod((0, 4.8, 0), (0, 9.4, 0), .14, "gold"); s.ball((0, 9.4, 0), .28, "purple", 7)
    s.lathe((0, 3.3, 0), [(0, 1.6), (.3, 1.4), (.8, .6), (1.3, .5), (1.6, .9)], "gold", 10)
    anvil(s, 3.35, .75, "dsteel", "gold", -3.9, 1.6); flask(s, (3.4, 3.38, 1.9), .6, "pink"); flask(s, (4.4, 3.38, 1.1), .42, "lime"); s.saw((3.6, 3.5, -1.8), Y, .85, "gold", 14, .1); hammer(s, (-3.2, 3.6, -.4), 40, "gold"); book(s, (-3.9, 3.38, -2.0), 20, "blue", 1.1); s.gem((4.6, 3.38, -.4), Y, 1.4, .35, "cyan"); s.gem((4.3, 3.38, -.7), V(-.3, 1, -.3), .9, .22, "cyan"); s.flame((1.8, 3.38, 2.4), 1.1, .4, 3); s.lathe((1.8, 3.38, 2.4), [(0, .6), (.25, .7)], "gold", 8)

GROUPS = {"AllStations_Tier1to2": {"Workbench": workbench, "Furnace": furnace, "Chest": chest, "CookingPot": cookpot, "Loom": loom, "Sawmill": sawmill, "Grinder": grinder, "Smeltery": smeltery, "Anvil": anvil_, "MachinistsBench": machinist},
          "AllStations_Tier3to6": {"EnchantingAltar": altar, "AlchemyTable": alchemy, "GolemWorkshop": golem, "StormForge": stormforge, "MagmaFoundry": magma, "TitanAnvil": titan, "SummoningAltar": summon, "RiftForge": riftforge, "VoidGate": voidgate, "Worldbench": worldbench}}
if __name__ == "__main__": export(OUT, GROUPS, 7000)
