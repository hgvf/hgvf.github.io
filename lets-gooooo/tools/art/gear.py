"""Missiles, guns, sensors and scenery. Equipment stands on z = 0 at the origin and faces +X, so ships.py can bolt it on."""
from kit import *
from land_air import S2, bodyat, tyre, belt, bradley, smoke, mg
MODELS = {}
def model(ids, size, side='side', az=-52, el=17, roll=0, plat=None):
    def wrap(fn): MODELS[ids.split()[0]] = dict(fn=fn, ids=ids.split(), size=size, side=side, az=az, el=el, roll=roll, plat=(plat or '').split()); return fn
    return wrap
def ring(r, h, m='navyd', r2=None): cyl((0, 0, 0), (0, 0, h), r, m, r2, n=28)

# ---------- guns ----------
def barrel(l, r, el=8, z=0, x=0, m='navyd', sleeve=.35, brake=0, y=0):
    with at(x, y, z, pitch=el):
        cyl((0, 0, 0), (l * sleeve, 0, 0), r * 1.7, m, r * 1.35, n=16); cyl((l * sleeve * .9, 0, 0), (l, 0, 0), r, m, r * .85, n=14)
        if brake: cyl((l - brake, 0, 0), (l, 0, 0), r * 1.5, 'gun', n=14)
        cyl((l, 0, 0), (l + .02, 0, 0), r * .55, 'black', n=10)
def mk45(m='navy'):
    ring(2.0, .3); W = [(-2.7, 0, 1.55), (-2.5, 1.5, 1.25), (-.9, 2.35, .95), (1.2, 2.2, .85), (2.35, 1.0, 1.0), (2.6, 0, 1.3)]
    rings(m, [[(x, -w, .25 + z) for x, z, w in W], [(x, w, .25 + z) for x, z, w in W]]); barrel(7.9, .115, 8, 1.35, 1.2, brake=.15); box(2.05, 0, 1.4, .5, .7, .9, 'navyd'); box(-2.55, .5, 1.0, .3, .8, 1.2, 'navyd')
def mk42(m='navy'):
    ring(2.1, .3); body([(-3.4, .6, .5, 1.5, 3), (-3.0, 1.5, 1.25, 1.55, 4), (.4, 1.65, 1.4, 1.65, 4), (1.7, 1.3, 1.1, 1.55, 3), (2.4, .7, .6, 1.5, 3)], m, 26); barrel(6.6, .13, 8, 1.65, 1.8, brake=.12); [sph(-.2, s * 1.05, 2.75, .55, 'glass' if s < 0 else m, half=True) for s in S2]; box(-3.1, 0, 1.5, .8, 1.6, 1.1, 'navyd')
def mk75(m='navy'):
    ring(1.35, .3); sph(-.1, 0, .9, 1.75, m, 1.75, half=True, n=28); cyl((-.1, 0, .25), (-.1, 0, .95), 1.6, m, 1.75, n=28); box(1.25, 0, 1.4, 1.0, .55, 1.4, 'navyd'); barrel(4.7, .085, 8, 1.45, .8, sleeve=.45, brake=.5)
def oto127c(m='navy'):
    ring(2.1, .3); body([(-2.9, .3, .3, 1.0), (-2.6, 1.2, 1.1, 1.3), (-1.4, 1.85, 1.75, 1.45), (.4, 1.95, 1.85, 1.45), (1.6, 1.5, 1.4, 1.35), (2.3, .7, .7, 1.3)], m, 30); box(1.6, 0, 1.7, 1.4, .6, 1.4, 'navyd'); barrel(6.9, .12, 8, 1.7, 1.2, sleeve=.4, brake=.55)
def oto127lw(m='navy'):
    ring(2.0, .3); rings(m, [[(-2.6, -1.4, .3), (1.6, -1.6, .3), (2.8, -.7, .3), (2.8, .7, .3), (1.6, 1.6, .3), (-2.6, 1.4, .3)], [(-2.8, -1.6, 1.0), (1.7, -1.75, 1.0), (2.9, -.7, 1.1), (2.9, .7, 1.1), (1.7, 1.75, 1.0), (-2.8, 1.6, 1.0)], [(-1.8, -.8, 2.5), (.5, -.85, 2.6), (1.2, -.4, 2.5), (1.2, .4, 2.5), (.5, .85, 2.6), (-1.8, .8, 2.5)]]); barrel(7.6, .125, 8, 1.6, 1.6, sleeve=.38, brake=.6)
def mk8(m='rn'):
    ring(2.1, .3, 'rn'); W = [(-2.6, 0, 1.45), (-2.7, 1.2, 1.5), (-1.9, 2.3, 1.15), (.3, 2.45, 1.0), (1.9, 1.5, .9), (2.5, .5, 1.05), (2.5, 0, 1.2)]; rings(m, [[(x, -w, .25 + z) for x, z, w in W], [(x, w, .25 + z) for x, z, w in W]]); barrel(6.6, .12, 8, 1.5, 1.2, m='navyd', sleeve=.4, brake=.6); cyl((4.2, 0, 1.93), (5.0, 0, 2.04), .22, 'navyd')
def bofors57(m='navy'):
    ring(1.4, .25); rings(m, [[(-1.9, -.9, .25), (1.0, -1.1, .25), (2.0, -.5, .25), (2.0, .5, .25), (1.0, 1.1, .25), (-1.9, .9, .25)], [(-2.0, -1.05, .9), (1.1, -1.2, .9), (2.1, -.5, 1.0), (2.1, .5, 1.0), (1.1, 1.2, .9), (-2.0, 1.05, .9)], [(-1.2, -.6, 1.95), (.3, -.65, 2.05), (.9, -.3, 1.9), (.9, .3, 1.9), (.3, .65, 2.05), (-1.2, .6, 1.95)]]); barrel(4.0, .075, 8, 1.35, 1.1, sleeve=.3, brake=.2)
def ak130(m='navy'):
    ring(2.4, .3); W = [(-3.4, 0, 2.0), (-3.5, 1.6, 2.0), (-2.6, 2.9, 1.7), (.9, 2.9, 1.7), (2.5, 1.5, 1.8), (2.6, 0, 2.0)]; rings(m, [[(x, -w, .25 + z) for x, z, w in W], [(x, w, .25 + z) for x, z, w in W]]); [barrel(7.4, .13, 8, 1.75, 1.6, sleeve=.35, y=s * .55) for s in S2]; box(2.1, 0, 1.75, .9, 2, 1.2, 'navyd'); cyl((-.8, -1.0, 3.1), (-.8, -1.0, 3.6), .4, 'navyd'); box(-2.6, .9, 3.3, .8, .8, .5, 'navyd')
def fr100(m='navy'):
    ring(1.8, .3); body([(-2.6, .4, .5, 1.2, 3), (-2.3, 1.3, 1.1, 1.35, 3.4), (.3, 1.5, 1.3, 1.5, 3.4), (1.6, 1.1, 1.0, 1.4, 3), (2.0, .5, .5, 1.4)], m, 26); box(1.7, 0, 1.55, .9, .7, .8, 'navyd'); barrel(5.6, .1, 8, 1.55, 1.5, brake=.25); cyl((-.4, .7, 2.7), (-.4, .7, 3.05), .38, 'navyd')
def six_in(m='navy'):
    ring(2.7, .8); rings(m, [[(-3.4, -2.3, .7), (2.0, -2.7, .7), (2.9, -1.9, .7), (2.9, 1.9, .7), (2.0, 2.7, .7), (-3.4, 2.3, .7)], [(-3.4, -2.2, 2.7), (.8, -2.5, 2.9), (1.8, -1.8, 2.8), (1.8, 1.8, 2.8), (.8, 2.5, 2.9), (-3.4, 2.2, 2.7)]]); [barrel(6.4, .17, 6, 2.0, 2.2, sleeve=.3, y=y) for y in (-1.3, 0, 1.3)]; [box(-1.6, s * 2.5, 2.3, .5, .7, .5, 'navyd') for s in S2]
def five_in(m='navy'): ring(1.5, .4); blk(-1.6, 1.5, 2.6, .4, 2.6, m, f=.6, s=.2); barrel(3.2, .13, 14, 1.7, 1.2)
def mk6(m='rn'): ring(1.9, .35); body([(-2.4, .9, .9, 1.4, 4), (-2.1, 1.6, 1.2, 1.45, 4), (1.2, 1.6, 1.25, 1.45, 4), (2.0, 1.2, .9, 1.35, 4)], m, 22); [barrel(4.6, .11, 10, 1.55, 1.6, y=s * .6) for s in S2]
def oerlikon(m='navyd'): cyl((0, 0, 0), (0, 0, 1.2), .22, m); box(.1, 0, 1.45, .8, .25, .3, 'gun'); cyl((.3, 0, 1.5), (2.0, 0, 1.75), .05, 'gun'); box(.25, 0, 1.6, .06, 1.1, .9, m)
def oerlikon35(m='navy'): ring(1.2, .3); blk(-1.3, 1.0, 1.9, .3, 1.9, m, f=.5, s=.3); [barrel(3.2, .06, 10, 1.4, .7, y=s * .4, brake=.2) for s in S2]
def ak230(m='navy'): ring(.9, .3); sph(0, 0, .4, 1.1, m, 1.25, half=True); [barrel(2.0, .05, 8, .95, .6, y=s * .22) for s in S2]
def millennium(m='navy'): ring(1.0, .3); blk(-1.2, 1.0, 1.8, .3, 1.9, m, f=.8, b=.3, s=.35); barrel(2.6, .07, 10, 1.4, .6, brake=.3)
def phalanx(m='navy'):
    ring(.95, .45, m); box(0, 0, .65, 1.9, 1.5, .4, m); [box(-.1, s * .72, 1.45, .7, .16, 1.4, m) for s in S2]
    with at(0, 0, 1.55, pitch=6): cyl((-.6, 0, 0), (.4, 0, 0), .33, 'navyd', n=16); [cyl((.4, .13 * math.cos(k * math.pi / 3), .13 * math.sin(k * math.pi / 3)), (2.0, .13 * math.cos(k * math.pi / 3), .13 * math.sin(k * math.pi / 3)), .035, 'gun', n=6) for k in range(6)]; cyl((1.5, 0, 0), (1.6, 0, 0), .2, 'gun', n=14); cyl((-.15, 0, -.75), (-.15, 0, -.25), .42, 'navyd', n=16)
    cyl((0, 0, 1.95), (0, 0, 3.35), .62, 'white', n=24); sph(0, 0, 3.35, .62, 'white', half=True, n=24); box(.35, .72, 2.1, .4, .3, .35, 'gun')
def goalkeeper(m='navy'):
    ring(1.5, .4); [prism([(-1.4, .4), (-1.2, 2.5), (.3, 2.7), (.9, 1.5), (1.0, .4)], s * .65, s * 1.2, m) for s in S2]
    with at(0, 0, 1.75, pitch=6): cyl((-1.3, 0, 0), (.9, 0, 0), .5, 'navyd', n=18); [cyl((.8, .2 * math.cos(k * math.tau / 7), .2 * math.sin(k * math.tau / 7)), (3.3, .2 * math.cos(k * math.tau / 7), .2 * math.sin(k * math.tau / 7)), .05, 'gun', n=6) for k in range(7)]; cyl((2.4, 0, 0), (2.55, 0, 0), .32, 'gun', n=16); cyl((3.1, 0, 0), (3.25, 0, 0), .32, 'gun', n=16)
    cyl((-.6, 0, 2.5), (-.6, 0, 3.4), .25, 'navyd'); box(-.6, 0, 3.55, .5, 2.5, .5, m)
    with at(.7, 0, 3.0): dish(.62, 'cream')
def ak630(m='navy'):
    ring(1.25, .35); cyl((0, 0, .35), (0, 0, 1.15), 1.2, m, 1.15, n=24); sph(0, 0, 1.15, 1.15, m, .85, half=True, n=24); box(.95, 0, 1.25, .8, .7, .8, 'navyd')
    with at(1.0, 0, 1.3, pitch=8): cyl((0, 0, 0), (1.7, 0, 0), .24, 'gun', .21, n=16); cyl((1.7, 0, 0), (1.74, 0, 0), .16, 'black', n=12); [cyl((.45 + i * .35, 0, 0), (.52 + i * .35, 0, 0), .27, 'navyd', n=16) for i in range(4)]
