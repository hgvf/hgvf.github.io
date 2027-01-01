"""Radars and sonars. Metres, antenna facing +X. Antenna outlines follow public photographs; faces are simplified."""
import math, kit
from kit import *
from gear import S2, dish, grid_ant, ring, spg60, stir, t993
from uav import nose_bay, cone, grid, baz, face_house, truck_wheels
from armor import truck, jacks
from land_air import tyre
MODELS = {}
def model(ids, size, side='side', az=-42, el=14, roll=0, plat=None):
    def wrap(fn): MODELS[ids.split()[0]] = dict(fn=fn, ids=ids.split(), size=size, side=side, az=az, el=el, roll=roll, plat=(plat or '').split()); return fn
    return wrap
kit.MAT.update({'sea1': ('6f7d84', .1, .7, 0), 'bed': ('8d7f63', .25, 1, 0), 'bldg': ('c9c4b4', .08, .85, 0), 'snow': ('d9dcdb', .06, .9, 0), 'rub': ('2f3335', .1, .85, 0), 'cer': ('cbb98f', .06, .6, 0)})
O8 = lambda k, x, w, h, c=.55: [(x, w * k * a, h * k * b) for a, b in ((-1, -c), (-c, -1), (c, -1), (1, -c), (1, c), (c, 1), (-c, 1), (-1, c))]

# ---------- aircraft nose radars ----------
NOSE = dict(az=-40, el=16)
def slot(r, x=0, m='metal', asp=1.0, dip=0):
    """Flat slotted plate."""
    cyl((x - .05, 0, 0), (x, 0, 0), r, m, n=36) if asp == 1 else rings(m, [[(x + q, r * math.copysign(abs(math.cos(t)) ** .55, math.cos(t)), r * asp * math.copysign(abs(math.sin(t)) ** .55, math.sin(t))) for t in (k * math.tau / 32 for k in range(32))] for q in (-.05, 0)])
    nz = 9
    for i in range(nz):
        z = r * asp * (-.84 + i * 1.68 / (nz - 1)); w = r * math.sqrt(max(.03, 1 - (z / (r * asp)) ** (2 if asp == 1 else 6))) * .94; k = max(1, int(w * 2 / (r * .24))); [box(x + .008, (j - (k - 1) / 2) * r * .24, z, .012, r * .15, r * .035, 'black') for j in range(k)]
    if dip: [tube([(x, y, z), (x + r * .16, y, z)], r * .02, 'copper') or box(x + r * .16, y, z, .01, r * .02, r * .3, 'copper') for y in (-r * .45, 0, r * .45) for z in (-r * .3, r * .3)]
def aesa(r, x=0, m='gaas', shape='round', back='gun', dot='cream', asp=.86):
    if shape == 'round': cyl((x - .1, 0, 0), (x, 0, 0), r * 1.07, back, n=36); cyl((x, 0, 0), (x + .03, 0, 0), r, m, n=36)
    else: rings(back, [O8(1.08, x - .1, r, r * asp, .5), O8(1.08, x, r, r * asp, .5)]); rings(m, [O8(1, x, r, r * asp, .5), O8(1, x + .03, r, r * asp, .5)])
    n = 11; s = r * 2 / n
    for i in range(n):
        for k in range(n):
            y, z = (i - (n - 1) / 2) * s, (k - (n - 1) / 2) * s * (asp if shape != 'round' else 1); q = math.hypot(y, z) / r if shape == 'round' else max(abs(y) / r, abs(z) / (r * asp), (abs(y) / r + abs(z) / (r * asp)) / 1.5)
            if q < .93: box(x + .035, y, z, .02, s * .55, s * .42, dot)
def nose(r, kind='slot', yaw=-18, pitch=8, bay='dgrey', c='cream', cl=None, bl=1.5, boxes=3, asp=1.0, dip=0, gx=.1, **k):
    """Avionics bay, gimbal and antenna with the radome slid off to the front."""
    R = r * 1.28; nose_bay(bl, R, bay, boxes)
    if kind != 'fixed': cyl((-.3, 0, 0), (-.06, 0, 0), r * .45, 'steel'); [box(-.1, s * r * .72, 0, .1, .05, r * 1.2, 'steel') for s in S2]
    with at(gx, 0, 0, yaw=yaw if kind != 'fixed' else 0, pitch=pitch):
        if kind == 'slot': slot(r, asp=asp, dip=dip)
        elif kind == 'dish': dish(r, 'metal', .3); tube([(-.05, 0, 0), (r * .85, 0, 0)], r * .05, 'copper'); cyl((r * .8, 0, 0), (r * .95, 0, 0), r * .14, 'gun')
        elif kind == 'cass': cyl((-.08, 0, 0), (0, 0, 0), r * .6, 'steel', r, n=36); [cyl((0, 0, 0), (.004 + .002 * i, 0, 0), r * (1 - i * .16), ('metal', 'dlight')[i % 2], n=36) for i in range(5)]; [tube([(0, r * .8 * math.cos(a), r * .8 * math.sin(a)), (r * .8, r * .12 * math.cos(a), r * .12 * math.sin(a))], r * .025, 'copper', 6) for a in (.5, 2.6, 4.7)]; cyl((r * .78, 0, 0), (r * .84, 0, 0), r * .3, 'cream', n=24)
        else: aesa(r, shape=k.get('shape', 'round'), m=k.get('m', 'gaas'), dot=k.get('dot', 'cream'), asp=k.get('ap', .86))
    cone(gx + r * 1.9 + .3, cl or r * 2.7, R * .97, c)
def n(i, r, kind='slot', **k): cl = k.get('cl') or r * 2.7; k['cl'] = cl; model(i, k.get('bl', 1.5) + r * 1.9 + .4 + cl, **NOSE)(lambda: nose(r, kind, **k))
n('apg-63', .47, c='cream', bay='jet'); n('apg-65', .35, c='jet', bay='engw' if 'engw' in kit.MAT else 'jet', bl=1.3); n('apg-66', .37, asp=.66, c='jetd', bl=1.2); n('apg-68', .37, asp=.66, c='jet', bl=1.5, boxes=4); n('apg-77', .5, 'fixed', c='jetd', m='gaas', shape='hex', pitch=14); n('apg-79', .36, 'fixed', c='jet', m='faced', pitch=18, shape='round'); n('apg-81', .36, 'fixed', c='ddark', m='gaas', shape='hex', pitch=14, bl=1.2); n('apg-83', .35, 'fixed', c='jetd', m='faced', asp=.7, shape='hex', ap=.68, pitch=10, bl=1.3); n('apg-85', .38, 'fixed', c='ddark', m='copper', dot='gun', shape='hex', pitch=14, bl=1.4)
n('awg-9', .46, dip=1, c='cream', bay='jetd', bl=1.9, boxes=4); n('apq-120', .33, 'dish', c='black', bay='green', bl=1.6); n('zhuk', .34, c='white', bay='dblue', bl=1.4); n('n011m', .48, 'fixed', c='white', bay='dblue', m='face', dot='gun', pitch=0); n('ps-05', .3, c='dgrey', bay='engg' if 'engg' in kit.MAT else 'green', bl=1.2); n('blue-vixen', .32, c='rn', bay='navyd', bl=1.2); n('foxhunter', .4, 'cass', c='rn', bay='navyd', bl=1.8, boxes=4); n('el-m-2032', .3, c='cream', bay='dsand', bl=1.2, boxes=4); n('el-m-2052', .33, 'fixed', c='dlight', bay='dsand', m='faced', pitch=10, bl=1.3); n('j-apg-1', .34, 'fixed', c='jetd', bay='engg' if 'engg' in kit.MAT else 'green', m='gaas', pitch=8, bl=1.2); n('klj-7', .31, c='dgrey', bay='dblue', asp=.86, bl=1.3); n('uttam', .32, 'fixed', c='cream', bay='dblue', m='faced', dot='copper', pitch=12, bl=1.3)
n('cyrano', .3, 'cass', c='black', bay='jet', bl=1.3); n('rdy', .33, c='black', bay='dgrey', bl=1.4, boxes=4); n('rdm', .33, 'cass', c='black', bay='jetd', bl=1.5); n('kopyo', .27, c='green', bay='dblue', bl=1.1)
@model('n036', 5.6, **NOSE)
def n036():
    """Tilted main array, cheek arrays and the L-band strip from the wing edge."""
    nose_bay(1.8, .66, 'dblue', 4)
    with at(.1, 0, 0, pitch=12): aesa(.45, shape='hex', asp=.9, dot='dlight')
    for s in S2:
        with at(-.75, s * .72, .05, yaw=s * 74): aesa(.24, shape='hex', asp=.6, m='faced')
    with at(-1.3, -1.35, -.1, yaw=-24): box(0, 0, 0, .22, 1.7, .16, 'dgrey'); [box(.12, -.7 + i * .2, 0, .03, .14, .1, 'gaas') for i in range(8)]
    cone(1.5, 1.6, .6, 'white')
@model('apg-78', 2.4, az=-40, el=14)
def apg78():
    """Mast-mounted dome with the shell lifted off."""
    cyl((0, 0, -.9), (0, 0, -.1), .09, 'steel', n=18); [box(.38 * math.cos(a), .38 * math.sin(a), -.72, .6, .16, .06, 'gun') for a in (0, math.pi)]; cyl((0, 0, -.76), (0, 0, -.68), .22, 'gun', n=24); cyl((0, 0, -.1), (0, 0, .02), .5, 'army', n=36)
    with at(.08, 0, .28, yaw=-12): body([(-.12, .3, .1), (-.02, .42, .14), (.02, .43, .15)], 'metal', 28); box(.05, 0, 0, .02, .74, .22, 'gaas'); [box(.065, 0, -.08 + i * .04, .01, .7, .012, 'black') for i in range(5)]; box(-.24, 0, 0, .22, .4, .26, 'army')
    cyl((0, 0, .75), (0, 0, .98), .53, 'green', n=36); cyl((0, 0, .98), (0, 0, 1.08), .53, 'green', .4, n=36); [box(math.cos(a) * .53, math.sin(a) * .53, .87, .05, .05, .16, 'army') for a in (.6, 2.2, 3.7, 5.3)]; box(-.9, .5, -.6, .5, .35, .4, 'army')
@model('apq-181', 5.2, az=-32, el=22)
def apq181():
    """Two flat antennas behind panels under the leading edge."""
    for s in S2:
        with at(0, s * 1.15, 0, yaw=s * 24, pitch=-8): box(-.15, 0, 0, .3, 1.5, .5, 'gun'); box(.02, 0, 0, .06, 1.42, .44, 'faced'); [box(.055, 0, -.18 + i * .06, .02, 1.36, .02, 'cream') for i in range(7)]; box(-.55, 0, 0, .6, .9, .4, 'jetd')
        rings('stealth', [[(.9, s * .02, .52), (-.1, s * 2.2, .52), (-1.9, s * 2.2, .62), (-1.9, s * .02, .75)], [(.86, s * .02, .46), (-.14, s * 2.2, .46), (-1.9, s * 2.2, .5), (-1.9, s * .02, .6)]])
    [box(-1.35, y, -.05, .5, .42, .36, m) for y, m in ((-1.1, 'dgrey'), (-.5, 'jet'), (.5, 'jet'), (1.1, 'dgrey'))]
@model('apy-9', 8, az=-42, el=14)
def apy9():
    """Rotodome with the front of the shell cut away."""
    cyl((0, 0, -1.7), (0, 0, -.35), .32, 'jet', .5, n=26); [tube([(x, y, -1.7), (x * .4, y * .4, -.4)], .08, 'jet') for x in (-.9, .9) for y in (-.7, .7)]; box(0, 0, -1.75, 5.0, 1.8, .14, 'jetd')
    R = [[(3.65 * k * math.cos(t), 3.65 * k * math.sin(t), z) for t in (math.radians(40 + a * 280 / 30) for a in range(31))] + [(0, 0, z)] for z, k in ((-.38, .75), (-.12, .98), (.05, 1.0), (.2, .96), (.42, .7))]; rings('jet', R)
    [box(.6, -2.4 + i * .28, 0, .7, .05, .5, 'gaas') for i in range(18)]; box(.2, 0, 0, .2, 5.0, .55, 'gun')
@model('apy-10', 3.6, **NOSE)
def apy10():
    nose_bay(1.4, .72, 'jet', 4); cyl((0, 0, -.62), (0, 0, -.5), .3, 'steel')
    with at(.15, 0, -.05, yaw=-22, pitch=-6): rings('metal', [[(.18 * (y * y) + .1 * z * z - .1, y * .62, z * .38) for y, z in ((-1, -.6), (-.6, -1), (.6, -1), (1, -.6), (1, .6), (.6, 1), (-.6, 1), (-1, .6))], [(.18 * (y * y) + .1 * z * z - .04, y * .62, z * .38) for y, z in ((-1, -.6), (-.6, -1), (.6, -1), (1, -.6), (1, .6), (.6, 1), (-.6, 1), (-1, .6))]]); tube([(0, 0, -.36), (.45, 0, -.3), (.5, 0, 0)], .025, 'copper'); box(.5, 0, 0, .1, .22, .14, 'gun')
    cone(1.15, 1.1, .7, 'cream')
@model('aps-154', 8.4, az=-46, el=8)
def aps154():
    """Long canoe pod carried under the belly on a lowering rack."""
    box(0, 0, 1.0, 5.0, .5, .1, 'jetd'); [tube([(x, 0, 1.0), (x + .35, 0, .45)], .09, 'steel') for x in (-1.9, -.4, 1.2)]; body([(4.0, .06, .1, 0), (3.7, .25, .3, 0, 3), (3.1, .33, .44, 0, 4), (-3.1, .33, .44, 0, 4), (-3.7, .25, .3, 0, 3), (-4.0, .06, .1, 0)], 'jet', 26); [box(0, s * .335, 0, 5.6, .02, .6, 'dgrey') for s in S2]; [box(-2.6 + i * .75, s * .35, 0, .03, .02, .6, 'jetd') for i in range(8) for s in S2]; box(0, 0, .5, 4.4, .3, .12, 'gun')
@model('searchwater', 4.2, az=-44, el=12)
def searchwater():
    """Inflated 'bag' dome on its swinging arm, cut open to show the dish."""
    tube([(-1.5, 0, 1.6), (-.9, 0, 1.6), (-.1, 0, .9)], .13, 'rn', 14); cyl((-1.5, -.3, 1.6), (-1.5, .3, 1.6), .2, 'navyd'); cyl((-.0, 0, .55), (.0, 0, .95), .55, 'rn', .35, n=28)
    n_ = 26; R = []
    for i in range(11): a = math.pi * i / 10; z = -.35 + .92 * math.cos(a); r = max(.01, .92 * math.sin(a)); R.append([(r * math.cos(t), r * math.sin(t), z) for t in (math.radians(35 + k * 255 / 20) for k in range(21))] + [(0, 0, z)])
    rings('rub', R)
    with at(.12, .0, -.35, yaw=-6): dish(.62, 'metal', .3); tube([(0, 0, -.5), (.5, 0, 0)], .03, 'copper'); box(.5, 0, 0, .12, .16, .16, 'gun')
    cyl((0, 0, -.1), (0, 0, .6), .12, 'steel')