def defa():
    cyl((-.1, 0, 0), (1.1, 0, 0), .035, 'gun', .028, n=14); cyl((1.02, 0, 0), (1.12, 0, 0), .045, 'gun', n=14); cyl((-.42, 0, 0), (-.12, 0, 0), .115, 'steel', n=20); [cyl((-.44, .075 * math.cos(k * math.tau / 5), .075 * math.sin(k * math.tau / 5)), (-.1, .075 * math.cos(k * math.tau / 5), .075 * math.sin(k * math.tau / 5)), .03, 'brass', n=10) for k in range(5)]
    box(-.6, 0, 0, .36, .16, .17, 'gun'); box(-.25, 0, -.1, .7, .1, .06, 'gun'); cyl((-.1, 0, .06), (.45, 0, .06), .018, 'steel', n=10); box(.1, 0, 0, .1, .12, .12, 'steel'); box(-.8, 0, 0, .1, .1, .1, 'steel')
def three_in(m='navy'): ring(1.0, .4, m); box(-.1, 0, 1.0, 1.5, .9, .8, m); barrel(3.7, .075, 10, 1.35, .5, sleeve=.45); [box(.55, s * .72, 1.35, .1, .85, 1.3, m) for s in S2]
def bofors40(m='navy'): ring(1.0, .35, m); box(-.2, 0, .85, 1.7, 1.5, .6, m); [barrel(2.7, .055, 14, 1.3, .4, y=s * .24, sleeve=.5, brake=.22) for s in S2]; [box(.5, s * .8, 1.35, .1, .7, 1.1, m) for s in S2]; box(-.3, 0, 1.55, .5, .9, .5, 'gun')
def single45(m='rn'): ring(1.5, .35, m); blk(-1.3, 1.5, 2.6, .35, 2.3, m, f=.7, s=.25); barrel(4.4, .12, 10, 1.45, 1.1, sleeve=.3); box(-1.32, 0, 1.3, .06, 1.6, 1.4, 'black')
def tt4(m='navyd', n=4): ring(.9, .7, m); [cyl((-3.6, (k - (n - 1) / 2) * .62, 1.05), (3.6, (k - (n - 1) / 2) * .62, 1.05), .29, m, n=12) for k in range(n)]; [cyl((3.6, (k - (n - 1) / 2) * .62, 1.05), (3.66, (k - (n - 1) / 2) * .62, 1.05), .22, 'black', n=12) for k in range(n)]; box(-.4, 0, 1.6, 1.2, 1.3, .7, m)
def limbo_big():
    ring(1.55, .35, 'navyd'); box(-.3, 0, .8, 2.0, 2.9, .9, 'rn'); [box(-.2, s * 1.35, 1.6, 1.3, .24, 1.6, 'rn') for s in S2]; cyl((-.1, -1.5, 1.8), (-.1, 1.5, 1.8), .3, 'navyd')
    with at(-.1, 0, 1.8, pitch=52):
        for y in (-.78, 0, .78): cyl((-.8, y, 0), (2.5, y, 0), .24, 'navyd', n=20); cyl((2.44, y, 0), (2.56, y, 0), .28, 'gun', n=20); cyl((2.55, y, 0), (2.58, y, 0), .19, 'black', n=18); cyl((-.9, y, 0), (-.5, y, 0), .32, 'steel', n=18); [cyl((q, y, 0), (q + .08, y, 0), .27, 'steel', n=18) for q in (.5, 1.4)]
    for i in range(3):
        with at(-1.9, (i - 1) * .7, .5, pitch=90): cyl((-.45, 0, 0), (.35, 0, 0), .16, 'yellow', n=16); cyl((.35, 0, 0), (.55, 0, 0), .16, 'gun', .05, n=16)
def oerlikon_big():
    cyl((0, 0, 0), (0, 0, .12), .5, 'navyd', n=26); cyl((0, 0, .12), (0, 0, .95), .24, 'navy', .16, n=20); [box(.34 * math.cos(a), .34 * math.sin(a), .16, .1, .1, .1, 'gun') for a in (.8, 2.3, 3.9, 5.5)]; cyl((0, 0, .95), (0, 0, 1.1), .2, 'navyd', n=18); [box(0, s * .13, 1.22, .22, .05, .34, 'navyd') for s in S2]
    with at(0, 0, 1.36, pitch=14):
        box(-.1, 0, 0, 1.0, .13, .16, 'gun'); cyl((.4, 0, 0), (1.55, 0, 0), .032, 'gun', n=12); cyl((.4, 0, 0), (.95, 0, 0), .06, 'navyd', n=14); [cyl((.42 + k * .07, 0, 0), (.45 + k * .07, 0, 0), .075, 'gun', n=14) for k in range(7)]; cyl((1.5, 0, 0), (1.62, 0, 0), .045, 'gun', n=12); cyl((-.02, -.12, .2), (-.02, .12, .2), .18, 'gun', n=24); cyl((-.02, -.13, .2), (-.02, .13, .2), .07, 'steel', n=14)
        for s in S2: rings('navy', [[(.24, s * .1, -.35), (.24, s * .62, -.25), (.2, s * .62, .42), (.2, s * .1, .5)], [(.27, s * .1, -.35), (.27, s * .62, -.25), (.23, s * .62, .42), (.23, s * .1, .5)]]); tube([(-.55, s * .08, 0), (-.75, s * .2, .05), (-1.0, s * .22, .02)], .03, 'gun'); box(-1.0, s * .22, 0, .1, .1, .26, 'wood')
        box(.42, 0, .2, .03, .03, .2, 'steel')
def aden():
    cyl((.0, 0, 0), (1.05, 0, 0), .036, 'gun', .027, n=14); cyl((.98, 0, 0), (1.1, 0, 0), .043, 'gun', n=14); cyl((-.32, 0, 0), (-.02, 0, 0), .12, 'steel', n=20); [cyl((-.35, .078 * math.cos(k * math.tau / 5), .078 * math.sin(k * math.tau / 5)), (0, .078 * math.cos(k * math.tau / 5), .078 * math.sin(k * math.tau / 5)), .03, 'brass', n=10) for k in range(5)]; box(-.5, 0, 0, .4, .2, .2, 'navyd'); box(-.2, 0, .13, .75, .12, .06, 'gun'); cyl((0, 0, -.075), (.6, 0, -.075), .022, 'steel', n=10); box(.18, 0, 0, .12, .14, .14, 'steel'); box(-.72, 0, 0, .1, .12, .12, 'gun'); [box(-.95 + i * .055, .16 + .0 * i, .02 + .012 * i, .035, .18, .045, 'brass') for i in range(8)]
def corvus():
    cyl((0, 0, 0), (0, 0, .2), .75, 'rndeck', n=28); cyl((0, 0, .2), (0, 0, 1.0), .42, 'rn', n=24); box(0, 0, 1.25, 1.0, 1.2, .6, 'rn'); box(-.75, 0, .7, .5, .7, .9, 'navyd')
    def tb(a, x, y, z):
        with at(x, y, z, yaw=a, pitch=30): cyl((-.8, 0, 0), (1.05, 0, 0), .1, 'navyd', n=16); cyl((1.0, 0, 0), (1.08, 0, 0), .12, 'gun', n=16); cyl((1.07, 0, 0), (1.1, 0, 0), .075, 'black', n=14); cyl((-.82, 0, 0), (-.7, 0, 0), .12, 'steel', n=16)
    [tb(45, .1, .28 - k * .28, 1.62) for k in range(3)]; [tb(-45, .1, -.28 + k * .28, 2.0) for k in range(3)]; [tb(0, .1, s * .2, 1.28) for s in S2]
def uaa1():
    cyl((0, 0, 0), (0, 0, 2.4), .16, 'navyd', n=16); cyl((0, 0, 2.4), (0, 0, 2.6), .75, 'rn', n=28); cyl((0, 0, 3.5), (0, 0, 3.65), .7, 'rn', n=28); cyl((0, 0, 2.6), (0, 0, 3.5), .32, 'rn', n=20)
    for k in range(8):
        with at(0, 0, 3.05, yaw=k * 45): cyl((.3, 0, 0), (.68, 0, 0), .06, 'copper', .2, n=14); cyl((.68, 0, 0), (.7, 0, 0), .17, 'black', n=14)
    for k in range(8):
        with at(0, 0, 3.95, yaw=k * 45 + 22): cyl((.15, 0, 0), (.42, 0, 0), .04, 'copper', .12, n=12)
    cyl((0, 0, 3.65), (0, 0, 4.25), .16, 'rn', n=16); sph(0, 0, 4.25, .3, 'cream', half=True); cyl((0, 0, 4.5), (0, 0, 5.2), .03, 'gun'); [tube([(0, s * .1, 1.6), (0, s * .9, 2.0)], .05, 'navyd') for s in S2]; [cyl((0, s * .9, 1.8), (0, s * .9, 2.9), .035, 'gun') for s in S2]; box(-.35, 0, .9, .4, .5, .9, 'navyd')
GUN = dict(az=-50, el=18)
for ids, sz, fn in (('mk45', 11, mk45), ('mk42', 11, mk42), ('mk75', 7, mk75), ('oto127c', 11, oto127c), ('oto127lw', 12, oto127lw), ('mk8-45in', 10.5, mk8), ('bofors57', 7, bofors57), ('ak130', 12.5, ak130), ('fr100', 9.5, fr100), ('ciws', 4.6, phalanx), ('goalkeeper', 5, goalkeeper), ('ak630', 4, ak630)): model(ids, sz, **GUN)(fn)
model('defa-552', 2, **GUN)(defa); model('aden-30mm', 2, **GUN)(aden); model('mk6-45in', 8.5, **GUN)(mk6); model('limbo', 5, **GUN)(limbo_big); model('oerlikon-20mm', 2.9, **GUN)(oerlikon_big)

# ---------- launchers ----------
def canister(l, r, m='navy', cap='black'): cyl((-l / 2, 0, 0), (l / 2, 0, 0), r, m, n=20); [cyl((l * k - .06, 0, 0), (l * k + .06, 0, 0), r * 1.12, 'navyd', n=20) for k in (-.44, -.15, .15, .44)]; cyl((l / 2, 0, 0), (l / 2 + .03, 0, 0), r * .86, cap, n=18)
def harpoon_quad(m='navy'):
    with at(0, 0, 1.45, pitch=32): [(lambda y, z: canister_at(0, y, z, 4.7, .33, m))(s * .4, .1 + k * .78) for s in S2 for k in (0, 1)]
    for s in S2: tube([(1.5, s * .75, 0), (1.35, s * .75, 2.1)], .09, 'navyd'); tube([(-1.5, s * .75, 0), (-1.4, s * .75, .8)], .09, 'navyd'); tube([(-1.5, s * .75, .1), (1.5, s * .75, .1)], .09, 'navyd'); tube([(-1.4, s * .75, .7), (1.45, s * .75, .2)], .07, 'navyd')
def canister_at(x, y, z, l, r, m):
    with at(x, y, z): canister(l, r, m)
def nsm_quad(m='navy'):
    with at(0, 0, .95, pitch=28): [box(0, s * .5, .05 + k * .92, 4.1, .86, .8, m) for s in S2 for k in (0, 1)]; [box(2.07, s * .5, .05 + k * .92, .04, .7, .64, 'navyd') for s in S2 for k in (0, 1)]
    [tube([(1.2, s * .7, 0), (1.1, s * .7, 1.4)], .1, 'navyd') for s in S2]
def exocet_box(m='rn'):
    with at(0, 0, .6, pitch=12): [box(0, s * .62, .4, 5.4, 1.1, 1.05, m) for s in S2]; [box(2.72, s * .62, .4, .05, .95, .9, 'navyd') for s in S2]
def c802_box():
    with at(0, 0, .5, pitch=14): [box(0, 0, .3 + k * .9, 5.4, .85, .8, 'navy') for k in (0, 1)]; [box(2.72, 0, .3 + k * .9, .05, .7, .65, 'navyd') for k in (0, 1)]
def gabriel_box():
    with at(0, 0, .3, pitch=14): box(0, 0, .3, 3.5, 1.05, 1.0, 'navy'); box(1.77, 0, .3, .05, .9, .85, 'navyd'); [box(-1.2 + i * .8, 0, .3, .12, 1.12, 1.08, 'navyd') for i in range(4)]