@model('el-m-2075', 11, az=-40, el=14)
def elm2075():
    """Nose bulb and long cheek array of the Phalcon aircraft."""
    body([(5.3, .3, .3, -.2), (4.9, 1.0, 1.0, -.2), (3.9, 1.45, 1.4, -.2), (2.9, 1.5, 1.5, -.1), (2.2, 1.8, 1.8, .1), (-5.2, 1.88, 1.9, .1)], 'jet', 34); box(-1.6, -1.95, .0, 6.6, .3, 1.7, 'cream'); [box(-4.7 + i * .5, -2.12, 0, .04, .02, 1.6, 'dgrey') for i in range(13)]; [box(-1.6, -2.12, -.7 + i * .35, 6.4, .02, .03, 'dgrey') for i in range(5)]; rings('glass', [[(3.05 - q * .75, y, .95 + q * .6) for y in (-.9, .9)] + [(3.1 - q * .75, y, .95 + q * .6) for y in (.9, -.9)] for q in (0, 1)]); [box(-4.6 + i * .7, -1.83, 1.05, .22, .04, .3, 'glass') for i in range(8)]; body([(-1.2, .3, .15, 2.05), (0, .5, .3, 2.1), (1.2, .3, .12, 2.05)], 'jetd', 16)
@model('ps-890', 10, az=-44, el=14)
def ps890():
    """The 'balance beam' over a slice of fuselage."""
    body([(-4.2, .85, .85, -2.2), (4.2, .98, .98, -2.2)], 'jet', 30); rings('dlight', [[(-4.6, y, z) for y, z in ((-.38, -.38), (.38, -.38), (.38, .38), (-.38, .38))]] + [[(x, y, z) for y, z in ((-.42, -.5), (.42, -.5), (.42, .5), (-.42, .5))] for x in (-4.2, 4.2)] + [[(4.8, y, z) for y, z in ((-.2, -.25), (.2, -.25), (.2, .25), (-.2, .25))]]); [box(-3.9 + i * .39, s * .43, 0, .3, .02, .8, 'faced') for i in range(21) for s in S2]; [tube([(x, y, -1.35), (x, 0, -.45)], .1, 'jetd') for x in (-2.8, 0, 2.8) for y in (-.4, .4)]; body([(5.2, .1, .14, .05), (4.75, .2, .24, 0)], 'jetd', 14); [box(-3.2 + i * 1.0, -.9, -1.85, .3, .04, .32, 'glass') for i in range(7)]

# ---------- rotating shipboard antennas ----------
def ped(h=1.2, r=.55, m='navyd'): cyl((0, 0, -.8), (0, 0, h), r, m, r * .8, n=24); cyl((0, 0, h), (0, 0, h + .2), r * 1.15, 'gun', n=24)
def flat(w, h, m='navy', face='face', rows=10, z=None, tilt=8, th=.35, back=1, iff=0, base=1.2, r=.55, cols=0, yaw=0, cut=0):
    ped(base, r)
    with at(0, 0, (z or base + .35 + h / 2), pitch=tilt, yaw=yaw):
        if cut: rings(m, [O8(1, -th / 2, w / 2, h / 2, cut), O8(1, th / 2, w / 2, h / 2, cut)]); rings(face, [O8(.94, th / 2, w / 2, h / 2, cut), O8(.94, th / 2 + .04, w / 2, h / 2, cut)])
        else: box(0, 0, 0, th, w, h, m); box(th / 2, 0, 0, .05, w * .95, h * .94, face)
        [box(th / 2 + .04, 0, -h * .45 + (i + .5) * h * .9 / rows, .03, w * .92, h * .9 / rows * .28, 'faced') for i in range(rows)]; [box(th / 2 + .05, -w * .46 + i * w * .92 / cols, 0, .03, w * .012, h * .9, 'gun') for i in range(cols + 1 if cols else 0)]
        if back: box(-th * .5 - .3, 0, -h * .12, .6, w * .42, h * .5, 'navyd'); [box(-th / 2 - .06, s * w * .3, 0, .12, .1, h * .9, 'gun') for s in S2]
        if iff: box(.1, 0, h / 2 + .22, .28, w * .8, .26, 'cream')
def mesh(w, h, nx=11, nz=6, m='navyd', cx=.5, cz=.2, feed=1.6, base=1.1, r=.5, cut=.0, iff=0, z=None, fm='gun', tilt=0, horn=.35, rr=.06):
    """Open parabolic reflector: horizontal wires on curved ribs, with a feed horn on a boom."""
    ped(base, r); z = z or base + .3 + h / 2
    with at(0, 0, z, pitch=tilt):
        P = lambda a, b: (-(1 - a * a) * cx + b * b * cz, a * w / 2, b * h / 2 * (1 - cut * abs(a) ** 3)); A_ = [-1 + 2 * i / nx for i in range(nx + 1)]; B = [-1 + 2 * i / nz for i in range(nz + 1)]
        for b in B: tube([P(a, b) for a in A_], rr * (1.5 if abs(b) == 1 else 1), m, 6)
        for a in A_[::2] + ([A_[-1]] if nx % 2 else []): tube([P(a, b) for b in B], rr * 1.4, m, 6)
        [tube([P(a, b), (-cx - .5, a * w * .12, -h * .25)], rr * 1.3, m, 6) for a in (-.6, .6) for b in (-.6, .6)]; box(-cx - .45, 0, -h * .2, .5, w * .16, h * .4, 'gun')
        tube([(-cx - .2, 0, -h * .5), (feed * .7, 0, -h * .5), (feed, 0, -h * .16)], rr * 1.8, m, 8); box(feed, 0, 0, .3, horn * w * .5, h * .3, fm)
        if iff: box(-cx * .4, 0, h / 2 + .3, .25, w * .55, .22, 'cream')
def bar(w, h=.25, m='gun', base=.8, r=.35, d=.4, box_=0, cm='navyd'): cyl((0, 0, -.5), (0, 0, base), r, cm, r * .8, n=22); box(-.05, 0, base + .12, d * 1.6, d * 1.3, .28, cm); rings(m, [[(x, y, z) for y, z in ((-w / 2, base + .3), (w / 2, base + .3), (w / 2, base + .3 + h), (-w / 2, base + .3 + h))] for x in (-d / 2, d / 2)]); box(d / 2, 0, base + .3 + h / 2, .03, w * .96, h * .5, 'cream'); box_ and box(-.1, 0, base - .15, d * 2, d * 2.4, .5, cm)
def cheese(w, h, m='navyd', d=.8, base=.9, dbl=0):
    """Half-moon 'cheese' antenna: two plates with a curved back."""
    ped(base, .42)
    for q in range(1 + dbl):
        z = base + .25 + q * (h + .1); P = [(-d * math.cos(t), w / 2 * math.sin(t)) for t in (math.radians(-90 + i * 18) for i in range(11))]; [plan(P + [(.1, w / 2), (.1, -w / 2)], z + k * h, z + k * h + .05, m) for k in (0, 1)]; rings(m, [[(x * 1.0, y, z) for x, y in P] + [(x * .94, y * .94, z) for x, y in P[::-1]], [(x * 1.0, y, z + h) for x, y in P] + [(x * .94, y * .94, z + h) for x, y in P[::-1]]]); tube([(-d * .1, 0, z), (-d * .1, 0, z + h)], .06, 'copper')
def matt(w, h, nx, nz, m='navyd', el=.5, base=1.1, two=0, r=.05):
    """'Mattress' or yagi frame: a flat grid with rods standing out in front."""
    ped(base, .5); z0 = base + .4
    for i in range(nx + 1): y = -w / 2 + i * w / nx; cyl((0, y, z0), (0, y, z0 + h), r, m, n=6)
    for k in range(nz + 1): z = z0 + k * h / nz; cyl((0, -w / 2, z), (0, w / 2, z), r * 1.3, m, n=6)
    for i in range(nx):
        for k in range(nz): y, z = -w / 2 + (i + .5) * w / nx, z0 + (k + .5) * h / nz; cyl((0, y, z), (el, y, z), r * .9, 'gun', n=6); [box(el * u, y, z, .05, .05, h / nz * .7, 'cream') for u in ((1,) if not two else (.5, .75, 1))]
    box(-.35, 0, z0 + h * .4, .5, w * .16, h * .7, m)
def r_(i, size, fn, az=-42, el=14): model(i, size, az=az, el=el)(fn)
r_('sps-49', 9, lambda: mesh(7.3, 4.3, 12, 8, cx=1.1, feed=2.6, base=1.3, r=.7, iff=0, rr=.08, cut=.25)); r_('sps-48', 8, lambda: (flat(5.2, 5.2, 'navyd', 'dlight', 18, tilt=16, th=.3, base=1.2, r=.8, cols=0), box(-.9, 0, 5.2, .5, 3.2, .5, 'gun'))); r_('sps-10', 4.6, lambda: mesh(3.2, 1.5, 9, 7, cx=.6, feed=1.2, base=.8, r=.3, rr=.035, horn=.2, cut=.4)); r_('sps-40', 7.5, lambda: mesh(5.5, 3.0, 9, 6, cx=.9, feed=2.2, base=1.1, r=.5, rr=.08, cut=.5, iff=1))
r_('sps-52', 7, lambda: (flat(4.2, 4.3, 'navy', 'dgrey', 22, tilt=20, th=.2, base=1.1, r=.6, cols=1), cyl((.35, -2.1, 1.3), (.35, 2.1, 1.3), .14, 'gun'))); r_('sps-39', 7, lambda: (mesh(4.0, 4.4, 8, 16, cx=.5, cz=0, feed=1.7, base=1.1, r=.6, horn=.1, rr=.05), cyl((1.7, 0, 1.4), (1.7, 0, 5.6), .16, 'gun'))); r_('sps-55', 3, lambda: bar(2.0, .22, 'jet', base=.7, box_=1)); r_('sps-67', 4, lambda: bar(3.1, .32, 'cream', base=.8, d=.45)); r_('sps-29', 8, lambda: matt(5.3, 3.6, 7, 4, el=1.0, base=1.2, r=.07)); r_('smart-s', 6.5, lambda: (flat(4.0, 3.2, 'dlight', 'face', 16, tilt=24, th=.45, base=1.1, r=.7, iff=1, cut=.72)))
@model('artisan', 6, az=-42, el=14)
def artisan():
    ped(1.0, .7, 'rn')
    with at(0, 0, 2.8, pitch=20): box(0, 0, 0, .55, 3.7, 2.2, 'rn'); box(.3, 0, 0, .08, 3.5, 2.0, 'faced'); [box(.35, 0, -.9 + i * .15, .02, 3.4, .03, 'cream') for i in range(13)]
    box(-.8, 0, 2.3, 1.1, 1.7, 1.2, 'navyd'); [box(-.5, s * 1.4, 2.6, .8, .2, 1.4, 'rn') for s in S2]; box(-.1, 0, 4.25, .35, 2.8, .25, 'cream')
r_('s1850m', 10.5, lambda: (flat(8.2, 4.0, 'ddark', 'gun', 12, tilt=6, th=.5, base=1.4, r=1.0, cols=0), [box(-.8, s * 2.6, 3.6, 1.0, .16, .4, 'navyd') for s in S2], box(-1.6, 0, 3.2, 1.2, 2.4, 1.8, 'navy'))); r_('type-1022', 9, lambda: (mesh(7.6, 2.6, 13, 7, m='rn', cx=1.4, feed=2.7, base=1.2, r=.7, cut=.45, rr=.07), box(-.6, 0, 3.6, .4, 3.4, .3, 'cream')))
@model('type-984', 9, az=-38, el=12)
def type984():
    """The 'dustbin': a huge drum with a lens antenna in its mouth."""
    cyl((0, 0, -1.4), (0, 0, .6), 1.6, 'rn', 1.9, n=30); cyl((0, 0, .6), (0, 0, 1.0), 2.2, 'navyd', n=30); [box(-.2, s * 2.35, 2.6, 2.2, .4, 3.4, 'rn') for s in S2]
    with at(0, 0, 3.8, pitch=6): cyl((-2.4, 0, 0), (1.6, 0, 0), 2.1, 'rn', 2.25, n=36); cyl((-3.0, 0, 0), (-2.4, 0, 0), 1.3, 'rn', 2.1, n=36); [cyl((x, 0, 0), (x + .12, 0, 0), 2.3, 'navyd', n=36) for x in (-1.6, .2, 1.5)]; cyl((1.6, 0, 0), (1.66, 0, 0), 2.1, 'faced', n=36); [box(1.68, 0, -1.8 + i * .36, .04, 2 * math.sqrt(max(.05, 2.05 ** 2 - (-1.8 + i * .36) ** 2)), .05, 'cream') for i in range(11)]
@model('type-277', 4, az=-42, el=12)
def type277():
    ped(1.1, .4, 'rn'); [box(0, s * .55, 1.7, .3, .1, 1.0, 'rn') for s in S2]
    with at(.05, 0, 2.2, pitch=6): dish(.95, 'navyd', .35); tube([(0, 0, -.9), (.75, 0, 0)], .04, 'gun')
    box(-.6, 0, 1.9, .5, .5, .5, 'gun')
@model('type-271', 3.4, az=-42, el=12)
def type271():
    """'Lantern' of clear panels round two stacked cheese aerials."""
    cyl((0, 0, -.8), (0, 0, .3), .95, 'rn', 1.0, n=8); [cyl((.95 * math.cos(math.radians(22.5 + k * 45)), .95 * math.sin(math.radians(22.5 + k * 45)), .3), (.95 * math.cos(math.radians(22.5 + k * 45)), .95 * math.sin(math.radians(22.5 + k * 45)), 1.9), .05, 'wood', n=6) for k in range(8)]; cyl((0, 0, 1.9), (0, 0, 2.0), 1.05, 'rn', n=8); cyl((0, 0, 2.0), (0, 0, 2.3), 1.05, 'rn', .2, n=8); cyl((0, 0, .3), (0, 0, .5), .2, 'gun')
    for z in (.62, 1.18): P = [(-.42 * math.cos(t), .68 * math.sin(t)) for t in (math.radians(-90 + i * 18) for i in range(11))] + [(.12, .68), (.12, -.68)]; [plan(P, z + k, z + k + .03, 'copper') for k in (0, .38)]; plan([(x * 1.0, y) for x, y in P[:11]] + [(x * .9, y * .95) for x, y in P[:11]][::-1], z, z + .38, 'metal')