def styx_box(): body([(-3.4, .85, .8, .5, 4), (-3.3, .95, .9, .5, 4), (2.9, .95, .9, .5, 4), (3.3, .8, .75, .5, 4)], 'navy', 20); [body([(x, 1.02, .97, .5, 4), (x + .16, 1.02, .97, .5, 4)], 'navyd', 20) for x in (-2.4, -.8, .8, 2.3)]; cyl((3.28, 0, .5), (3.36, 0, .5), .68, 'navyd', n=16)
def mk29(m='navy'):
    ring(.9, .9); [box(0, s * .95, 1.9, 3.6, 1.15, 1.5, m) for s in S2]; [box(1.82, s * .95 + a * .28, 1.9 + b * .37, .04, .46, .62, 'navyd') for s in S2 for a in S2 for b in S2]; box(0, 0, 1.6, 1.2, .8, 1.2, 'navyd')
def ram21(m='navy'):
    ring(.7, .7)
    with at(0, 0, 1.5, pitch=15): box(0, 0, 0, 2.6, 1.3, 1.2, m); [cyl((1.3, (a - 2) * .24, (b - 1) * .3), (1.33, (a - 2) * .24, (b - 1) * .3), .1, 'black', n=8) for a in range(5) for b in range(3)]
def missile_small(l, r, m='white', nose='gun'): cyl((-l / 2, 0, 0), (l / 2 - r * 5, 0, 0), r, m, n=12); cyl((l / 2 - r * 5, 0, 0), (l / 2, 0, 0), r, nose, r * .1, n=12); cross(-l * .3, -l * .46, -l * .38, -l * .46, r, r * 2, .04, m)
def mk13(m='navy'):
    ring(1.6, .5); cyl((0, 0, .5), (0, 0, 1.8), .9, m)
    with at(0, 0, 2.2, pitch=20): box(-.3, 0, .1, 4.2, .4, .4, 'navyd'); at_missile(.2, 0, .5, 4.6, .2)
def at_missile(x, y, z, l, r, m='white'):
    with at(x, y, z): missile_small(l, r, m)
def seadart_launcher(m='rn'):
    ring(1.7, .5); cyl((0, 0, .5), (0, 0, 2.2), .75, m); box(0, 0, 2.3, 1.2, 2.2, .8, m)
    with at(0, 0, 2.5, pitch=16): [(box(0, s * 1.35, .1, 3.8, .3, .35, 'navyd'), at_missile(.3, s * 1.35, .55, 4.4, .24)) for s in S2]
def seaslug(m='rn'):
    ring(2.2, .5)
    with at(0, 0, 2.2, pitch=10):
        for s in S2: [tube([(-3.2, s * 1.5 + a, b), (3.4, s * 1.5 + a, b)], .11, 'navyd') for a in (-.75, .75) for b in (-.75, .75)]; [[tube([(x, s * 1.5 - .75, -.75), (x, s * 1.5 + .75, -.75), (x, s * 1.5 + .75, .75), (x, s * 1.5 - .75, .75), (x, s * 1.5 - .75, -.75)], .1, 'navyd')] for x in (-3.2, -1, 1.2, 3.4)]; at_missile(0, s * 1.5, 0, 5.8, .32)
    cyl((0, 0, .4), (0, 0, 2.2), 1.2, m)
def seacat(m='rn'): ring(.8, .4); cyl((0, 0, .4), (0, 0, 1.4), .45, m); box(0, 0, 1.5, .7, 2.2, .5, m); [at_missile(.2, y, 1.5 + z, 1.6, .12) for y in (-.95, .95) for z in (-.5, .5)]
def seawolf6(m='rn'):
    ring(1.3, .5); [box(0, s * .95, 1.8, 2.6, .75, 2.3, m) for s in S2]; box(0, 0, 1.7, 1.2, 1.2, 1.4, 'navyd'); [box(1.32, s * .95, 1.05 + k * .75, .04, .55, .6, 'navyd') for s in S2 for k in range(3)]
def limbo(m='navyd'): ring(1.4, .5); [cyl((-.4, y, .7), (1.0, y, 3.0), .26, m, n=12) for y in (-.7, 0, .7)]; box(0, 0, .9, 1.2, 2.4, .8, m)
def mk32_tubes(m='navy'):
    ring(.6, .5); [canister_at(.2, y, .95 + z, 3.2, .2, m) for y, z in ((-.24, 0), (.24, 0), (0, .4))]; box(0, 0, .85, .5, 1.1, .5, 'navyd'); box(-1.2, 0, 1.1, .25, 1.0, 1.0, 'navyd'); [cyl((1.8, y, .95 + z), (1.85, y, .95 + z), .17, 'black', n=14) for y, z in ((-.24, 0), (.24, 0), (0, .4))]
def mk41():
    n = 4; m = 'navy'
    for j in range(2):
        for i in range(n):
            x, y = (i - 1.5) * .95, (j - .5) * 1.35 + (.2 if j else -.2); box(x, y, 3.0, .86, 1.1, 6, m); box(x, y, 6.12, .8, 1.0, .2, 'navyd'); [box(x, y - .55 * (1 if y > 0 else -1) * -1, z, .88, .04, .08, 'navyd') for z in (1, 2, 3, 4, 5)]
    box(0, 0, 3.2, 3.8, .36, 6.2, 'gun'); [box(0, s * 1.55, .3, 4.1, .2, .5, 'navyd') for s in S2]; box(0, 0, 6.05, 4.2, 3.4, .12, 'navyd')
    x, y = -.475, -.875
    with at(x, y, 6.2, pitch=0): box(-.42, 0, .42, .06, 1.0, .8, m)
    with at(x, y, 6.9, pitch=90): body([(-1.2, .17, .17), (1.6, .17, .17), (2.4, .1, .1), (2.75, .01, .01)], 'white', 16); cross(-.6, -1.1, -.8, -1.1, .17, .22, .03, 'white'); cyl((1.2, 0, 0), (1.35, 0, 0), .175, 'yellow', n=16)
VIEW = dict(az=-50, el=20)
model('mk141', 5, **VIEW)(harpoon_quad); model('mk32', 4, **VIEW)(mk32_tubes); model('mk41', 9.5, **VIEW)(mk41)

# ---------- sensors ----------
def spg62(m='navyd'):
    cyl((0, 0, 0), (0, 0, 1.0), .55, m)
    with at(0, 0, 1.7, pitch=12): dish(1.15, 'cream'); box(-.5, 0, 0, .8, 1.0, 1.0, m)
def spg60():
    cyl((0, 0, 0), (0, 0, 1.4), .7, 'navyd')
    with at(0, 0, 2.6, pitch=12): dish(2.0, 'navyd')
def stir():
    cyl((0, 0, 0), (0, 0, 1.2), .6, 'navyd')
    with at(0, 0, 2.2, pitch=12): dish(1.3, 'navyd')
def t910(): cyl((0, 0, 0), (0, 0, 1.0), .8, 'rn'); box(0, 0, 1.6, 1.4, 1.8, 1.2, 'rn'); [dish_at(.8, s * .75, 1.9, .75) for s in S2]
def dish_at(x, y, z, r, m='cream'):
    with at(x, y, z): dish(r, m)
def t901():
    cyl((0, 0, 0), (0, 0, 2), 1.4, 'rn')
    with at(0, 0, 3.6, pitch=10): dish(2.4, 'navyd'); [dish_at(.2, s * 2.6, .6, .6) for s in S2]
def dish_big():
    with at(1, 0, 0): dish(2.2, 'navyd')
def director(): cyl((0, 0, 0), (0, 0, 1.4), 1.3, 'navy'); box(0, 0, 2.2, 2.6, 3.6, 1.8, 'navy'); dish_at(1.4, 0, 3.4, 1.0, 'navyd')
def dome_small(): cyl((0, 0, -.2), (0, 0, .8), .8, 'navyd'); sph(0, 0, 1.8, 1.4, 'cream')
def nav_radar(): cyl((0, 0, 0), (0, 0, .8), .4, 'navyd'); box(0, 0, 1.0, .6, 3.4, .5, 'gun')
def grid_ant(w, h, n, m='navyd', curve=.5, r=.12, x=0, z=0):
    """Open lattice reflector, w wide and h tall."""
    P = lambda i, k: (x - curve * (1 - (2 * i / n - 1) ** 2), w * (i / n - .5), z + h * k)
    for i in range(n + 1): cyl(P(i, 0), P(i, 1), r, m, n=6)
    for k in (0, .33, .66, 1):
        for i in range(n): cyl(P(i, k), P(i + 1, k), r, m, n=6)
def sps49(): cyl((0, 0, -.4), (0, 0, 1.2), .6, 'navyd'); grid_ant(7.3, 2.6, 10, z=.8, x=.8, curve=1.2); cyl((-.5, 0, .9), (2.4, 0, .9), .15, 'navyd'); box(2.4, 0, 1.3, .5, 2.6, .6, 'gun')
def sps40(): cyl((0, 0, -.4), (0, 0, 1.0), .5, 'navyd'); grid_ant(6.4, 2.2, 8, z=.7, x=.6, curve=1); cyl((-.4, 0, .8), (2.2, 0, .8), .15, 'navyd'); box(2.2, 0, 1.2, .4, 1.4, .5, 'gun')
def artisan(): cyl((0, 0, -.5), (0, 0, 1.2), .6, 'navyd'); box(.1, 0, 2.2, 1.0, 3.6, 2.4, 'rn'); box(.65, 0, 2.2, .1, 3.2, 2.0, 'navyd')
def dome3d(): cyl((0, 0, -.4), (0, 0, 1.0), .7, 'navyd'); box(0, 0, 2.0, 1.1, 3.4, 2.2, 'navyd'); sph(0, 0, 4.0, .9, 'cream')
def t967(): cyl((0, 0, -.5), (0, 0, 1), .6, 'navyd'); box(.6, 0, 1.6, .5, 4.8, 1.7, 'navyd'); box(-.6, 0, 1.6, .5, 4.8, 1.7, 'gun'); box(0, 0, 1.6, .9, 1.4, 1.2, 'navyd')
def t993(): cyl((0, 0, -.4), (0, 0, .8), .5, 'navyd'); box(.3, 0, 1.4, .5, 5.0, .8, 'gun')
def t992(m='navyd'):
    cyl((0, 0, -.6), (0, 0, .9), .55, m); cyl((0, 0, .9), (0, 0, 1.2), .9, m); body([(-.55, 3.1, .55, 1.8, 3), (.1, 3.2, .7, 1.8, 3), (.6, 3.1, .5, 1.8, 3)], 'rn', 20); box(.66, 0, 1.8, .06, 6.0, .7, 'gun'); [box(-.5, s * 1.6, 1.4, .4, .2, .9, m) for s in S2]
def t965(double=0, m='navyd'):
    """The big 'bedstead': one tier of eight elements (AKE-1); double=1 adds the second tier."""
    cyl((0, 0, -.8), (0, 0, .8), .6, m)
    for k in range(1 + double): grid_ant(8.2, 2.4, 9, m, curve=0, r=.13, x=-.5, z=.6 + k * 2.6); [cyl((-.5, (i - 3.5) * 1.05, 1.8 + k * 2.6), (1.4, (i - 3.5) * 1.05, 1.8 + k * 2.6), .1, 'gun', n=6) or cyl((1.0, (i - 3.5) * 1.05, 1.1 + k * 2.6), (1.0, (i - 3.5) * 1.05, 2.5 + k * 2.6), .1, 'gun', n=6) for i in range(8)]
    box(-.8, 0, 1.6, .5, 1.6, .5, m)
def t909():
    cyl((0, 0, 0), (0, 0, 1.4), 1.3, 'rn'); cyl((0, 0, 1.4), (0, 0, 1.8), 1.7, 'navyd'); [box(-.2, s * 1.15, 2.9, 1.0, .3, 2.0, 'rn') for s in S2]
    with at(.3, 0, 3.3, pitch=10): dish(1.25, 'cream', .45); cyl((0, 0, 0), (1.1, 0, 0), .09, 'gun'); box(1.1, 0, 0, .25, .35, .35, 'gun'); box(-.9, 0, 0, 1.0, 1.4, 1.4, 'navyd')
    # radome lifted off behind the antenna
    sph(-4.2, 0, 1.9, 1.9, 'cream', 1.9, n=26); cyl((-4.2, 0, 0), (-4.2, 0, .5), 1.4, 'navyd')