r_('ops-24', 6.5, lambda: (flat(4.0, 3.0, 'jsdf' if 'jsdf' in kit.MAT else 'navy', 'faced', 12, tilt=18, th=.6, base=1.2, r=.8, cols=8), box(-.2, 0, 4.9, .3, 2.6, .24, 'cream'))); r_('ops-14', 8, lambda: mesh(6.4, 2.6, 11, 7, cx=1.0, feed=2.3, base=1.1, r=.5, rr=.07, cut=.3)); r_('ops-28', 4, lambda: mesh(2.6, .95, 8, 6, cx=.5, feed=1.0, base=.9, r=.35, rr=.035, cut=.35, fm='gun')); r_('ops-11', 6.5, lambda: matt(4.6, 3.0, 4, 2, el=1.6, two=1, base=1.0, r=.06)); r_('ops-12', 6.5, lambda: (flat(3.8, 3.8, 'navy', 'dgrey', 20, tilt=16, th=.25, base=1.1, r=.6, cut=.75), box(-.5, 0, 4.7, .3, 2.4, .2, 'cream')))
r_('ops-18', 4.4, lambda: mesh(3.0, 1.1, 9, 6, cx=.5, feed=1.1, base=.8, r=.3, rr=.035, cut=.2, horn=.22)); r_('ops-20', 3.2, lambda: bar(2.3, .2, 'cream', base=.7, d=.3, box_=1)); r_('ops-9', 3, lambda: cheese(2.0, .22, d=.55, base=.7)); r_('drbv-15', 6, lambda: (mesh(4.4, 1.9, 10, 7, m='navy', cx=.8, feed=1.7, base=1.1, r=.5, rr=.05, cut=.4), box(-.3, 0, 3.6, .25, 2.2, .2, 'cream'))); r_('lw08', 10, lambda: mesh(8.2, 3.4, 14, 8, m='pale' if 'pale' in kit.MAT else 'navy', cx=1.5, feed=2.9, base=1.3, r=.7, rr=.075, cut=.5)); r_('da08', 8, lambda: (mesh(6.0, 2.6, 11, 7, m='pale' if 'pale' in kit.MAT else 'navy', cx=1.1, feed=2.2, base=1.1, r=.55, rr=.065, cut=.45), box(-.2, 0, 4.4, .3, 4.0, .25, 'cream'))); r_('zw06', 4.2, lambda: mesh(3.0, .8, 9, 5, m='jet', cx=.55, feed=1.1, base=.8, r=.35, rr=.04, cut=.1, horn=.2))
@model('fregat-radar', 7, az=-34, el=14)
def fregat():
    """'Top Plate': two flat grids set back to back at an angle."""
    ped(1.2, .7, 'sov' if 'sov' in kit.MAT else 'navyd')
    for q, w, h in ((0, 3.6, 3.0), (180, 3.4, 2.8)):
        with at(0, 0, 3.2, yaw=q):
            with at(.75, 0, 0, pitch=18): [cyl((0, -w / 2, -h / 2 + i * h / 14), (0, w / 2, -h / 2 + i * h / 14), .045, 'navyd', n=6) for i in range(15)]; [box(-.06, -w / 2 + i * w / 8, 0, .06, .05, h, 'gun') for i in range(9)]
    box(0, 0, 2.4, .9, 1.4, 1.6, 'navyd'); box(0, 0, 4.9, .3, 2.0, .2, 'cream')
@model('voskhod-radar', 10, az=-40, el=14)
def voskhod():
    """'Top Sail': tall lattice sail tilted back, with a line feed."""
    ped(1.4, 1.0, 'sov' if 'sov' in kit.MAT else 'navyd')
    with at(0, 0, 4.7, pitch=20, roll=20):
        P = lambda a, b: (-(1 - a * a) * 1.2, a * 3.2, b * 3.9 * (1 - .25 * a * a)); [tube([P(a / 6, b / 9) for a in range(-6, 7)], .06, 'navyd', 6) for b in range(-9, 10)]; [tube([P(a / 6, b / 4) for b in range(-4, 5)], .09, 'navyd', 6) for a in range(-6, 7, 2)]; cyl((1.8, 0, -3.4), (1.8, 0, 3.4), .22, 'gun', n=16); [tube([(1.8, 0, z), (-1.0, s * 1.6, z * 1.05)], .08, 'navyd', 6) for z in (-3.2, 0, 3.2) for s in S2]
    box(-1.6, 0, 2.6, 1.6, 1.8, 1.6, 'navyd')
@model('angara-radar', 9, az=-36, el=14)
def angara():
    """'Head Net C': two lattice reflectors back to back, one canted."""
    ped(1.4, .7, 'sov' if 'sov' in kit.MAT else 'navyd')
    for q, t in ((0, 0), (180, 22)):
        with at(0, 0, 3.3, yaw=q):
            with at(.9, 0, 0, roll=t, pitch=6): P = lambda a, b: (-(1 - a * a) * -.0 + a * a * .9, a * 3.2, b * 1.3 * (1 - .4 * abs(a) ** 3)); [tube([P(a / 6, b / 3) for a in range(-6, 7)], .055, 'navyd', 6) for b in range(-3, 4)]; [tube([P(a / 6, b / 2) for b in range(-2, 3)], .07, 'navyd', 6) for a in range(-6, 7)]; tube([(.2, 0, -1.3), (1.9, 0, -.9), (2.1, 0, -.1)], .09, 'gun'); box(2.1, 0, 0, .3, .9, .35, 'gun')
    box(0, 0, 2.4, 1.0, 1.4, 1.6, 'navyd')
r_('type-996', 5.5, lambda: (flat(3.6, 1.5, 'rn', 'faced', 9, tilt=12, th=.8, base=1.2, r=.6, cut=.8), box(-.2, 0, 3.4, .3, 2.6, .22, 'cream')))
@model('type-993', 6, az=-42, el=14)
def type993():
    """'Cheese' antenna with a long slotted waveguide."""
    ped(1.0, .5, 'rn'); body([(-.7, 2.3, .28, 1.65, 3), (-.2, 2.55, .36, 1.65, 3), (.35, 2.6, .4, 1.65, 3), (.4, 2.6, .4, 1.65, 3)], 'rn', 22); box(.42, 0, 1.65, .05, 5.0, .3, 'gun'); [box(.46, -2.35 + i * .33, 1.65, .02, .04, .3, 'cream') for i in range(15)]; [tube([(-.1, s * 1.7, 1.35), (-.3, s * .4, .9)], .07, 'navyd') for s in S2]
@model('type-364', 3.4, az=-42, el=12)
def type364():
    """Small fast-spinning antenna; the radome is lifted clear."""
    chn = 'chn' if 'chn' in kit.MAT else 'navy'; cyl((0, 0, -.6), (0, 0, .3), .75, chn, .85, n=28); cyl((0, 0, .3), (0, 0, .42), .95, 'navyd', n=28); cyl((0, 0, .4), (0, 0, .7), .2, 'steel'); mesh(1.5, .55, 7, 5, cx=.3, feed=.55, base=.6, r=.12, rr=.025, z=1.1); sph(0, 0, 1.75, .98, 'cream', .95, half=True, n=30); cyl((0, 0, 1.62), (0, 0, 1.75), 1.0, 'cream', n=30)
r_('ran-10s', 6, lambda: (mesh(4.0, 1.5, 11, 6, m='navy', cx=.8, feed=1.6, base=1.0, r=.5, rr=.05, cut=.15), box(-.3, 0, 3.1, .3, 3.2, .26, 'cream'))); r_('type-381', 6.6, lambda: (flat(4.0, 4.2, 'chn' if 'chn' in kit.MAT else 'navy', 'dgrey', 20, tilt=22, th=.25, base=1.1, r=.6, cut=.7), box(-.7, 0, 2.6, .8, 1.6, 1.4, 'navyd'))); r_('type-354', 6.4, lambda: (mesh(4.6, 1.8, 10, 6, m='navy', cx=.9, feed=1.8, base=1.0, r=.45, rr=.05, cut=.5), mesh(4.6, 1.8, 10, 6, m='navyd', cx=.9, feed=1.8, base=1.0, r=.45, rr=.05, cut=.5, z=4.15)))
r_('sg-radar', 2.4, lambda: (mesh(1.25, .42, 7, 6, cx=.28, feed=.5, base=.7, r=.2, rr=.022, cut=.0, horn=.25), box(0, 0, -.35, .9, .9, .5, 'navyd')))
@model('zps-radar', 5.2, az=-46, el=8)
def zps():
    """Submarine mast raised through its fairing."""
    prism([(1.4, -1.9), (1.3, -.6), (-1.6, -.6), (-1.8, -1.9)], -.45, .45, 'sub'); cyl((0, 0, -.6), (0, 0, 1.3), .2, 'subd', n=22); cyl((0, 0, 1.3), (0, 0, 2.0), .13, 'steel', n=18); body([(-.16, .55, .13, 2.15, 3), (.12, .58, .15, 2.15, 3), (.2, .5, .1, 2.15, 3)], 'cream', 18); cyl((0, 0, 2.28), (0, 0, 2.4), .08, 'gun'); [cyl((x, 0, -.6), (x, 0, z), r, m, n=16) for x, z, r, m in ((-.7, .7, .11, 'subd'), (.7, .4, .13, 'subd'))]; sph(-.7, 0, .75, .15, 'gun'); box(.7, 0, .55, .22, .2, .3, 'glass')
@model('cobra-judy', 13, az=-38, el=12)
def cobrajudy():
    """Turning house on a ship's stern with one big octagonal face."""
    box(0, 0, -.6, 11, 11, .5, 'deck'); cyl((0, 0, -.4), (0, 0, .8), 4.4, 'white', n=40); cyl((0, 0, .8), (0, 0, 1.2), 4.7, 'gun', n=40); rings('white', [[(-3.6, -4.2, 1.2), (3.6, -4.2, 1.2), (3.6, 4.2, 1.2), (-3.6, 4.2, 1.2)], [(-3.4, -4.2, 5.0), (2.6, -4.2, 5.0), (2.6, 4.2, 5.0), (-3.4, 4.2, 5.0)], [(-2.2, -3.0, 10.4), (.4, -3.0, 10.4), (.4, 3.0, 10.4), (-2.2, 3.0, 10.4)]])
    with at(2.3, 0, 5.8, pitch=19): rings('jet', [O8(1.06, -.3, 3.7, 3.7, .42), O8(1.06, .1, 3.7, 3.7, .42)]); rings('faced', [O8(1, .1, 3.7, 3.7, .42), O8(1, .18, 3.7, 3.7, .42)]); [box(.22, 0, -3.2 + i * .53, .04, 6.6 - max(0, abs(-3.2 + i * .53) - 1.5) * 2.0, .06, 'cream') for i in range(13)]
@model('sbx', 120, az=-46, el=14)
def sbx():
    """Self-propelled twin-hull platform with the great white dome."""
    for s in S2: body([(58, 3, 4, -26, 3), (54, 7, 5.5, -26, 4), (-54, 7, 5.5, -26, 4), (-58, 3, 4, -26, 3)], 'red', 20); [cyl((x, s * 26, -22), (x, s * 26, 0), 6.0, 'cream', n=22) for x in (-36, 0, 36)]
    [tube([(x, -26, -18), (x, 26, -18)], 1.6, 'cream') for x in (-36, 36)]; box(0, 0, 4, 104, 66, 9, 'cream'); box(0, 0, 8.7, 98, 60, .8, 'deck'); sph(-4, 0, 22, 18.5, 'white', 18.5, n=40); cyl((-4, 0, 9), (-4, 0, 14), 16.5, 'jet', n=40); blk(34, 50, 34, 9, 21, 'white'); blk(37, 47, 24, 21, 28, 'white'); box(50.1, 0, 19, .3, 30, 2, 'glass'); [cyl((42, y, 28), (42, y, 42), .5, 'jet') for y in (-8, 8)]; sph(42, 0, 31, 3, 'cream'); [box(-44, y, 13, 10, 12, 8, 'jet') for y in (-20, 20)]; cyl((46, 26, 9), (46, 26, 10), 9, 'flight', n=26); [tube([(-48, s * 28, 9), (-48, s * 28, 26), (-34, s * 34, 34)], .8, 'yellow') for s in S2]

# ---------- fire control ----------
r_('spg-60', 5, spg60); r_('stir', 4, stir)
@model('spq-9', 4.2, az=-42, el=10)
def spq9():
    """Egg-shaped radome cut open over a fast-turning antenna."""
    cyl((0, 0, -.8), (0, 0, .2), .7, 'navy', .8, n=30); cyl((0, 0, .2), (0, 0, .35), 1.1, 'navyd', n=30); cyl((0, 0, .3), (0, 0, .8), .25, 'steel'); R = []
    for i in range(12): a = math.pi * i / 11; z = 1.5 - 1.25 * math.cos(a); r = max(.01, 1.15 * math.sin(a) ** .9); R.append([(r * math.cos(t), r * math.sin(t), z) for t in (math.radians(50 + k * 230 / 18) for k in range(19))] + [(0, 0, z)])
    rings('cream', R); [box(q * .22, 0, 1.45, .1, 1.7, .5, 'faced') for q in S2]; [box(.28, 0, 1.3 + i * .1, .02, 1.6, .03, 'cream') for i in range(4)]; box(0, 0, .95, .4, .5, .4, 'gun')
@model('mk92-fcs', 4.6, az=-42, el=10)
def mk92():
    """Egg dome holding a search antenna above a tracking dish."""
    cyl((0, 0, -.9), (0, 0, .1), .9, 'navy', 1.0, n=30); R = []
    for i in range(12): a = math.pi * i / 11; z = 1.6 - 1.6 * math.cos(a); r = max(.01, 1.25 * math.sin(a) ** .85); R.append([(r * math.cos(t), r * math.sin(t), z) for t in (math.radians(55 + k * 225 / 18) for k in range(19))] + [(0, 0, z)])
    rings('dlight', R); cyl((0, 0, 0), (0, 0, .7), .3, 'steel')
    with at(.15, 0, 1.25, pitch=8): dish(.62, 'metal', .3); tube([(0, 0, -.5), (.4, 0, 0)], .03, 'copper')
    with at(.05, 0, 2.3): rings('metal', [[(.2 * y * y - .1, y * .85, z * .28) for y, z in ((-1, -1), (-.5, -1), (0, -1), (.5, -1), (1, -1), (1, 1), (.5, 1), (0, 1), (-.5, 1), (-1, 1))], [(.2 * y * y - .06, y * .85, z * .28) for y, z in ((-1, -1), (-.5, -1), (0, -1), (.5, -1), (1, -1), (1, 1), (.5, 1), (0, 1), (-.5, 1), (-1, 1))]])
    cyl((0, 0, 1.7), (0, 0, 2.1), .12, 'steel')
def director(w, l, h, r, dx=.0, m='navy', eyes=1, rung=0, zt=1.0, dm='navyd', two=0, base=1.2):
    """Manned or remote gun director with its dish on top."""
    cyl((0, 0, 0), (0, 0, base), w * .36, m, n=26); cyl((0, 0, base), (0, 0, base + .15), w * .48, 'navyd', n=26); blk(-l / 2, l / 2, w, base + .15, base + .15 + h, m, f=l * .18, s=w * .06)
    if eyes: [cyl((l * .1, s * w * .5, base + h * .72), (l * .1, s * (w * .5 + w * .16), base + h * .72), .16, 'navyd', n=16) for s in S2]; [box(l * .5 - l * .1, y, base + h * .75, .08, w * .14, .2, 'glass') for y in (-w * .22, w * .22)]
    [box(dx - .1, s * r * .8, base + h + .15 + r * .35, .3, .12, r * 1.2, m) for s in S2]
    with at(dx + .1, 0, base + h + .25 + r * zt, pitch=10):
        if two: [(cyl((0, y, 0), (.3, y, 0), r * .5, dm, n=26), cyl((.3, y, 0), (.34, y, 0), r * .44, 'cream', n=26)) for y in (-r * .56, r * .56)]
        else: dish(r, dm, .3); tube([(0, 0, 0), (r * .8, 0, 0)], .06, 'gun')
r_('mk37-fcs', 6.6, lambda: director(3.4, 3.0, 1.9, 1.0, base=1.0), az=-40, el=16); r_('mk56-fcs', 4.2, lambda: (director(1.9, 1.7, .9, .72, base=.9, eyes=0, dm='jet'), box(.2, 1.05, 1.9, .5, .3, .5, 'gun')), az=-40, el=16); r_('mk68-fcs', 6.4, lambda: (director(3.0, 3.2, 1.8, 1.15, base=1.1, dm='navy'), sph(-.6, .8, 3.1, .45, 'glass', half=True)), az=-40, el=16)
@model('mk86-fcs', 6.4, az=-40, el=14)
def mk86():
    """SPQ-9 egg behind an SPG-60 tracking dish."""
    with at(1.0, -.9, 0): spg60()
    with at(-1.4, 1.5, .2, s=.95): spq9()
    box(-.2, .3, -.7, 5.0, 5.0, .3, 'deck')
@model('type-344', 3.6, az=-40, el=14)
def t344():
    c = 'chn' if 'chn' in kit.MAT else 'navy'; cyl((0, 0, 0), (0, 0, .9), .55, c, .5, n=26); cyl((0, 0, .9), (0, 0, 1.05), .7, 'navyd', n=26); [box(-.05, s * .62, 1.7, .7, .2, 1.4, c) for s in S2]; box(-.4, 0, 1.9, .6, 1.0, 1.0, c)
    with at(.15, 0, 1.95, pitch=8): dish(.72, 'cream', .3); tube([(0, 0, -.5), (.5, 0, 0)], .03, 'gun')
    box(.2, .82, 2.1, .5, .24, .34, 'gun'); box(.46, .82, 2.1, .03, .16, .22, 'glass')
@model('type-347', 3.2, az=-40, el=14)
def t347():
    c = 'chn' if 'chn' in kit.MAT else 'navy'; cyl((0, 0, 0), (0, 0, .7), .45, c, n=24); cyl((0, 0, .7), (0, 0, .85), .6, 'navyd', n=24); box(-.15, 0, 1.45, .8, .7, 1.0, c); [box(-.05, s * .45, 1.35, .3, .16, 1.0, c) for s in S2]
    with at(.35, 0, 1.6, pitch=8): cyl((-.2, 0, 0), (.12, 0, 0), .52, 'navyd', .56, n=30); cyl((.12, 0, 0), (.2, 0, 0), .53, 'cream', .4, n=30)
    box(0, 0, 2.3, .4, .3, .26, 'gun'); box(.2, 0, 2.3, .02, .2, .16, 'glass')