def array(kind):
    """One fixed phased-array face on its deckhouse corner."""
    blk(-2.2, 1.6, 6.6, 0, 5.6, 'navy', f=.9, s=.5)
    with at(1.25, 0, 2.95, pitch=9.2):
        if kind == 'spy1d': cyl((-.1, 0, 0), (.22, 0, 0), 2.35, 'navyd', n=8); cyl((.2, 0, 0), (.3, 0, 0), 2.0, 'cream', n=8); [box(.31, (i - 3) * .52, 0, .01, .04, 3.4 - abs(i - 3) * .55, 'steel') for i in range(7)]; [box(.31, 0, (i - 3) * .52, .01, 3.4 - abs(i - 3) * .55, .04, 'steel') for i in range(7)]
        else:
            rings('navyd', [[(x, 2.45 * a, 2.3 * b) for a, b in ((-1, -.7), (-.7, -1), (.7, -1), (1, -.7), (1, .7), (.7, 1), (-.7, 1), (-1, .7))] for x in (-.1, .25)]); [box(.3, (i - 2.5) * .66, (j - 2.5) * .66, .12, .6, .6, 'cream' if not (abs(i - 2.5) > 2 and abs(j - 2.5) > 2) else 'navyd') for i in range(6) for j in range(6)]
    box(-.4, 0, 5.75, 3.2, 5.4, .3, 'navyd'); [cyl((-1.2, s * 2, 5.8), (-1.2, s * 2, 7.2), .1, 'navyd') for s in S2]
def agave():
    cyl((-1.0, 0, 0), (-.35, 0, 0), .24, 'gun', n=20); [box(-.95 + i * .2, 0, .1, .15, .5, .34, 'army') for i in range(3)]; cyl((-.35, 0, 0), (-.25, 0, 0), .27, 'steel', n=20); cyl((-.25, 0, 0), (-.05, 0, 0), .07, 'steel')
    with at(.05, 0, 0, pitch=6): body([(-.05, .06, .06), (0, .3, .19), (.03, .34, .22)], 'cream', 22); cyl((.03, 0, 0), (.22, 0, 0), .03, 'copper'); box(.23, 0, 0, .05, .08, .08, 'copper')
    body([(.75, .27, .27), (1.1, .2, .2), (1.45, .1, .1), (1.7, .01, .01)], 'ednavy', 20)
def slq32_box(m='navy'): blk(-1.0, 1.0, 1.8, 0, 2.6, m, f=.3); box(.95, 0, 1.9, .12, 1.5, .7, 'gun'); box(.95, 0, .9, .12, 1.5, .5, 'cream')
def slq32():
    ring(.7, .5); rings('navy', [[(-1.0, -1.2, .5), (.8, -1.3, .5), (.8, 1.3, .5), (-1.0, 1.2, .5)], [(-1.0, -1.2, 3.0), (.55, -1.3, 3.0), (.55, 1.3, 3.0), (-1.0, 1.2, 3.0)]])
    for s in S2:
        with at(.75, s * .62, 2.35, yaw=s * 14, pitch=5): box(0, 0, 0, .3, 1.05, .8, 'gun'); [box(.17, 0, -.3 + i * .15, .04, .96, .07, 'cream') for i in range(5)]
        with at(.85, s * .62, 1.25, yaw=s * 14, pitch=5): box(0, 0, 0, .3, 1.05, .9, 'cream'); [box(.17, (i - 1.5) * .24, 0, .04, .04, .8, 'navyd') for i in range(4)]
    cyl((-.3, 0, 3.0), (-.3, 0, 3.4), .25, 'navyd'); sph(-.3, 0, 3.6, .42, 'cream'); box(-1.15, 0, 1.7, .3, 1.6, 1.6, 'navyd')
def aegis_room():
    """Combat information centre: large displays and operator consoles."""
    box(0, 0, -.1, 6.4, 7.2, .2, 'navyd'); box(-3.1, 0, 1.9, .2, 7.2, 3.8, 'ednavy')
    for i in range(4):
        y = (i - 1.5) * 1.65; box(-2.95, y, 2.55, .08, 1.5, 1.5, 'black'); box(-2.9, y, 2.55, .04, 1.38, 1.36, 'panel')
        for k in range(3):
            with at(-2.87, y, 2.55, roll=0): cyl((0, 0, 0), (.01 + .01 * k, 0, 0), .6 - k * .2, 'screen' if k % 2 == 0 else 'panel', n=20)
        box(-2.84, y + .25, 2.75, .03, .16, .12, 'orange'); box(-2.84, y - .3, 2.3, .03, .14, .12, 'yellow')
    for r, x in enumerate((-.9, 1.4)):
        for i in range(4):
            y = (i - 1.5) * 1.65; prism([(x - .55, 0), (x - .55, 1.35), (x - .3, 1.4), (x - .1, .85), (x + .4, .75), (x + .4, 0)], y - .7, y + .7, 'steel')
            with at(x - .19, y, 1.13, pitch=24): box(0, 0, 0, .04, 1.15, .5, 'screen')
            box(x + .15, y, .82, .4, 1.0, .05, 'black'); cyl((x + .95, y, 0), (x + .95, y, .45), .07, 'gun'); box(x + .95, y, .5, .5, .5, .12, 'gun'); box(x + 1.2, y, .85, .1, .5, .6, 'gun')
model('type-965', 9, az=-38, el=16)(t965); model('type-992', 7, az=-38, el=16)(t992); model('type-909', 9, **VIEW)(t909); model('spy1d', 7.5, az=-34, el=14)(lambda: array('spy1d')); model('spy6', 7.5, az=-34, el=14)(lambda: array('spy6')); model('agave', 2.8, az=-40, el=16)(agave); model('slq32', 4, az=-34, el=14)(slq32); model('aegis', 8, az=-38, el=30)(aegis_room)
@model('sqs53', 16, az=-46, el=8)
def sqs53():
    """Bow sonar dome under a cutaway forefoot."""
    prism([(-8, 2.2), (-8, 7.2), (8.6, 8.4), (6.6, 4.4), (5.0, 2.2)], -.9, .9, 'navy'); prism([(-8, 1.2), (-8, 2.2), (5.0, 2.2), (4.4, 1.2)], -1.0, 1.0, 'boot'); prism([(-8, -2.0), (-8, 1.2), (4.4, 1.2), (3.0, -1.0), (0, -2.0)], -1.1, 1.1, 'red')
    body([(-6, .4, .6, -2.4), (-3.5, 1.6, 1.4, -2.6), (0, 2.4, 1.9, -2.6), (3.2, 2.5, 1.95, -2.6), (5.4, 1.9, 1.5, -2.6), (6.6, .8, .7, -2.6), (6.9, .05, .05, -2.6)], 'black', 26)
    with at(1.8, 0, -2.6): [box(2.62 * math.cos(a), 2.62 * math.sin(a), z, .3, .42, .34, 'cream') for a in (math.radians(-100 + i * 11) for i in range(13)) for z in (-.8, -.4, 0, .4, .8)]
@model('towed', 12, az=-50, el=20)
def towed():
    """Winch, cable and the acoustic array it streams."""
    box(3.5, 0, .1, 4.4, 4.2, .2, 'navyd'); [cyl((3.5, s * 1.35, 1.7), (3.5, s * 1.5, 1.7), 1.6, 'navy', n=30) for s in S2]; cyl((3.5, -1.35, 1.7), (3.5, 1.35, 1.7), 1.15, 'black', n=30); [cyl((3.5, -1.2 + i * .3, 1.7), (3.5, -1.08 + i * .3, 1.7), 1.22, 'gun', n=30) for i in range(9)]
    for s in S2: prism([(2.0, .2), (3.2, 1.9), (3.8, 1.9), (5.0, .2)], s * 1.5, s * 1.68, 'navy')
    box(5.2, 1.0, .8, .9, 1.1, 1.3, 'navy'); P = [(3.0, 0, 2.8), (1.0, 0, 2.2), (-1, 0, 1.5), (-2.6, -.2, 1.1)]; tube(P, .09, 'black')
    with at(-2.6, -.2, 1.1, pitch=8): cyl((0, 0, 0), (-3.6, 0, 0), .24, 'orange', n=14); [cyl((-.5 - i * .7, 0, 0), (-.6 - i * .7, 0, 0), .27, 'black', n=14) for i in range(5)]; cyl((-3.6, 0, 0), (-4.4, 0, 0), .24, 'black', .06, n=14)
@model('lm2500', 6.6, az=-52, el=20)
def lm2500():
    for x0, x1, r0, r1, m in ((3.0, 2.6, .95, .62, 'steel'), (2.6, .9, .6, .52, 'steel'), (.9, .5, .52, .62, 'gun'), (.5, -.2, .66, .66, 'copper'), (-.2, -.7, .62, .7, 'gun'), (-.7, -1.9, .72, .92, 'steel'), (-1.9, -2.1, 1.0, 1.0, 'gun'), (-2.1, -2.9, .95, 1.15, 'copper')): cyl((x0, 0, 0), (x1, 0, 0), r0, m, r1, n=30)
    cyl((3.0, 0, 0), (3.02, 0, 0), .84, 'black', n=30); cyl((2.98, 0, 0), (3.35, 0, 0), .3, 'steel', .04, n=18)
    for k in range(16):
        with at(3.03, 0, 0, roll=k * 22.5): box(0, 0, .56, .03, .08, .5, 'steel')
    for i in range(7): cyl((2.4 - i * .22, 0, 0), (2.34 - i * .22, 0, 0), .66 - i * .015, 'navyd', n=30)
    for k in range(10):
        with at(0, 0, 0, roll=k * 36): tube([(.1, 0, .66), (.35, 0, .85), (.7, 0, .7)], .035, 'brass', 6)
    for s in S2: tube([(2.2, s * .62, -.2), (.5, s * .8, -.4), (-1.6, s * .95, -.4)], .05, 'steel'); box(1.4, s * .3, -.85, .9, .35, .4, 'gun')
    for x in (1.9, -1.4): [tube([(x, s * .5, -.5), (x, s * .85, -1.55)], .08, 'navy') for s in S2]
    box(0, 0, -1.6, 6.0, 2.0, .16, 'navy'); cyl((-2.9, 0, 0), (-3.4, 0, 0), .2, 'steel', n=16)

# ---------- missiles, torpedoes, shells ----------
def msl(l, d, nose=.1, m='white', nm='cream', tail=None, strakes=None, wings_=None, booster=None, bands=(), intake=None, blunt=False, ogive=None):
    """Generic missile. tail / wings_: (x0 lead, x1 trail, tip lead, tip trail, span, n, a0) as fractions of the length from the tail, span in diameters. booster: (length fraction, diameter ratio, fins)."""
    r = d / 2; X = lambda u: (u - .5) * l; b = booster[0] if booster else 0; B = r * (booster[1] if booster else 1)
    cyl((X(b), 0, 0), (X(1 - nose), 0, 0), r, m, n=24); k = [(0, 1), (.35, .88), (.65, .62), (.88, .28), (1, .02)] if not blunt else [(0, 1), (.4, .93), (.75, .7), (.93, .38), (1, .02)]; body([(X(1 - nose) + nose * l * a, r * q, r * q) for a, q in k], nm, 24)
    if booster:
        cyl((X(0), 0, 0), (X(b) - r * .8, 0, 0), B, 'white' if len(booster) < 4 else booster[3], n=24); cyl((X(b) - r * .8, 0, 0), (X(b) + .001, 0, 0), B, 'gun', r, n=24)
        if booster[2]: c, sp = booster[2]; cross(X(c), X(.005), X(c * .55), X(.005), B, sp * d, d * .1, 'navyd')
    cyl((X(0) - .01 * l, 0, 0), (X(0), 0, 0), B * .7, 'black', n=18)
    for f in (tail, strakes, wings_):
        if f: a0, a1, t0, t1, sp, *q = f; q = (q + [4, 45][len(q):]) if len(q) < 2 else q; cross(X(a0), X(a1), X(t0), X(t1), r, sp * d, d * .1, m, n=q[0], a0=q[1])
    for u, w, c in bands: cyl((X(u), 0, 0), (X(u + w), 0, 0), r * 1.03, c, n=24)
    if intake: x0, x1, w, h = intake; blk(X(x0), X(x1), w * d, -r - h * d, -r * .6, m, f=.2 * d); box(X(x1) - .01, 0, -r - h * d * .5, .04, w * d * .8, h * d * .7, 'black')