# ---------- multifunction ----------
@model('mf-star', 9.5, az=-30, el=12)
def mfstar():
    """Four tilted panels round a slim mast."""
    rings('pale' if 'pale' in kit.MAT else 'navy', [[(x * k, y * k, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, k in ((0, 2.2), (3.6, 1.7), (3.61, 1.95), (6.8, 1.35), (8.2, .8), (9.0, .7))])
    for q in (0, 90, 180, 270):
        with at(0, 0, 5.2, yaw=q):
            with at(1.72, 0, 0, pitch=11): box(0, 0, 0, .24, 3.0, 2.7, 'navyd'); box(.13, 0, 0, .06, 2.8, 2.5, 'face'); [box(.17, 0, -1.1 + i * .2, .02, 2.7, .04, 'faced') for i in range(12)]
    cyl((0, 0, 9.0), (0, 0, 10.2), .2, 'navyd'); box(0, 0, 9.4, .3, 2.4, .25, 'cream')
@model('spy-3', 8.5, az=-30, el=14)
def spy3():
    """Flat faces let into a sloping stealth deckhouse."""
    rings('navy', [[(-4.2, -4.4, 0), (4.0, -4.4, 0), (4.0, 4.4, 0), (-4.2, 4.4, 0)], [(-2.6, -2.7, 7.6), (1.9, -2.7, 7.6), (1.9, 2.7, 7.6), (-2.6, 2.7, 7.6)]])
    def f(y, z, w, h, m): box(0, y, z, .16, w, h, 'navyd'); box(.09, y, z, .05, w * .92, h * .92, m); [box(.12, y, z - h * .4 + i * h * .16, .02, w * .88, .04, 'gun') for i in range(6)]
    with at(3.0, 0, 3.8, pitch=15.5): f(-1.0, .6, 2.1, 2.7, 'faced'); f(1.7, .9, 1.5, 1.9, 'face'); f(1.5, -1.7, 1.0, .7, 'gaas')
    with at(-.8, -3.55, 3.8, yaw=-90, pitch=12.6): f(-.6, .5, 2.1, 2.7, 'faced'); f(1.6, .7, 1.2, 1.6, 'face')
    box(-.4, 0, 7.75, 3.8, 4.6, .3, 'navyd')
@model('spy-7', 9, az=-32, el=14)
def spy7():
    blk(-2.6, 1.8, 8.0, 0, 7.4, 'navy', f=1.1, s=.6)
    with at(1.35, 0, 3.8, pitch=8.6):
        rings('navyd', [O8(1.07, -.12, 2.5, 2.6, .6), O8(1.07, .16, 2.5, 2.6, .6)]); [box(.22, -1.9 + i * .77, -1.95 + j * .78, .12, .7, .71, 'face' if (i + j) % 2 else 'cream') for i in range(6) for j in range(6) if abs(i - 2.5) + abs(j - 2.5) < 4.6]
    box(-.6, 0, 7.55, 3.4, 6.0, .3, 'navyd'); [cyl((-1.4, s * 2.4, 7.6), (-1.4, s * 2.4, 9.0), .1, 'navyd') for s in S2]
@model('herakles', 5.4, az=-40, el=14)
def herakles():
    """One flat array on a turntable under a big radome, cut away here."""
    cyl((0, 0, -.8), (0, 0, .3), 1.5, 'pale' if 'pale' in kit.MAT else 'navy', 1.7, n=32); cyl((0, 0, .3), (0, 0, .5), 1.9, 'navyd', n=32); R = []
    for i in range(9): a = math.pi / 2 * i / 8; z = 1.8 + 1.7 * math.sin(a); r = max(.01, 1.8 * math.cos(a)); R.append([(r * math.cos(t), r * math.sin(t), z) for t in (math.radians(58 + k * 235 / 18) for k in range(19))] + [(0, 0, z)])
    R.insert(0, [(p[0], p[1], .5) for p in R[0]]); rings('cream', R)
    with at(.35, 0, 1.9, pitch=22): rings('gun', [O8(1.06, -.25, 1.2, 1.15, .6), O8(1.06, .02, 1.2, 1.15, .6)]); rings('faced', [O8(1, .02, 1.2, 1.15, .6), O8(1, .08, 1.2, 1.15, .6)]); [box(.1, 0, -.95 + i * .19, .02, 2.0, .04, 'gaas') for i in range(11)]
@model('arabel', 5.2, az=-42, el=12)
def arabel():
    cyl((0, 0, -1.0), (0, 0, .2), 1.0, 'pale' if 'pale' in kit.MAT else 'navy', 1.2, n=32); cyl((0, 0, .2), (0, 0, .4), 1.5, 'navyd', n=32)
    with at(.1, 0, 1.75, pitch=26): cyl((-.7, 0, 0), (0, 0, 0), .95, 'navyd', 1.12, n=34); cyl((0, 0, 0), (.08, 0, 0), 1.08, 'face', n=34); [box(.1, 0, -.9 + i * .18, .02, 2 * math.sqrt(max(.03, 1.02 ** 2 - (-.9 + i * .18) ** 2)), .035, 'faced') for i in range(11)]
    [box(-.2, s * 1.25, 1.3, .9, .2, 1.7, 'pale' if 'pale' in kit.MAT else 'navy') for s in S2]; sph(-.0, 0, 3.4, 1.35, 'cream', 1.2, half=True, n=32); cyl((0, 0, 3.3), (0, 0, 3.4), 1.37, 'navyd', n=32)

# ---------- land radars ----------
def trailer(l=9, w=2.4, G='nato', z=1.05, ax=(-2.6, -3.7), jk=1, r=.5):
    box(0, 0, z, l, w, .3, 'army' if G != 'sand' else 'sandd'); [tyre(x, s * (w / 2 - .1), r, r, .34, G) for x in ax for s in S2]; tube([(l / 2, 0, z), (l / 2 + 1.1, 0, z - .3)], .1, 'army')
    if jk: [(cyl((x, s * (w / 2 + .45), .05), (x, s * (w / 2 + .45), z), .08, 'steel'), cyl((x, s * (w / 2 + .45), 0), (x, s * (w / 2 + .45), .07), .28, 'gun'), box(x, s * (w / 2 + .2), z, .16, .5, .14, 'steel')) for x in (l * .4, -l * .44) for s in S2]
def panel(w, h, G, face='face', rows=10, cols=0, th=.4, brace=1, fm='faced'):
    box(-th / 2, 0, 0, th, w, h, G); box(.03, 0, 0, .06, w * .95, h * .95, face); [box(.07, 0, -h * .45 + (i + .5) * h * .9 / rows, .03, w * .92, h * .9 / rows * .3, fm) for i in range(rows)]; [box(.075, -w * .46 + i * w * .92 / cols, 0, .03, .05, h * .9, 'gun') for i in range(cols + 1 if cols else 0)]
    if brace: [box(-th - .12, s * w * .28, 0, .24, .16, h * .9, 'army') for s in S2]; box(-th - .3, 0, -h * .1, .6, w * .36, h * .45, G)
def cabin(x, y, G, l=2.4, w=2.2, h=1.9, z=1.2): box(x, y, z + h / 2, l, w, h, G); box(x + l * .3, y - w / 2 - .01, z + h * .45, l * .28, .03, h * .75, 'army'); box(x - l * .2, y - w / 2 - .02, z + h * .6, l * .3, .03, h * .3, 'gun')
L_ = dict(az=-42, el=16)
@model('tps-80', 9.5, **L_)
def tps80():
    trailer(8, 2.3, 'sand'); cabin(2.4, 0, 'sand', 1.6, 2.1, 1.5); cyl((-1.4, 0, 1.2), (-1.4, 0, 2.0), .8, 'sandd', n=26)
    with at(-1.3, 0, 4.0, yaw=-10, pitch=12): panel(2.9, 3.7, 'sand', 'faced', 14, 8, fm='gaas')
@model('fps-117', 12, **L_)
def fps117():
    lattice(0, 4.4, 2.6, 2.2, 'navyd', 3, .12); box(0, 0, 4.5, 4.4, 4.4, .25, 'steel'); cyl((0, 0, 4.6), (0, 0, 5.4), .9, 'jet', n=28)
    with at(.1, 0, 8.6, pitch=10, yaw=-8): panel(7.3, 7.3 * .8, 'white', 'dlight', 22, 0, th=.5); box(-.2, 0, 3.2, .3, 5.4, .35, 'cream')
    [tube([(x, y, 4.6), (x, y, 5.5)], .05, 'yellow') for x in (-2.1, 2.1) for y in (-2.1, 0, 2.1)]
def pyramid(w, h, k, face_r, m='bldg', faces=(0, -120), n=3, fm='faced', ew=0):
    """Sloping building with round array faces."""
    A_ = [math.radians(60 + i * 360 / n) if n == 3 else math.radians(45 + i * 90) for i in range(n)]; rings(m, [[(w * q * math.cos(a), w * q * math.sin(a), z) for a in A_] for z, q in ((0, 1.0), (h, k))])
    ap0, ap1 = w * math.cos(math.pi / n), w * k * math.cos(math.pi / n); sl = math.degrees(math.atan2(ap0 - ap1, h))
    for f in faces:
        with at(0, 0, h * .5, yaw=f):
            with at((ap0 + ap1) / 2, 0, 0, pitch=sl): cyl((-.2, 0, 0), (.35, 0, 0), face_r * 1.08, 'jet', n=44); cyl((.3, 0, 0), (.5, 0, 0), face_r, fm, n=44); [box(.55, 0, -face_r * .9 + i * face_r * .15, .1, 2 * math.sqrt(max(.1, (face_r * .96) ** 2 - (-face_r * .9 + i * face_r * .15) ** 2)), face_r * .025, 'cream') for i in range(13)]
@model('fps-132', 54, az=-28, el=16)
def fps132(): cyl((0, 0, -.6), (0, 0, 0), 34, 'bed', n=30); pyramid(26, 30, .52, 12, 'bldg', (0, 120, -120)); box(-26, -12, 3, 12, 8, 6, 'bldg'); [box(26, y, 2, 6, 5, 4, 'jet') for y in (-20, 20)]
@model('pave-paws', 52, az=-28, el=16)
def pavepaws(): cyl((0, 0, -.6), (0, 0, 0), 32, 'jungle', n=30); pyramid(24, 28, .56, 10.5, 'cream', (0, -120), fm='jet'); box(-20, 10, 4, 16, 14, 8, 'cream'); cyl((-24, -12, 0), (-24, -12, 7), 4, 'white', n=24)
@model('tps-43', 8.5, **L_)
def tps43():
    G = 'nato'; box(0, 0, .5, 5.0, 2.6, .4, 'army'); [cyl((x, s * 1.9, 0), (x, s * 1.9, .7), .1, 'steel') for x in (-2, 2) for s in S2]; [box(x, s * 1.6, .5, .14, .7, .12, 'steel') for x in (-2, 2) for s in S2]; cyl((0, 0, .7), (0, 0, 1.7), .55, G, n=26)
    with at(.1, 0, 3.6, pitch=8, yaw=-10): P = lambda a, b: (-(1 - a * a) * 1.2 + b * b * .4, a * 3.1, b * 2.1 * (1 - .15 * a * a)); [tube([P(a / 6, b / 9) for a in range(-6, 7)], .05, G, 6) for b in range(-9, 10)]; [tube([P(a / 6, b / 4) for b in range(-4, 5)], .07, 'army', 6) for a in range(-6, 7, 2)]; [box(2.2, 0, -1.4 + i * .22, .35, .5, .16, 'gun') for i in range(8)]; [tube([(2.1, s * .3, -1.3), (-1.0, s * 1.6, -1.6)], .08, 'army') for s in S2]
    cabin(-4.2, 0, G, 2.0, 2.2, 1.9, .2)
@model('tpy-2', 14.5, az=-46, el=16)
def tpy2():
    trailer(12.5, 2.6, 'desert', 1.1, (-4.0, -5.2)); box(-3.6, 0, 2.3, 4.0, 2.5, 2.0, 'desert'); [box(-5.0 + i * .9, -1.27, 2.4, .5, .03, 1.2, 'sandd') for i in range(4)]; cyl((2.2, 0, 1.2), (2.2, 0, 1.7), 1.0, 'sandd')
    with at(2.2, -.2, 3.2, yaw=-52, pitch=24): panel(5.2, 2.6, 'desert', 'faced', 9, 12, th=.8, fm='gaas')
@model('cobra-dane', 56, az=-30, el=14)
def cobradane():
    box(-4, 0, -.5, 56, 44, 1, 'snow'); rings('bldg', [[(-16, -17, 0), (17, -17, 0), (17, 17, 0), (-16, 17, 0)], [(-14, -17, 36), (3.5, -17, 36), (3.5, 17, 36), (-14, 17, 36)]])
    with at(10.6, 0, 18.5, pitch=20.5): cyl((-.2, 0, 0), (.4, 0, 0), 15.6, 'jet', n=48); cyl((.3, 0, 0), (.6, 0, 0), 14.5, 'faced', n=48); [box(.7, 0, -13 + i * 2.0, .12, 2 * math.sqrt(max(1, 14 ** 2 - (-13 + i * 2.0) ** 2)), .3, 'cream') for i in range(14)]
    box(-20, -6, 5, 12, 18, 10, 'bldg'); cyl((-22, 10, 0), (-22, 10, 14), 1.0, 'jet')
@model('duga', 150, az=-34, el=12)
def duga():
    """Giant wall of lattice masts hung with caged dipoles."""
    box(0, 0, -.5, 50, 160, 1, 'jungle'); H = 95
    for i in range(7):
        y = (i - 3) * 22; h = H; [tube([(-6 if q else 6, y, 0), (-2 if q else 2, y, h)], .9, 'steel', 6) for q in (0, 1)]; [tube([(6 - 4 * z / h, y, z), (-6 + 4 * (z + 9) / h, y, z + 9)], .45, 'steel', 6) for z in range(0, h - 8, 10)]; [tube([(6 - 4 * z / h, y, z), (-6 + 4 * z / h, y, z)], .45, 'steel', 6) for z in range(0, h, 10)]
    for z in range(12, H, 14): [tube([(x, -66, z), (x, 66, z)], .5, 'steel', 6) for x in (-3.5, 3.5)]
    for i in range(12):
        for z in range(16, H - 4, 14): y = -60.5 + i * 11; cyl((9, y - 3.6, z), (9, y + 3.6, z), 1.3, 'cream', n=8); [cyl((9, y + s * 3.6, z), (9, y + s * 4.8, z), 1.3, 'gun', .2, n=8) for s in S2]; cyl((3, y, z), (9, y, z), .3, 'steel', n=6)
@model('voronezh-radar', 46, az=-32, el=14)
def voronezh():
    box(-4, 0, -.4, 40, 50, .8, 'snow'); box(0, 0, 14, 8, 28, 28, 'bldg'); rings('jet', [[(4, -13, 2), (6, -13, 2), (6, 13, 2), (4, 13, 2)], [(4, -13, 27), (4.4, -13, 27), (4.4, 13, 27), (4, 13, 27)]]); [box(6.1 - i * .27, 0, 3.6 + i * 3.9, .3, 25, 3.4, 'dlight') for i in range(6)]; [box(6.4 - .14 * 6, -12 + i * 4, 14.4, .2, .3, 24, 'jet') for i in range(7)]; [box(-8 - k * 5, y, 2.2, 4, 10, 4.4, 'blue2' if 'blue2' in kit.MAT else 'jet') for k in range(2) for y in (-14, 0, 14)]; box(-5, 18, 5, 6, 8, 10, 'bldg')
@model('dnepr-radar', 84, az=-30, el=16)
def dnepr():
    """Two very long horn antennas either side of a control block."""
    box(0, 0, -.4, 50, 110, .8, 'jungle'); box(-6, 0, 6, 18, 18, 12, 'bldg'); box(-6, 0, 13, 10, 10, 3, 'jet')
    for s in S2:
        with at(-2, s * 9, 0, yaw=s * 8): prism([(-9, 0), (8, 0), (11, 9), (6, 17), (-4, 15), (-9, 7)], s * 2, s * 44, 'bldg'); prism([(9.2, 3.0), (10.9, 9.0), (7.0, 15.4), (6.6, 15.0), (10.2, 8.8), (8.6, 3.2)], s * 3, s * 43, 'gun'); [box(9.4, s * (5 + k * 4), 9, .5, .4, 11, 'cream') for k in range(10)]
@model('daryal', 110, az=-34, el=14)
def daryal():
    """Separate transmitting and receiving blocks; the receiver face is huge."""
    box(0, 10, -.4, 80, 150, .8, 'jungle'); rings('bldg', [[(-22, -10, 0), (22, -10, 0), (22, 74, 0), (-22, 74, 0)], [(-16, -4, 78), (-2, -4, 78), (-2, 68, 78), (-16, 68, 78)]])
    with at(9.8, 32, 38, pitch=17.2): rings('jet', [O8(1.05, 0, 34, 34, .5), O8(1.05, .8, 34, 34, .5)]); rings('faced', [O8(1, .8, 34, 34, .5), O8(1, 1.2, 34, 34, .5)]); [box(1.5, 0, -30 + i * 6, .4, 66 - max(0, abs(-30 + i * 6) - 17) * 2, .8, 'cream') for i in range(11)]
    rings('bldg', [[(-14, -62, 0), (16, -62, 0), (16, -26, 0), (-14, -26, 0)], [(-10, -59, 42), (2, -59, 42), (2, -29, 42), (-10, -29, 42)]])
    with at(8.9, -44, 21, pitch=18.4): box(.5, 0, 0, 1, 29, 32, 'faced'); [box(1.1, 0, -14 + i * 4, .3, 27, .8, 'cream') for i in range(8)]
@model('volga-radar', 60, az=-32, el=14)
def volga():
    box(0, 0, -.4, 50, 74, .8, 'jungle')
    for y, w, h in ((-19, 26, 20), (15, 34, 28)):
        rings('bldg', [[(-10, y - w / 2, 0), (10, y - w / 2, 0), (10, y + w / 2, 0), (-10, y + w / 2, 0)], [(-8, y - w / 2 + 1, h), (2, y - w / 2 + 1, h), (2, y + w / 2 - 1, h), (-8, y + w / 2 - 1, h)]])
        with at(6, y, h / 2, pitch=math.degrees(math.atan2(8, h))): box(.3, 0, 0, .8, w * .86, h * .86, 'jet'); [box(.8, -w * .36 + i * w * .145, 0, .3, w * .1, h * .8, 'faced') for i in range(6)]; [box(1.0, 0, -h * .34 + k * h * .17, .2, w * .82, .5, 'cream') for k in range(5)]
@model('don-2n', 150, az=-28, el=18)
def don2n():
    """Truncated pyramid with a round face on each of its four sides."""
    box(0, 0, -1, 170, 170, 2, 'jungle'); pyramid(92, 34, .69, 9.5, 'bldg', (0, 90, 180, 270), 4, 'cream')
    ap = (92 + 92 * .69) / 2 * math.cos(math.pi / 4); sl = math.degrees(math.atan2(92 * .31 * math.cos(math.pi / 4), 34))
    for q in (0, -90):
        with at(0, 0, 17, yaw=q):
            with at(ap, 0, 0, pitch=sl): box(.4, 22, 0, .8, 12, 12, 'jet'); box(.9, 22, 0, .4, 10.5, 10.5, 'faced')
    box(0, 0, 34.6, 30, 30, 1.4, 'jet')
@model('container', 120, az=-36, el=20)
def container():
    """Field of tall receiving masts in long rows, with cabins in front."""
    box(0, 0, -.4, 80, 130, .8, 'jungle')
    for r in range(3):
        x = 16 - r * 16
        for i in range(16): y = -56 + i * 7.5; cyl((x, y, 0), (x, y, 32), .32, 'steel', .2, n=6); [tube([(x, y, z), (x, y + 2.8, z - 4)], .16, 'steel', 6) for z in (30, 20)]; [tube([(x, y, z), (x, y - 2.8, z - 4)], .16, 'steel', 6) for z in (30, 20)]
        [tube([(x, -56, z), (x, 56, z)], .12, 'gun', 6) for z in (10, 21, 31)]
    [box(32, y, 1.7, 3, 9, 3.4, 'green') for y in range(-50, 51, 20)]
def yagi(x, y, z, l, n_, h, m='steel', v=0): cyl((x, y, z), (x + l, y, z), .05, m, n=6); [cyl((x + l * k / (n_ - 1), y - (0 if v else h / 2), z - (h / 2 if v else 0)), (x + l * k / (n_ - 1), y + (0 if v else h / 2), z + (h / 2 if v else 0)), .04, 'cream', n=6) for k in range(n_)]
def ural(G='green'): truck(G, 8.4, [2.7, -1.2, -2.6], cab='nose', W=2.5)
@model('p-12', 10.5, az=-44, el=14)
def p12():
    ural(); cabin(-1.6, 0, 'green', 4.0, 2.4, 1.9, 1.3); cyl((-3.4, 0, 1.4), (-3.4, 0, 7.6), .16, 'army', n=14); [tube([(-3.4, -2.6, z), (-3.4, 2.6, z)], .09, 'army') for z in (5.6, 7.4)]; [yagi(-3.4, -2.6 + i * 1.04, z, 2.3, 5, .9, v=1) for i in range(6) for z in (5.6, 7.4)]
@model('p-15-radar', 11, az=-44, el=14)
def p15():
    ural(); cabin(-1.6, 0, 'green', 4.4, 2.4, 1.9, 1.3); cyl((-1.8, 0, 3.2), (-1.8, 0, 4.6), .3, 'army')
    for z in (5.4, 8.4):
        with at(-1.6, 0, z, yaw=-12): P = lambda a, b: (a * a * 1.3 + b * b * .3, a * 5.0, b * 1.2 * (1 - .3 * a * a)); [tube([P(a / 6, b / 4) for a in range(-6, 7)], .05, 'army', 6) for b in range(-4, 5)]; [tube([P(a / 6, b / 2) for b in range(-2, 3)], .06, 'army', 6) for a in range(-6, 7, 2)]; tube([(0, 0, -1.2), (2.7, 0, -.8), (2.9, 0, 0)], .08, 'green'); box(2.9, 0, 0, .3, .5, .4, 'gun')
    cyl((-1.8, 0, 4.4), (-1.8, 0, 8.4), .14, 'army')
def big2(w, h, zs, G='green', van=1, tilt=(4, 12), k=1):
    box(0, 0, 1.3, 7.5, 2.7, .4, 'army'); [tyre(x, s * 1.15, .55, .55, .4, G) for x in (-2.6, 2.6) for s in S2]; van and cabin(0, 0, G, 6.4, 2.7, 2.2, 1.5); cyl((0, 0, 3.7), (0, 0, 4.2), 1.0, 'army', n=26); [tube([(x, s * 1.4, 1.2), (x, s * 2.8, .1)], .1, 'steel') for x in (-3.3, 3.3) for s in S2]
    for i, z in enumerate(zs):
        with at(.4, 0, z, pitch=tilt[i], yaw=-8 if k else 0): P = lambda a, b: (a * a * w * .14 + b * b * .35, a * w / 2, b * h / 2 * (1 - .25 * a * a)); [tube([P(a / 7, b / 5) for a in range(-7, 8)], .055, 'army', 6) for b in range(-5, 6)]; [tube([P(a / 7, b / 2) for b in range(-2, 3)], .07, 'army', 6) for a in range(-7, 8, 2)]; [tube([(-.6, s * .8, -h * .4), P(s * .6, .2)], .08, G) for s in S2]; [box(w * .32, 0, -h * .3 + q * .34, .35, .4, .26, 'gun') for q in range(3)]; tube([(-.4, 0, -h * .5), (w * .3, 0, -h * .4)], .1, G)
    box(-.6, 0, (zs[0] + zs[-1]) / 2 + .2, .9, 1.8, zs[-1] - 3.9 if len(zs) > 1 else 1.6, G)
model('p-35-radar', 12, **L_)(lambda: big2(9.7, 3.0, (6.0, 9.2)))
def _p70():
    G = 'green'; [(box(x, 0, 1.4, 8, 3.0, .5, 'army'), [tyre(x + q, s * 1.3, .6, .6, .4, G) for q in (-2.6, 2.6) for s in S2]) for x in (0,)]; box(0, 0, 3.0, 7.4, 3.0, 2.6, G); cyl((0, 0, 4.3), (0, 0, 5.2), 1.3, 'army', n=26)
    for q in (0, 180):
        with at(0, 0, 9.4, yaw=q - 14): P = lambda a, b: (1.2 + a * a * 3.4 + b * b * .8, a * 11.5, b * 3.6 * (1 - .35 * a * a)); [tube([P(a / 8, b / 5) for a in range(-8, 9)], .08, 'army', 6) for b in range(-5, 6)]; [tube([P(a / 8, b / 3) for b in range(-3, 4)], .1, 'army', 6) for a in range(-8, 9, 2)]; [tube([(0, 0, -4), P(s * .55, .3)], .14, G) for s in S2]; tube([(.8, 0, -3.8), (6.6, 0, -2.6), (7.0, 0, -.4)], .14, G); box(7.0, 0, 0, .5, 1.4, 1.0, 'gun')
    box(0, 0, 7.6, 1.8, 2.6, 5.0, G)
@model('p-40', 11, az=-44, el=14)
def p40():
    """Tracked chassis with a tall fold-down reflector."""
    from land_air import belt
    G = 'green'; [belt(3.9, -3.9, .75, .75, .42, s * 1.35, .5, [-2.9, -1.95, -1.0, -.05, .9, 1.85, 2.8], .4, G) for s in S2]; prism([(-4.7, 1.0), (-4.7, 2.0), (3.6, 2.0), (4.8, 1.5), (4.8, 1.0), (4.1, .55), (-4.3, .55)], -1.5, 1.5, G); box(-.6, 0, 2.5, 5.0, 2.7, 1.1, G); rings(G, [[(2.6, -1.4, 2.0), (4.2, -1.4, 1.9), (4.2, 1.4, 1.9), (2.6, 1.4, 2.0)], [(2.6, -1.3, 2.9), (3.6, -1.3, 2.9), (3.6, 1.3, 2.9), (2.6, 1.3, 2.9)]]); box(4.0, 0, 2.45, .3, 2.2, .5, 'glass'); cyl((-1.6, 0, 3.0), (-1.6, 0, 3.9), .6, 'army')
    with at(-1.3, 0, 6.6, pitch=10, yaw=-12): P = lambda a, b: (a * a * .9 + b * b * .9, a * 3.6 * (1 - .3 * b * b), b * 3.1); [tube([P(a / 6, b / 8) for a in range(-6, 7)], .045, 'army', 6) for b in range(-8, 9)]; [tube([P(a / 3, b / 4) for b in range(-4, 5)], .07, 'army', 6) for a in range(-3, 4)]; tube([(0, 0, -3.0), (3.2, 0, -1.8), (3.4, 0, -.3)], .1, G); [box(3.4, 0, -.3 + i * .32, .3, .5, .24, 'gun') for i in range(3)]
@model('tpq-36', 6, az=-46, el=16)
def tpq36():
    G = 'nato'; box(0, 0, .75, 4.0, 1.9, .25, 'army'); [tyre(-.4, s * 1.0, .42, .42, .28, G) for s in S2]; tube([(2.0, 0, .7), (3.2, 0, .45)], .08, 'army'); [cyl((x, s * 1.2, 0), (x, s * 1.2, .8), .06, 'steel') for x in (1.7, -1.8) for s in S2]; box(-1.4, 0, 1.3, 1.0, 1.6, .8, G)
    with at(.5, 0, 2.1, pitch=20, yaw=-8): panel(2.1, 1.7, G, 'radome', 8, 0, th=.35)
@model('tpq-53', 9, az=-46, el=16)
def tpq53():
    G = 'sand'; truck(G, 7.6, [2.4, -1.1, -2.4]); box(-1.4, 0, 1.45, 4.8, 2.4, .2, 'sandd'); box(.4, 0, 2.2, 1.0, 2.3, 1.3, G); jacks([.9, -3.6], 1.5)
    with at(-1.9, 0, 3.4, yaw=-32, pitch=18): panel(3.0, 2.4, G, 'faced', 10, 6, th=.45, fm='gaas')
@model('arthur', 8, az=-46, el=16)
def arthur():
    G = 'nato'; truck(G, 7.4, [2.3, -.9, -2.3]); box(-1.3, 0, 2.2, 3.6, 2.4, 1.7, G); [box(-1.3 + i, -1.21, 2.3, .6, .03, .8, 'army') for i in (-1, 1)]; cyl((-1.8, 0, 3.0), (-1.8, 0, 3.4), .6, 'army')
    with at(-1.7, 0, 4.4, yaw=-16, pitch=14): panel(2.2, 1.7, G, 'face', 9, 0, th=.35)
@model('cobra-radar', 12, az=-44, el=16)
def cobra():
    G = 'nato'; truck(G, 10.2, [4.0, 2.5, -2.4, -3.8], W=2.5); box(-1.0, 0, 1.5, 7.4, 2.5, .25, 'army'); box(1.3, 0, 2.5, 2.2, 2.4, 1.8, G); jacks([.0, -4.6], 1.6, .1); cyl((-2.6, 0, 1.6), (-2.6, 0, 2.2), .9, 'army')
    with at(-2.5, 0, 4.3, yaw=-22, pitch=16): panel(3.6, 3.4, G, 'radome', 12, 10, th=.6, fm='faced')
@model('zoopark', 9, az=-46, el=16)
def zoopark():
    from land_air import belt
    G = 'green'; [belt(3.3, -3.3, .72, .66, .38, s * 1.25, .4, [-2.5, -1.6, -.7, .2, 1.1, 2.0], .35, G) for s in S2]; prism([(-3.8, .9), (-3.8, 1.75), (2.4, 1.75), (3.9, 1.25), (4.0, .95), (3.3, .5), (-3.4, .5)], -1.42, 1.42, G); [box(3.0, s * .6, 1.64, .7, .7, .16, 'glass') for s in S2]; box(-.6, 0, 2.0, 3.6, 2.5, .5, G); cyl((-1.4, 0, 2.2), (-1.4, 0, 2.6), .7, 'army')
    with at(-1.2, 0, 4.1, yaw=-20, pitch=12): panel(2.6, 2.9, G, 'radome', 11, 0, th=.5)
@model('ames-85', 26, az=-40, el=14)
def ames85():
    """Blue Yeoman reflector on its turning gantry over a concrete block."""
    box(0, 0, 1.6, 13, 13, 3.2, 'conc'); cyl((0, 0, 3.2), (0, 0, 4.2), 5.5, 'gun', n=40); [box(-1.5, y, 5.6, 8, .7, 2.8, 'jet') for y in (-3.6, 3.6)]; box(-3.4, 0, 6.6, 3.2, 8.0, 4.4, 'jet')
    with at(.5, 0, 11.2, pitch=8): P = lambda a, b: (a * a * 3.6 + b * b * 1.2 - 1.5, a * 9.2, b * 6.4 * (1 - .1 * a * a)); [tube([P(a / 8, b / 9) for a in range(-8, 9)], .1, 'jetd', 6) for b in range(-9, 10)]; [tube([P(a / 4, b / 4) for b in range(-4, 5)], .16, 'navyd', 6) for a in range(-4, 5)]; box(9.0, 0, -2.5, 1.4, 4.6, 3.4, 'jet'); [tube([(8.6, s * 1.8, -3.6), (-1.6, s * 5.0, -5.6)], .26, 'navyd') for s in S2]; [box(8.2, 0, -3.6 + i * .5, .3, 4.0, .2, 'gun') for i in range(5)]
@model('chain-home', 130, az=-40, el=10)
def chainhome():
    """Steel transmitter towers with cantilever stages and the wire curtain between."""
    box(0, 0, -.5, 40, 150, 1, 'jungle')
    for i in range(3):
        y = (i - 1) * 54
        with at(0, y, 0): lattice(0, 108, 9, 2.2, 'steel', 11, .5); [box(0, 0, z, 5, 24, .8, 'steel') for z in (36, 70, 106)]
    for z in (40, 48, 56, 64, 72, 80, 88, 96): [tube([(0, y, z), (0, y + 27, z - 2), (0, y + 54, z)], .22, 'gun', 6) for y in (-54, 0)]
    box(16, -14, 2, 8, 14, 4, 'brick'); box(16, 22, 2, 8, 10, 4, 'brick')
@model('wurzburg', 4.6, az=-42, el=14)
def wurzburg():
    G = 'ddark'; box(0, 0, .55, 2.2, 1.8, .3, G); [tyre(-.2, s * 1.05, .42, .42, .2, G) for s in S2]; [tube([(x * .9, s * .8, .5), (x * 1.5, s * 1.3, .05)], .06, 'steel') for x in S2 for s in S2]; cyl((0, 0, .7), (0, 0, 1.3), .3, G); box(-.5, 0, 1.7, .8, 1.0, 1.0, G); box(-1.0, .5, 1.3, .3, .3, .2, 'gun')
    with at(.1, 0, 2.1, pitch=20): dish(1.5, 'jet', .25); cyl((0, 0, 0), (.95, 0, 0), .05, 'gun'); cyl((.9, 0, 0), (.98, 0, 0), .16, 'cream'); [tube([(-.35, .3 * math.cos(a), .3 * math.sin(a)), (.0, 1.45 * math.cos(a), 1.45 * math.sin(a))], .025, 'gun', 6) for a in (k * math.tau / 12 for k in range(12))]
@model('freya', 7.4, az=-42, el=14)
def freya():
    G = 'ddark'; box(0, 0, .8, 2.6, 2.4, 1.0, G); [tube([(x, y, .4), (x * 2.0, y * 1.9, .05)], .09, 'steel') for x in (-1.2, 1.2) for y in (-1.1, 1.1)]; cyl((0, 0, 1.3), (0, 0, 1.6), .7, 'gun'); box(-.4, 0, 2.2, 1.4, 1.6, 1.4, G)
    for z0, h in ((1.9, 2.2), (4.3, 2.2)):
        for i in range(9): cyl((.5, -2.5 + i * .625, z0), (.5, -2.5 + i * .625, z0 + h), .035, 'steel', n=6)
        for k in range(5): cyl((.5, -2.5, z0 + k * h / 4), (.5, 2.5, z0 + k * h / 4), .05, 'steel', n=6)
        for i in range(6): y = -2.1 + i * .84; [cyl((.5, y, z0 + h * q), (.85, y, z0 + h * q), .03, 'gun', n=6) or cyl((.85, y, z0 + h * q - .38), (.85, y, z0 + h * q + .38), .045, 'cream', n=6) for q in (.27, .73)]
    [tube([(-.6, s * .5, 2.8), (.45, s * 1.6, 6.3)], .07, G) for s in S2]
@model('j-fps-5', 46, az=-36, el=12)
def jfps5():
    """'Turtle shell' domes on a three-sided turning building."""
    cyl((0, 0, -.5), (0, 0, 0), 24, 'jungle', n=36); cyl((0, 0, 0), (0, 0, 5), 11, 'bldg', n=36); rings('bldg', [[(11 * math.cos(a), 11 * math.sin(a), z) for a in (math.radians(60 + k * 120 + q) for k in range(3) for q in (-14, 14))] for z in (5, 34)])
    for f, r in ((0, 8.6), (120, 6), (-120, 6)):
        with at(0, 0, 20, yaw=f): cyl((5.2, 0, 0), (8.2, 0, 0), r * 1.04, 'jet', n=44); body([(8.2, r, r), (9.6, r * .97, r * .97), (11.2, r * .84, r * .84), (12.4, r * .62, r * .62), (13.2, r * .34, r * .34), (13.5, .1, .1)], 'cream', 40)
@model('j-fps-3', 30, az=-38, el=12)
def jfps3():
    lattice(0, 10, 6, 5, 'steel', 3, .3); box(0, 0, 10.3, 11, 11, .6, 'conc'); box(0, 0, 13, 6, 6, 5, 'bldg'); cyl((0, 0, 10.6), (0, 0, 11.4), 5.2, 'gun', n=36)
    with at(3.2, 0, 14.2, pitch=12): box(0, 0, 0, .8, 7.2, 6.6, 'jet'); box(.45, 0, 0, .1, 6.8, 6.2, 'face'); [box(.52, 0, -2.8 + i * .56, .06, 6.6, .12, 'faced') for i in range(11)]
    R = []
    for i in range(10): a = math.pi / 2 * i / 9; z = 12 + 8 * math.sin(a); r = max(.05, 8 * math.cos(a)); R.append([(r * math.cos(t), r * math.sin(t), z) for t in (math.radians(62 + k * 236 / 20) for k in range(21))] + [(0, 0, z)])
    rings('white', R)
@model('j-fps-7', 30, az=-34, el=12)
def jfps7():
    cyl((0, 0, -.4), (0, 0, 0), 15, 'jungle', n=36); rings('bldg', [[(x * k, y * k, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, k in ((0, 5.5), (12, 5.0), (12.1, 6.2), (22, 5.4))])
    for q in (0, -90, 90, 180):
        with at(0, 0, 17, yaw=q):
            with at(5.9, 0, 0, pitch=4.6): box(0, 0, 0, .5, 9.4, 8.0, 'jet'); box(.3, 0, 0, .1, 8.8, 7.5, 'face'); [box(.38, 0, -3.3 + i * .6, .06, 8.6, .14, 'faced') for i in range(12)]
    cyl((0, 0, 22), (0, 0, 26), .3, 'red'); [box(5.3, y, 3.5, .1, 1.6, 2.6, 'gun') for y in (-2.5, 2.5)]
@model('lanza', 11, **L_)
def lanza():
    G = 'nato'; trailer(8.5, 2.5, G); cabin(2.7, 0, G, 2.0, 2.3, 1.8); cyl((-1.6, 0, 1.2), (-1.6, 0, 2.0), .9, 'army', n=28)
    with at(-1.5, 0, 5.0, yaw=-10, pitch=10): panel(5.6, 5.2, G, 'dlight', 17, 0, th=.45, fm='gun')

# ---------- sonars ----------
def bow(m='navy', kind='bulb', r=2.3, l=9, hull=1, rows=5, dm='black', cut=1, arr='cer', keel=0, x=0, boot=1):
    """Slice of the forefoot with the sonar dome below it; the near half of the dome is left off to show the array."""
    X = l * .62
    if hull: prism([(-X, -.15), (-X, .05), (X + .2, .05), (X, -.15)], -.82, .82, 'boot'); prism([(-X, -1.4), (-X, -.15), (X, -.15), (X * .8, -.9), (X * .55, -1.4)], -.85, .85, 'red')
    if kind == 'bulb': z = -1.4 - r * .42; st = [(-l * .6, r * .2, r * .26), (-l * .38, r * .72, r * .62), (-l * .02, r, r * .8), (l * .28, r * 1.02, r * .82), (l * .46, r * .78, r * .63), (l * .57, r * .3, r * .26), (l * .59, .04, .04)]; cx = l * .16; q = r * .98
    else: z = -1.4 - r * .55; st = [(-l * .5, .06, .1), (-l * .3, r * .55, r * .55), (l * .05, r * .8, r * .68), (l * .3, r * .66, r * .6), (l * .45, r * .3, r * .34), (l * .5, .05, .05)]; cx = l * .02; q = r * .74
    R = [[(sx, a * math.cos(u), z + b_ * math.sin(u)) for u in (math.radians(-80 + k * 160 / 16) for k in range(17))] for sx, a, b_ in st]; rings(dm, R)
    rings(dm, [[(sx, a * math.cos(u) * .97, z + b_ * math.sin(u) * .97) for u in (math.radians(-80 + k * 160 / 16) for k in range(17))] for sx, a, b_ in st][::-1], cap=False)
    box(cx, 0, z - q * .9, l * .5, .08, .1, 'gun'); cyl((cx, 0, z), (cx, 0, -1.4), r * .1, 'steel', n=12)
    with at(cx, 0, z):
        if rows: [box(q * math.cos(a), q * math.sin(a), (k - (rows - 1) / 2) * q * .9 / rows, q * .1, q * .17, q * .8 / rows, arr) for a in (math.radians(-170 + i * 12) for i in range(29)) for k in range(rows)]; [cyl((0, 0, s * q * .5), (0, 0, s * q * .53), q * 1.02, 'gun', n=30) for s in S2]
S_ = dict(az=-46, el=14)
b = lambda i, size=16, **k: model(i, size, **S_)(lambda: bow(**k))
b('sqs-23', m='navy', kind='dome', r=2.0, l=7.5, rows=4); b('sqs-26', m='navy', r=2.6, l=10, rows=6, dm='rub'); b('sqs-4', m='navy', kind='dome', r=1.5, l=5.4, rows=3, dm='navyd'); b('oqs-3', m='jsdf' if 'jsdf' in kit.MAT else 'navy', r=2.1, l=8.5, rows=4, dm='navyd'); b('oqs-4', m='jsdf' if 'jsdf' in kit.MAT else 'navy', kind='dome', r=1.8, l=7, rows=5); b('oqs-101', m='jsdf' if 'jsdf' in kit.MAT else 'navy', r=2.5, l=9.5, rows=6, dm='rub', arr='copper'); b('sqs-56', m='navy', kind='dome', r=1.35, l=5.0, rows=4, dm='rub'); b('dsqs-21', m='pale' if 'pale' in kit.MAT else 'navy', r=1.9, l=7.5, rows=5); b('dubv-23', m='pale' if 'pale' in kit.MAT else 'navy', r=2.2, l=9.5, rows=4, dm='navyd'); b('sonar-177', m='rn', kind='dome', r=1.7, l=6, rows=4, dm='rndeck'); b('sonar-2016', m='rn', kind='dome', r=1.8, l=6.4, rows=6); b('sqs-505', m='navy', kind='dome', r=1.6, l=6, rows=4, arr='copper'); b('spherion', m='pale' if 'pale' in kit.MAT else 'navy', r=1.7, l=6.6, rows=1, arr='steel'); b('kingklip', m='pale' if 'pale' in kit.MAT else 'navy', kind='dome', r=1.15, l=4.2, rows=5, arr='copper'); b('platina', m='sov' if 'sov' in kit.MAT else 'navy', kind='dome', r=2.0, l=7.4, rows=5, dm='boot'); b('titan-2-sonar', m='sov' if 'sov' in kit.MAT else 'navy', r=2.4, l=9, rows=5, dm='boot'); b('duba-25', m='pale' if 'pale' in kit.MAT else 'navy', kind='dome', r=1.2, l=4.6, rows=3, dm='navyd'); b('sqs-17', m='navy', kind='dome', r=1.1, l=4.0, rows=3, dm='navyd')
@model('spherion', 15, **S_)
def spherion():
    """Spherical array inside the bow bulb."""
    bow(m='pale' if 'pale' in kit.MAT else 'navy', r=1.7, l=7.2, rows=0); z = -1.4 - 1.7 * .42
    with at(7.2 * .16, 0, z): sph(0, 0, 0, 1.12, 'steel', n=26); [box(1.16 * math.cos(e) * math.cos(a), 1.16 * math.cos(e) * math.sin(a), 1.16 * math.sin(e), .16, .16, .16, 'cer') for e in (-.8, -.45, -.1, .25, .6) for a in (math.radians(-170 + i * 18) for i in range(10))]
@model('qc-sonar', 3.4, az=-46, el=14)
def qc():
    """Searchlight projector on its shaft, lowered through the keel."""
    box(0, 0, 1.0, 3.0, 2.0, .14, 'red'); cyl((0, 0, .6), (0, 0, 2.2), .22, 'navyd', n=22); cyl((0, 0, 1.1), (0, 0, 1.35), .45, 'gun', n=26); cyl((0, 0, -.35), (0, 0, .6), .09, 'steel', n=16); box(-.35, .4, 1.8, .5, .4, .7, 'navyd')
    with at(0, 0, -.55): cyl((-.16, 0, 0), (.14, 0, 0), .36, 'gun', n=32); cyl((.14, 0, 0), (.17, 0, 0), .33, 'copper', n=32); [cyl((.17, y, z), (.19, y, z), .025, 'steel', n=8) for y in (-.2, -.1, 0, .1, .2) for z in (-.2, -.1, 0, .1, .2) if y * y + z * z < .07]
    [tube([(-.9, s * .5, .92), (-.9, s * .45, -.9), (.6, s * .45, -.9), (.6, s * .5, .92)], .03, 'navyd') for s in S2]
def winch(x, G='navy', w=2.6, r=1.5, cable='black'): box(x, 0, .1, r * 2.6, w * 1.5, .2, 'navyd'); [cyl((x, s * w / 2, r + .15), (x, s * (w / 2 + .14), r + .15), r, G, n=32) for s in S2]; cyl((x, -w / 2, r + .15), (x, w / 2, r + .15), r * .72, cable, n=32); [cyl((x, -w / 2 + (i + .1) * w / 9, r + .15), (x, -w / 2 + (i + .75) * w / 9, r + .15), r * .77, 'gun', n=32) for i in range(9)]; [prism([(x - r, .2), (x - .25, r + .3), (x + .25, r + .3), (x + r, .2)], s * (w / 2 + .15), s * (w / 2 + .3), G) for s in S2]; box(x + r * 1.1, w * .55, .7, .7, .7, 1.0, G)
def fish(l, r, m='orange', nm='black', fins=1, body_='tor'):
    """Towed body: streamlined shell with a tail."""
    body([(l * .5, r * .1, r * .1), (l * .44, r * .55, r * .55), (l * .3, r * .95, r * .95), (l * .1, r, r), (-l * .25, r * .8, r * .8), (-l * .48, r * .25, r * .25)], m, 24); body([(l * .5, r * .1, r * .1), (l * .44, r * .56, r * .56), (l * .34, r * .9, r * .9)], nm, 24)
    if fins: cross(-l * .22, -l * .46, -l * .36, -l * .5, r * .7, r * 1.1, r * .12, m, a0=0)
def tow(G='navy', f=(3.0, .55, 'orange'), arr=1, w=2.6, r=1.5, am='black', crane=1, tail=0):
    winch(3.4, G, w, r)
    if crane: [tube([(.6, s * 1.0, .1), (-.6, s * .9, 3.3)], .14, G) for s in S2]; tube([(-.6, -.9, 3.3), (-.6, .9, 3.3)], .14, G); cyl((-.6, -.2, 3.1), (-.6, .2, 3.1), .3, 'gun', n=20)
    p = [(3.2, 0, r * 1.85), (-.6, 0, 3.4 if crane else 2.4), (-2.6, 0, 1.9 if f else 1.4)]; tube(p, .06, 'black')
    if f:
        l, q, m = f
        with at(-3.2, 0, 1.1, pitch=-4): fish(l, q, m); tube([(.2, 0, q), (.55, 0, .85)], .05, 'steel')
    if arr: P = [(-2.6 if not f else -3.2 - f[0] * .5, 0, 1.4 if not f else 1.05), (-5.2, -.4, .8), (-6.6, .3, .5), (-8.0, 0, .3)]; tube(P, .13, am, 12); [cyl(tuple(a + (b_ - a) * t for a, b_ in zip(P[i], P[i + 1])), tuple(a + (b_ - a) * (t + .06) for a, b_ in zip(P[i], P[i + 1])), .17, 'orange' if am == 'black' else 'gun', n=12) for i in range(3) for t in (.3, .75)]
T_ = dict(az=-50, el=20)
w_ = lambda i, size=13, **k: model(i, size, **T_)(lambda: tow(**k))
w_('sqs-35', 10, f=(3.4, .75, 'yellow'), arr=0); w_('sonar-2087', G='rn', f=(2.6, .85, 'yellow'), w=2.8, r=1.7); w_('captas', G='pale' if 'pale' in kit.MAT else 'navy', f=(2.2, .7, 'orange'), w=2.2, r=1.3); w_('sonar-2031', G='rn', f=None, crane=0, w=3.0, r=1.6); w_('oqr-1', G='jsdf' if 'jsdf' in kit.MAT else 'navy', f=None, crane=0, w=2.4, r=1.4, am='gun')
@model('surtass', 15, **T_)
def surtass():
    """Two reels: the long quiet array and the low-frequency projector string."""
    winch(4.6, 'white', 3.2, 1.9); P = [(4.4, 0, 3.5), (.5, 0, 2.4), (-2.6, 0, 1.4), (-5.2, .5, .8), (-8.0, 0, .4)]; tube(P, .13, 'black', 12); [cyl((-3.4 - i * .9, .15 + (i % 3) * .1, 1.2 - i * .16), (-3.6 - i * .9, .15 + (i % 3) * .1, 1.16 - i * .16), .19, 'orange', n=12) for i in range(5)]; [tube([(.2, s * 2.4, .1), (-.4, s * 2.2, 4.4)], .18, 'white') for s in S2]; tube([(-.4, -2.2, 4.4), (-.4, 2.2, 4.4)], .18, 'white'); tube([(-.4, -1.4, 4.4), (-.4, -1.4, -2.6)], .05, 'black'); [(cyl((-.4, -1.4, 2.9 - i * 1.2), (-.4, -1.4, 2.4 - i * 1.2), .55, 'yellow', n=24), cyl((-.4, -1.4, 2.72 - i * 1.2), (-.4, -1.4, 2.58 - i * 1.2), .6, 'gun', n=24)) for i in range(4)]
@model('aqs-13', 3.0, az=-46, el=12)
def aqs13():
    """Cabin winch and the ball-shaped transducer on its cable."""
    box(0, 0, 1.35, 1.7, 1.3, .08, 'jet'); [box(0, s * .4, 1.8, .7, .06, .8, 'jetd') for s in S2]; cyl((0, -.36, 1.85), (0, .36, 1.85), .28, 'black', n=28); [cyl((0, s * .34, 1.85), (0, s * .38, 1.85), .4, 'steel', n=28) for s in S2]; tube([(.28, 0, 1.85), (.3, 0, 1.4), (.3, 0, -.15)], .02, 'black'); cyl((.3, 0, 1.0), (.3, 0, 1.36), .26, 'gun', .34, n=26); box(-.6, .1, 1.7, .4, .6, .6, 'gun'); box(-.38, .1, 1.85, .02, .4, .26, 'screen')
    with at(.3, 0, -.5): cyl((0, 0, .1), (0, 0, .36), .1, 'steel', .05, n=18); cyl((0, 0, -.28), (0, 0, .1), .24, 'orange', .22, n=30); [box(.25 * math.cos(math.tau * k / 16), .25 * math.sin(math.tau * k / 16), -.1, .03, .04, .3, 'gun') for k in range(16)]; sph(0, 0, -.28, .24, 'black', .16, n=26); cyl((0, 0, -.46), (0, 0, -.42), .1, 'steel', n=16)
@model('sonobuoy', 2.4, az=-46, el=14)
def sonobuoy():
    """Packed tubes beside one that has opened: float, cable, hydrophone and drogue."""
    for i, (m, c) in enumerate((('jet', 'orange'), ('dlight', 'yellow'), ('jet', 'white'))):
        with at(-.75 + i * .3, .4, 0): cyl((0, 0, -.46), (0, 0, .46), .0625 * 1.4, m, n=22); cyl((0, 0, .38), (0, 0, .46), .092, c, n=22); cyl((0, 0, -.46), (0, 0, -.4), .092, 'gun', n=22); cyl((0, 0, .1), (0, 0, .14), .09, c, n=22)
    with at(.55, -.1, 0): sph(0, 0, .85, .16, 'orange', .12, n=22); cyl((0, 0, .95), (0, 0, 1.25), .008, 'gun', n=6); cyl((0, 0, .5), (0, 0, .74), .08, 'jet', n=20); tube([(0, 0, .5), (.04, 0, .1), (-.03, 0, -.25), (0, 0, -.55)], .012, 'black'); cyl((0, 0, -.1), (0, 0, .04), .2, 'cream', .06, n=14); cyl((0, 0, -.82), (0, 0, -.55), .075, 'gun', n=20); [box(.09 * math.cos(k * 1.57), .09 * math.sin(k * 1.57), -.68, .02, .02, .24, 'copper') for k in range(4)]; cyl((0, 0, -1.0), (0, 0, -.82), .02, 'black'); [cyl((0, 0, -1.02), (.22 * math.cos(k * 1.57 + .4), .22 * math.sin(k * 1.57 + .4), -1.05), .012, 'steel', n=6) for k in range(4)]
@model('sqq-32', 9, **T_)
def sqq32():
    """Two-part towed body: search array above, close-look array below."""
    winch(3.0, 'navy', 1.6, 1.0); [tube([(.6, s * .7, .1), (-.4, s * .6, 2.9)], .12, 'navy') for s in S2]; tube([(-.4, -.6, 2.9), (-.4, .6, 2.9)], .12, 'navy'); tube([(2.8, 0, 2.0), (-.4, 0, 2.9), (-2.2, 0, 1.9)], .05, 'black')
    with at(-2.4, 0, .9): body([(1.6, .06, .08, .35), (1.4, .3, .34, .35), (.7, .45, .5, .35), (-1.0, .4, .42, .35), (-1.7, .1, .12, .35)], 'yellow', 24); cyl((.55, 0, -.75), (.55, 0, -.1), .44, 'black', n=26); [box(.55 + .46 * math.cos(a), .46 * math.sin(a), -.42, .04, .08, .5, 'cer') for a in (math.radians(-90 + i * 18) for i in range(11))]; cross(-1.0, -1.7, -1.4, -1.8, .3, .55, .06, 'yellow', a0=0); tube([(.1, 0, .85), (.2, 0, 1.0)], .06, 'steel')
@model('aqs-20', 3.8, az=-50, el=14)
def aqs20():
    """Torpedo-shaped towed body with side-looking arrays."""
    fish(3.2, .2, 'yellow', 'gun', 0); [box(.05, s * .2, -.03, 1.5, .03, .12, 'black') for s in S2]; [box(.05, s * .215, -.03, 1.4, .012, .05, 'cer') for s in S2]; wings((-.05, -.35, .18, .02, .05), (-.15, -.38, .55, .0, .03), 'yellow'); cross(-1.05, -1.5, -1.3, -1.55, .1, .3, .035, 'yellow', a0=45); tube([(.25, 0, .18), (.32, 0, .42), (.9, 0, .9)], .02, 'black'); box(.25, 0, .22, .3, .06, .1, 'steel'); cyl((-1.0, 0, -.18), (-.7, 0, -.18), .05, 'glass')
@model('sonar-2093', 7.4, az=-46, el=12)
def s2093():
    """Lowered through a well in the hull on a cable, in stacked sections."""
    box(0, 0, 2.5, 5.4, 2.6, .16, 'rndeck'); cyl((0, 0, 2.2), (0, 0, 2.6), .9, 'gun', n=30); [tube([(x, s * .9, 2.6), (x * .3, s * .3, 4.4)], .1, 'rn') for x in (-1.1, 1.1) for s in S2]; cyl((-.05, -.35, 4.3), (-.05, .35, 4.3), .32, 'steel', n=26); tube([(0, 0, 4.0), (0, 0, .9)], .05, 'black'); box(-1.9, 0, 3.1, 1.0, 1.4, 1.0, 'rn')
    cyl((0, 0, .5), (0, 0, .95), .3, 'yellow', .12, n=28); cyl((0, 0, -.2), (0, 0, .5), .62, 'yellow', n=32); [box(.64 * math.cos(math.tau * k / 24), .64 * math.sin(math.tau * k / 24), .15, .04, .09, .5, 'black') for k in range(24)]; cyl((0, 0, -.75), (0, 0, -.2), .55, 'orange', n=32); cyl((0, 0, -1.3), (0, 0, -.75), .5, 'gun', n=32); [box(.52 * math.cos(math.tau * k / 18), .52 * math.sin(math.tau * k / 18), -1.02, .04, .1, .4, 'cer') for k in range(18)]; sph(0, 0, -1.3, .5, 'yellow', .3, n=28)
@model('sosus', 26, az=-44, el=22)
def sosus():
    """Hydrophones laid along the seabed and cabled to a shore station."""
    plan([(-13, -7), (13, -7), (13, 7), (-13, 7)], -1.6, -1.0, 'bed'); plan([(-13, -7), (-7.5, -7), (-6.0, 0), (-8.0, 7), (-13, 7)], -1.0, 2.0, 'bed'); plan([(-13, -7), (-8.6, -7), (-7.2, 0), (-9.0, 7), (-13, 7)], 2.0, 3.0, 'jungle'); box(-10.6, -1.0, 4.0, 3.6, 5.0, 2.0, 'bldg'); box(-10.6, -1.0, 5.1, 3.8, 5.2, .2, 'navyd'); [box(-8.78, -2.6 + i * 1.5, 4.1, .06, .7, .7, 'glass') for i in range(3)]; cyl((-11.6, 2.8, 3), (-11.6, 2.8, 8), .12, 'steel'); tube([(-8.6, .5, 3.0), (-6.6, .6, 1.4), (-5.2, .8, -.8), (-2, .9, -.8), (12, 0, -.8)], .16, 'black', 8)
    for i in range(9): x = -3.2 + i * 1.8; y = .9 - (x + 2) * .064; box(x, y, -.85, .9, .9, .3, 'steel'); cyl((x, y, -.7), (x, y, .3), .26, 'gun', n=16); sph(x, y, .3, .3, 'orange', n=16)
@model('sqq-89', 9, az=-38, el=26)
def sqq89():
    """Anti-submarine consoles with the sensors they combine: bow dome, towed array and helicopter link."""
    box(0, 0, -.1, 5.2, 6.6, .2, 'navyd'); box(-2.5, 0, 1.6, .2, 6.6, 3.2, 'ednavy')
    for i in range(3): y = (i - 1) * 2.0; box(-2.36, y, 2.1, .06, 1.8, 1.1, 'black'); [cyl((-2.33, y + s * .42, 2.1), (-2.31, y + s * .42, 2.1), .36, 'screen', n=22) for s in S2]
    for i in range(4):
        y = (i - 1.5) * 1.55; prism([(-.4, 0), (-.4, 1.5), (-.15, 1.5), (.1, .85), (.7, .75), (.7, 0)], y - .68, y + .68, 'steel')
        with at(-.02, y, 1.2, pitch=22): box(0, 0, 0, .04, 1.1, .56, 'panel'); [box(.03, 0, -.2 + k * .1, .01, .95, .025, 'screen') for k in range(5)]
        box(.4, y, .8, .4, .9, .05, 'black'); cyl((1.3, y, 0), (1.3, y, .45), .07, 'gun'); box(1.3, y, .5, .5, .5, .12, 'gun'); box(1.55, y, .85, .1, .5, .6, 'gun')
def subbow(m='sub', arr='sph', flank=1, G='red', rows=5):
    """Submarine bow with the casing removed over the main array."""
    body([(-6.5, 2.4, 2.4), (1.2, 2.4, 2.4)], m, 34); [cyl((x - .04, 0, 0), (x + .04, 0, 0), 2.43, 'subd', n=34) for x in (-4.5, -2.0, 1.15)]; cyl((1.2, 0, 0), (1.35, 0, 0), 2.3, 'steel', n=34)
    if arr == 'sph': sph(3.1, 0, -.3, 1.75, 'steel', n=34); [box(3.1 + 1.78 * math.cos(e) * math.cos(a), 1.78 * math.cos(e) * math.sin(a), -.3 + 1.78 * math.sin(e), .2, .22, .2, 'cer') for e in (-1.0, -.7, -.4, -.1, .2, .5, .8) for a in (math.radians(-150 + i * 15) for i in range(21))]
    else: cyl((2.9, 0, -1.3), (2.9, 0, 1.0), 1.5, 'steel', n=36); [box(2.9 + 1.55 * math.cos(math.tau * k / 30), 1.55 * math.sin(math.tau * k / 30), -1.05 + j * 2.0 / rows, .12, .24, 1.7 / rows, 'cer') for k in range(30) for j in range(rows)]
    [tube([(1.35, 2.1 * math.cos(a), 2.1 * math.sin(a)), (3.4, 1.95 * math.cos(a), 1.95 * math.sin(a)), (4.9, 1.0 * math.cos(a), 1.0 * math.sin(a)), (5.2, 0, 0)], .05, 'subd', 6) for a in (math.radians(20), math.radians(90), math.radians(160), math.radians(250), math.radians(290))]
    if flank: [box(-5.4 + i * 1.55, -2.42, -.3, 1.3, .14, 1.0, 'black') for i in range(flank)]; [box(-5.4 + i * 1.55, -2.5, -.3, 1.2, .03, .06, 'cer') for i in range(flank)]
    cyl((-4.6, 0, 2.3), (-4.6, 0, 2.7), .5, 'subd', n=20)
U_ = dict(az=-40, el=12); model('sonar-2076', 13, **U_)(lambda: subbow(flank=4)); model('skat', 13, **U_)(lambda: subbow('subd', 'cyl', 3, rows=6)); model('csu-90', 12.5, **U_)(lambda: subbow('sub', 'cyl', 2, rows=4))
model('p-70-radar', 24, az=-42, el=14)(_p70)

# ================= 圖鑑補完：瞄準／偵照光電莢艙與感測器 =================
POD = dict(az=-40, el=14)
def tgpod(l, d, m='white', bm='gun', win='glass', lug=1, tail='cone', wins=2, ball=1, faceted=0):
    """Targeting / nav pod: cylindrical body, gimballed nose turret with optical windows, top mounting lugs."""
    r = d / 2; X = lambda u: l * (.5 - u)
    cyl((X(.16), 0, 0), (X(.88), 0, 0), r, m, n=30)
    [cyl((X(u + .006), 0, 0), (X(u - .006), 0, 0), r * 1.02, 'gun', n=30) for u in (.34, .62)]  # joint rings
    if tail == 'cone': body([(X(.88), r * .96, r * .96), (X(1.0), r * .4, r * .4)], m, 24)
    else: cyl((X(.88), 0, 0), (X(.96), 0, 0), r, m, r * .72, n=26); cyl((X(.96), 0, 0), (X(1.0), 0, 0), r * .5, 'gun', n=20)
    cyl((X(.04), 0, 0), (X(.16), 0, 0), r, bm, n=30)  # rotating gimbal drum
    if ball:
        sph(X(.04), 0, 0, r * .98, bm, n=26)
        with at(X(.04), 0, 0, yaw=-16, pitch=8): cyl((r * .5, 0, 0), (r * .74, 0, 0), r * .66, win, n=24)  # main window, angled
    elif faceted:
        body([(X(.16), r * .96, r * .96), (X(.02), r * .74, r * .74), (X(-.04), r * .4, r * .4)], bm, 10)
        with at(X(.02), 0, 0, yaw=-18): box(r * .6, 0, 0, r * .5, r * .9, r * .9, win)
    for k in range(wins):
        a = .6 + k * 1.4; box(X(.11), r * .66 * math.cos(a), r * .66 * math.sin(a), .05, r * .3, r * .3, win)  # side apertures
    if lug: box(X(.5), 0, r + .12, l * .3, r * .3, .14, 'gun'); [box(X(u), 0, r + .05, .1, r * .42, .12, 'gun') for u in (.36, .64)]
p = lambda i, l, d, **k: model(i, l, **POD)(lambda: tgpod(l, d, **k))
p('litening', 2.2, .4, m='white', tail='cone')
p('sniper', 2.52, .3, m='cream', tail='flat', bm='steel')
p('damocles', 2.5, .35, m='white', tail='cone')
p('lantirn', 2.0, .3, m='jet', tail='flat', wins=3)
p('nite-hawk', 1.9, .38, m='white', tail='cone')
p('pave-spike', 3.7, .3, m='white', tail='cone', bm='white')
p('atflir', 1.83, .33, m='cream', tail='flat', bm='steel')
p('tiald', 2.9, .3, m='white', tail='cone')

@model('tads-pnvs', 1.4, **POD)
def tads_pnvs():
    """Apache nose: TADS day/night turret below, PNVS night-vision turret above, both rotating."""
    box(-.5, 0, .2, .5, .8, .7, 'army')  # mount to airframe
    with at(.0, 0, .55):  # PNVS (upper, smaller)
        cyl((0, 0, 0), (0, 0, .18), .2, 'gun', n=22); sph(0, 0, .22, .22, 'gun', n=20)
        with at(.0, 0, .22, pitch=10): cyl((.14, 0, 0), (.2, 0, 0), .13, 'glass', n=18)
    with at(.1, 0, -.15):  # TADS (lower, larger, two windows side by side)
        cyl((0, s if 0 else 0, 0), (0, 0, 0), .3, 'gun') if 0 else None
        sph(0, 0, 0, .34, 'gun', n=24)
        for y, rr, mm in ((-.16, .14, 'glass'), (.16, .1, 'screen')): 
            with at(0, y, 0, yaw=-14): cyl((.24, 0, 0), (.32, 0, 0), rr, mm, n=16)
        box(0, 0, -.34, .5, .6, .14, 'gun')

@model('eots', 1.6, **POD)
def eots():
    """F-35 EOTS: a multi-faceted sapphire window in a chin housing."""
    body([(.7, .34, .3), (.2, .52, .46), (-.5, .54, .48), (-.8, .36, .32)], 'jetd', 20)  # faired housing
    box(-.75, 0, .3, .2, .7, .6, 'gun')  # bulkhead to fuselage
    with at(.35, 0, -.18):  # faceted transparent window (7 facets)
        for k in range(5):
            a = -1.0 + k * .5; box(.16 * math.cos(a), .0, -.16 * abs(math.sin(a)) - .02, .16, .34, .14, 'glass')
        body([(.34, .2, .1), (.0, .42, .26), (-.3, .36, .2)], 'glass', 14)

@model('osf', 1.3, **POD)
def osf():
    """Rafale OSF: two sensor balls (IRST and TV) on a base ahead of the canopy."""
    box(-.2, 0, -.1, .7, .7, .3, 'jetd')
    for x, rr, mm in ((.45, .24, 'glass'), (-.05, .2, 'canopy')):
        cyl((x, 0, .0), (x, 0, .16), rr * .9, 'gun', n=22); sph(x, 0, .2, rr, 'gun', n=22)
        with at(x, 0, .2, pitch=6): cyl((rr * .5, 0, 0), (rr * .7, 0, 0), rr * .6, mm, n=18)

@model('pirate', 1.2, **POD)
def pirate():
    """Typhoon PIRATE IRST: a faceted sensor head with flat windows on a side mount."""
    body([(.5, .28, .3), (.1, .42, .44), (-.4, .4, .42), (-.6, .24, .26)], 'jetd', 18)
    box(-.58, 0, 0, .18, .6, .6, 'gun')
    with at(.28, 0, 0, yaw=-20, pitch=8):
        box(.18, 0, 0, .1, .5, .5, 'glass'); [box(.2, y, z, .06, .18, .18, 'screen') for y, z in ((-.18, .14), (.18, -.14))]

@model('das', 1.0, **POD)
def das():
    """AN/AAQ-37 DAS: one of six distributed flush IR apertures, a faceted window in a flat plate."""
    box(0, 0, 0, .18, .8, .8, 'stealth')  # skin panel
    with at(.1, 0, 0):
        body([(.1, .26, .26), (.0, .34, .34), (-.02, .3, .3)], 'gun', 8)  # bezel
        box(.12, 0, 0, .05, .42, .42, 'glass')  # faceted window
        [box(.14, y * .18, z * .18, .02, .14, .14, 'screen') for y in (-1, 1) for z in (-1, 1)]

@model('tarps', 4.6, az=-42, el=16)
def tarps():
    """TARPS reconnaissance pod: long pod with camera stations and downward optical windows."""
    r = .34; X = lambda u: 4.6 * (.5 - u)
    body([(X(.0), r * .4, r * .4), (X(.08), r * .9, r * .9), (X(.9), r, r), (X(1.0), r * .5, r * .5)], 'jet', 26)
    [cyl((X(u + .006), 0, 0), (X(u - .006), 0, 0), r * 1.02, 'gun', n=26) for u in (.34, .6)]
    for u, w in ((.22, 'glass'), (.5, 'glass'), (.78, 'screen')):  # camera windows on the belly
        box(X(u), 0, -r * .88, r * .5, r * .9, r * .3, w)
    box(X(.5), 0, r + .1, 1.4, r * .3, .14, 'gun'); [box(X(u), 0, r + .04, .1, r * .4, .12, 'gun') for u in (.36, .64)]  # lugs