MS = dict(az=-58, el=14, roll=-16)
def rec(ids, l, d, plat=None, **k): model(ids, l, plat=plat, **MS)(lambda: msl(l, d, **k))
T4 = lambda a, t, sp: (a, .01, t, .01, sp)
# size of thin missiles is exaggerated a little in diameter so the fins stay readable
rec('sm1', 4.47, .40, plat='sm1', nose=.14, tail=T4(.12, .06, .75), strakes=(.62, .16, .58, .16, .35), bands=((.80, .012, 'yellow'), (.5, .01, 'brick')))
rec('sm2', 4.72, .40, nose=.14, tail=T4(.12, .06, .75), strakes=(.64, .16, .60, .16, .35), bands=((.80, .012, 'yellow'), (.55, .02, 'gun')))
rec('sm2er', 6.55, .42, nose=.1, tail=(.38, .30, .345, .30, .75), strakes=(.70, .41, .67, .41, .35), booster=(.27, 1.32, (.09, .55)), bands=((.86, .008, 'yellow'),))
rec('sm3', 6.55, .42, plat='sm3', nose=.17, tail=(.38, .30, .345, .30, .75), strakes=(.62, .41, .60, .41, .3), booster=(.27, 1.5, (.08, .45)), nm='gun', bands=((.80, .015, 'orange'), (.66, .01, 'gun')))
rec('sm6', 6.55, .42, nose=.12, tail=(.38, .30, .345, .30, .75), strakes=(.70, .41, .67, .41, .35), booster=(.27, 1.5, (.08, .45)), nm='cream', bands=((.84, .012, 'yellow'), (.62, .03, 'navyd')))
rec('essm', 3.66, .31, nose=.12, tail=T4(.11, .05, .8), strakes=(.6, .2, .57, .2, .28), bands=((.82, .015, 'yellow'),))
rec('rim7', 3.66, .26, nose=.13, tail=T4(.14, .05, 1.0), wings_=(.60, .43, .50, .43, 1.6), bands=((.75, .015, 'yellow'), (.30, .015, 'brick')))
rec('sea-cat', 1.48, .22, nose=.2, tail=(.10, .01, .08, .01, .55, 4, 0), wings_=(.62, .30, .42, .30, 1.05), blunt=True, m='cream', nm='brick', bands=((.7, .03, 'orange'),))
rec('sea-dart', 4.4, .44, nose=.16, booster=(.30, 1.0, (.20, .85)), strakes=(.78, .40, .70, .40, .3), tail=(.42, .33, .38, .33, .75), nm='gun', bands=((.3, .012, 'gun'), (.7, .015, 'orange')))
@model('sea-slug', 6.1, **MS)
def sea_slug():
    msl(6.1, .42, nose=.13, tail=(.16, .02, .11, .02, 1.05), wings_=(.52, .36, .46, .36, 1.05), nm='gun', bands=((.7, .015, 'orange'),))
    for k in range(4):
        with at(roll=k * 90): cyl((-.2, 0, .36), (2.1, 0, .36), .14, 'cream', n=14); cyl((2.1, 0, .36), (2.45, 0, .32), .14, 'gun', .02, n=14); cyl((-.2, 0, .36), (-.35, 0, .36), .1, 'black', n=12)
rec('sea-wolf', 1.9, .19, nose=.16, tail=T4(.10, .05, .7), wings_=(.62, .32, .42, .32, .85), nm='brick', bands=((.72, .02, 'orange'),))
def am39(): msl(4.7, .36, nose=.12, tail=(.12, .01, .06, .01, .75), wings_=(.60, .38, .46, .38, 1.35), nm='gun', bands=((.76, .012, 'orange'), (.35, .01, 'gun')))
model('exocet-am39', 4.7, plat='am39 msl', **MS)(am39)
rec('exocet', 5.8, .37, nose=.1, booster=(.0, 1, None), tail=(.10, .01, .05, .01, .75), wings_=(.62, .42, .50, .42, 1.35), nm='gun', bands=((.80, .01, 'orange'), (.3, .012, 'gun')))
rec('harpoon', 4.6, .37, plat='antiship', nose=.09, booster=(.19, .95, (.10, .6), 'steel'), tail=(.29, .22, .25, .22, .75), wings_=(.62, .46, .52, .46, 1.15), blunt=True, nm='cream', intake=(.48, .60, .5, .22), bands=((.84, .01, 'yellow'),))
rec('nsm', 3.96, .36, nose=.14, booster=(.13, .85, (.08, .5), 'gun'), tail=(.22, .15, .18, .15, .8), wings_=(.56, .46, .48, .42, 1.6, 2, 90), m='jet', nm='gun', blunt=True, intake=(.32, .48, .6, .3))
rec('sea-skua', 2.5, .26, nose=.13, tail=(.12, .01, .08, .01, .6), wings_=(.62, .46, .52, .46, 1.0), nm='gun', blunt=True, bands=((.8, .02, 'orange'), (.3, .02, 'gun')))
# air-to-air missiles
rec('aim-9b', 2.83, .15, plat='aim9', nose=.05, blunt=True, tail=(.17, .01, .12, .01, 1.55), strakes=(.88, .80, .83, .80, .95), nm='glass', bands=((.70, .012, 'yellow'), (.52, .01, 'brick'), (.905, .025, 'gun')))
rec('aim-9l', 2.89, .15, nose=.05, blunt=True, m='jet', tail=(.17, .01, .12, .01, 1.75), strakes=(.90, .80, .85, .82, 1.35), nm='glass', bands=((.70, .012, 'yellow'), (.52, .01, 'brick'), (.915, .02, 'gun')))
rec('k-13', 2.74, .15, m='steel', nose=.05, blunt=True, tail=(.17, .01, .12, .01, 1.55), strakes=(.88, .80, .83, .80, .95), nm='glass', bands=((.74, .06, 'army'), (.905, .025, 'gun')))
rec('aim-7', 3.66, .24, plat='aim7', nose=.13, tail=(.14, .02, .07, .02, 1.05), wings_=(.60, .43, .47, .43, 2.0), nm='cream', bands=((.75, .012, 'yellow'), (.30, .012, 'brick')))
@model('hf3', 6.1, **MS)
def hf3():
    msl(6.1, .46, nose=.2, tail=(.12, .01, .06, .01, .7), wings_=(.52, .34, .42, .34, .6), nm='gun', bands=((.78, .012, 'orange'),))
    for k in range(4):
        with at(roll=k * 90): box(-.2, 0, .3, 2.4, .2, .2, 'cream'); box(1.02, 0, .3, .05, .16, .16, 'black')
    for s in S2: cyl((-3.0, s * .42, -.12), (-1.0, s * .42, -.12), .15, 'steel', n=16); cyl((-1.0, s * .42, -.12), (-.6, s * .36, -.12), .15, 'gun', .03, n=16)
@model('moskit', 9.745, **MS)
def moskit():
    msl(9.4, .78, nose=.14, tail=(.11, .01, .06, .01, .75), wings_=(.55, .36, .42, .36, .95), nm='gun', m='jet', bands=((.82, .008, 'orange'),))
    for k in range(4):
        with at(roll=45 + 45 + k * 90 - 45): body([(-4.2, .1, .12, .5), (-3.4, .26, .26, .55), (.6, .26, .26, .55), (1.0, .24, .24, .55)], 'jet', 14); cyl((.98, 0, .55), (1.05, 0, .55), .2, 'black', n=14)
rec('tomahawk', 6.25, .52, plat='tomahawk', nose=.1, booster=(.12, 1.0, None, 'gun'), tail=(.19, .14, .16, .14, .85, 4, 45), wings_=(.56, .49, .53, .48, 2.4, 2, 90), blunt=True, m='jet', nm='jetd', intake=(.28, .38, .5, .4), bands=((.8, .008, 'yellow'),))
@model('asroc', 4.85, **MS)
def asroc(): msl(4.85, .36, nose=.05, booster=(.48, .92, (.12, .8), 'white'), blunt=True, m='green', nm='black', bands=((.48, .03, 'gun'), (.93, .02, 'orange'), (.72, .012, 'gun')))
def torpedo(l, d, m, nm, bands, n=2):
    r = d / 2; cyl((-l * .34, 0, 0), (l * .44, 0, 0), r, m, n=24); body([(l * .44, r, r), (l * .475, r * .9, r * .9), (l * .495, r * .5, r * .5), (l * .5, .01, .01)], nm, 24); body([(-l * .34, r, r), (-l * .42, r * .75, r * .75), (-l * .47, r * .4, r * .4)], 'gun', 24); cross(-l * .38, -l * .46, -l * .42, -l * .46, r * .5, d * .55, d * .08, m)
    for j in range(n):
        for k in range(5):
            with at(-l * (.478 + j * .014), 0, 0, roll=k * 72 + j * 30): box(0, 0, r * .55, l * .008, d * .22, r * .95, 'brass')
    for u, w, c in bands: cyl((l * u, 0, 0), (l * (u + w), 0, 0), r * 1.03, c, n=24)
model('mk46', 2.6, **MS)(lambda: torpedo(2.6, .33, 'green', 'black', ((.2, .02, 'yellow'), (-.05, .015, 'gun'), (-.25, .015, 'gun'))))
model('_torpedo', 6.6, plat='torpedo', **MS)(lambda: torpedo(6.6, .56, 'steel', 'brass', ((.25, .012, 'gun'), (0, .008, 'gun'), (-.25, .012, 'gun'))))
@model('_bomb', 3.3, plat='bomb', **MS)
def bomb(): body([(-1.0, .06, .06), (-.75, .17, .17), (-.2, .23, .23), (.6, .23, .23), (1.1, .17, .17), (1.4, .07, .07), (1.5, .03, .03)], 'army', 26); cyl((-1.6, 0, 0), (-.7, 0, 0), .14, 'army', .15); cross(-.75, -1.6, -1.2, -1.6, .12, .26, .03, 'army'); cyl((.85, 0, 0), (.92, 0, 0), .22, 'yellow', n=24); [box(x, 0, .25, .08, .05, .1, 'gun') for x in (-.1, .35)]
@model('_sabot', .8, plat='sabot', **MS)
def sabot():
    cyl((-.36, 0, 0), (.3, 0, 0), .013, 'gun', n=12); cyl((.3, 0, 0), (.4, 0, 0), .013, 'steel', .001, n=12); cross(-.28, -.38, -.32, -.38, .01, .045, .006, 'steel', n=6, a0=0)
    for k in range(3):
        with at(roll=k * 120): body([(-.1, .02, .012, .02), (-.03, .05, .03, .04), (.06, .055, .032, .042), (.1, .03, .02, .028), (.17, .05, .02, .05)], 'cream', 12)
    cyl((0, 0, 0), (.03, 0, 0), .078, 'black', n=24)

# ---------- scenery and extra units for battles ----------
@model('_reactor', 78, plat='reactor')
def reactor():
    box(0, 0, -.5, 100, 34, 1, 'conc'); cyl((0, 0, 0), (0, 0, 9), 16, 'conc', n=40); sph(0, 0, 9, 16, 'cream', 12, half=True, n=40); [box(16.1 * math.cos(math.radians(a)), 16.1 * math.sin(math.radians(a)), 4.5, 1.2, 1.4, 9, 'sandd') for a in range(-170, 180, 24)]
    blk(16, 46, 22, 0, 13, 'sand'); blk(-46, -17, 20, 0, 9, 'sand'); [box(18 + i * 3.6 + 1.5, -11.05, z, 2, .3, 1.8, 'glass') for i in range(7) for z in (4, 9)]; [box(-44 + i * 3.6 + 1.5, -10.05, 5, 2, .3, 1.8, 'glass') for i in range(7)]; cyl((-24, 5, 0), (-24, 5, 27), 1.2, 'conc', .9); cyl((-24, 5, 24), (-24, 5, 25.5), 1.15, 'red'); cyl((-24, 5, 20), (-24, 5, 21.5), 1.2, 'red'); [box(22 + i * 8, 2, 13.8, 4, 5, 1.6, 'steel') for i in range(3)]
@model('_platform', 80, plat='platform')
def platform():
    for x in (-24, -8, 8, 24):
        for y in (-9, 9): cyl((x, y, -4), (x, y, 14), 1.1, 'orange', n=12)
    for x in (-24, -8, 8):
        for y in (-9, 9): cyl((x, y, -2), (x + 16, y, 13), .6, 'orange', n=8); cyl((x + 16, y, -2), (x, y, 13), .6, 'orange', n=8)
    box(0, 0, 15, 58, 26, 2, 'steel'); box(0, 0, 22, 54, 24, 1.4, 'steel'); [box(x, -9, 18.5, 11, 6, 5.4, m) for x, m in ((-19, 'cream'), (-5, 'yellow'), (9, 'cream'), (21, 'steel'))]; blk(-26, -12, 16, 22.7, 29, 'cream'); [box(-25 + i * 3, -8.1, 26.4, 1.8, .3, 1.6, 'glass') for i in range(4)]; box(8, 2, 25, 14, 10, 4.5, 'steel')
    [cyl((2 + i * 5, -6, 22.7), (2 + i * 5, -6, 28), 1.6, 'cream', n=14) for i in range(3)]
    with at(20, 3, 22.7): lattice(0, 26, 4.4, 1.4, 'orange', 6, .35)
    tube([(-10, 4, 23), (-10, 4, 33), (4, -2, 38)], .5, 'yellow'); cyl((-20, 6, 29), (-20, 6, 29.8), 7.5, 'flight', n=24); tube([(28, 0, 21), (44, 0, 31)], .6, 'orange'); sph(44.8, 0, 32.6, 1.6, 'yellow')
model('p-15-termit', 6.0, plat='styx', **MS)(lambda: msl(6.0, .8, nose=.16, m='jet', nm='gun', blunt=True, tail=(.16, .01, .08, .01, .7, 3, 90), wings_=(.60, .40, .48, .40, .95, 2, 90), bands=((.8, .012, 'orange'),)))
model('gabriel', 3.35, plat='gabriel', **MS)(lambda: msl(3.35, .36, nose=.14, nm='gun', tail=(.14, .01, .10, .01, .6, 4, 45), wings_=(.62, .42, .54, .42, 1.1, 4, 45), bands=((.78, .012, 'orange'), (.3, .012, 'gun'))))
model('tow', 1.45, plat='tow', **MS)(lambda: msl(1.45, .17, nose=.12, m='olive', nm='gun', blunt=True, tail=(.16, .10, .12, .10, .7, 4, 45), wings_=(.55, .48, .53, .48, 1.0), bands=((.7, .02, 'yellow'),)))
model('_skipper', 4.3, plat='skipper', **MS)(lambda: msl(4.3, .5, nose=.1, m='army', nm='gun', tail=(.24, .08, .16, .08, .9, 4, 45), strakes=(.86, .80, .83, .80, .6, 4, 45), bands=((.72, .02, 'yellow'), (.78, .02, 'gun'))))
def soldier(x, y, yaw=0, m='sandd'):
    with at(x, y, 0, yaw=yaw): box(0, 0, .45, .3, .42, .9, m); box(0, 0, 1.2, .3, .55, .65, m); sph(0, 0, 1.72, .17, 'cream'); sph(0, 0, 1.76, .2, 'army', .15, half=True); cyl((.1, -.1, 1.25), (.95, -.1, 1.35), .04, 'gun')
def sandbags(x0, y0, x1, y1, rows=3, m='sand'):
    n = max(2, round(math.dist((x0, y0), (x1, y1)) / .62)); a = math.degrees(math.atan2(y1 - y0, x1 - x0))
    for r in range(rows):
        for i in range(n - r % 2):
            t = (i + .5 + (r % 2) * .5) / n
            with at(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, .16 + r * .28, yaw=a): body([(-.3, .1, .08), (-.24, .2, .14), (.24, .2, .14), (.3, .1, .08)], m if (i + r) % 3 else 'sandd', 10)
@model('_inf', 9, plat='inf')
def inf(): sandbags(3, -3, 3, 3, 4); sandbags(-2.5, -3, 3, -3, 3); sandbags(-2.5, 3, 3, 3, 3); [soldier(x, y, a) for x, y, a in ((2.2, -1.6, 0), (2.2, .4, 5), (2.2, 2.0, -6), (0, -2.2, -40), (-.6, .8, 10))]; box(-1.6, 1.8, .3, 1.2, .7, .6, 'army'); cyl((2.4, -.6, 1.2), (4.0, -.6, 1.35), .06, 'gun')
def aagun(m='olive'):
    [tube([(0, 0, .5), (2.2 * math.cos(a), 2.2 * math.sin(a), .12)], .1, m) for a in (0, 1.57, 3.14, 4.71)]; cyl((0, 0, .2), (0, 0, .9), .5, m); box(-.2, 0, 1.2, 1.2, 1.3, .6, m); [barrel(3.6, .06, 40, 1.5, .1, m='gun', y=s * .35, brake=.3) for s in S2]; box(.35, 0, 1.6, .08, 1.9, 1.0, m); box(-.7, .6, 1.3, .4, .4, .5, 'gun')
@model('_samsite', 16, plat='samsite')
def samsite():
    n = 12; [sandbags(3.4 * math.cos(a) - 2, 3.4 * math.sin(a), 3.4 * math.cos(a + math.tau / n) - 2, 3.4 * math.sin(a + math.tau / n), 2) for a in (i * math.tau / n for i in range(n))]
    with at(-2, 0, 0): aagun()
    with at(5.2, 1, 0): box(0, 0, .9, 3, 2, .3, 'olive'); [tyre(x, s * .95, .42, .42, .3, 'olive') for x in (-.9, .9) for s in S2]; box(-.3, 0, 1.8, 2, 1.8, 1.5, 'olive'); cyl((.4, 0, 2.5), (.4, 0, 3.3), .2, 'gun'); dish_at(.7, 0, 4.1, 1.1, 'steel')
    soldier(-3.6, 1.6, 20, 'army'); soldier(-3.9, -.8, -10, 'army')
@model('_base', 60, plat='base')
def base():
    box(0, 0, -.2, 64, 34, .4, 'conc')
    for x in (-18, 8):
        n = 9; A = [(x + 11 * math.cos(math.pi * i / n), 9.5 * math.sin(math.pi * i / n)) for i in range(n + 1)]; prism(A, -4, 14, 'sand'); prism([(x + (a - x) * .8, b * .84) for a, b in A], -4.2, -3.9, 'black')
    blk(22, 28, 6, 0, 15, 'cream'); blk(20.6, 29.4, 8.8, 15, 19, 'glass', s=-.4); box(25, 0, 19.4, 9.4, 9.4, .8, 'cream'); cyl((25, 0, 19.8), (25, 0, 26), .3, 'red')
@model('_village', 26, plat='village')
def village():
    for x, y, a, b, h in ((-8, 3, 7, 6, 3.4), (0, 4.5, 6, 5, 3), (7, 2.5, 7, 6, 4.4), (-3, -2.5, 5, 4, 2.8), (11, -3, 4, 4, 2.8)): box(x, y, h / 2, a, b, h, 'sand'); box(x, y, h + .15, a + .3, b + .3, .3, 'sandd'); box(x, y - b / 2 - .03, .95, 1, .1, 1.9, 'wood'); [box(x + k * a * .3, y - b / 2 - .03, h * .6, .8, .1, .8, 'black') for k in S2]
    with at(3.5, -4.5, 0, yaw=-10): aagun()
    sandbags(1, -6.6, 6.6, -6.6, 2); [soldier(x, -5.4, -60) for x in (-7, 9)]
@model('bmp-1', 6.74, plat='bmp')
def bmp():
    G = 'sandd'; prism([(-3.2, .7), (-3.3, 1.3), (-3.0, 1.75), (.9, 1.7), (3.2, 1.0), (3.35, .8), (2.7, .45), (-2.9, .45)], -.95, .95, G)
    for s in S2: prism([(-3.3, 1.1), (-3.0, 1.7), (.9, 1.65), (3.1, 1.05), (3.1, .95)], s * .95, s * 1.45, G); belt(2.7, -2.75, .7, .66, .3, s * 1.2, .36, [1.95 - i * .78 for i in range(6)], .3, G); [box(-2.6 + i * .5, s * 1.38, 1.45, .2, .1, .14, 'black') for i in range(4)]
    for i in range(6): box(1.3 + i * .22, -.1, 1.62 - i * .068, .08, 1.5, .06, 'black')
    cyl((-.3, 0, 1.7), (-.3, 0, 2.15), .85, G, .55, n=24); cyl((.2, 0, 1.92), (1.75, 0, 2.0), .06, 'gun'); cyl((.1, 0, 1.92), (.6, 0, 1.94), .13, G); cyl((-.1, 0, 2.3), (.9, 0, 2.34), .07, 'army', n=12); box(.95, .62, 1.8, .3, .2, .16, 'black')
def crane(): cyl((0, 0, 0), (0, 0, 6), .5, 'navyd'); tube([(0, 0, 6), (-7, 0, 9.5)], .35, 'navyd'); tube([(0, 0, 1), (-7, 0, 9.5)], .2, 'navyd')

# ---------- radars and launchers for the 1950s-1990s battles ----------
def blue_fox():
    box(-.35, 0, 0, .55, .5, .42, 'navyd'); box(-.62, 0, .02, .1, .4, .34, 'gun'); [box(-.35, s * .26, 0, .4, .03, .3, 'gun') for s in S2]; cyl((-.1, 0, 0), (.12, 0, 0), .12, 'steel', n=18); box(.08, 0, 0, .1, .34, .3, 'steel')
    with at(.2, 0, 0, yaw=-8, pitch=4): cyl((0, 0, 0), (.05, 0, 0), .3, 'cream', n=30); [box(.06, 0, -.24 + i * .08, .012, .5 * math.sqrt(max(.05, 1 - ((-.24 + i * .08) / .3) ** 2)) * 1.1, .02, 'gun') for i in range(7)]; tube([(.05, 0, -.28), (.24, 0, -.1), (.24, 0, 0)], .014, 'copper')
    [tube([(-.1, s * .2, .15), (.12, s * .14, .1)], .02, 'copper') for s in S2]; box(-.35, 0, .23, .3, .2, .06, 'yellow')
model('blue-fox', 1.4, az=-50, el=16)(blue_fox)
def aps20():
    cyl((0, 0, 0), (0, 0, .25), .7, 'gun', n=28); cyl((0, 0, .25), (0, 0, .75), .28, 'steel', n=20); box(-.35, 0, .85, .7, .7, .45, 'navyd')
    with at(0, 0, 1.35, pitch=6):
        n, k = 13, 7
        P = [[(.55 * ((2 * i / (n - 1) - 1) ** 2) + .32 * ((2 * j / (k - 1) - 1) ** 2), 1.22 * (2 * i / (n - 1) - 1), .62 * (2 * j / (k - 1) - 1)) for i in range(n)] for j in range(k)]
        add('cream', [p for r in P for p in r] + [(p[0] - .05, p[1], p[2]) for r in P for p in r], [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(k - 1) for i in range(n - 1)] + [(o + j * n + i, o + (j + 1) * n + i, o + (j + 1) * n + i + 1, o + j * n + i + 1) for o in (n * k,) for j in range(k - 1) for i in range(n - 1)])
        for i in range(0, n, 2): tube([tuple(c - (.07 if q == 0 else 0) for q, c in enumerate(P[j][i])) for j in range(k)], .022, 'navyd')
        for j in (0, 3, 6): tube([tuple(c - (.07 if q == 0 else 0) for q, c in enumerate(p)) for p in P[j]], .026, 'navyd')
        tube([(0, 0, -.62), (.75, 0, -.5), (.95, 0, 0)], .05, 'copper'); box(.95, 0, .02, .14, .24, .2, 'gun')
    box(-1.0, 0, .45, .8, 1.0, .8, 'navyd'); [box(-.98, -.51, .3 + i * .2, .5, .03, .06, 'steel') for i in range(3)]
model('apr-neptune', 3, az=-48, el=16)(aps20)
model('corvus', 3.2, **VIEW)(corvus); model('uaa1-abbey-hill', 5.4, az=-50, el=14)(uaa1)
def ural(G='green', L=7.4):
    from land_air import truck_wheels
    truck_wheels([2.3, -1.3, -2.6], 1.0, .58, .42, G); box(-.3, 0, .95, L - .6, .9, .3, 'army'); prism([(1.7, 1.1), (1.7, 2.75), (2.55, 2.75), (2.8, 1.95), (3.75, 1.8), (3.8, 1.1)], -1.1, 1.1, G); box(2.68, 0, 2.35, .3, 1.9, .55, 'glass'); [box(2.2, s * 1.11, 2.35, .6, .04, .5, 'glass') for s in S2]; box(3.82, 0, 1.4, .05, 1.4, .5, 'black'); [cyl((3.8, s * .85, 1.45), (3.88, s * .85, 1.45), .13, 'cream', n=14) for s in S2]
@model('p-18', 9.5, plat='p18', az=-50, el=14)
def p18():
    ural(); box(-1.2, 0, 1.3, 4.8, 2.3, .2, 'green'); box(.6, 0, 2.1, 1.4, 2.2, 1.5, 'green'); cyl((-1.4, 0, 1.4), (-1.4, 0, 2.4), .4, 'army'); [tube([(x, s * 1.1, 1.0), (x * 1.1 - .1, s * 2.1, .06)], .07, 'steel') for x in (.4, -3.2) for s in S2]
    with at(-1.4, 0, 2.2): lattice(0, 4.4, .5, .35, 'army', 4, .06)
    with at(-1.4, 0, 0, yaw=-14):
        for z in (5.4, 6.9):
            cyl((0, -4.6, z), (0, 4.6, z), .09, 'army'); tube([(0, -4.6, z), (-.5, 0, z + .3), (0, 4.6, z)], .05, 'army')
            for i in range(8):
                y = -4.4 + i * 1.257; cyl((-.9, y, z), (1.9, y, z), .045, 'steel', n=6); [cyl((x, y, z - w), (x, y, z + w), .035, 'steel', n=6) for x, w in ((-.8, .62), (-.2, .55), (.5, .5), (1.2, .46), (1.8, .43))]
        [cyl((0, y, 5.4), (0, y, 6.9), .06, 'army') for y in (-3, 0, 3)]
def v601(k=1):
    msl(6.1 * k, .5 * k, nose=.14, booster=(.38, 1.35, (.30, .85), 'jet'), tail=(.52, .42, .47, .42, .85), strakes=(.86, .79, .82, .79, .55), nm='gun', bands=((.70, .012, 'orange'), (.39, .012, 'gun')))
@model('s-125', 9.5, plat='s125', az=-50, el=15)
def s125():
    G = 'green'; cyl((0, 0, 0), (0, 0, .3), 2.1, 'army', n=30); [tube([(1.2 * math.cos(a), 1.2 * math.sin(a), .25), (3.0 * math.cos(a), 3.0 * math.sin(a), .1)], .16, 'army') for a in (.78, 2.36, 3.93, 5.5)]; [cyl((3.0 * math.cos(a), 3.0 * math.sin(a), 0), (3.0 * math.cos(a), 3.0 * math.sin(a), .14), .36, 'gun') for a in (.78, 2.36, 3.93, 5.5)]
    cyl((0, 0, .3), (0, 0, 1.3), .85, G, .65, n=24); box(-.2, 0, 1.6, 1.4, 1.3, .7, G); box(-.9, 0, 1.5, .5, 1.0, .9, 'army')
    with at(0, 0, 2.2, pitch=26):
        box(0, 0, -.25, .5, 4.4, .3, G)
        for y in (-1.95, -.65, .65, 1.95):
            box(-.1, y, 0, 5.0, .16, .22, G); [box(x, y, .2, .16, .3, .24, 'army') for x in (-1.7, 1.2)]
            with at(.1, y, .62): v601()
@model('_itb', 9.5, plat='itb')
def itb():
    box(-.4, 0, .95, 8, 2.3, .28, 'army'); [tyre(x, s * 1.05, .5, .5, .36, 'army') for x in (-2.4, -3.4) for s in S2]; tube([(3.6, .5, .9), (4.8, 0, .75), (3.6, -.5, .9)], .09, 'army'); [cyl((x, s * 1.2, .05), (x, s * 1.2, .95), .09, 'steel') for x in (3.2, -4.1) for s in S2]
    with at(.6, 0, 1.1): exocet_box('navy')
    [tube([(2.4, s * .9, 1.1), (2.2, s * .9, 2.0)], .1, 'steel') for s in S2]; box(-3.2, 0, 1.75, 1.5, 1.9, 1.3, 'olive'); [box(-3.2 + i * .3, -.96, 1.9, .1, .04, .7, 'black') for i in range(-1, 3)]; tube([(-2.4, .5, 1.3), (-1.6, .6, 1.25), (-1.2, .5, 1.6)], .05, 'black')
@model('_oilfarm', 90, plat='oilfarm')
def oilfarm():
    box(0, 0, -.4, 96, 46, .8, 'conc')
    for x, y, r, h in ((-32, 9, 9.5, 11), (-9, 10, 9.5, 11), (15, 10, 9.5, 11), (36, 8, 7, 14), (-36, -11, 6, 9), (-20, -12, 6, 9), (-3, -12, 6, 9)):
        cyl((x, y, 0), (x, y, h), r, 'cream', n=36); cyl((x, y, h), (x, y, h + 1.4), r, 'steel', .4, n=36); cyl((x, y, h * .62), (x, y, h * .66), r + .1, 'red', n=36); tube([(x + r * math.cos(a), y - r * math.sin(a), h * (a - .3) / 1.7) for a in (.3, .7, 1.1, 1.5, 2.0)], .22, 'gun')
    tube([(-44, -20, 1.2), (44, -20, 1.2)], .5, 'steel'); tube([(-44, -21.5, 1.2), (44, -21.5, 1.2)], .5, 'steel'); [tube([(x, -20, 1.2), (x, y, 1.2)], .4, 'steel') for x, y in ((-20, -12), (-3, -12), (15, 10), (30, 6))]; blk(18, 34, 9, 0, 6, 'sand', y=-12); [box(20 + i * 3.2, -16.6, 3.4, 1.6, .2, 1.4, 'glass') for i in range(4)]; cyl((42, -14, 0), (42, -14, 22), .7, 'conc', .5)

# ---------- weapons of the later batches ----------
def band_stand(): cyl((0, 0, 0), (0, 0, .8), 1.7, 'navyd', n=26); body([(-2.0, .02, .02, 2.2), (-1.9, .8, .8, 2.2), (-1.0, 1.75, 1.6, 2.2), (0, 2.0, 1.8, 2.2), (1.0, 1.75, 1.6, 2.2), (1.9, .8, .8, 2.2), (2.0, .02, .02, 2.2)], 'cream', 24)
def dome3f():
    cyl((0, 0, 0), (0, 0, 1.6), 1.9, 'navyd', n=24); cyl((0, 0, 1.6), (0, 0, 2.6), 2.5, 'navy', 2.7, n=26); box(1.2, 0, 4.4, 1.0, 4.4, 3.8, 'navy'); cyl((1.7, 0, 4.4), (2.0, 0, 4.4), 1.9, 'cream', n=28); [cyl((1.7, k * 1.9, 2.9), (2.0, k * 1.9, 2.9), .6, 'cream', n=16) for k in S2]
def ak176(m='navy'):
    ring(1.5, .35); rings(m, [[(-1.7, -1.3, .35), (1.3, -1.3, .35), (1.3, 1.3, .35), (-1.7, 1.3, .35)], [(-1.8, -1.35, 1.2), (1.15, -1.25, 1.35), (1.15, 1.25, 1.35), (-1.8, 1.35, 1.2)], [(-1.35, -.95, 2.35), (.35, -.8, 2.4), (.35, .8, 2.4), (-1.35, .95, 2.35)]]); box(.95, 0, 1.6, .5, .55, .8, 'navyd'); barrel(4.2, .1, 12, 1.65, .7, sleeve=.45); box(-.3, .75, 2.4, .5, .4, .3, 'gun'); box(-1.78, 0, 1.1, .06, .9, 1.0, 'navyd')
model('ak-176', 6.6, **GUN)(ak176)
def bofors_big():
    G = 'navy'; cyl((0, 0, 0), (0, 0, .14), 1.0, 'navyd', n=30); cyl((0, 0, .14), (0, 0, .75), .5, G, .4, n=24); box(-.15, 0, .82, 1.5, 1.25, .14, 'navyd'); [box(0, k * .32, 1.15, .7, .12, .7, G) for k in S2]; [box(-.65, k * .52, 1.05, .32, .3, .08, 'gun') for k in S2]; [rings(G, [[(.55, k * .22, .7), (.55, k * 1.0, .75), (.5, k * 1.0, .75), (.5, k * .22, .7)], [(.42, k * .22, 1.95), (.42, k * .9, 1.8), (.37, k * .9, 1.8), (.37, k * .22, 1.95)]]) for k in S2]
    with at(0, 0, 1.45, pitch=20): box(-.25, 0, 0, 1.2, .3, .36, 'gun'); box(-.25, 0, .4, .34, .16, .6, 'brass'); cyl((.3, 0, 0), (2.35, 0, 0), .06, G, .045); [cyl((.4 + i * .09, 0, 0), (.44 + i * .09, 0, 0), .1, 'gun', n=16) for i in range(8)]; cyl((2.3, 0, 0), (2.55, 0, 0), .05, 'gun', .1); cyl((.3, 0, -.13), (1.1, 0, -.13), .045, 'steel', n=10)
    [tube([(-.4, k * .45, 1.4), (-.15, k * .65, 1.55), (-.15, k * .65, 1.35)], .03, 'steel') for k in S2]; [cyl((.1, k * .5, 1.7), (.12, k * .5, 1.7), .14, 'steel', n=16) for k in S2]
model('bofors-40mm', 3.6, **GUN)(bofors_big)
rec('9m14-malyutka', .86, .15, m='green', nm='gun', nose=.3, tail=(.42, .16, .26, .16, 1.25), bands=((.46, .03, 'steel'),))
@model('r-360-neptune', 5.05, plat='r360', **MS)
def neptune():
    msl(5.05, .42, nose=.13, booster=(.16, .92, (.12, .62), 'gun'), tail=(.27, .19, .235, .19, .8), wings_=(.62, .47, .53, .47, 1.3), nm='gun', m='navy', bands=((.80, .012, 'orange'), (.36, .01, 'gun')))
    for k in range(4):
        with at(roll=k * 90): body([(-1.05, .05, .05, .2), (-.75, .09, .09, .23), (-.1, .09, .09, .23), (.02, .06, .06, .22)], 'navyd', 10)
rec('s-300f', 7.25, .56, nose=.17, m='cream', nm='gun', tail=(.085, .01, .05, .01, .62), bands=((.52, .008, 'gun'), (.3, .008, 'gun'), (.79, .01, 'orange')))
rec('osa-m', 3.158, .26, nose=.13, m='jet', nm='gun', tail=(.15, .01, .08, .01, .95), wings_=None, strakes=(.90, .80, .84, .80, .7), bands=((.62, .015, 'orange'), (.36, .01, 'gun')))
rec('as-12', 1.87, .24, plat='as12', nose=.16, blunt=True, m='cream', nm='green', wings_=(.45, .16, .26, .16, 1.0), bands=((.62, .03, 'gun'), (.80, .02, 'orange')))
@model('al-husayn', 12.46, plat='scud', **MS)
def scud():
    cyl((-5.7, 0, 0), (3.1, 0, 0), .5, 'army', n=28); cyl((3.1, 0, 0), (4.1, 0, 0), .5, 'olive', .4, n=28); body([(4.1, .4, .4), (5.2, .24, .24), (6.0, .08, .08), (6.23, .01, .01)], 'gun', 26); cyl((-5.7, 0, 0), (-6.2, 0, 0), .5, 'gun', .56, n=28); cyl((-6.2, 0, 0), (-6.24, 0, 0), .3, 'black', n=22)
    cross(-4.4, -6.15, -5.3, -6.15, .5, .62, .08, 'army'); [cyl((x, 0, 0), (x + .06, 0, 0), .515, 'gun', n=28) for x in (-4.2, -1.6, .6, 2.4)]; [box(-.6, 0, .52 * k, 6.4, .14, .06, 'olive') for k in S2]
@model('mk-84', 3.84, **MS)
def mk84():
    body([(1.92, .02, .02), (1.86, .05, .05), (1.55, .14, .14), (1.0, .23, .23), (.3, .25, .25), (-.35, .24, .24), (-.95, .15, .15), (-1.05, .13, .13)], 'army', 28); cyl((-.95, 0, 0), (-1.85, 0, 0), .16, 'army', .1); cross(-.95, -1.88, -1.35, -1.9, .1, .34, .03, 'army'); [cyl((x, 0, 0), (x + .06, 0, 0), .218 if x > .9 else .245, 'yellow', n=28) for x in (1.02,)]; [tube([(x - .08, 0, .23), (x, 0, .33), (x + .08, 0, .23)], .02, 'gun') for x in (-.05, .55)]
@model('gbu-16', 3.7, **MS)
def gbu16():
    body([(.75, .16, .16), (.4, .2, .2), (0, .21, .21), (-.45, .19, .19), (-.8, .13, .13)], 'army', 28); cyl((.75, 0, 0), (1.35, 0, 0), .12, 'gun', n=22); cyl((1.35, 0, 0), (1.62, 0, 0), .07, 'jet', n=18); cyl((1.62, 0, 0), (1.72, 0, 0), .13, 'jet', n=22); cyl((1.7, 0, 0), (1.84, 0, 0), .06, 'glass', .05, n=16); cross(1.2, .82, 1.0, .82, .1, .28, .03, 'army'); cyl((-.8, 0, 0), (-1.8, 0, 0), .14, 'gun', .12); cross(-.95, -1.85, -1.4, -1.85, .1, .6, .035, 'army'); cyl((.5, 0, 0), (.56, 0, 0), .195, 'yellow', n=28); [tube([(x - .07, 0, .19), (x, 0, .28), (x + .07, 0, .19)], .018, 'gun') for x in (-.2, .25)]
model('mk8-torpedo', 6.4, **MS)(lambda: torpedo(6.4, .56, 'green', 'brass', ((.25, .012, 'gun'), (-.05, .008, 'gun'), (-.25, .012, 'gun'))))
model('tigerfish', 6.5, **MS)(lambda: torpedo(6.5, .56, 'black', 'orange', ((.36, .02, 'white'), (.1, .008, 'gun'), (-.22, .02, 'orange'))))
model('cht-02d', 7.35, **MS)(lambda: torpedo(7.35, .56, 'navyd', 'gun', ((.3, .012, 'orange'), (0, .008, 'gun'), (-.25, .012, 'gun'))))
@model('mk11-depth-charge', 1.45, plat='depthcharge', **MS)
def mk11():
    cyl((-.45, 0, 0), (.6, 0, 0), .14, 'army', n=28); cyl((.6, 0, 0), (.69, 0, 0), .14, 'gun', .11, n=28); cyl((-.45, 0, 0), (-.72, 0, 0), .13, 'army', .1, n=24); cross(-.42, -.72, -.5, -.72, .09, .1, .02, 'army', a0=0); cyl((-.6, 0, 0), (-.72, 0, 0), .19, 'gun', n=28); [cyl((x, 0, 0), (x + .035, 0, 0), .147, 'yellow' if x > .3 else 'gun', n=28) for x in (.42, -.1, -.38)]; [tube([(x - .05, 0, .13), (x, 0, .2), (x + .05, 0, .13)], .014, 'steel') for x in (-.05, .25)]
# ---------- infantry weapons ----------
INF = dict(az=-58, el=14)
@model('javelin', 1.45, plat='javelin', **INF)
def javelin():
    with at(0, 0, .35, pitch=8):
        cyl((-.62, 0, 0), (.6, 0, 0), .078, 'army', n=26); cyl((.6, 0, 0), (.7, 0, 0), .115, 'gun', n=26); cyl((-.62, 0, 0), (-.72, 0, 0), .115, 'gun', n=26); [cyl((x, 0, 0), (x + .025, 0, 0), .084, 'gun', n=26) for x in (-.35, -.02, .34)]; box(.12, -.16, .02, .26, .2, .22, 'olive'); cyl((.25, -.16, .06), (.31, -.16, .06), .055, 'glass', n=18); box(.0, -.22, .04, .06, .08, .09, 'black'); box(.1, -.17, -.17, .05, .05, .16, 'gun'); tube([(-.4, 0, -.08), (-.1, .02, -.17), (.4, 0, -.08)], .012, 'black')
@model('rpg-7', 1.35, **INF)
def rpg7():
    with at(-.1, 0, .3, pitch=8):
        cyl((-.45, 0, 0), (.38, 0, 0), .022, 'gun', n=18); cyl((-.28, 0, 0), (.02, 0, 0), .036, 'wood', n=18); cyl((-.45, 0, 0), (-.56, 0, 0), .022, 'gun', .055, n=20); box(.1, 0, -.09, .035, .03, .14, 'wood'); box(-.08, 0, -.09, .03, .025, .13, 'gun'); box(.1, -.045, .06, .13, .04, .06, 'black'); cyl((.17, -.045, .07), (.21, -.045, .07), .025, 'glass', n=14); box(.3, 0, .05, .012, .012, .07, 'gun')
        cyl((.38, 0, 0), (.5, 0, 0), .02, 'olive', .042, n=20); cyl((.5, 0, 0), (.58, 0, 0), .043, 'olive', n=22); cyl((.58, 0, 0), (.74, 0, 0), .043, 'olive', .012, n=22); cyl((.74, 0, 0), (.78, 0, 0), .012, 'brass', .006, n=12); cyl((.57, 0, 0), (.585, 0, 0), .046, 'gun', n=22)
def tripod(h, r=.75, m='army'): [tube([(0, 0, h), (a, b, .02)], .024, m) for a, b in ((r, 0), (-r * .9, r * .55), (-r * .9, -r * .55))]; tube([(-r * .62, r * .38, h * .32), (-r * .62, -r * .38, h * .32)], .018, m); cyl((0, 0, h - .03), (0, 0, h + .1), .05, 'gun', n=16)
@model('mk19', 1.5, **INF)
def mk19():
    tripod(.36)
    with at(.05, 0, .54, pitch=7): box(-.16, 0, 0, .62, .15, .17, 'gun'); cyl((.15, 0, .01), (.56, 0, .01), .036, 'gun', n=18); cyl((.52, 0, .01), (.6, 0, .01), .05, 'black', n=18); box(-.12, 0, .1, .36, .13, .04, 'black'); [tube([(-.47, s * .05, .02), (-.56, s * .07, .02), (-.56, s * .07, -.1)], .013, 'black') for s in S2]; box(-.05, .24, -.08, .38, .24, .26, 'army'); [cyl((-.05 + i * .055, .1, .05), (-.05 + i * .055, .16, .02), .022, 'brass', n=12) for i in range(4)]
@model('m2-browning', 1.9, **INF)
def m2():
    tripod(.4, .8)
    with at(-.12, 0, .56, pitch=6): box(-.12, 0, 0, .66, .09, .15, 'gun'); cyl((.2, 0, .01), (.52, 0, .01), .036, 'gun', n=18); [cyl((.24 + i * .055, 0, .01), (.262 + i * .055, 0, .01), .04, 'black', n=18) for i in range(5)]; cyl((.5, 0, .01), (1.12, 0, .01), .018, 'gun', n=16); cyl((1.08, 0, .01), (1.16, 0, .01), .026, 'black', n=16); [tube([(-.45, s * .05, .02), (-.54, s * .055, .02), (-.54, s * .055, -.09)], .012, 'black') for s in S2]; box(.0, .19, -.03, .26, .14, .2, 'army'); [cyl((.0, .06 + i * .02, .02 - i * .006), (.1, .06 + i * .02, .02 - i * .006), .009, 'brass', n=8) for i in range(5)]; box(.14, 0, .09, .05, .03, .05, 'black')
@model('_barracks', 60, plat='barracks')
def barracks():
    box(0, 0, -.2, 66, 34, .4, 'conc'); prism([(-24, 0), (-24, 7), (24, 7), (24, 0)], -9, 9, 'cream'); rings('steel', [[(x, -9.6, 7), (x, 0, 10.4), (x, 9.6, 7)] for x in (-25, 25)]); [box(-22 + i * 4, -9.06, 3.6, .3, .1, 7, 'steel') for i in range(12)]; [box(x, -9.1, 2.6, 5, .1, 5.2, 'navyd') for x in (-14, 10)]; [box(-6 + i * 4, -9.1, 5.4, 2, .1, 1.2, 'glass') for i in range(3)]; box(0, -9.1, 1.2, 1.4, .1, 2.4, 'wood')
    [box(-19 + i * 2.3, -13.4, .55, 2, 1.0, 1.1, 'sand' if i % 2 else 'sandd') for i in range(6)]; [box(9 + i * 2.3, -13.4, .55, 2, 1.0, 1.1, 'sandd' if i % 2 else 'sand') for i in range(6)]
    with at(27, -6, 0, yaw=90): prism([(-2.35, .62), (-2.35, 1.5), (.55, 1.6), (.8, 1.2), (2.2, 1.0), (2.2, .6)], -.9, .9, 'sand'); [tyre(x, s * .92, .46, .46, .3, 'sand') for x in (1.5, -1.6) for s in S2]
    cyl((-28, 6, 0), (-28, 6, 12), .5, 'steel'); cyl((-28, 6, 12), (-28, 6, 16), 2.6, 'steel', 2.6, n=24); cyl((-28, 6, 16), (-28, 6, 17.4), 2.6, 'steel', .3, n=24)

# ================= 圖鑑補完：艦載飛彈發射架與近迫飛彈系統 =================
def twin_arm(base_h=1.8, arm_l=4.4, pitch=20, m='navy', box_mag=0, rails=2):
    """Trainable twin-arm (or single-arm) guided-missile launcher with a magazine below."""
    ring(1.7, .5); cyl((0, 0, .5), (0, 0, base_h), 1.0, m)
    if box_mag: [box(0, s * .8, base_h - .5, 2.6, 1.3, 1.1, m) for s in S2]  # Mk 26 flanking magazine
    with at(0, 0, base_h + .3, pitch=pitch):
        for k in range(rails):
            y = (k - (rails - 1) / 2) * 1.1
            box(-.3, y, .05, arm_l * .8, .42, .4, 'navyd'); at_missile(.3, y, .45, arm_l, .22)
        box(-arm_l * .34, 0, .05, .5, rails * 1.1 + .3, .5, m)  # arm root

def vls(cols, rows, cell=.85, h=6.2, m='navy', lid='navyd', openc=1):
    """Vertical launching system: an array of cells with deck hatches; one cell open."""
    for i in range(cols):
        for j in range(rows):
            x = (i - (cols - 1) / 2) * cell; y = (j - (rows - 1) / 2) * cell
            op = openc and i == 0 and j == 0
            box(x, y, h / 2, cell * .92, cell * .92, h, m)
            if op: box(x, y, h - .1, cell * .8, cell * .8, .3, 'black')
            else: box(x, y, h + .05, cell * .86, cell * .86, .12, lid); box(x, y, h + .12, cell * .8, .05, .03, 'gun')
    box(0, 0, h * .5, cols * cell + .2, rows * cell + .2, .3, 'gun'); box(0, 0, .15, cols * cell + .3, rows * cell + .3, .3, 'deck')
    if openc:
        with at(-(cols - 1) / 2 * cell, -(rows - 1) / 2 * cell, h + .2, pitch=90): missile_small(3.2, .22, 'white')

def ciws_ram(cells, m='navy', dome=1, cols=None):
    """RAM-type point-defence launcher on a trainable mount; optional Phalanx-style radome (SeaRAM)."""
    cols = cols or (6 if cells > 12 else 4); rows = -(-cells // cols)
    ring(1.0, .4); cyl((0, 0, .4), (0, 0, 1.3), .8, m)
    with at(0, 0, 1.5, pitch=12):
        box(-.1, 0, .55, 1.3, cols * .28 + .3, rows * .3 + .3, m)
        n = 0
        for j in range(rows):
            for i in range(cols):
                if n >= cells: break
                y = (i - (cols - 1) / 2) * .28; z = .55 + (j - (rows - 1) / 2) * .3
                cyl((.55, y, z), (.58, y, z), .11, 'black', n=10); cyl((.3, y, z), (.55, y, z), .12, 'navyd', n=10); n += 1
        if dome:
            cyl((-.2, 0, .55 + rows * .18), (-.2, 0, .95 + rows * .18), .5, 'navyd', n=20); sph(-.2, 0, 1.3 + rows * .18, .55, 'cream', n=22)

VIEW = dict(az=-50, el=20)
model('mk13', 6.5, **VIEW)(mk13)
model('mk11', 7, **VIEW)(lambda: twin_arm(base_h=1.9, arm_l=4.6, m='navy', rails=2))
model('mk26', 7, **VIEW)(lambda: twin_arm(base_h=1.5, arm_l=4.4, m='navy', box_mag=1, rails=2))
model('k-vls', 7.5, **VIEW)(lambda: vls(4, 2, cell=.9, h=6.5, m='navy'))
model('gjb-5860', 7.5, **VIEW)(lambda: vls(4, 2, cell=.85, h=6.2, m='ednavy', lid='gun'))
model('searam', 4.5, **VIEW)(lambda: ciws_ram(11, dome=1, cols=4))
model('hq-10', 4.5, **VIEW)(lambda: ciws_ram(18, dome=0, cols=6))
