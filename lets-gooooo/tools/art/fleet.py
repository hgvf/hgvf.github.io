"""Surface ships of every navy, one line per class. Length and beam come from data/weapons/<id>.json, so drawings stay to scale with the spec table.

A line is a list of items separated by ';'. Positions are fractions of the hull: 0 = stern, 1 = bow. Things stack: each item stands on whatever is already there.
  b u0 u1 w h      deckhouse, w = fraction of the beam, h = metres        d ...    the same, always from the main deck
  br u0 u1 w h     bridge with windows                                    hg ...   hangar with a door facing aft
  tow u0 u1 w h    closed mast                                            f ...    funnel     2f ... pair of funnels
  lat u h [w]      lattice mast     pole u h   pole mast                  fl u0 u1 helicopter deck
  v u0 u1 w        vertical launcher   rv u0 u1 n [y]  round launcher lids   pa u0 u1 w z  four array faces, z metres above the deck
  <gear>[@scale][:height] u [y] [yaw]   one piece from GEAR; a leading 2 puts one on each side"""
import json, os
from kit import *
import kit
import gear as g
from land_air import S2
from ships import Ship, MODELS as OLD, line, jetp, ski, CV
import ships
MODELS = {}; DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'weapons')
kit.MAT.update({'chn': ('a3acb0', .08, .7, 0), 'jsdf': ('7d878b', .12, .7, 0), 'sov': ('7f8e96', .12, .7, 0), 'pale': ('9ba5a9', .1, .7, 0), 'ijn': ('6c7376', .14, .75, 0), 'blue': ('2b5a94', .06, .6, 0), 'cgred': ('b8342a', .08, .6, 0), 'green2': ('4d7a5a', .1, .8, 0), 'reddeck': ('8c4a3a', .15, .9, 0)})
def dims(i): s = json.load(open(f'{DATA}/{i}.json'))['specs']; return s['length_ship_m']['value'], s['beam_m']['value']

# ---------- gear that gear.py lacks ----------
def tur(n, l=7, w=6, h=2.6, bl=7, r=.2, m='navy', sp=1.5):
    ring_ = min(w, l) * .42; cyl((0, 0, 0), (0, 0, .5), ring_, 'navyd', n=24); rings(m, [[(-l * .5, -w * .36, .4), (-l * .3, -w / 2, .4), (l * .3, -w / 2, .4), (l * .5, -w * .38, .4), (l * .5, w * .38, .4), (l * .3, w / 2, .4), (-l * .3, w / 2, .4), (-l * .5, w * .36, .4)], [(-l * .48, -w * .34, h), (-l * .28, -w * .46, h), (l * .1, -w * .46, h * .98), (l * .28, -w * .34, h * .9), (l * .28, w * .34, h * .9), (l * .1, w * .46, h * .98), (-l * .28, w * .46, h), (-l * .48, w * .34, h)]])
    [g.barrel(bl, r, 9, h * .62, l * .4, y=(k - (n - 1) / 2) * sp, sleeve=.3) for k in range(n)]
def arm(n=2, l=5.2, r=.2, m='navy'):
    cyl((0, 0, 0), (0, 0, .5), 1.7, 'navyd', n=22); cyl((0, 0, .5), (0, 0, 1.9), .75, m); box(0, 0, 2.1, 1.3, 2.0 if n > 1 else .9, 1.0, m)
    with at(0, 0, 2.2, pitch=14): [(box(.4, y, 0, l * .75, .24, .3, 'navyd'), g.missile_small(l, r) if y == 0 else g.at_missile(.4, y, .42, l, r)) for y in ((-1.1, 1.1) if n > 1 else (0,))]
def rbu(n=12):
    g.ring(1.0, .4); box(-.1, 0, .9, .7, 1.4, .9, 'navyd')
    with at(0, 0, 1.6, pitch=22): [cyl((-.9, math.cos(a) * .85, math.sin(a) * .6), (.9, math.cos(a) * .85, math.sin(a) * .6), .17, 'navyd', n=8) for a in [math.radians(-25 + 230 * i / (n - 1)) for i in range(n)]]
def asroc():
    g.ring(1.4, .5); box(-.2, 0, 1.1, 2.0, 3.0, 1.2, 'navyd')
    with at(0, 0, 2.3, pitch=10): [(box(0, (j - 1.5) * .95, i * 1.05, 4.6, .86, .96, 'navy'), box(2.32, (j - 1.5) * .95, i * 1.05, .06, .6, .7, 'gun')) for i in (0, 1) for j in range(4)]
def crot(m='navy'):
    g.ring(1.0, .5); cyl((0, 0, .4), (0, 0, 1.6), .5, m); box(0, 0, 1.9, .9, 1.0, 1.0, m); cyl((.45, 0, 2.7), (.8, 0, 2.7), .5, 'cream')
    with at(0, 0, 1.9, pitch=6): [cyl((-1.4, y, z), (1.4, y, z), .24, m, n=10) for y in (-1.25, -.75, .75, 1.25) for z in (-.28, .28)]
def cans(n=4, l=6, r=.42, m='navyd', pitch=14, sq=False, rows=2, cap='gun'):
    """Slanted launch canisters: n side by side in rows."""
    c = max(1, n // rows); d = r * 2.25
    box(0, 0, .35, l * .5, c * d, .6, 'navyd')
    with at(0, 0, .8 + r, pitch=pitch):
        for i in range(c):
            for j in range(rows):
                y, z = (i - (c - 1) / 2) * d, j * d
                if sq: box(0, y, z, l, r * 2, r * 2, m); box(l / 2, y, z, .08, r * 1.6, r * 1.6, cap)
                else: cyl((-l / 2, y, z), (l / 2, y, z), r, m, n=14); cyl((l / 2, y, z), (l / 2 + .15, y, z), r * .8, cap, n=14); [cyl((l * q, y, z), (l * q + .25, y, z), r * 1.1, 'navy', n=14) for q in (-.35, .1, .4)]
def fregat():
    cyl((0, 0, -.4), (0, 0, 1.0), .5, 'navyd')
    with at(.5, 0, 2.3, pitch=20): g.grid_ant(4.4, 3.0, 8, curve=.4); box(-.25, 0, 0, .12, 4.2, 2.8, 'navyd')
    with at(-.6, 0, 2.1, yaw=180, pitch=20): g.grid_ant(4.0, 2.2, 6, curve=.4); box(-.25, 0, 0, .12, 3.8, 2.0, 'navyd')
def topsail():
    cyl((0, 0, -.4), (0, 0, 1.4), .8, 'navyd')
    with at(.6, 0, 4.6, pitch=14): g.grid_ant(7.0, 6.2, 12, curve=.9); box(-.3, 0, 0, .2, 6.4, 5.6, 'navyd')
def smartl(): cyl((0, 0, -.6), (0, 0, 1.4), 1.0, 'navyd'); box(0, 0, 3.4, 1.7, 8.2, 3.9, 'gun'); box(.9, 0, 3.4, .12, 7.6, 3.3, 'black'); box(-.9, 0, 3.4, .5, 5.0, 2.4, 'navyd')
def bar(w=6, h=1.6): cyl((0, 0, -.4), (0, 0, .9), .45, 'navyd'); box(.1, 0, 1.0 + h / 2, .5, w, h, 'navyd'); box(.4, 0, 1.0 + h / 2, .1, w * .92, h * .8, 'gun')
def yagi(): cyl((0, 0, -.4), (0, 0, 1.2), .4, 'navyd'); [cyl((-.8, y, z), (2.6, y, z), .1, 'navyd', n=6) for y in (-3, -1, 1, 3) for z in (1.4, 3.2)]; [cyl((.2, -3.4, z), (.2, 3.4, z), .12, 'navyd', n=6) for z in (1.4, 3.2)]; [cyl((x, y, .7), (x, y, 3.9), .07, 'navyd', n=5) for y in (-3, -1, 1, 3) for x in (.6, 1.6, 2.5)]
def ball(r=2.6, m='cream'): cyl((0, 0, -.6), (0, 0, r * .5), r * .62, 'navyd', n=22); sph(0, 0, r * 1.25, r, m, n=20)
def apar():
    rings('navy', [[(x * a, y * a, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for a, z in ((3.0, -.4), (2.4, 5.0))])
    for y in (0, 90, 180, 270):
        with at(yaw=y): box(2.75, 0, 2.6, .25, 3.0, 3.2, 'gun')
def kdish(r=2.2, el=20):
    cyl((0, 0, -.2), (0, 0, r * .8), r * .3, 'navyd'); box(-.1, 0, r * 1.05, r * .5, r * 1.1, r * .6, 'navyd')
    with at(.2, 0, r * 1.35, pitch=el): dish(r, 'cream')
def ras(h=13, w=5.4, m='navy'):
    [cyl((0, k * w, 0), (0, k * w, h), .5, m, n=10) for k in S2]; box(0, 0, h - .6, 1.1, w * 2 + 1.4, 1.1, m); box(0, 0, h * .62, .7, w * 2, .7, m)
    for k in S2: tube([(0, k * w, h * .82), (0, k * (w + 5), h * .98)], .3, m); cyl((0, k * (w + 1), 1.4), (0, k * (w + 1), 2.6), .6, 'navyd', n=12)
def king(h=15, l=11, m='cream'): cyl((0, 0, 0), (0, 0, h), .62, m, .42, n=12); [tube([(0, 0, 2.2), (x, 0, h * .8)], .3, m) for x in (l, -l)]; [tube([(0, 0, h - .3), (x, 0, h * .8)], .1, 'navyd') for x in (l, -l)]
def jib(h=5, l=12, m='yellow', el=24): cyl((0, 0, 0), (0, 0, h), .9, m, n=16); box(-.3, 0, h + .8, 2.8, 2.2, 1.8, m); q = math.radians(el); tube([(.6, 0, h + 1.2), (l * math.cos(q), 0, h + 1.2 + l * math.sin(q))], .42, m); tube([(0, 0, h + 3.2), (l * .7 * math.cos(q), 0, h + 1.6 + l * .7 * math.sin(q))], .12, 'gun')
def aframe(h=7, w=4, m='yellow'): [tube([(1.2, k * w, 0), (-1.8, k * w * .9, h)], .42, m) for k in S2]; cyl((-1.8, -w * .9, h), (-1.8, w * .9, h), .42, m, n=10)
def drum(w=3.4, r=1.0, m='copper'): cyl((0, -w / 2, r), (0, w / 2, r), r, m, n=20); [cyl((0, k * w / 2 - .1, r), (0, k * w / 2 + .1, r), r * 1.3, 'navyd', n=20) for k in S2]
def mine(): sph(0, 0, .75, .6, 'black', n=12); box(0, 0, .15, 1.2, .9, .3, 'gun')
def ags(): blk(-4.6, 4.2, 5.2, 0, 3.2, 'navyd', f=2.4, b=.8, s=1.1); box(1.6, 0, 1.9, 5.0, .7, .7, 'navyd')
def lcm(): blk(-9, 8, 5.4, 0, 1.8, 'navyd', f=-1); box(-1, 0, 1.9, 12, 3.6, .1, 'gun'); blk(-8.4, -5.6, 3, 1.8, 3.8, 'navy')
def rhib(): body([(-3.4, 1.0, .5, .6), (2, 1.0, .5, .6), (3.6, .2, .3, 1.0)], 'gun', 12); box(-.4, 0, 1.4, .8, .8, 1.0, 'navy')
def helo(m='jetd'): body([(4, .2, .2, 1.7), (3, 1.0, 1.0, 1.7), (-1, 1.1, 1.1, 1.8), (-3, .4, .5, 2.2), (-8, .2, .3, 2.6)], m, 12); body([(3.7, .1, .1, 1.9), (3, .7, .7, 2.0), (1.6, .3, .5, 2.6)], 'glass', 10); fin((-7, -8.2, 0, 2.6, .3), (-7.8, -8.6, 0, 4.4, .2), m); cyl((0, 0, 2.8), (0, 0, 3.5), .3, 'gun'); [tube([(0, 0, 3.5), (7 * math.cos(a), 7 * math.sin(a), 3.4)], .14, 'gun', 5) for a in (.5, 2.07, 3.64, 5.2)]
L_ = lambda f, *a, **k: (lambda: f(*a, **k))
GEAR = {k: getattr(g, v) for k, v in dict(mk45='mk45', mk42='mk42', mk75='mk75', o127='oto127c', lw127='oto127lw', mk8='mk8', b57='bofors57', ak130='ak130', fr100='fr100', ak176='ak176', five='five_in', mk6='mk6', mg='oerlikon', oer35='oerlikon35', ak230='ak230', mil='millennium', phx='phalanx', gk='goalkeeper', ak630='ak630', b40='bofors40', three='three_in', ram='ram21', mk29='mk29', mk13='mk13', seacat='seacat', sw='seawolf6', limbo='limbo', tt='mk32_tubes', tt4='tt4', harp='harpoon_quad', nsm='nsm_quad', exo='exocet_box', c802='c802_box', gab='gabriel_box', styx='styx_box', stir='stir', spg='spg62', spg60='spg60', t910='t910', dir='director', ds='dome_small', nav='nav_radar', sps49='sps49', sps40='sps40', art='artisan', d3='dome3d', t967='t967', t993='t993', t992='t992', t965='t965', t909='t909', t901='t901', band='band_stand', d3f='dome3f', bdish='dish_big', crane='crane', slug='seaslug', dart='seadart_launcher').items()}
GEAR.update(t1=L_(tur, 1, 5, 3.4, 2.5, 5.6, .15), t2=L_(tur, 2, 5.4, 4.6, 2.6, 5.6, .14, sp=1.5), t3=L_(tur, 3, 7, 6.4, 2.7, 7.4, .2, sp=1.6), t26=L_(tur, 2, 6.6, 5.4, 2.8, 7.2, .19, sp=1.9), t2o=L_(tur, 2, 4.6, 4.0, 2.4, 5.4, .13, sp=1.3), arm=arm, arm1=L_(arm, 1), rbu=rbu, asroc=asroc, crot=crot, fregat=fregat, topsail=topsail, smartl=smartl, bar=bar, bar2=L_(bar, 8, 2.4), yagi=yagi, ball=ball, apar=apar, kdish=kdish, ras=ras, king=king, jib=jib, aframe=aframe, drum=drum, mine=mine, ags=ags, lcm=lcm, rhib=rhib, helo=helo,
    cans4=L_(cans, 4), cans2=L_(cans, 2), cans2w=L_(cans, 2, rows=1), cans3=L_(cans, 3, rows=1), cans1=L_(cans, 1, rows=1), box4=L_(cans, 4, sq=True, r=.5, l=5.2), box2=L_(cans, 2, sq=True, r=.5, l=5.2, rows=1), box1=L_(cans, 1, sq=True, r=.6, l=5.4, rows=1), big4=L_(cans, 4, 10, .95), big4f=L_(cans, 4, 11, 1.0, rows=1, pitch=8), big2=L_(cans, 2, 10.5, 1.0, rows=2), big3=L_(cans, 3, 8.8, .85, rows=1), big2h=L_(cans, 2, 9.6, .8), hy3=L_(cans, 3, 7.2, .9, rows=1, sq=True, pitch=9))
AFT = {'crane', 'jib', 'ras', 'king', 'aframe', 'drum', 'mine', 'nav', 'ds', 'ball', 'band', 'sps49', 'sps40', 'smartl', 'fregat', 'topsail', 'bar', 'bar2', 'yagi', 'd3', 't967', 't992', 't993', 't965', 'apar', 'art', 'lcm', 'rhib', 'helo', 'kdish'}  # always face forward unless told otherwise

class Fleet(Ship):
    def __init__(s, L, B, hull, **k):
        sh = []
        for p in hull.split():
            u, h = p.split(':'); u = float(u); h = [float(x) for x in h.split('|')]; sh += [(u, h[0])] + [(u + .006, x) for x in h[1:]]
        s.top = []; super().__init__(L, B, sh, **k)
    def roof(s, u, y=0): return max([s.z(u)] + [z for a, b, z, c, w in s.top if a <= u <= b and abs(y - c) <= w])
    def item(s, t):
        o, *a = t.split(); n = [float(x) for x in a if x[0] in '-.0123456789']; m = next((x for x in a if x[0] not in '-.0123456789'), None)
        if o in ('b', 'd', 'br', 'hg', 'tow', 'f', '2f'):
            u0, u1, w, h = n[:4]; c = (u0 + u1) / 2; base = s.roof(c) if o != 'd' else s.z(c); r = base - min(s.z(u0), s.z(u1)) if o[-1] != 'f' else base - s.z(c); y = n[4] if len(n) > 4 else 0; q = min(1, s.L / 90)
            low = min(s.roof(u0 + (u1 - u0) * k / 6, y) for k in range(7)) if o != '2f' else base
            if o != 'd' and low < base - .4: s.blk(u0, u1, w, low - min(s.z(u0), s.z(u1)), r + .3, m, i=0, y=y * s.B)
            if o == 'br': s.bridge(u0, u1, w, r, r + h, f=1.4 * q, i=.6 * q, m=m)
            elif o in ('f', '2f'):
                for k in S2 if o == '2f' else (0,):
                    with at(0, k * s.B * (y or .27), 0): s.funnel(u0, u1, w, r, r + h, m=m, b=1.4 * q)
            elif o == 'tow': s.blk(u0, u1, w, r, r + h, m, f=min(2.4, (u1 - u0) * s.L * .26), b=min(1.8, (u1 - u0) * s.L * .2), i=min(1.8, w * s.B * .22))
            else:
                s.blk(u0, u1, w, r, r + h, m, f=.8 * q, b=.3 * q, i=.5 * q, y=y * s.B)
                if o == 'hg': s.blk(u0 - .003, u0 + .002, min(.42, w * .6), r + .3, r + h * .8, 'gun')
            s.top += [(u0, u1, base + h, k * (y or .27) if o == '2f' else 0 if o == 'f' else y, w / 2 + .01) for k in (S2 if o == '2f' else (1,))]
        elif o == 'lat': base = s.roof(n[0]); d = base - s.z(n[0]); w = n[2] if len(n) > 2 else n[1] * .16; s.lat(n[0], d, d + n[1], w, w * .32, bays=max(3, int(n[1] / 3))); s.yard(n[0], base, n[1]); s.top.append((n[0] - .004, n[0] + .004, base + n[1], 0, .05))
        elif o == 'pole': base = s.roof(n[0]); d = base - s.z(n[0]); s.pole(n[0], d, d + n[1], max(n[1] * .03, kit.MINR * 1.5), m or 'navyd'); s.yard(n[0], base, n[1]); s.top.append((n[0] - .004, n[0] + .004, base + n[1], 0, .05))
        elif o == 'fl': s.flight(n[0], n[1], .8, s.roof((n[0] + n[1]) / 2) - s.z(n[0]) + .06)
        elif o == 'v': d = s.roof((n[0] + n[1]) / 2) - s.z(n[0]); s.vls(n[0], n[1], n[2], d + .5)
        elif o == 'rv':
            for i in range(int(n[2])):
                u = n[0] + (n[1] - n[0]) * i / max(1, n[2] - 1)
                for k in S2 if len(n) > 3 else (0,):
                    with at(s.x(u), k * s.B * (n[3] if len(n) > 3 else 0), s.roof(u)): cyl((0, 0, 0), (0, 0, .55), 1.25, 'navyd', n=20); cyl((0, 0, .55), (0, 0, .75), .4, 'gun', n=12)
        elif o == 'pa':
            z = s.z(n[0]) + n[3]; r = min(1.9, s.B * .1)
            for x, yw in ((s.x(n[1]) - r * .9, 45), (s.x(n[0]) + r * .9, 135)):
                for k in S2:
                    with at(x, k * (n[2] * s.B / 2 - r * .45), z, yaw=k * yw, pitch=8): cyl((-4, 0, 0), (-.95, 0, 0), r, 'navyd', n=8); cyl((-.97, 0, 0), (-.85, 0, 0), r * .84, m or 'cream', n=8)
        elif o == 'p': s.ports(n[0], n[1], n[2] if len(n) > 2 else -2.2, 4.5 if s.L > 70 else 3)
        elif o == 'boats': s.boats(n[0], n[1], n[2] if len(n) > 2 else .42, max(3.6, min(8, s.L * .055)), m or 'orange')
        elif o == 'rack': [cyl((s.x(.012 + i * 1.3 / s.L), k * s.B * .26, s.z(0) + .9), (s.x(.012 + i * 1.3 / s.L), k * s.B * .34, s.z(0) + .9), .4, 'gun', n=10) for i in range(5) for k in S2]
        elif o == 'mines': [s.gear('mine', n[0] + (n[1] - n[0]) * i / 9, k * .32, 0, 1, None) for i in range(10) for k in S2]
        elif o == 'rail': s.band(n[0], n[1], m or 'blue')
        elif o == 'stripe': s.stripe(n[0], n[1], m or 'blue')
        elif o == 'well': d = s.z(0); box(s.x(0) - .1, 0, d * .5, .3, s.B * n[0], d * .8, 'gun')
        elif o == 'cargo': [s.blk(n[0] + (n[1] - n[0]) * i / n[2], n[0] + (n[1] - n[0]) * (i + .8) / n[2], n[3], 0, n[4], m or 'navyd', i=.3) for i in range(int(n[2]))]
        else:
            two = o[0] == '2' and o[1:].split('@')[0].split(':')[0] in GEAR; o = o[1:] if two else o; o, _, h = o.partition(':'); o, _, k = o.partition('@'); k = float(k or 1); u = n[0]; h = float(h) if h else None
            if two:
                for q in S2: s.gear(o, u, q * (n[1] if len(n) > 1 else .34), q * (n[2] if len(n) > 2 else 75), k, h)
            else: s.gear(o, u, n[1] if len(n) > 1 else 0, n[2] if len(n) > 2 else (0 if u > .5 or o in AFT else 180), k, h)
    def gear(s, o, u, y, yaw, k, h):
        k *= 1.22 if s.L > 100 else 1.1
        with at(s.x(u), y * s.B, s.roof(u, y) if h is None else s.z(u) + h, yaw=yaw, s=k): GEAR[o]()
    def yard(s, u, z, h): w = min(4.6, h * .22); [cyl((s.x(u), -w * q, z + h * f), (s.x(u), w * q, z + h * f), max(h * .012, kit.MINR * .8), 'navyd', n=6) for f, q in ((.62, 1), (.82, .72))]
    def side(s, u, t):
        """Point on the hull side, t from 0 (waterline) to 1 (deck edge)."""
        q = min(1, s.L / 110); z = .7 * q + (s.z(u) - .7 * q) * t; w = .25 + .75 * t; return s.x(u) - .05 * s.L * (1 - w) * u ** 8, s.half(u, 0) + (s.half(u, 1) - s.half(u, 0)) * (w if w < 1 else 1), z
    def stripe(s, u, w, m, lean=.03):
        """Coast-guard slash on both bows."""
        for k in S2: P = [s.side(a, t) for t in (0, .5, 1) for a in (u + lean * t, u + w + lean * t)]; add(m, [(x, k * (y + .12), z) for x, y, z in P], [(0, 1, 3, 2), (2, 3, 5, 4)])
    def band(s, u0, u1, m, a=.72, b=.86):
        for k in S2: us = [u0 + (u1 - u0) * i / 12 for i in range(13)]; P = [s.side(u, t) for u in us for t in (a, b)]; add(m, [(x, k * (y + .1), z) for x, y, z in P], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(12)])
def build(L, B, hull, spec, cat=None, hb=None, extra=None, **k):
    """cat = side hulls: (beam, offset from the middle, height, length as a fraction of the ship, where the deck starts to narrow). hb = beam of the middle hull; 0 leaves it out."""
    if cat:
        b, y, h, q, nose = cat; D = float(hull.split()[0].split(':')[1].split('|')[0]); X = lambda u: (u - .5) * L; w = y + b / 2
        for c in S2:
            with at((q - 1) * L / 2, c * y, 0): Ship(L * q, b, [(0, h), (.8, h), (1, h + .2)], k.get('m', 'navy'), fine=.5, transom=.9)
        P = [(X(0), -w), (X(nose), -w), (X(.98 if not hb else nose + .12), -w * (.34 if not hb else .4)), (X(.98 if not hb else nose + .12), w * (.34 if not hb else .4)), (X(nose), w), (X(0), w)]; plan(P, h * .55, D - .05, k.get('m', 'navy')); plan(P, D - .05, D + .02, k.get('deck', 'deck'))
    if cat and not hb: keep = ships.add; ships.add = lambda *a: None
    s = Fleet(L, hb or B, hull, **k); s.B = B
    if cat and not hb: ships.add = keep
    [s.item(t.strip()) for t in spec.split(';') if t.strip()]; extra and extra(s); return s
def ship(ids, hull, spec, az=-50, el=17, L=None, B=None, **k):
    for i in ids.split():
        if not os.path.exists(f'{DATA}/{i}.json'): continue
        l, b = (L, B) if L and B else dims(i); b = B or b; l = L or l; k.setdefault('keel', min(1.4, l * .012))
        MODELS[i] = dict(fn=(lambda l=l, b=b: build(l, b, hull, spec, **k)), ids=[i], size=l, side='side', az=az, el=el, roll=0, plat=[])
def old(i, src):
    if os.path.exists(f'{DATA}/{i}.json'): MODELS[i] = dict(OLD[src], ids=[i], plat=[])

# ---------- flat tops ----------
class Isle(Fleet):
    """An invisible hull at deck height, so that an island is written with the same items as a ship; one beam = the width of the island."""
    def __init__(s, L, B, D, m): s.L, s.B, s.sheer, s.m, s.dk, s.top = L, B, [(0, D), (1, D)], m, 'flight', []
def flat(ids, D, hb, w, isles, spec='', ang=None, sk=None, bow=(.86, .86), lifts=(), air='', well=0, m='navy', dk='flight', open_bow=0, fwd=1, **k):
    """Carrier or helicopter ship. D deck height, hb beam of the hull, w (starboard, port) half widths of the deck, ang (where the angled deck ends, its half width),
    sk (height, length, starboard edge, port edge) ski-jump, isles [(distance to starboard, width, items)], lifts [(u, y, length, width)], air 'j|h u0 u1 n y yaw; ...', fwd = where the deck stops."""
    def fn(L):
        X = lambda u: (u - .5) * L; a, b = w; q = Ship(L * .97, hb, [(0, D - 2.4), (.8, D - 2.4), (1, D - 1.0 + open_bow)], m, dk, fine=.62, rake=.07, keel=min(2.4, L * .008), flare=.82)
        P = [(X(0), -a * .92), (X(0), b * .92)]
        P += [(X(.03), b)] if not ang else [(X(.10), b), (X(.16), ang[1] * .97), (X(ang[0] - .10), ang[1]), (X(ang[0]), b + (ang[1] - b) * .35), (X(ang[0] + .06), b)]
        P += [(X(fwd - .12), b), (X(fwd), b * bow[1]), (X(fwd), -a * bow[0]), (X(fwd - .12), -a), (X(.03), -a)]
        plan(P, D - 2.6, D - .2, m); plan(P, D - .2, D, dk)
        if sk: ski(X(fwd) - sk[1], X(fwd) + .3, sk[2], sk[3], D, sk[0], m)
        e = X(fwd) - (sk[1] if sk else 4)
        if ang:
            y = ang[1] - 8; line((X(.02), -2), (X(ang[0] - .02), y), .8, D + .1); line((X(.02), -min(a, 16)), (X(ang[0] + .05), y - 17), .8, D + .1); line((X(.2), 3), (e, 0), .6, D + .1, 'steel')
        else: line((X(.02), (b - a) / 2 + min(3, b * .2)), (e, (b - a) / 2 + min(3, b * .2)), .7, D + .1); [line((X(u), (b - a) / 2 + min(3, b * .2) - 3.6), (X(u), (b - a) / 2 + min(3, b * .2) + 3.6), .5, D + .1) for u in (.10, .22, .34, .46, .58, .70, .82)[:7 if not sk else 6]]
        for u, y, l, wd in lifts: [line(p1, p2, .5, D + .12, 'steel') for p1, p2 in (((X(u) - l / 2, y - wd / 2), (X(u) + l / 2, y - wd / 2)), ((X(u) + l / 2, y - wd / 2), (X(u) + l / 2, y + wd / 2)), ((X(u) + l / 2, y + wd / 2), (X(u) - l / 2, y + wd / 2)), ((X(u) - l / 2, y + wd / 2), (X(u) - l / 2, y - wd / 2)))]
        if well: box(-L * .485 - .1, 0, D * .3, .3, hb * well, D * .5, 'gun')
        for y, wi, it in isles:
            with at(0, -y, 0): i = Isle(L, wi, D, m); [i.item(t.strip()) for t in it.split(';') if t.strip()]
        i = Isle(L, hb, D, m); [i.item(t.strip()) for t in spec.split(';') if t.strip()]
        for t in air.split(';'):
            if not t.strip(): continue
            o, u0, u1, n, y, yw = t.split(); n = int(n)
            for j in range(n):
                with at(X(float(u0) + (float(u1) - float(u0)) * j / max(1, n - 1)), float(y), D, yaw=float(yw)): jetp(k=.9) if o == 'j' else helo('navyd')
    for i in ids.split():
        if os.path.exists(f'{DATA}/{i}.json'): l = k.get('L') or dims(i)[0]; MODELS[i] = dict(fn=(lambda l=l: fn(l)), ids=[i], size=l, side='side', az=-46, el=27, roll=0, plat=[])
flat('kuznetsov', 18, 38, (31, 25), [(28, 12, 'b .40 .555 1 8; b .42 .55 .94 6; f .425 .465 .8 6; br .49 .545 .9 5; tow .475 .53 .7 9; pa .475 .53 .7 27 navyd; band .50; lat .455 14; bar2 .455')], 'ak630:-2 .06 -.74 200; ak630:-2 .06 .62 160; ak630:-2 .93 .3 30', ang=(.70, 40), sk=(7, 34, -15, 17), bow=(.52, .62), lifts=((.60, -25, 16, 14), (.36, -25, 16, 14)), air='j .10 .30 5 -24 60; j .66 .78 3 -22 80; h .06 .06 1 6 0', m='sov')
flat('liaoning', 18, 38, (31, 25), [(28, 12, 'b .41 .555 1 8; b .42 .55 .94 6; f .43 .47 .8 6; br .49 .545 .9 5; tow .475 .53 .7 9; pa .475 .53 .7 24; pole .50 10; d3 .50; ds .54')], 'gk:-2 .05 -.7 200; gk:-2 .05 .62 160; ram:-2 .90 -.55; ram:-2 .90 .5', ang=(.70, 41), sk=(7, 34, -15, 17), bow=(.52, .62), lifts=((.60, -25, 16, 14), (.365, -25, 16, 14)), air='j .08 .30 6 -24 60; j .66 .78 3 -22 80', m='chn')
flat('shandong', 18, 38, (31, 25), [(28.4, 11, 'b .43 .555 1 8; b .435 .55 .92 5; f .44 .475 .74 6; br .49 .55 .96 5; tow .48 .54 .7 9; pa .48 .54 .72 22; pole .505 11; d3 .505; ds .54')], 'gk:-2 .05 -.7 200; gk:-2 .05 .62 160; ram:-2 .90 -.55; ram:-2 .90 .5', ang=(.70, 41), sk=(6, 34, -15, 17), bow=(.52, .62), lifts=((.60, -25, 16, 14), (.385, -25, 16, 14)), air='j .08 .34 7 -24 60; j .65 .78 4 -22 80', m='chn')
flat('fujian', 19, 40, (31, 26), [(28.6, 10, 'b .37 .455 1 8; b .372 .452 .92 5; f .378 .408 .72 6; br .41 .452 .96 5; tow .395 .448 .72 8; pa .395 .448 .76 21; pole .42 12; d3 .42; ds .447')], 'gk:-2 .05 -.7 200; gk:-2 .05 .62 160; ram:-2 .92 -.6; ram:-2 .92 .5', ang=(.66, 38), bow=(.7, .74), lifts=((.51, -25, 18, 14), (.315, -25, 18, 14)), air='j .06 .26 6 -25 60; j .57 .76 6 -24 80; j .86 .94 3 -12 125; h .30 .30 1 -14 60', m='chn')
flat('vikrant', 17, 34, (27, 22), [(24.6, 9, 'b .40 .54 1 8; f .41 .45 .74 9; b .46 .54 .92 5; br .49 .535 .94 5; tow .475 .525 .7 9; f .455 .475 .7 4; pole .50 9; smartl@.7 .50')], '', ang=(.68, 34), sk=(6, 32, -13, 15), bow=(.52, .66), lifts=((.60, -22, 10, 14), (.35, -22, 10, 14)), air='j .08 .30 5 -21 60; j .66 .76 3 -20 80; h .06 .06 1 6 0', m='pale')
flat('vikramaditya', 16, 33, (20, 17), [(18, 9, 'b .38 .62 1 7; f .43 .48 .8 9; b .49 .62 .92 5; br .56 .615 .94 5; tow .51 .56 .7 8; pole .53 9; topsail .53; d3f@.8 .40 0 180; ds .60')], '', ang=(.66, 31), sk=(5.4, 30, -11, 12), bow=(.56, .7), lifts=((.66, -10, 18, 10), (.28, -6, 18, 10)), air='j .06 .30 5 -14 60; j .68 .78 2 -14 80', m='pale')
flat('kiev-class', 15.5, 32, (17, 14), [(15, 10, 'b .38 .66 1 6; f .42 .49 .8 10; b .50 .66 .9 5; br .59 .655 .94 5; tow .53 .58 .7 12; topsail .555; fregat .48; d3f@.8 .39 0 180; d3f@.8 .63; band .52; t2o .37 0 180')], 't2o:-2 .885; arm:-2 .84; 2big2:-2 .80 .28 5; 2big2:-2 .745 .30 5; rbu:-1 .93 .2; rbu:-1 .93 -.2; ak630:-1 .70 .4 30; ak630:-2 .02 -.35 200', ang=(.68, 34), bow=(1, 1), lifts=((.60, -4, 18, 9), (.24, 2, 18, 9)), air='j .08 .34 6 -10 62; h .44 .50 2 8 20', m='sov', fwd=.71)
flat('moskva-class', 13.5, 26, (17, 17), [(0, 14, 'b .50 .66 1 5; hg .49 .50 .8 4; b .51 .65 .9 6; f .515 .56 .6 12; tow .565 .625 .7 12; topsail .60; fregat .535; br .61 .655 .9 5; d3f@.8 .64; band .575')], 'arm:-3 .715; arm:-3 .765; arm:-3 .82; rbu:-2 .92 .2; rbu:-2 .92 -.2; 2t2o:-5 .66 .42 60', bow=(1, 1), lifts=((.40, -7, 16, 6), (.40, 7, 16, 6)), air='h .08 .30 3 -8 0; h .12 .34 2 8 0', m='sov', fwd=.49)
flat('hyuga-class', 15.5, 26, (17, 16), [(12, 8.5, 'b .42 .68 1 6; f .44 .49 .8 9; b .52 .67 .92 6; br .60 .67 .94 5; f .52 .55 .7 6; tow .555 .60 .7 9; pa .555 .60 .72 25 cream; pole .578 9; nav .578; dir .65')], 'phx:0 .94 -.35; v .03 .07 .3; phx:-3 .01 .55 160', bow=(.7, .78), lifts=((.68, 1, 20, 10), (.27, 1, 20, 13)), air='h .12 .52 3 5 0', m='jsdf')
flat('izumo-class', 17, 31, (19, 19), [(14.4, 8.5, 'b .40 .64 1 6.5; f .41 .455 .8 9; b .49 .63 .92 6; f .495 .52 .7 7; br .565 .63 .94 5; tow .53 .58 .7 9; pa .53 .58 .72 25 cream; pole .553 9; nav .553; dir .61')], 'phx:0 .95 -.35; ram:0 .92 .42; phx:0 .015 .42 160; ram:0 .02 -.42 180', bow=(.8, .86), lifts=((.68, 1, 20, 13), (.34, -14, 15, 14)), air='h .10 .30 2 6 0; j .72 .84 2 -10 80; h .46 .62 2 7 0', m='jsdf')
flat('juan-carlos', 18.5, 32, (17, 15.5), [(12.4, 8, 'b .42 .62 1 7; f .45 .485 .8 7; f .50 .53 .8 7; b .54 .615 .92 5; br .56 .61 .94 4.4; tow .535 .56 .7 9; pole .548 10; ds .59; d3@1.2 .438')], '', sk=(6, 34, -4, 13), bow=(.5, .8), lifts=((.02, 0, 12, 14), (.70, -8, 17, 9)), air='j .06 .30 4 -9 60; h .36 .60 2 6 0', well=.6)
flat('canberra-class', 18.5, 32, (17, 15.5), [(12.4, 8, 'b .42 .62 1 7; f .45 .485 .8 7; f .50 .53 .8 7; b .54 .615 .92 5; br .56 .61 .94 4.4; tow .535 .56 .7 9; pole .548 10; d3 .548; ds .59')], '', sk=(6, 34, -4, 13), bow=(.5, .8), lifts=((.02, 0, 12, 14), (.70, -8, 17, 9)), air='h .10 .62 5 6 0', well=.6)
flat('tcg-anadolu', 18.5, 32, (17, 15.5), [(12.4, 8, 'b .42 .62 1 7; f .45 .485 .8 7; f .50 .53 .8 7; b .54 .615 .92 5; br .56 .61 .94 4.4; tow .535 .56 .7 10; smartl@.6 .548; ds .59')], 'phx:-2 .01 .52 170; ram:-2 .94 -.35; ram:-2 .01 -.5 180', sk=(6, 34, -4, 13), bow=(.5, .8), lifts=((.02, 0, 12, 14), (.70, -8, 17, 9)), air='h .10 .34 2 6 0; h .46 .62 2 6 0', well=.6, m='pale')
flat('cavour', 15.5, 28, (20, 15), [(14.5, 9, 'b .40 .64 1 7; f .43 .475 .8 8; b .50 .635 .92 5; f .53 .56 .7 7; br .58 .63 .94 4.6; tow .57 .61 .6 9; ball@1.1 .59; pole .50 14; smartl@.7 .455')], 'mk75:-1 .93 -.42; mk75:-1 .015 -.5 180; v .02 .05 .2', sk=(5, 30, -1, 13), bow=(.45, .86), lifts=((.68, -8, 18, 11), (.30, -13, 15, 14)), air='j .08 .26 4 -11 60; h .40 .60 2 6 0')
flat('trieste', 18, 33, (24, 18), [(18, 9.5, 'b .33 .43 1 7; f .35 .385 .8 9; tow .395 .425 .7 14; pa .395 .425 .72 20 cream; b .50 .62 1 7; b .505 .615 .9 5; f .515 .55 .8 7; br .57 .61 .94 4.6; tow .56 .60 .7 9; pa .56 .60 .74 22 cream; smartl@.6 .37')], 'mk75:-1 .94 -.55; 2mk75:-3 .01 .5 170', sk=(6, 34, 0, 15), bow=(.5, .84), lifts=((.25, -17, 15, 15), (.68, -17, 15, 15)), air='j .06 .20 3 -14 60; h .30 .62 3 7 0', well=.6)
flat('giuseppe-garibaldi', 11.5, 23, (15, 15), [(10.6, 8, 'b .34 .62 1 5.5; f .39 .44 .8 8; f .46 .50 .8 7; b .52 .615 .92 5; br .565 .61 .94 4; lat .52 12; bar2 .52; lat .43 8; sps49 .43; d3f@.6 .35 0 180')], 'mk29:-1 .93 0; mk29:-1 .02 -.3 180; b40:-2 .90 .5; b40:-2 .90 -.5; b40:-2 .01 0 180; styx:-3 .02 .5 170', sk=(3, 26, -6, 8), bow=(.55, .7), lifts=((.66, -4, 18, 10), (.28, -4, 18, 10)), air='j .06 .28 4 -9 60; h .40 .56 2 5 0')
flat('principe-de-asturias', 12.5, 22, (15, 14), [(10.5, 8, 'b .26 .47 1 5.5; f .29 .33 .8 7; f .345 .385 .8 7; b .40 .465 .92 5; br .42 .465 .94 4; lat .405 12; bar2 .405; ball .28')], 'gk:0 .01 .5 170; gk:0 .01 -.5 170; gk:0 .90 .5; gk:0 .90 -.5', sk=(5, 46, -11, 11), bow=(.85, .9), lifts=((.56, -3, 16, 9), (.01, 0, 14, 10)), air='j .06 .22 3 -9 60; h .32 .52 2 5 0; j .56 .60 1 -9 60')
flat('chakri-naruebet', 12.5, 21, (14.5, 13), [(10.5, 7, 'b .24 .44 1 5.5; f .27 .31 .8 7; f .325 .365 .8 6; b .38 .435 .92 5; br .40 .435 .94 4; lat .385 11; bar2 .385; dir .425')], '', sk=(5, 42, -10, 10), bow=(.85, .9), lifts=((.54, -3, 16, 9), (.02, 0, 14, 10)), air='h .10 .30 2 4 0; j .50 .60 2 -8 60')
flat('clemenceau-class', 15, 29, (22, 16), [(17, 8.5, 'b .46 .66 1 6; f .53 .575 .8 9; b .59 .655 .92 5; br .61 .65 .94 5; ball@1.3 .605; tow .575 .60 .6 6; pole .588 16; d3 .588; bar2 .49')], '2fr100:-3 .86 .55 20; 2fr100:-3 .06 .6 160', ang=(.68, 27), bow=(.5, .62), lifts=((.70, -13, 17, 13), (.45, -20, 16, 11)), air='j .06 .36 6 -15 60; j .78 .88 3 -9 100')
flat('audacious-class', 16, 33, (24, 20), [(20.4, 9, 'b .40 .66 1 6; f .46 .51 .8 10; b .54 .655 .92 6; br .60 .65 .94 5; t965@1.4 .42; ball@1.4 .635; lat .565 18; t992 .565')], '', ang=(.66, 29), bow=(.56, .66), lifts=((.72, -3, 16, 13), (.26, -3, 16, 13)), air='j .06 .36 7 -17 60; j .74 .90 4 -10 100', m='rn')
flat('midway-class', 16, 37, (28, 22), [(24, 9, 'b .44 .64 1 7; f .47 .53 .8 10; b .55 .635 .92 6; br .58 .63 .94 5; lat .545 20; sps49 .545; bar2 .50')], 'mk29:-3 .90 -.7; phx:-3 .04 -.75 180; phx:-3 .10 .7 160', ang=(.66, 38), bow=(.5, .64), lifts=((.72, -23, 18, 14), (.36, -23, 18, 14)), air='j .05 .33 8 -19 60; j .66 .92 6 -14 85')
flat('forrestal-class', 19, 39, (36, 28), [(31, 10, 'b .38 .50 1 8; b .385 .495 .92 6; f .40 .43 .7 8; br .455 .495 .94 5; tow .43 .46 .6 8; pole .445 18; bar2 .445; sps49 .48')], 'mk29:-4 .92 -.7; phx:-4 .02 .7 170; mk29:-4 .02 -.7 180', ang=(.66, 40), bow=(.42, .56), lifts=((.62, -29, 21, 14), (.35, -29, 21, 14), (.25, -29, 21, 14)), air='j .04 .32 8 -26 60; j .54 .70 5 -26 85; j .80 .95 4 -11 125; j .74 .90 4 12 -125')
flat('kitty-hawk-class', 19, 39, (37, 28), [(31, 10, 'b .32 .43 1 8; b .325 .425 .92 6; f .335 .365 .7 8; br .385 .425 .94 5; tow .36 .39 .6 8; pole .375 18; bar2 .375; sps49 .41'), (30, 7, 'lat .265 26; bar2 .265')], 'mk29:-4 .92 -.7; phx:-4 .02 .7 170; mk29:-4 .02 -.7 180', ang=(.66, 39), bow=(.42, .56), lifts=((.62, -30, 21, 14), (.50, -30, 21, 14), (.22, -30, 21, 14)), air='j .03 .20 5 -26 60; j .46 .72 8 -26 85; j .80 .95 4 -11 125; j .74 .90 4 12 -125')
def e65(b=19.4):
    with at(0, 0, 0): blk(-9, 9, 11, 0, 8, 'navy', f=1, b=1); blk(-9.5, 9.5, 18, 8, 17, 'navy', f=.8, b=.8, s=.8); blk(-9.8, 9.8, 18.4, 13.6, 15.2, 'glass'); [(box(k * 9.7, 0, 11, .3, 11, 4, 'gun'), box(0, k * 9.2, 11, 11, .3, 4, 'gun')) for k in S2]; blk(-5, 5, 9, 17, 22, 'navy', f=1.4, b=1.4, s=1.4); cyl((0, 0, 22), (0, 0, 37), .8, 'navyd', .4); cyl((0, -5, 30), (0, 5, 30), .3, 'navyd')
GEAR['e65'] = e65
flat('enterprise-cvn65', 19.5, 40.5, (37, 29), [(29, 10, 'e65 .40; bar2 .43')], 'mk29:-4 .92 -.7; phx:-4 .02 .7 170; mk29:-4 .02 -.7 180', ang=(.66, 40), bow=(.42, .56), lifts=((.60, -30, 21, 14), (.50, -30, 21, 14), (.28, -30, 21, 14)), air='j .03 .24 7 -27 60; j .48 .72 8 -26 85; j .80 .95 4 -11 125; j .74 .90 4 12 -125')
flat('ulyanovsk', 18.5, 40, (34, 27), [(29.5, 11, 'b .37 .47 1 8; b .375 .465 .94 6; br .42 .465 .92 5; tow .395 .445 .7 10; pa .395 .445 .74 27 navyd; band@1.2 .42; pole .455 7; bar2 .38')], 'ak630:-2 .06 -.74 200; ak630:-2 .06 .62 160', ang=(.68, 42), sk=(6, 34, -15, 17), bow=(.52, .62), lifts=((.53, -27, 18, 14), (.31, -27, 18, 14), (.25, 34, 18, 12)), air='j .06 .27 6 -26 60; j .58 .78 6 -24 80; h .10 .10 1 6 0', m='sov')
flat('yorktown-class', 16.5, 25, (13, 13.5), [(13.5, 6.5, 'b .46 .62 1 6; f .465 .535 .84 13; b .55 .615 .9 6; br .57 .61 .94 4; lat .553 15; bar .553; dir .60'), (13.4, 5, '2t2o@.7 .66 .1 20; five .69 .1; five .43 .1 180; t2o@.8 .44 .1 180')], '2five:-3 .88 .5 40; 2five:-3 .06 .5 140; 2b40:-3 .78 .55 60; 2b40:-3 .25 .55 100', bow=(.72, .72), lifts=((.80, 0, 14, 14), (.46, 0, 14, 14), (.20, 0, 14, 14)), air='j .04 .30 6 4 0; j .06 .32 6 -5 0', dk='flight')
def ijnf(): [tube([(0, 0, -1), (0, -4.5, .4), (-3, -8, -4)], 1.5, 'ijn')]; cyl((-3, -8, -4), (-3.4, -8.4, -4.8), 1.6, 'black', n=16)
GEAR['ijnf'] = ijnf
flat('shokaku-class', 14.5, 26, (14, 14), [(14.2, 6, 'b .60 .66 1 4; br .61 .655 .94 4; dir .645; pole .625 14; bar@.8 .625'), (12, 6, 'ijnf .53; ijnf .565')], '2t2o:-3 .86 .5 30; 2t2o:-3 .30 .5 100; 2t2o:-3 .10 .5 140; 2b40:-3 .74 .52 70; 2b40:-3 .42 .52 100', bow=(.62, .62), lifts=((.80, 0, 13, 14), (.46, 0, 13, 12), (.22, 0, 13, 12)), air='j .06 .34 6 4 0; j .08 .36 6 -5 0', m='ijn')
# amphibious ships with a full-length deck
flat('type-075', 19.5, 35, (18.4, 18.4), [(13.6, 8.5, 'b .36 .60 1 7; f .39 .425 .8 7; f .50 .535 .8 7; b .54 .595 .92 5; br .55 .592 .94 4.6; tow .435 .475 .7 9; pole .455 10; d3 .455; ds .57')], 'gk:-1 .01 .4 170; gk:-1 .94 -.3; ram:-1 .94 .3; ram:-1 .01 -.45 180', bow=(.7, .78), lifts=((.02, 0, 12, 16), (.64, -14, 16, 10)), air='h .10 .86 6 7 0', well=.6, m='chn')
flat('type-076', 20.5, 40, (22.5, 22.5), [(17.6, 9, 'b .52 .64 1 7; f .54 .57 .8 7; br .59 .635 .94 5; tow .57 .605 .7 10; pa .57 .605 .74 21; pole .588 8; b .30 .40 1 7; f .32 .355 .8 7; tow .36 .39 .7 8; ds .375')], 'gk:-1 .01 .4 170; gk:-1 .94 -.3; ram:-1 .94 .3; ram:-1 .01 -.45 180', bow=(.72, .78), lifts=((.46, -16, 18, 12), (.24, -16, 18, 12)), air='j .06 .20 3 -14 60; j .68 .84 3 -13 85; h .14 .40 2 8 0', well=.5, m='chn')
flat('dokdo-class', 16.5, 30, (15.5, 15.5), [(11.2, 7.5, 'b .40 .64 1 6.5; f .43 .475 .8 6; b .50 .635 .92 5; br .58 .632 .94 4.4; f .52 .55 .7 5; tow .56 .59 .7 9; smartl@.7 .575; ds .62')], 'gk:0 .94 -.3; ram:0 .40 -.42 170; gk:0 .02 .3 170', bow=(.72, .8), lifts=((.34, -11, 14, 8), (.70, -11, 14, 8)), air='h .10 .84 5 5 0', well=.6)
flat('mistral-class', 18.5, 30, (16, 16), [(11.6, 8, 'b .44 .72 1 7; f .47 .505 .8 6; b .55 .715 .92 5; br .66 .712 .94 4.6; tow .60 .64 .7 9; d3@1.2 .62; pole .49 9; ds .69')], 'mil:-3 .95 0; mil:-3 .03 -.4 180', bow=(.62, .8), lifts=((.02, 0, 14, 14), (.40, -10, 13, 8)), air='h .12 .86 6 6 0', well=.6)
flat('wasp-class', 19.5, 32, (18, 17), [(14, 9, 'b .36 .62 1 7.5; f .42 .455 .8 7; f .54 .575 .8 7; b .46 .53 .9 5; b .58 .615 .9 5; br .575 .617 .94 5; lat .485 15; bar2 .485; lat .565 12; sps49 .45')], 'ram:-1 .95 .3; mk29:-1 .95 -.3; phx:-1 .01 .45 170; phx:-1 .01 -.5 170; mk29:0 .02 0 180', bow=(.8, .84), lifts=((.50, 14, 15, 12), (.32, -14, 15, 12)), air='h .10 .30 3 6 0; j .70 .86 3 -11 80; j .06 .24 3 -12 60; h .50 .64 2 6 0', well=.6)
flat('america-class', 19.5, 32, (18, 17), [(14, 9, 'b .38 .61 1 7.5; f .42 .455 .8 7; f .53 .565 .8 7; b .46 .52 .9 5; b .57 .605 .9 5; br .57 .607 .94 5; lat .48 15; bar2 .48; lat .555 12; sps49 .45; d3 .59')], 'ram:-1 .95 .3; mk29:-1 .95 -.3; phx:-1 .01 .45 170; phx:-1 .01 -.5 170', bow=(.8, .84), lifts=((.50, 14, 15, 12), (.32, -14, 15, 12)), air='j .06 .32 6 -12 60; j .68 .88 5 -11 80; h .14 .50 3 6 0')
flat('tarawa-class', 19.5, 32, (18, 18), [(13.6, 10, 'b .36 .66 1 8; b .38 .64 .9 5; f .44 .475 .8 6; f .55 .585 .8 6; br .605 .642 .94 5; lat .515 17; bar2 .515; lat .60 12; sps40 .41')], 'five:-3 .955 .3; five:-3 .955 -.3; phx:-1 .01 .45 170; ram:-1 .02 -.4 180', bow=(.8, .84), lifts=((.02, 0, 13, 16), (.34, 15, 15, 12)), air='h .10 .84 6 6 0', well=.7)
def land(ids, hull, spec, **k): ship(ids, hull, spec, az=-48, el=20, **k)
flat('san-giorgio-class', 11.5, 20, (10.2, 10.2), [(6.6, 6, 'b .38 .66 1 5.5; f .41 .455 .7 5; b .54 .655 .92 4; br .59 .652 .94 3.6; lat .52 11; nav .52; ds .57')], 'mk75:0 .93 0', bow=(.5, .5), lifts=(), air='h .10 .84 3 3.4 0', well=.6)
flat('osumi-class', 14.5, 25.8, (12.9, 12.9), [(8.6, 7, 'b .38 .68 1 6; f .42 .465 .8 6; b .53 .675 .92 5; br .61 .672 .94 4; lat .55 13; bar .55; nav .47')], 'phx:0 .92 0; phx:0 .30 -.36 180', bow=(.45, .45), lifts=((.33, 0, 14, 6), (.72, 3, 14, 6)), air='h .06 .22 2 3 0', well=.6, m='jsdf')
land('type-071', '0:8.4 .30:8.4|14 .74:14.6 1:17.4', 'well .7; p .32 .92 -4; fl .01 .27; hg .285 .40 .96 7.6; b .39 .73 .94 5; 2f .42 .46 .22 6 .28; tow .44 .475 .34 9; bar .458; b .55 .725 .86 5.4; br .63 .72 .9 5; lat .60 11; d3 .60; ak176 .86; 2ak630 .66 .34 60; 2ak630 .36 .34 130; boats .50 3.4 .44', m='chn', transom=.94)
land('san-antonio-class', '0:9 .27:9|15.6 .72:16 1:18.4', 'well .7; p .3 .9 -4; fl .01 .26; hg .265 .33 .8 6; ram .30; b .33 .72 .96 6; f .37 .41 .4 6; tow .43 .475 .42 21; f .52 .56 .4 6; tow .60 .645 .42 21; br .655 .715 .9 5; ds .69; ram .80; mg .93 .1; boats .49 2 .44', transom=.94)
land('albion-class', '0:8 .32:8|13.4 .74:14 1:16.6', 'well .7; p .34 .9 -4; fl .01 .31; b .32 .73 .94 5; gk .345 0 180; 2f .43 .48 .24 8 .24; b .50 .72 .84 5; br .63 .715 .9 5; lat .585 16; t996@1 .585; lat .455 10; gk .79; 2lcm .40 .47; boats .53 2 .44; 2mg .84 .3 60'.replace('t996@1', 'art'), m='rn', transom=.94)
land('rotterdam-class', '0:8.2 .34:8.2|14 .76:14.4 1:16.6', 'well .7; p .36 .9 -4; fl .01 .32; hg .335 .47 .94 6.6; gk .45; b .46 .75 .92 6; 2f .49 .53 .24 6 .26; b .56 .745 .86 5; br .67 .74 .9 5; tow .60 .635 .4 10; bar .617; gk .80; boats .55 3 .44', m='pale', transom=.94)
land('galicia-class', '0:8.2 .34:8.2|14 .76:14.4 1:16.6', 'well .7; p .36 .9 -4; fl .01 .32; hg .335 .47 .94 6.6; b .46 .75 .92 6; 2f .49 .53 .24 6 .26; b .56 .745 .86 5; br .67 .74 .9 5; lat .61 14; d3 .61; 2mg .80 .2; boats .55 3 .44', transom=.94)
land('yushan', '0:8.6 .30:8.6|14 .74:14.6 1:16.8', 'well .7; p .32 .9 -4; fl .01 .27; hg .285 .40 .96 7; phx .38; b .39 .73 .94 5.4; 2f .44 .48 .22 6 .28; b .55 .725 .86 5; br .64 .72 .9 4.6; tow .59 .63 .44 11; d3 .61; ds .68; phx .765; mk75 .86; boats .50 3 .44', transom=.94)
land('makassar-class', '0:7.4 .32:7.4|12.6 .74:13.2 1:15.6', 'well .7; p .34 .9 -4; fl .01 .30; hg .315 .42 .94 6; b .41 .74 .94 5; 2f .45 .49 .22 5 .28; b .56 .735 .88 5; br .65 .73 .92 4.4; lat .61 12; nav .61; b40 .85; boats .50 2.6 .44', transom=.94)
land('type-072a', '0:6 .30:6|6 .74:7.4 .9:10 1:11.6', 'p .2 .8; fl .01 .20; b .22 .50 .94 7; f .28 .325 .5 6; b .32 .49 .8 5; br .42 .485 .84 4; lat .39 11; nav .39; ds .45; ak630 .235 0 180; t2o .92; 2lcm@.6 .30 .5; cargo .54 .84 1 .7 .5', m='chn', transom=.96)
land('ivan-gren-class', '0:7 .70:7.6 .86:10 1:12.6', 'p .1 .9; fl .01 .18; hg .19 .30 .9 6.4; b .29 .44 .9 5; f .32 .365 .5 6; lat .39 10; crane .47; crane .66; b .68 .82 .92 5; br .745 .815 .9 4.6; tow .72 .765 .5 9; nav .742; ak630 .85; 2ak630 .27 .34 140; boats .37 2 .44', m='sov', transom=.94)
land('ivan-rogov-class', '0:7.6 .16:7.6|11 .52:11.4|11 .84:11.4 1:14.4', 'well .6; p .2 .9 -4; fl .01 .15; b .17 .52 .94 6; hg .16 .20 .7 5; b .24 .51 .86 6; 2f .27 .32 .24 7 .24; b .36 .505 .82 5; br .43 .50 .86 4.6; lat .40 15; topsail@.7 .40; d3f@.5 .33; t2o .555; fl .60 .74; rbu@1.2 .80; 2ak630 .35 .4 90', m='sov', transom=.94)
land('alligator-class', '0:5.6 .72:6.4 .86:9 1:11.4', 'p .1 .9; b .06 .32 .9 5.4; f .10 .16 .5 8; b .18 .31 .84 5; br .25 .305 .86 4; lat .20 13; nav .20; 2t2o@.7 .34 .34 0; jib@.8 .44 0 0; jib@.8 .60 0 0; cargo .40 .80 3 .6 .8; t2o .90; boats .14 2 .44', m='sov', transom=.94)
def zubr(L, B):
    plan([(-L * .5, -B * .42), (-L * .5, B * .42), (-L * .42, B / 2), (L * .36, B / 2), (L * .5, B * .3), (L * .5, -B * .3), (L * .36, -B / 2), (-L * .42, -B / 2)], .2, 3.2, 'black'); plan([(-L * .49, -B * .4), (-L * .49, B * .4), (L * .36, B * .43), (L * .47, B * .26), (L * .47, -B * .26), (L * .36, -B * .43)], 3.2, 4.4, 'sov')
    for k in S2: blk(-L * .40, L * .30, B * .19, 4.4, 8.2, 'sov', f=1.4, b=1, y=k * B * .32)
    blk(-L * .40, L * .40, B * .36, 4.4, 9.4, 'sov', f=4, b=1.4); blk(L * .10, L * .24, B * .26, 9.4, 12.2, 'sov', f=1.4, b=.6); blk(L * .13, L * .243, B * .27, 10.4, 11.5, 'glass')
    with at(L * .06, 0, 9.4): lattice(0, 5, 1.4, .5, 'navyd', 3, .12); cyl((0, -1.6, 4), (0, 1.6, 4), .12, 'navyd')
    for y in (-.32, 0, .32):
        with at(-L * .455, y * B, 4.0): cyl((-1.1, 0, 4.2), (1.1, 0, 4.2), 3.5, 'navyd', n=26); cyl((-1.16, 0, 4.2), (1.16, 0, 4.2), 3.05, 'black', n=26); cyl((-1.3, 0, 4.2), (1.3, 0, 4.2), .5, 'sov', n=12); [box(-1.3, math.sin(a) * 1.5, 4.2 + math.cos(a) * 1.5, .1, .4 if abs(math.sin(a)) < .5 else 2.8, 2.8 if abs(math.sin(a)) < .5 else .4, 'steel') for a in (0, 1.57, 3.14, 4.71)]; fin((-1.4, -2.6, 0, .8, .2), (-1.4, -2.6, 0, 7.6, .2), 'sov'); box(.6, 0, .4, 1.4, 1.0, 1.4, 'navyd')
    for k in S2:
        with at(L * .20, k * B * .32, 8.2, s=.8): GEAR['ak630']()
        [cyl((L * u, k * B * .32, 8.2), (L * u, k * B * .32, 8.7), 1.3, 'gun', n=18) for u in (-.02, -.14, -.26)]
if os.path.exists(f'{DATA}/zubr-class.json'): _l, _b = dims('zubr-class'); MODELS['zubr-class'] = dict(fn=lambda: zubr(_l, _b), ids=['zubr-class'], size=_l, side='side', az=-46, el=24, roll=0, plat=[])

# ---------- destroyers and cruisers ----------
FL = 'fl .01 .14; '
C, J, V_ = dict(m='chn'), dict(m='jsdf'), dict(m='sov')
ship('type-055', '0:6 .72:6.6 1:11.5', FL + 'hg .15 .30 .94 6.6; ram .275; b .29 .48 .92 6; v .335 .39 .4; f .405 .46 .4 5.5; b .47 .74 .96 7.4; tow .49 .56 .34 7; br .60 .73 .8 5; tow .61 .70 .5 9; pa .605 .712 .62 16.6 navyd; pole .655 6; v .775 .85 .5; gk .752; mk45@1.15 .895; boats .43 2', **C)
ship('type-052d', '0:5.6 .72:6.2 1:10.4', FL + 'hg .15 .255 .86 6.2; ram .235; b .25 .50 .8 5; v .27 .315 .4; yagi .36; f .405 .465 .42 6.4; b .49 .735 .95 6.4; pole .52 12; br .60 .725 .78 4.4; tow .60 .69 .44 4; pa .60 .712 .74 9.8 navyd; pole .635 13; d3 .635; v .765 .825 .48; gk .74; mk45@1.12 .885; boats .44 2', **C)
ship('type-052c', '0:5.6 .72:6.2 1:10.4', FL + 'hg .15 .255 .86 6.2; gk .235; b .25 .50 .8 5; rv .28 .28 1 .18; yagi .36; f .405 .465 .42 6.4; b .49 .735 .95 6.4; 2cans4 .545 .2 90; br .60 .725 .78 4.4; tow .60 .69 .44 4; pa .60 .712 .74 9.8; pole .635 13; d3 .635; rv .765 .825 3 .13; gk .74; fr100 .885; boats .44 2', **C)
ship('sovremenny-class', '0:5.6 .13:5.8|7.2 .7:7.8 .84:9.4 1:12.6', 'p .15 .9; ak130 .075; arm .165; b .19 .31 .7 3.4; d3f@.8 .275 0 180; fl .335 .455; b .455 .52 .7 5; f .46 .525 .56 9; b .52 .73 .86 5.4; lat .555 13; fregat .555; tow .59 .625 .3 9; br .64 .725 .7 4.4; band .685; 2big4@.86 .625 .47 6; d3f@.55 .60; arm .785; ak130 .875; 2ak630 .74 .3 30; rbu .82 .22; rbu .82 -.22; boats .40 2.4', **V_)
ship('udaloy-class', '0:5 .125:5.2|7.4 .74:8 .86:10 1:13', 'p .15 .9; fl .01 .12; hg .135 .205 .8 3.6; rv .225 .245 2; b .21 .72 .6 4.4; 2f .29 .34 .28 8 .17; lat .365 14; bar2 .365; b .42 .54 .5 3; 2f .455 .505 .28 7 .17; b .54 .725 .7 3; br .63 .72 .62 4.6; lat .575 13; fregat .575; d3f@.7 .665; 2big4@.76 .655 .45 5; 2tt .40 .42; fr100 .795; fr100 .875; rv .93 .955 2; 2ak630 .52 .36 80; boats .35 4 .42', **V_)
ship('kirov-class', '0:8 .13:8|10 .6:10.6 .8:12.4 1:17', 'p .15 .9; fl .01 .12; ak130@1.15 .165; b .20 .73 .62 5; b .26 .42 .5 5; d3f .30 0 180; 2band .37 .12; lat .40 12; bar2 .40; f .455 .53 .5 14; topsail .49; b .54 .72 .56 5; tow .56 .65 .44 14; fregat .60; br .65 .725 .5 7; d3f .69; 2ak630 .62 .3 60; 2ak630 .34 .32 100; b .76 .80 .4 .8; rv .775 .86 5 .14; 2ak630 .745 .3 20; rbu .93; boats .44 4 .4', **V_)
ship('kynda-class', '0:4.6 .74:5.2 .86:7 1:10', 'p .05 .9; t2o .075; t2o .165; b .20 .24 .4 1.6; dir .225; big4f .325 0 180; b .39 .70 .6 4; tow .415 .455 .4 13; f .47 .525 .44 7; bar2 .435; tow .55 .60 .4 14; bar2 .575; f .605 .645 .42 7; br .645 .705 .6 4.6; d3f@.6 .67; big4f .765; arm .875 0; rbu .935 .12; rbu .935 -.12; 2tt .50 .42; boats .36 3 .4', **V_)
ship('kara-class', '0:5 .125:5.2|7.6 .74:8.2 .86:10 1:13', 'p .15 .9; fl .01 .12; hg .135 .18 .5 2; b .17 .73 .6 4; arm .195; d3f .255 0 180; lat .31 11; f .36 .45 .6 11; b .50 .60 .5 5; tow .515 .585 .4 11; topsail .55; b .60 .72 .6 3; br .64 .715 .62 5; bar2 .31; d3f .675; arm .775; 2big4@.76 .665 .45 5; 2t2o@.7 .47 .4 80; 2tt .42 .43; 2ak630 .40 .3 90; rbu .87 .15; rbu .87 -.15; boats .33 3 .42', **V_)
ship('horizon-class', '0:6 .72:6.6 1:11', FL + 'hg .155 .30 .94 6.8; mk75@.9 .25 0 180; b .29 .50 .84 5.4; f .305 .355 .36 5; tow .375 .41 .36 6; smartl .392; 2exo .45 .2 90; f .47 .515 .4 6.4; b .50 .745 .96 6.8; br .62 .735 .8 4.8; tow .575 .665 .5 11; ball@1.1 .62; pole .56 9; v .775 .845 .5; 2mk75 .895 .2 12; boats .42 1.6')
ship('visakhapatnam-class kolkata-class', '0:5.6 .72:6.4 .86:8.6 1:12', FL + 'hg .15 .27 .9 6; v .285 .315 .4; b .27 .50 .8 4.8; f .30 .355 .4 7; bar2@.95 .39; tow .375 .405 .3 5; f .475 .53 .4 7.4; b .51 .735 .94 6.2; br .61 .725 .8 4.6; tow .575 .665 .46 11; pa .575 .67 .5 19.5; pole .62 8; v .765 .815 .46; rbu .84 .14; rbu .84 -.14; mk75 .895; 2ak630 .43 .4 90; 2ak630 .70 .38 70; boats .24 1.4', m='pale')
ship('murasame-class', '0:5.6 .76:6.2 1:10', 'fl .01 .165; hg .17 .295 .84 6.2; phx .275; b .29 .60 .72 4.8; f .325 .385 .46 7; v .43 .47 .42; 2harp .42 .16 90; f .505 .56 .46 7; b .56 .745 .9 5.6; br .63 .735 .8 4.4; lat .585 15; d3 .585; dir .69; phx .755; v .785 .815 .42; mk75 .885; boats .40 2 .42; spg .31 0 180', **J)
ship('takanami-class', '0:5.6 .76:6.2 1:10', 'fl .01 .165; hg .17 .295 .84 6.2; phx .275; b .29 .60 .72 4.8; f .325 .385 .46 7; 2harp .44 .16 90; f .505 .56 .46 7; b .56 .745 .9 5.6; br .63 .735 .8 4.4; lat .585 15; d3 .585; dir .69; phx .755; v .775 .83 .44; o127 .89; boats .40 2 .42; spg .31 0 180', **J)
ship('akizuki-class', '0:5.6 .76:6.4 1:10.2', 'fl .01 .165; hg .17 .30 .9 6.4; pa .17 .29 .9 5 navyd; phx .275; b .29 .60 .8 5; f .33 .39 .46 7; 2harp .445 .16 90; f .505 .555 .46 7; b .56 .75 .94 6.4; br .63 .74 .86 5.4; pa .60 .735 .9 9.6 navyd; tow .59 .635 .34 6; lat .612 11; phx .757; v .78 .835 .46; mk45 .89; boats .42 2 .42', **J)
ship('asahi-class', '0:5.6 .76:6.4 1:10.2', 'fl .01 .165; hg .17 .30 .9 6.4; phx .275; b .29 .60 .8 5; f .33 .39 .46 7; 2harp .445 .16 90; f .505 .555 .46 7; b .56 .75 .94 6.4; br .63 .74 .86 5.4; tow .58 .65 .5 10; pa .58 .65 .56 18.5 navyd; pole .615 9; phx .757; v .78 .835 .46; mk45 .89; boats .42 2 .42', **J)
ship('kdx1', '0:5 .74:5.8 1:9.4', 'fl .01 .165; hg .17 .325 .88 6; gk .30; stir@.8 .33 0 180; b .32 .56 .76 4.4; sps49 .365; f .40 .47 .46 6.4; 2harp .515 .16 90; b .55 .745 .9 5.4; br .62 .735 .8 4.4; tow .575 .63 .36 9; d3 .60; pole .59 7; stir@.8 .69; gk .755; v .785 .82 .4; o127 .885; boats .36 2 .42', m='pale')
ship('choe-hyon-class', '0:5.4 .74:6 1:10', FL + 'b .15 .30 .84 4.6; v .20 .28 .5; b .29 .50 .8 5; ak630 .315 0 180; f .40 .455 .42 5.4; 2box4 .36 .16 90; b .49 .745 .95 6.4; br .60 .735 .82 4.6; tow .57 .665 .5 9; pa .57 .67 .54 17.5 navyd; pole .62 7; ds .70; ak630 .757; v .785 .855 .5; mk45@1.1 .895; boats .45 1.4', m='pale')
ship('zumwalt', '0:7.5 1:8.6', 'fl .03 .22; b .27 .36 .7 5; b .34 .615 .84 9; tow .35 .60 .66 11; pa .36 .59 .62 13 navyd; ags .70; ags .805; pole .47 3', m='navyd', rake=-.07, flare=1.35, transom=.7)
SPR = '0:5.4 .115:5.4|7.6 .74:8.2 .86:10 1:12.4'
ship('kee-lung-class', SPR, 'p .2 .86; mk45 .068; arm .155; fl .215 .33; b .335 .56 .82 5.4; f .40 .46 .5 8.6; b .55 .735 .86 5.2; f .565 .615 .5 9; lat .525 19; sps49 .525; b .62 .72 .7 3; br .65 .728 .8 4; lat .635 13; d3 .635; phx .43 .28 90; phx .60 -.36 -90; spg .67; spg .36 0 180; 2harp .49 .16 90; arm .81; mk45 .875; boats .47 2')
ship('forrest-sherman-class', '0:4 .55:4.6 .76:6 1:9', 'p .08 .92; mk42 .07; b .12 .70 .56 2.8; mk42 .175; f .345 .395 .4 8; lat .425 14; sps40 .425; f .49 .54 .4 8; b .57 .70 .66 2.8; lat .575 15; bar .575; br .61 .69 .56 4; dir .65; asroc .745; 2tt .46 .4; mk42 .85; rack; boats .44 3 .42 navyd')
ship('gearing-class', '0:3.4 .5:4 .76:5.2 1:8', 'p .08 .92; t2 .065; b .12 .70 .5 2.8; hg .20 .29 .5 3; fl .125 .195; f .345 .39 .36 8; asroc@.85 .435; f .485 .53 .36 8; b .56 .70 .6 2.6; lat .565 15; sps40 .565; br .605 .685 .5 3.8; dir@.8 .645; 2tt .30 .42; b .72 .78 .4 1.4; t2 .85; lat .315 7; boats .40 3 .42 navyd')
KASH = '0:4.6 .75:5.6 .87:7.6 1:10.6'
ship('kashin-class', KASH, 'p .05 .92; t2o .07; arm .16; b .20 .71 .56 3.4; d3f@.7 .215 0 180; 2f .27 .32 .26 6 .19; lat .36 12; bar2 .36; tt4@.9 .41; 2f .455 .505 .26 6 .19; lat .55 14; d3 .55; br .60 .70 .56 5; d3f@.7 .665; arm .78; t2o .87; rbu .73 .3; rbu .73 -.3; boats .39 3 .42', **V_)
ship('rajput-class', KASH, 'p .05 .92; fl .02 .13; hg .135 .18 .4 2.4; arm .205; b .23 .71 .56 3.4; d3f@.7 .245 0 180; 2f .285 .33 .26 6 .19; lat .37 12; bar2 .37; tt4@.9 .415; 2f .455 .505 .26 6 .19; lat .55 14; d3 .55; br .60 .70 .56 5; d3f@.7 .665; 2cans1@1.3 .72 .36 8; arm .78; t2o .87; boats .39 3 .42', m='pale')
KOT = '0:3.6 .5:4.2 .76:5.6 1:8.6'
ship('kotlin-class', KOT, 'p .06 .92; t2@1.05 .115; b .17 .70 .5 2.8; b .19 .24 .3 2; b40 .215; f .335 .39 .38 8; lat .41 10; tt4@1.05 .455; f .51 .56 .38 8; tow .575 .605 .3 9; pole .59 9; bar .59; br .625 .70 .54 5; dir .66; b40 .73; t2@1.05 .835; rbu .91; rack; boats .47 3 .42 navyd', **V_)
ship('type-051-destroyer', KOT, 'p .06 .92; t2@1.05 .095; hy3 .17 0 180; b .21 .70 .5 2.8; d3f@.5 .235 0 180; lat .30 10; f .335 .39 .4 8; bar .30; hy3 .455; f .52 .57 .4 8; tow .585 .61 .3 9; pole .597 8; bar .597; br .625 .70 .56 5; band@.7 .665; b40 .735; t2@1.05 .845; rbu .915; rack; boats .42 3 .42 navyd', **C)
ship('type-051b-destroyer', '0:5.4 .72:6 1:10', FL + 'hg .15 .27 .84 5.6; 2oer35@.9 .245 .24; b .27 .74 .7 4.6; lat .32 8; bar2 .32; f .39 .47 .46 7.4; 2cans4 .515 .15 90; b .56 .735 .9 4.4; br .63 .725 .78 4.4; tow .575 .63 .32 9; d3 .60; pole .59 7; ds .67; 2oer35@.9 .755 .3 20; crot .80; t2@.95 .88; boats .43 3', **C)
ship('type-051c-destroyer', '0:5.4 .72:6 1:10', FL + 'b .145 .30 .84 4; rv .18 .23 2 .15; d3f .275 0 180; b .30 .74 .7 4.6; f .40 .47 .46 8; lat .345 8; 2cans4 .52 .15 90; b .56 .735 .9 4.6; br .63 .725 .78 4.4; lat .59 13; topsail@.75 .59; band .67; 2gk .755 .3 25; rv .80 .80 1 .13; fr100 .885; boats .43 3', **C)
ship('type-052-destroyer', '0:5 .72:5.6 1:9.4', FL + 'hg .15 .26 .84 5.4; 2oer35@.9 .235 .24; b .26 .74 .72 4.4; lat .315 8; bar2 .315; f .385 .46 .46 7; 2cans4 .505 .15 90; b .55 .735 .9 4.4; br .625 .725 .78 4.4; lat .585 12; d3 .585; ds .67; 2oer35@.9 .755 .3 20; crot .795; t2@.95 .88; boats .42 3', **C)
ship('type-052b-destroyer', '0:5.6 .72:6.2 1:10.4', FL + 'hg .16 .25 .8 5.8; arm .275; b .24 .30 .7 3; b .30 .74 .8 5; 2spg .325 .2 150; lat .355 8; bar2 .355; f .405 .47 .44 7; 2cans4 .515 .15 90; b .56 .735 .92 5; br .63 .725 .78 4.4; tow .575 .63 .34 9; fregat .60; band .67; 2gk .50 .36 90; b .755 .82 .5 1.4; arm .79; fr100 .885; boats .43 2.4', **C)
JDD = '0:5 .16:5|7 .74:7.6 1:11.4'
ship('hatakaze-class', JDD, 'p .18 .9; fl .01 .15; mk42 .20; b .23 .74 .72 3.6; phx@.95 .40 .3 90; phx@.95 .40 -.3 -90; f .44 .52 .5 9; lat .555 15; d3 .555; b .575 .74 .84 3.6; br .64 .735 .78 4.4; 2spg .665 .16 0; asroc .765; mk42 .83; mk13 .905; 2harp .33 .15 90; boats .35 3', **J)
ship('hatsuyuki-class', '0:4.6 .72:5.4 1:9', 'p .2 .9; mk29 .055; fl .10 .235; hg .24 .37 .84 5.8; b .36 .74 .74 4.2; f .44 .52 .5 7; 2harp .40 .2 90; lat .57 14; bar .57; b .58 .74 .86 3.4; br .64 .735 .8 4.2; dir .68; 2phx .60 .32 90; asroc .775; mk75 .88; boats .47 3', **J)
ship('asagiri-class', '0:4.8 .72:5.6 1:9.4', 'p .2 .9; mk29 .05; fl .09 .215; hg .22 .36 .9 7.4; b .35 .74 .74 4.2; f .39 .445 .46 7.4; lat .465 11; f .51 .565 .46 7.4; 2harp .485 .2 90; lat .60 13; d3 .60; b .61 .74 .86 3.4; br .65 .735 .8 4.2; dir .69; 2phx .57 .34 90; asroc .78; mk75 .88; boats .33 3', **J)
ship('tachikaze-class', '0:4.6 .72:5.4 1:9.4', 'p .05 .92; mk13 .075; mk42 .175; b .22 .74 .72 3.6; spg .27 0 180; f .36 .425 .48 8; lat .39 9; sps40 .39; f .52 .58 .48 8; lat .55 10; d3 .55; b .59 .74 .84 3; br .64 .735 .78 4.4; spg .665; dir .69; asroc .79; mk42 .88; 2harp .47 .16 90; boats .45 3', **J)
HAR = '0:5 .30:5|7.4 .74:8 1:12'
ship('haruna-class', HAR, 'p .32 .92; fl .01 .27; hg .29 .44 .92 6.6; phx .41 .3 90; phx .41 -.3 -90; b .43 .73 .74 4; f .46 .535 .5 9; lat .50 7; d3 .50; b .56 .725 .84 4; br .62 .72 .78 4.6; lat .585 8; dir .665; mk29 .30 0 180; asroc .74; mk42@1.05 .80; mk42@1.05 .885; boats .45 3', **J)
ship('shirane-class', HAR, 'p .32 .92; fl .01 .27; hg .29 .42 .92 6.6; mk29 .30 0 180; b .41 .73 .74 4; f .425 .47 .44 9; lat .45 6; f .52 .57 .44 9; phx .495 .32 90; phx .495 -.32 -90; lat .54 8; d3 .54; b .575 .725 .84 4; br .63 .72 .78 4.6; dir .675; asroc .74; mk42@1.05 .80; mk42@1.05 .885; boats .45 3', **J)
ship('type45', '0:6.4 .74:7 1:11.4', FL + 'hg .16 .32 .92 8; tow .285 .315 .3 6; smartl .30; b .31 .52 .84 5.4; f .435 .495 .42 9; phx@.95 .46 .38 90; phx@.95 .46 -.38 -90; 2exo .755 .16 70; b .50 .75 .94 7; br .63 .74 .86 5; tow .575 .665 .5 17; ball@1.15 .62; tow .40 .425 .24 13; v .78 .845 .5; mk8@1.1 .90; boats .38 1.8', m='rn', deck='rndeck')
ship('durand-de-la-penne-class', '0:5.4 .16:5.4|7 .74:7.8 1:11.4', 'p .2 .9; fl .01 .165; hg .17 .27 .84 4.6; mk13 .245; b .27 .74 .74 4; mk75@.9 .295 0 180; f .375 .43 .46 8; lat .345 10; d3 .345; f .505 .56 .46 8; b .57 .74 .88 4; br .64 .735 .8 4.4; lat .60 10; bar2 .60; spg .67; 2mk75@.9 .60 .4 80; mk29 .79; o127 .885; 2cans2 .465 .2 90; boats .44 3', m='pale')
MEKO = '0:5.2 .74:6 1:9.6'
ship('almirante-brown-class', MEKO, FL + 'hg .16 .29 .84 5.6; mk29 .245; b40 .20 0 180; b .28 .74 .76 4.4; 2f .40 .455 .24 5 .2; b .54 .74 .86 3.4; br .63 .73 .78 4.4; lat .57 12; bar .57; tow .345 .375 .3 5; bar2 .36; band@.8 .67; 2exo .49 .14 90; 2b40 .335 .3 100; b40 .765; o127 .87; boats .46 2')
ship('iroquois-class', '0:5 .13:5|7 .74:7.6 1:11', 'p .15 .9; fl .13 .27; hg .275 .40 .92 7; phx .385; f .42 .485 .5 8; b .40 .74 .78 4.4; tow .50 .53 .34 9; bar2 .515; b .54 .74 .88 3.6; br .63 .735 .8 4.4; lat .575 12; d3 .575; stir@.9 .67; stir@.9 .33 0 180; v .775 .825 .44; mk75 .885; boats .49 2')
ship('delhi-class', '0:5.6 .72:6.4 .86:8.6 1:12', FL + 'hg .16 .27 .9 5.8; arm .30; b .27 .33 .7 2; b .33 .74 .74 4.6; 2spg .345 .2 150; f .37 .43 .46 8; bar2@1.05 .465; lat .45 7; f .505 .56 .46 8; b .57 .735 .92 4.8; br .63 .725 .78 4.4; lat .59 12; fregat .59; band .68; arm .775; 2cans4@.95 .745 .3 14; rbu .83 .14; rbu .83 -.14; fr100 .895; 2ak630 .52 .4 90; boats .40 3', m='pale')
ship('long-beach', '0:6.4 .6:7 .8:9 1:13.6', 'p .05 .92; arm .09; b .16 .66 .6 5; b .20 .27 .5 4; spg@1.3 .235 0 180; five .36 .3 90; five .36 -.3 -90; asroc .47; lat .335 16; sps40 .335; b .56 .70 .74 6; tow .59 .69 .66 15; pa .59 .69 .66 22; br .635 .69 .62 4; pole .64 8; spg@1.3 .715; b .705 .76 .5 4; spg@1.3 .74; arm .80; b .78 .82 .4 1; arm .875; boats .43 5 .36 navyd')
ship('leahy-class', '0:5 .13:5|7.4 .7:8 .86:10 1:13', 'p .15 .9; arm .16; b .20 .73 .66 4.4; 2spg .235 .1 180; 2spg .28 .1 180; f .355 .425 .46 13; lat .39 9; sps49 .39; f .52 .585 .46 13; lat .55 10; d3 .55; b .60 .72 .76 3.6; br .65 .72 .7 4; 2spg .675 .14 0; asroc .775; arm .87; 2harp .46 .16 90; 2phx .46 .34 90; boats .47 3 .4 navyd')
ship('virginia-class-cruiser', '0:5.4 .74:7.6 .86:9.6 1:12.6', 'p .05 .9; fl .01 .09; arm .165; mk45 .245; b .29 .74 .74 4.6; b .33 .44 .6 4; spg .32 0 180; spg .355 0 180; phx .30 .3 100; b .53 .73 .76 5; br .64 .725 .76 4.4; tow .39 .43 .34 6; lat .41 12; sps49 .41; tow .565 .615 .36 6; lat .59 12; d3 .59; spg .665; spg .695; mk45 .79; arm .875; 2harp .755 .2 40; boats .48 3 .42 navyd')
ship('sverdlov-class', '0:6 .56:6.8 .8:9 1:13', 'p .08 .92; t3@1.1 .11; b .155 .74 .5 3; b .165 .21 .4 .8; t3@1.1 .195; 2t2@.9 .33 .36 100; f .435 .48 .4 12; 2t2@.9 .40 .36 90; f .575 .62 .4 12; 2t2@.9 .53 .36 80; lat .39 18; bar2 .39; tow .635 .665 .4 14; pole .65 11; bar2 .65; b .66 .73 .5 5; br .675 .725 .46 5; dir@1.3 .70; dir@1.3 .30 0 180; b .745 .80 .44 3; t3@1.1 .77; t3@1.1 .855; 2b40 .60 .34; boats .48 4 .4 navyd', deck='wood', **V_)
ship('kresta-i-class', '0:5 .74:6.8 .87:9 1:12', 'p .05 .92; fl .01 .09; hg .10 .15 .5 3.6; arm .195; b .16 .71 .56 4; d3f .255 0 180; 2t2o@.7 .31 .34 100; b .35 .60 .5 4; f .43 .50 .48 8; tow .505 .56 .44 13; topsail@.9 .535; lat .40 12; bar2 .40; b .57 .70 .6 4; br .635 .705 .62 5; d3f .665; 2big2@.86 .655 .45 5; arm .80; rbu .89 .14; rbu .89 -.14; 2tt .36 .42; boats .39 5 .4', **V_)
ship('kresta-ii-class', '0:5 .74:6.8 .87:9 1:12', 'p .05 .92; fl .01 .10; hg .11 .16 .5 3.6; arm .205; b .17 .71 .56 4; d3f .265 0 180; 2t2o@.7 .32 .34 100; b .35 .60 .5 4; f .43 .50 .48 8; tow .505 .56 .44 13; topsail .535; lat .40 12; bar2 .40; b .57 .70 .6 4; br .635 .705 .62 5; d3f .665; 2big4@.74 .655 .45 5; arm .80; rbu .89 .14; rbu .89 -.14; 2tt .36 .42; 2ak630 .47 .34 90; boats .39 5 .4', **V_)
ship('vittorio-veneto', '0:7.4 .30:7.6 .6:8 .84:10.4 1:13.4', 'p .05 .9; fl .02 .26; b .31 .74 .74 4; 2mk75@.8 .33 .32 100; f .405 .465 .46 12; lat .37 14; bar2 .37; 2mk75@.8 .48 .4 90; f .54 .60 .46 12; lat .575 10; d3 .575; b .61 .735 .8 4; br .655 .73 .72 4.6; 2dir .68 .14 0; 2mk75@.8 .65 .42 60; arm .82; b .79 .85 .5 1; o127@.7 .75; 2cans2 .50 .2 90; boats .44 4', m='pale')
ship('tiger-class', '0:6 .56:6.8 .8:8.6 1:11.8', 'p .08 .92; fl .02 .19; hg .20 .34 .8 8; b .33 .74 .6 3.4; f .435 .485 .42 11; f .575 .625 .42 11; lat .395 17; t965@.9 .395; lat .54 17; bar2 .54; b .63 .735 .62 5; br .665 .73 .54 4.4; t909@.6 .70; 2seacat .37 .36 100; mk6 .77; b .755 .79 .4 1; t26@1.05 .855; boats .47 4 .42 navyd', m='rn', deck='rndeck')
ship('colbert', '0:6 .62:6.6 .84:9 1:12.4', 'p .06 .92; fl .01 .09; slug .165; b .20 .74 .56 3.6; t901 .265 0 180; f .455 .515 .44 13; lat .39 18; bar2 .39; 2t2o .37 .34 95; 2t2o .56 .36 85; tow .58 .62 .36 12; pole .60 12; topsail@.8 .60; b .62 .735 .6 6; br .665 .73 .54 5; dir@1.2 .70; 2exo .745 .2 30; fr100 .81; b .79 .82 .4 1.4; fr100 .875; boats .43 5 .4 navyd', m='pale')
ship('belknap-class', '0:5 .13:5|7.4 .7:8 .86:10 1:13', 'p .15 .9; mk42 .055; fl .14 .245; hg .25 .33 .8 5; b .32 .73 .68 4.4; spg .345 .1 180; spg .345 -.1 180; f .38 .445 .46 11; lat .415 9; sps49 .415; f .525 .585 .46 11; lat .555 10; d3 .555; b .60 .72 .78 3.6; br .65 .72 .7 4; 2spg .675 .14 0; arm .87; 2harp .48 .16 90; 2phx .49 .34 90; boats .47 3 .4 navyd')
old('charles-f-adams-class', '_adams')

# ---------- frigates ----------
H1 = '0:5.2 .73:5.8 1:9.8'
def stl(gun, aft='', *, hg='.155 .30 .94 6.2', mid='.29 .53 .84 4.8', fw='.51 .745 .96 6', br='.605 .735 .8 4.6', fn='f .42 .475 .4 6.4', tw='.565 .665 .46 10', top='d3 .615', vl='.775 .835 .46', ssm='2nsm .50 .15 90', x=''):
    """Slab-sided modern frigate; every part can be swapped."""
    return f'fl .01 .145; hg {hg}; b {mid}; {fn}; b {fw}; br {br}; tow {tw}; {top}; {"v " + vl + ";" if vl else ""} {gun}; {aft}; {ssm}; {x}; boats .37 1.8'
ship('type-054a', H1, stl('mk75@1.05 .885', '2gk@.9 .285 .34 110', fw='.52 .74 .94 5.4', tw='.57 .63 .34 8', top='fregat .60', ssm='2cans4 .515 .15 90', x='lat .36 8; bar .36; band@.9 .675; 2spg .665 .22 0; rbu .755 .22; rbu .755 -.22; spg .33 0 180'), **C)
ship('type-054b', H1, stl('fr100 .885', 'ram .275', tw='.575 .655 .5 11', top='apar .615', ssm='2cans4 .515 .15 90', x='gk .752; tow .36 .39 .3 7; ds .375; v .235 .265 .4'), **C)
ship('gorshkov-class', H1, stl('ak130 .895', '2ak630 .26 .36 110', tw='.565 .67 .5 12', top='pole .615 6', ssm='', x='pa .565 .67 .56 18 navyd; v .755 .79 .4; ds .70; tow .385 .41 .28 5'), **V_)
ship('krivak-class', '0:4.6 .4:4.8 .75:6 1:9.8', 'p .05 .9; mk75@1.05 .16 0 180; mk75@1.05 .245 0 180; b .28 .73 .6 3.6; f .40 .465 .46 7; crot@.8 .33 0 180; d3f@.6 .355 0 180; lat .53 13; bar2 .53; b .57 .72 .66 3; br .625 .715 .66 4.4; lat .60 8; d3 .60; d3f@.6 .665; crot@.8 .755; big4f@.9 .84; rbu .775 .3; rbu .775 -.3; 2tt .48 .4; boats .43 3 .42', **V_)
ship('fremm', H1, stl('mk75 .895', 'mk75@.9 .225 0 180', hg='.155 .31 .94 6.6', tw='.565 .66 .5 11', top='ball@1.05 .615', ssm='2exo .505 .16 90', x='tow .43 .455 .3 11; ds .70'), m='pale')
ship('la-fayette-class', H1, stl('fr100 .87', 'crot .25', fw='.51 .74 .96 5.6', tw='.58 .64 .36 9', top='d3 .61', vl=None, ssm='2exo .505 .16 90', fn='tow .38 .46 .5 8', x='b .745 .80 .7 1.4; ds .69; 2mg .47 .4 90'), m='pale')
ship('kang-ding-class', H1, stl('mk75 .87', 'phx .25', fw='.51 .74 .96 5.6', tw='.58 .64 .36 9', top='d3 .61', vl=None, ssm='2cans2 .505 .16 90', fn='tow .38 .46 .5 8', x='b .745 .79 .7 1.4; ram@.9 .77; ds .69; 2b40 .47 .38 90'))
ship('sachsen-class', H1, stl('mk75 .89', '2ram .245 .3 160', tw='.60 .665 .42 13', top='apar .632', ssm='2harp .49 .16 90', fn='2f .425 .48 .24 5.4 .2', x='tow .345 .385 .32 6; smartl .365; ram .757'), m='pale')
ship('brandenburg-class', H1, stl('mk75 .89', 'ram .27', fw='.53 .74 .94 5.4', tw='.575 .635 .38 9', top='d3 .605', ssm='2exo .51 .16 90', fn='2f .39 .445 .24 6 .2', x='tow .335 .36 .3 6; bar2 .348; stir@.9 .69; stir@.9 .30 0 180; ram .757'), m='pale')
ship('baden-class', H1, stl('o127 .885', '2ram .26 .32 160', hg='.16 .31 .94 6.6', tw='.58 .66 .5 12', top='d3 .62', vl=None, ssm='2nsm .47 .15 90', fn='2f .37 .42 .24 6 .2', x='tow .44 .475 .4 9; ds .457; b .76 .80 .6 1.4; rhib .53 .42; ram@.8 .78'), m='pale')
ship('de-zeven-class', H1, stl('o127 .89', 'gk .27', tw='.595 .665 .44 12', top='apar .63', ssm='2harp .49 .16 90', fn='2f .425 .48 .24 5.4 .2', x='tow .35 .39 .32 6; smartl .37; gk .755'), m='pale')
ship('iver-huitfeldt-class', '0:6.4 .73:7 1:11.4', stl('mk75 .895', 'mil .265', hg='.155 .32 .94 6.6', tw='.60 .67 .46 12', top='apar .635', vl='.35 .41 .4', ssm='2nsm .43 .12 90', fn='f .455 .505 .4 7', x='tow .325 .35 .32 6; smartl .337; mk75 .81; b .775 .83 .6 1'))
ship('type31', '0:6.4 .73:7 1:11.4', stl('b57@1.1 .895', 'b40 .265', hg='.155 .32 .94 6.6', tw='.60 .67 .46 11', top='art@1.2 .635', vl='.35 .41 .4', ssm='', fn='f .455 .505 .4 7', x='b40 .76'), B=19.8, m='rn', deck='rndeck')
ship('mogami-class', H1, stl('mk45 .895', 'ram@1.1 .27', fw='.50 .75 .98 7', br='.62 .74 .84 4', tw='.56 .69 .5 9', top='tow .60 .645 .2 7', vl='.775 .82 .4', ssm='', fn='f .40 .46 .4 6', x='pa .56 .70 .56 17 navyd; rhib .34 .43'), **J)
ship('daegu-class', H1, stl('mk45 .885', 'phx .275', tw='.57 .64 .4 9', top='d3 .61', ssm='2cans4 .505 .15 90', x='stir@.8 .69'), m='pale')
ship('incheon-class', H1, stl('mk45 .87', 'phx .275', tw='.57 .64 .4 9', top='d3 .61', vl=None, ssm='2cans4 .505 .15 90', x='b .745 .80 .7 1.4; ram@1.1 .775; stir@.8 .69'), m='pale')
PERRY = 'p .1 .85; fl .02 .16; hg .17 .34 .9 5.8; b .34 .74 .84 5.2; br .64 .735 .84 3.6; f .33 .385 .42 4; phx .24; mk75 .47; lat .60 16; pole .60 5; lat .415 9; sps49@1.05 .675; stir .53; ds .69; {x}; mk13 .835; boats .4 2.6'
ship('cheng-kung-class', '0:6.2 .72:6.4 .86:8.2 1:10.6', PERRY.format(x='2cans2 .50 .16 90; cans2 .555 .16 90; 2b40 .44 .4 90'))
ship('istanbul-class', H1, stl('mk75 .885', 'gk .265', fw='.53 .74 .94 5.4', tw='.575 .635 .38 9', top='smartl@.8 .605', ssm='2cans4 .505 .15 90', x='stir@.8 .69; tow .36 .385 .3 6; ds .373'), m='pale')
ship('valour-class', H1, stl('mk75 .885', '2oer35 .27 .24 170', tw='.575 .65 .44 10', top='d3 .615', ssm='2exo .505 .16 90', fn='tow .37 .43 .5 6', x='tow .44 .465 .3 8'), m='pale')
ship('babur-class', H1, stl('mk75 .885', 'gk .265', fw='.53 .74 .94 5.4', tw='.575 .635 .38 9', top='smartl@.8 .605', vl='.77 .80 .36', ssm='2cans4 .505 .15 90', x='ds .69'), m='pale')
def knox(gun='mk42 .83', x='', k='.41 .50 .54 14'): return f'p .08 .92; fl .01 .13; {"mk29 .035;" if not x else "phx .035;"} hg .16 .27 .84 5.4; b .27 .72 .7 3.6; f {k}; tow .435 .475 .3 6; sps40 .455; pole .465 8; b .55 .715 .84 3.4; br .61 .71 .76 4.4; stir@.8 .665; asroc .76; {gun}; {x}; 2tt .33 .42; boats .53 2.4 .43 navyd'
ship('knox-class', '0:4.6 .72:5.6 .86:7.6 1:10.4', knox())
ship('chi-yang-class', '0:4.6 .72:5.6 .86:7.6 1:10.4', knox(x='2box4@.7 .30 .24 110; d3 .69; 2b40@.9 .36 .36 90'))
ship('garcia-class', '0:4.2 .72:5.2 .86:7 1:9.6', 'p .08 .92; fl .01 .13; hg .15 .27 .8 5.4; b .27 .72 .66 3.4; five .33 .0 180; f .42 .49 .5 12; tow .445 .475 .3 5; sps40 .46; pole .47 7; b .55 .715 .8 3.2; br .61 .71 .72 4.4; dir .66; asroc .765; five@1.1 .84; 2tt .37 .42; boats .53 2.4 .43 navyd')
LEA = '0:4.4 .12:4.4|5.4 .72:5.8|7.8 .85:8.4 1:10.2'
ship('leander-class', LEA, 'p .2 .86; limbo .10; fl .17 .275; hg .28 .37 .72 5.4; seacat .325; b .37 .66 .66 3.4; f .43 .505 .5 8; lat .40 8; t965 .40; b .545 .70 .78 2.6; br .60 .69 .7 4; lat .555 12; t993 .555; t910 .65; mk6 .81; boats .47 2.6 .43 navyd', m='rn', deck='rndeck')
ship('nilgiri-class', H1, stl('mk75 .895', '2ak630 .265 .36 120', tw='.565 .665 .5 12', top='pole .615 7', ssm='', x='pa .565 .665 .56 18 cream; tow .37 .395 .3 6; bar2@.9 .383; ds .70; rbu .845 .14; rbu .845 -.14'), m='pale')
ship('brahmaputra-class', '0:5 .74:6 1:9.6', 'p .15 .9; fl .01 .16; hg .17 .33 .9 6.4; b .33 .74 .76 4; f .42 .49 .48 8; lat .39 10; bar2 .39; b .55 .735 .88 3.6; br .61 .725 .78 4.4; lat .575 13; d3 .575; d3f@.55 .68; 2ak630 .52 .4 90; 2cans4@.9 .77 .22 10; mk75 .885; 2tt .48 .42; boats .45 2.6', m='pale')
ship('godavari-class', '0:5 .74:6 1:9.6', 'p .15 .9; fl .01 .16; hg .17 .33 .9 6.4; b .33 .74 .76 4; f .42 .49 .48 8; lat .39 10; bar2 .39; b .55 .735 .88 3.6; br .61 .725 .78 4.4; lat .575 13; d3 .575; d3f@.55 .68; arm@.8 .80; 2cans1@1.3 .77 .36 8; 2ak630 .52 .4 90; t2o .885; 2tt .48 .42; boats .45 2.6', m='pale')
ship('type23', '0:5.4 .73:6.2 1:10.4', FL + 'hg .16 .28 .88 6; b .28 .54 .76 4.2; f .40 .475 .52 7.6; 2t910@.9 .30 .22 150; b .53 .745 .9 5; br .63 .735 .8 4.4; tow .575 .625 .36 10; art .60; pole .585 7; 2t910@.9 .69 .2 20; 2harp .757 .14 60; b .77 .835 .42 1; rv .78 .83 3 .07; mk8@1.1 .895; 2oer35@.8 .50 .42 90; boats .34 2', m='rn', deck='rndeck')
ship('maestrale-class', '0:4.6 .73:5.4 1:9', 'p .15 .9; fl .01 .16; hg .17 .31 .84 5.4; b .31 .74 .72 3.8; f .42 .485 .5 7; b .55 .735 .86 3.4; br .62 .725 .78 4.2; lat .575 12; bar2 .575; ds .67; mk29 .775; o127 .875; 2b40 .49 .4 90; 4cans .1' .replace('; 4cans .1', '') + '; 2box2 .30 .24 110; 2box2 .345 .22 110; dir@.8 .33 0 180; boats .45 2.6', m='pale')
ship('lupo-class', '0:4.4 .73:5.2 1:8.8', 'p .1 .9; fl .02 .20; hg .21 .32 .82 5; mk29 .275; b .32 .74 .7 3.6; f .40 .47 .5 7; b .54 .735 .84 3.2; br .61 .725 .76 4; lat .57 12; bar2 .57; ds .665; o127 .865; 2b40 .49 .4 90; 2box2 .35 .3 110; 2box2 .755 .28 40; 2tt .30 .43; boats .45 2.4', m='pale')
ship('talwar-class', '0:5.6 .6:5.9 .82:7.6 1:10.6', 'p .2 .88; fl .01 .14; hg .15 .26 .84 5.6; b .25 .52 .74 3.8; f .36 .43 .46 6; tow .455 .50 .3 7; bar2 .478; b .50 .73 .9 5.2; br .60 .715 .76 4; tow .545 .605 .4 9; fregat .575; band .655; 2spg .53 .3 90; arm .80; v .745 .775 .44; fr100 .895; rbu .85; 2ak630 .235 .33 130; 2tt .30 .42; boats .40 3.4', m='pale')
ship('shivalik-class', '0:5.8 .73:6.6 .84:8 1:11', 'fl .01 .14; hg .15 .27 .92 6; b .26 .53 .82 4.4; f .37 .44 .44 6.4; tow .46 .50 .32 7; bar2 .48; b .52 .735 .94 5.6; br .61 .725 .8 4.4; tow .555 .62 .42 9; fregat .588; band .665; arm .80; v .755 .785 .44; mk75 .89; rbu .85 .12; rbu .85 -.12; 2ak630 .245 .34 130; boats .42 2.4', m='pale')
ship('halifax-class', '0:5.6 .73:6.4 1:10', FL + 'hg .16 .31 .92 6.6; phx .275; b .31 .54 .8 4.4; f .39 .475 .52 8; 2v .0 .0 .0'.replace('; 2v .0 .0 .0', '') + '; sps49 .335; tow .50 .53 .34 9; b .54 .74 .92 5; br .635 .73 .8 4.2; tow .565 .615 .4 10; smartl@.7 .59; stir .68; stir .325 0 180; 2harp .515 .2 90; 2cans4@.7 .45 .36 90; b57@1.15 .875; boats .36 2.4')
ANZ = '0:5.2 .74:6 1:9.8'
ship('anzac-class', ANZ, FL + 'hg .16 .29 .86 5.8; b .28 .74 .8 4.6; 2f .385 .44 .24 5 .2; b .54 .74 .9 3.2; br .63 .73 .8 4.2; tow .575 .635 .46 14; ball@.9 .605; tow .345 .37 .3 6; sps49@.8 .357; v .305 .33 .4; 2harp .765 .16 70; mk45 .87; boats .47 2.4')
ship('hydra-class', ANZ, FL + 'hg .16 .29 .86 5.8; phx .27; b .28 .74 .8 4.6; 2f .385 .44 .24 5 .2; b .54 .74 .9 3.2; br .63 .73 .8 4.2; lat .59 11; d3 .59; tow .345 .37 .3 6; bar2 .357; stir .68; v .305 .33 .4; 2harp .50 .16 90; phx .757; mk45 .87; boats .46 2.4')
ship('barbaros-class', ANZ, FL + 'hg .16 .29 .86 5.8; b .28 .74 .8 4.6; 2f .385 .44 .24 5 .2; b .54 .74 .9 3.2; br .63 .73 .8 4.2; lat .59 11; d3 .59; tow .345 .37 .3 6; bar2 .357; stir .68; mk29 .32 0 180; 2harp .50 .16 90; gk@.9 .757; gk@.9 .25; mk45 .87; boats .46 2.4', m='pale')
ship('karel-doorman-class', ANZ, FL + 'hg .16 .30 .9 6; gk .275; b .30 .74 .8 4.4; f .40 .465 .46 7; b .53 .74 .92 3.6; br .63 .73 .8 4.2; tow .565 .615 .4 10; d3 .59; smartl .345; stir .69; stir .315 0 180; 2harp .505 .16 90; mk75 .87; boats .37 2.4', m='pale')
KOR = '0:5 .73:6 1:9.6'
ship('kortenaer-class', KOR, 'p .15 .9; fl .01 .155; hg .17 .30 .86 5.8; gk .27; b .30 .74 .74 4.2; f .38 .445 .5 8; b .53 .74 .88 3.4; br .62 .73 .78 4.4; lat .58 11; bar .58; tow .345 .365 .3 6; bar2 .355; stir .66; ball@.75 .70; mk29 .79; mk75 .87; 2harp .50 .16 90; boats .47 2.6', m='pale')
ship('bremen-class', KOR, 'p .15 .9; fl .01 .155; hg .17 .30 .88 5.8; 2ram .275 .28 170; b .30 .74 .76 4.4; f .37 .445 .52 7; b .53 .74 .88 3.4; br .62 .73 .78 4.4; lat .58 11; d3 .58; stir .66; ball@.75 .70; mk29 .79; mk75 .87; 2harp .50 .16 90; boats .47 2.6', m='pale')
ship('floreal-class', '0:5.6 .7:6.2 1:9.6', 'p .2 .88; fl .02 .20; hg .21 .35 .9 5.6; b .35 .74 .8 4.2; 2f .37 .43 .24 5 .2; b .54 .74 .9 3.6; br .60 .73 .8 4.4; lat .57 10; bar .57; ds .67; fr100 .85; 2mg .50 .38 90; boats .47 2.6', m='pale')
ship('fdi', '0:6 .73:6.6 1:9.8', stl('mk75 .89', 'ram .265', hg='.16 .32 .94 6.4', tw='.575 .675 .52 13', top='pole .625 6', vl='.765 .82 .46', ssm='2exo .50 .15 90', fn='tow .40 .47 .44 6', x='pa .575 .675 .58 19 navyd'), rake=-.03, m='pale')
ship('thaon-di-revel-class', '0:6 .73:6.6 1:10.6', stl('lw127 .89', 'mk75@.95 .27 0 180', hg='.155 .31 .94 6.8', tw='.565 .66 .5 11', top='pole .615 6', vl='.765 .805 .42', ssm='', fn='f .355 .405 .4 6; f .46 .51 .4 6', x='pa .565 .665 .56 18 navyd; jib .435'), rake=-.02, m='pale')
ship('tromp-class', '0:4.8 .73:6 1:9.8', 'p .1 .9; fl .01 .15; hg .16 .28 .86 5.8; mk13 .30; b .31 .74 .74 4.2; 2f .39 .45 .24 7 .2; b .55 .74 .88 3.4; br .63 .73 .78 4.4; ball@2 .655; pole .59 14; 2spg .33 .2 170; mk29 .785; t2o@1.05 .87; 2harp .50 .16 90; boats .47 2.6', m='pale')
ship('suffren-class-frigate', '0:5.4 .73:7 1:11', 'p .1 .92; slug@.9 .075; b .13 .20 .6 3; d3f .17 0 180; b .24 .73 .68 4.2; f .43 .50 .5 13; pole .48 7; bar .48; b .55 .73 .82 3.6; br .60 .72 .74 4.4; ball@2.4 .645; dir .705; fr100@1.05 .80; fr100@1.05 .885; 2exo .36 .2 90; 2mg .52 .4 90; boats .36 3.6', m='pale')
ship('tourville-class', '0:5 .73:6.4 1:10.4', 'p .1 .9; fl .01 .15; hg .16 .28 .86 6; crot .245; b .28 .73 .72 4.2; f .42 .485 .5 11; lat .45 6; bar2 .45; b .54 .73 .86 3.8; br .62 .72 .76 4.4; lat .575 9; bar .575; ds .67; fr100@1.05 .79; fr100@1.05 .875; 2exo .505 .2 90; 2tt .33 .42; boats .37 3.4', m='pale')
ship('georges-leygues-class', '0:5 .73:6.2 1:10', 'p .1 .9; fl .01 .15; hg .16 .29 .86 6; crot .265; b .29 .73 .72 4.2; f .40 .47 .5 8; b .54 .73 .88 3.8; br .62 .72 .78 4.4; lat .58 12; bar2 .58; ds .67; fr100@1.05 .86; 2exo .505 .2 90; 2mg .755 .3 60; boats .35 3.4', m='pale')
ship('cassard-class', '0:5 .73:6.2 1:10', 'p .1 .9; fl .01 .13; hg .145 .25 .86 5.6; mk13 .285; b .31 .73 .72 4.2; 2ram .235 .28 170; spg .325 .1 180; spg .325 -.1 180; f .40 .455 .5 8; b .52 .73 .88 3.8; br .62 .72 .78 4.4; ball@1.8 .57; lat .47 13; bar2 .47; ds .68; fr100@1.05 .86; 2exo .505 .22 90; boats .37 3.4', m='pale')
ship('abukuma-class', '0:4.4 .72:5.2 1:8.6', 'p .1 .9; phx .06; b .12 .20 .6 2.6; 2harp .165 .12 90; b .22 .74 .74 3.6; f .31 .37 .46 6.4; asroc .42; f .485 .54 .46 6.4; b .57 .74 .9 3; br .62 .73 .78 4.4; lat .575 11; bar .575; ds .67; mk75 .87; 2tt .30 .42; boats .45 2.6', **J)
ship('type-053h3', '0:4.6 .72:5.4 1:8.8', 'p .1 .9; fl .01 .165; hg .18 .30 .84 5.4; 2oer35@.9 .27 .26 130; b .30 .74 .74 3.6; f .40 .47 .48 7; lat .355 8; bar .355; b .54 .74 .88 3.2; br .61 .73 .78 4.2; lat .58 10; bar2 .58; band@.7 .67; 2cans4@.9 .505 .16 90; 2oer35@.9 .755 .3 20; crot .80; t2@.85 .88; boats .42 2.4', **C)
ship('type-053', '0:3.6 .5:4 .74:5 1:8', 'p .06 .92; t2@.85 .11 0 180; 2oer35@.8 .19 .26 130; b .22 .72 .62 3; f .39 .45 .44 7.4; lat .34 9; bar .34; big2h@.85 .30 0 180; big2h@.85 .505 0 0; b .56 .71 .74 2.8; br .61 .70 .68 4.2; lat .575 9; bar .575; dir@.8 .655; 2oer35@.8 .74 .28 20; t2@.85 .84; rbu .90 .12; rbu .90 -.12; rack; boats .44 3 .42', **C)
ship('ulsan-class', '0:4.2 .72:5 1:8.4', 'p .1 .9; mk75 .10 0 180; b40 .19 0 180; b .16 .22 .5 2.4; b .24 .74 .72 3.6; b40@.95 .27 0 180; f .39 .46 .48 7; b .54 .74 .88 3; br .60 .73 .78 4.2; lat .565 11; bar .565; ds .66; b40 .775; mk75 .865; 2cans4@.85 .49 .18 90; 2tt .33 .42; boats .47 2.6', m='pale')
ship('gepard-class', '0:4.8 .72:5.6 1:9', 'p .15 .9; fl .01 .15; b .17 .30 .84 3; ak630 .25 0 180; b .30 .74 .78 4; f .37 .44 .48 6; 2cans4@.9 .33 .24 100; 2cans4@.9 .505 .24 90; b .54 .74 .92 3.4; br .61 .73 .8 4.2; tow .56 .615 .36 9; band .585; bar .59; ds .68; band@.6 .455; mk75 .88; gk .785; b .76 .80 .5 1.4; boats .42 2.4', m='pale')
ship('formidable-class', H1, stl('mk75 .88', '2mg .27 .34 130', tw='.56 .68 .5 10', top='ball@1.05 .62', ssm='2harp .47 .18 90; 2harp .495 .18 90', fn='tow .36 .42 .5 6', x='pole .39 9'), m='pale')
ship('naresuan-class', '0:5 .72:5.8 1:9.2', 'p .2 .9; fl .01 .155; hg .17 .29 .84 5.4; b .29 .74 .78 4.2; f .41 .475 .48 7; lat .355 7; bar2 .355; 2harp .505 .16 90; b .54 .74 .9 3.4; br .61 .73 .8 4.2; tow .57 .625 .36 8; d3 .60; stir .68; 2oer35@.9 .27 .26 130; 2oer35@.9 .755 .3 30; v .785 .815 .36; mk45 .88; boats .43 2.4', m='pale')
ship('jose-rizal-class', H1, stl('mk75 .875', 'gk@.9 .27', tw='.57 .635 .4 9', top='d3 .605', vl='.765 .79 .3', ssm='2cans2 .505 .15 90', x='ds .69'), m='pale')
ship('martadinata-class', H1, stl('mk75 .88', 'mil .27', tw='.565 .64 .44 10', top='smartl@.7 .605', vl='.765 .795 .34', ssm='2exo .505 .16 90', fn='tow .38 .44 .5 6', x='ds .69; pole .43 6'), m='pale')
ship('lekiu-class', H1, 'fl .01 .17; hg .18 .32 .88 5.6; b .32 .74 .8 4.2; f .40 .475 .5 6; b .53 .74 .92 3.6; br .61 .73 .8 4.2; tow .565 .62 .38 9; d3 .595; tow .35 .375 .3 5; bar2 .363; ds .68; 2exo .50 .18 90; v .765 .81 .4; b57@1.15 .875; 2oer35@.8 .47 .42 90; boats .43 2', m='pale')
ship('maharaja-lela-class', H1, stl('b57@1.15 .88', '2oer35@.8 .27 .3 130', tw='.565 .66 .5 11', top='pole .61 6', vl='.765 .80 .38', ssm='2nsm .505 .15 90', fn='tow .39 .45 .5 6', x='smartl@.7 .64'), m='pale')
ship('tamandare-class', H1, stl('mk75 .88', '2mg .27 .34 130', tw='.57 .645 .44 11', top='d3 .61', vl='.765 .795 .34', ssm='2cans2 .505 .15 90', fn='tow .38 .44 .5 6', x='ds .69; b40 .28'), m='pale')
ship('niteroi-class', '0:4.8 .72:5.6 1:9.2', 'p .1 .9; fl .10 .22; mk75@.0 .5'.replace('; mk75@.0 .5', '') + '; b40 .245 0 180; hg .27 .37 .84 5.4; mk29 .32 0 180; b .37 .74 .72 3.8; f .43 .495 .5 7; b .55 .74 .88 3.2; br .61 .73 .78 4.4; lat .575 11; bar .575; ds .67; 2exo .505 .2 90; 2b40 .395 .36 90; mk8@1.1 .86; rbu .795; boats .47 2.6', m='pale')
ship('zulfiquar-class', H1, 'p .2 .88; fl .01 .16; hg .17 .30 .86 5.6; b .29 .74 .8 4.4; 2gk@.85 .275 .34 110; f .39 .46 .46 7; tow .35 .375 .3 6; bar2 .363; 2cans4 .505 .15 90; b .54 .74 .92 3.6; br .62 .73 .8 4.2; tow .57 .63 .36 8; d3 .60; band@.8 .675; crot .775; mk75 .875; rbu .82 .2; rbu .82 -.2; boats .43 2.4', m='pale')
ship('neustrashimy-class', '0:5.4 .12:5.4|7 .74:7.6 1:11', 'p .15 .9; fl .01 .11; hg .125 .24 .86 4.6; b .24 .73 .72 4; gk .27; f .34 .40 .5 7; 2cans4 .455 .2 90; f .50 .555 .5 6; tow .425 .455 .3 5; bar2 .44; b .57 .73 .88 4; br .63 .72 .78 4.2; lat .59 9; fregat .59; d3f@.6 .67; rbu .765; rv .80 .84 3 .1; fr100 .885; boats .40 3', **V_)
ship('koni-class', '0:4.2 .72:5.2 1:8.6', 'p .1 .9; mk75 .12 0 180; oer35@.9 .20 0 180; b .17 .23 .4 1.6; b .24 .72 .72 3.2; arm@.7 .27 0 180; f .37 .445 .5 6; lat .50 9; bar2 .50; b .55 .715 .84 3; br .60 .705 .74 4.2; lat .575 8; d3 .575; dir@.8 .65; oer35@.9 .745; mk75 .83; rbu .775 .24; rbu .775 -.24; boats .46 2.6', **V_)
ship('petya-class', '0:3 .72:4.4 1:7.4', 'p .1 .9; mk75 .20 0 180; b .28 .72 .64 2.8; f .37 .45 .5 5; tt4@.9 .32; b .54 .71 .76 2.6; br .58 .70 .68 3.8; lat .555 11; bar .555; dir@.7 .645; mk75 .81; rbu .75 .22; rbu .75 -.22; rbu .10 .2 180; rbu .10 -.2 180; rack; boats .46 2.6 .4', **V_)
ship('riga-class', '0:3 .5:3.4 .72:4.4 1:7.4', 'p .08 .92; t1@.9 .13 0 180; oer35@.8 .20 0 180; b .17 .72 .58 2.6; f .42 .475 .4 7; tt4@.95 .36; b .56 .71 .7 2.4; br .60 .70 .62 4; lat .555 11; bar .555; dir@.8 .655; oer35@.8 .735; t1@.9 .79; t1@.9 .865; rack; boats .48 2.6 .4', **V_)
ship('freedom-class', '0:5.6 .65:6 1:9.6', 'fl .02 .30; hg .31 .47 .92 6.4; b .46 .75 .94 5.4; ram@1.1 .43; f .47 .52 .5 6; br .63 .74 .84 4.6; tow .545 .645 .5 9; d3 .60; pole .575 7; b57@1.15 .87; 2nsm .79 .16 40; 2mg .42 .36 110; boats .57 1.6')
ship('independence-class', '0:8.6 .55:8.8 .8:8.2 1:7', 'fl .03 .33; b .345 .60 .72 5.4; hg .345 .49 .7 1; b .49 .76 .4 6.4; br .62 .745 .38 4.4; tow .54 .62 .26 9; art@1.2 .58; pole .56 7; ram .44; b57@1.15 .865; nsm .81 .0 30', m='pale', cat=(4.2, 13.4, 6.6, .56, .60), hb=14, fine=.42)
ship('thetis-class', '0:5.6 .7:6.4 1:10', 'p .1 .9; fl .02 .20; hg .21 .34 .84 6; b .34 .74 .78 4.4; f .37 .445 .5 7; b .53 .74 .9 3.6; br .60 .73 .8 4.4; lat .565 12; bar2 .565; ball@.8 .68; mk75 .85; 2mg .50 .4 90; boats .46 2.6', m='pale')

# ---------- corvettes, missile boats, battleships ----------
ship('type-056', '0:4 .2:4 .72:4.8 1:8', 'fl .01 .19; b .20 .72 .8 3.6; f .30 .37 .46 4; 2cans2 .42 .16 90; b .48 .72 .92 3.4; br .56 .71 .8 3.6; tow .52 .575 .36 7; bar .55; ram .22; ds .64; 2mg .50 .4 90; mk75 .84; boats .27 2.2', **C)
ship('type-022', '0:2.6 1:3.6', 'b .10 .46 .8 1.8; 2big2h@.62 .24 .3 180; b .40 .74 .5 1.6; br .48 .70 .44 2; pole .47 6; ds@.6 .57; ak630@.9 .82', cat=(3.2, 4.4, 1.7, 1, .72), **C)
ship('steregushchiy-class', '0:4.4 .72:5.2 1:9', 'fl .01 .17; hg .18 .30 .88 5.4; b .29 .72 .86 3.8; 2ak630 .26 .34 120; f .37 .43 .46 5; b .49 .72 .94 3.6; br .57 .71 .8 4; tow .52 .61 .5 9; ball@.8 .565; ds .67; 2cans4@.8 .455 .2 90; v .75 .775 .4; ak176@1.15 .855; gk@.8 .735; boats .33 2', **V_)
ship('buyan-class', '0:3 .7:3.4 1:5.8', 'b .16 .70 .84 2.6; mk29@.8 .20 0 180; b .36 .69 .8 2.4; f .26 .33 .4 2; br .50 .68 .74 3; tow .45 .54 .46 5; ds .50; pole .47 4; ds@.8 .62; 2ak630@.9 .40 .3 110; fr100@.95 .83; boats .3 1.6', **V_)
ship('karakurt-class', '0:3.4 .7:4 1:6.6', 'b .18 .72 .84 2.8; ak630 .23 0 180; v .30 .36 .5; b .40 .71 .86 2.6; br .52 .70 .78 3.2; tow .44 .56 .56 7; pa .45 .56 .6 9.6 navyd; ds@.9 .50; pole .47 4; ak176@1.1 .85; boats .26 1.6', **V_)
ship('nanuchka-class', '0:3 .7:3.8 1:6.6', 'p .3 .9; mk75 .10 0 180; b .20 .72 .56 2.6; ak630 .23 0 180; f .28 .34 .3 2; b .42 .70 .54 2.4; br .54 .69 .54 3; lat .44 8; bar .44; band@.9 .60; 2big3@.72 .50 .37 4; arm@.6 .80; boats .30 2.8 .3', **V_)
ship('grisha-class', '0:3 .72:4.2 1:6.8', 'p .1 .9; t2o@.75 .10 0 180; rbu@.9 .19 0 180; b .22 .71 .7 2.8; f .33 .42 .46 4.4; b .50 .70 .8 2.6; br .56 .69 .72 3.4; lat .52 9; bar .52; d3f@.45 .625; 2tt .46 .38; 2rbu@.9 .745 .24 0; arm@.7 .81; boats .29 2.6 .4', **V_)
ship('braunschweig-class', '0:4.4 .2:4.4 .72:5.4 1:8.4', 'fl .01 .19; hg .20 .29 .84 3.4; b .28 .74 .86 3.8; ram .32 0 180; 2f .36 .41 .22 3 .24; 2box2 .455 .15 90; b .50 .74 .94 3.4; br .58 .73 .8 3.8; tow .53 .615 .44 10; d3 .57; ds .68; ram@.9 .765; b .75 .785 .5 1; mk75 .855; boats .35 2', m='pale')
ship('tuo-chiang-class', '0:3.8 .7:4 1:5.4', 'fl .02 .14; b .16 .40 .8 2.2; 2cans4@.7 .24 .2 100; 2cans4@.7 .32 .2 100; b .38 .74 .84 2.8; br .52 .71 .68 2.8; tow .46 .58 .5 7; d3@.9 .53; pole .49 4; phx@.95 .42; mk75@.95 .81', cat=(4, 5, 2.4, 1, .66))
ship('kuang-hua-vi', '0:2 .6:2.4 1:4', 'b .14 .40 .7 1.2; 2box2@.6 .22 .16 60; 2box2@.6 .34 .16 60; b .38 .72 .76 2; br .48 .69 .62 2.2; tow .42 .52 .4 4; pole .47 3; oer35@.7 .80')
ship('visby-class', '0:4.2 .7:4.6 1:6.6', 'fl .05 .26; b .30 .74 .86 3.6; br .52 .71 .66 3; tow .46 .58 .5 7; ball@.6 .52; b57 .82', m='navyd', transom=.9)
ship('ada-class', '0:4.8 .2:4.8 .72:5.6 1:8.8', 'fl .01 .17; hg .18 .30 .88 5; ram .27; b .29 .73 .84 3.8; f .39 .45 .44 5; 2cans4@.85 .48 .15 90; b .52 .73 .92 3.4; br .59 .72 .8 4; tow .55 .62 .42 9; smartl@.75 .585; stir@.8 .68; mk75 .85; boats .35 2', m='pale')
ship('saar6-class', '0:4.6 .72:5.6 1:8.6', 'fl .01 .18; hg .19 .30 .86 4.6; b .29 .74 .88 4; v .32 .37 .4; f .39 .44 .4 3.6; 2box4@.8 .46 .14 90; b .50 .74 .95 4; br .60 .73 .8 4; tow .52 .625 .54 11; pa .52 .625 .6 17 navyd; pole .575 5; v .755 .79 .4; mk75 .865; 2mg .48 .42 90', B=13.5, m='navyd')
BB = dict(deck='wood', fine=.36, transom=.5, az=-48, el=20)
ship('yamato', '0:9 .25:9.6 .6:10 .8:11.4 1:16', 'p .06 .94 -3; t3@2.1 .175; b .25 .66 .56 4; t3@.95 .305 0 180; b .30 .42 .4 4; f .42 .475 .3 16; tow .345 .375 .2 12; pole .36 14; tow .505 .55 .26 26; dir@1.6 .527; bar@1.3 .54; 2t2@.75 .40 .36 95; 2t2@.75 .45 .38 90; 2t2@.75 .50 .36 85; 2t2@.75 .43 .24 90; t3@.95 .61; b .66 .72 .4 2; t3@2.1 .705; t3@2.1 .81; 2t2@.55 .355 .4 95; 2t2@.55 .56 .38 80; crane .02', m='ijn', **BB)
ship('bismarck', '0:7.6 .25:8 .75:9 1:13.6', 'p .06 .94 -3; t26@2 .13; b .19 .24 .4 3; t26@2 .215; b .27 .70 .56 4; b .30 .38 .4 4; dir@1.5 .32 0 180; f .475 .53 .32 14; tow .40 .425 .16 12; pole .413 16; tow .565 .61 .3 20; dir@1.5 .587; 2t2 .39 .36 100; 2t2 .47 .38 90; 2t2 .57 .36 80; b .62 .69 .44 4; t26@2 .755; b .73 .78 .4 0.3; t26@2 .845; 2t2@.6 .43 .28 90; 2t2@.6 .54 .28 90; king@.7 .455; boats .50 6 .3 navyd', m='navy', **BB)
ship('iowa-class', '0:7 .25:7.6 .62:9 .82:11.4 1:15.6', 'p .08 .92 -3; t3@2 .165; b .24 .64 .52 5; b .28 .36 .36 4; dir@1.4 .30 0 180; f .375 .415 .3 14; pole .36 24; f .485 .525 .3 14; tow .55 .59 .26 22; sps49 .57; dir@1.4 .60; b .58 .64 .4 5; 2t2@.95 .33 .38 100; 2t2@.95 .41 .4 90; 2t2@.95 .49 .4 90; 2t2@.95 .55 .4 85; 2t2@.95 .60 .38 75; 2phx .455 .3 90; 2box4@.9 .44 .2 90; b .64 .68 .36 3; t3@2 .69; t3@2 .79; fl .01 .09', m='navy', **BB)
ship('niels-juel-class', '0:3.8 .72:4.6 1:7.4', 'p .1 .9; mk29@.85 .15 0 180; b .08 .20 .6 1.2; b .24 .74 .8 3; f .36 .43 .46 4.6; 2harp@.9 .30 .2 90; b .50 .74 .92 2.8; br .57 .73 .8 3.4; lat .535 10; bar .535; ds .64; mk75 .86; 2mg .47 .4 90; boats .42 2.4', m='pale')
ship('espora-class', '0:4.6 .2:4.6 .72:5.4 1:8.4', 'p .2 .88; fl .01 .17; hg .18 .27 .8 4.6; b40 .235 0 180; b .26 .74 .78 3.8; 2f .36 .41 .24 3.4 .22; 2exo@.9 .32 .2 90; b .50 .74 .92 3; br .60 .73 .8 3.8; lat .56 10; bar .56; ds .66; b40 .765; mk75 .855; 2tt .44 .42; boats .46 2.4')
ship('gowind', H1, stl('b57@1.1 .88', 'ram .265', hg='.17 .30 .9 5.4', mid='.29 .53 .84 4', fw='.51 .745 .94 5', br='.605 .735 .8 4', fn='tow .40 .45 .46 5', tw='.565 .66 .48 12', top='d3 .61', vl='.77 .805 .4', ssm='2exo@.9 .49 .15 90', x='ds .70'), L=102, B=16, m='pale')
ship('parchim-class', '0:3 .72:4 1:6.4', 'p .1 .9; ak230 .13 0 180; b .18 .71 .7 2.6; f .38 .46 .42 3; b .52 .70 .82 2.6; br .57 .69 .72 3.2; lat .54 9; bar .54; dir@.7 .635; 2rbu@.9 .745 .22 0; ak176@.85 .82; 2tt .40 .38; rack; boats .30 1.8 .38', **V_)
ship('pauk-class', '0:2.8 .5:3.2 .8:4.2 1:6.2', 'p .55 .9; box1@.8 .02; b .10 .70 .6 2.4; ak630 .20 0 180; b .42 .67 .52 2.2; br .54 .665 .56 2.8; lat .475 8; nav .475; dir@.7 .60; 2tt@.9 .34 .34; ak176@.95 .845; 2rbu@.8 .735 .22 0; boats .28 1.8 .36', **V_)
ship('khareef-class', '0:4.8 .2:4.8 .72:5.8 1:9', stl('mk75 .875', '2mg .27 .34 130', hg='.17 .30 .9 5.2', mid='.29 .53 .84 4', fw='.51 .745 .94 4.8', br='.605 .735 .8 4', tw='.565 .635 .42 9', top='smartl@.7 .60', vl='.77 .80 .4', ssm='2exo@.9 .50 .15 90', x='ds .69'), m='pale')
ship('kamorta-class', '0:4.8 .2:4.8 .72:5.6 1:9', stl('mk75 .885', '2ak630 .26 .34 120', hg='.17 .30 .9 5.4', mid='.29 .53 .84 4', fw='.51 .745 .94 4.8', br='.605 .735 .8 4', tw='.555 .63 .42 9', top='fregat .592', vl=None, ssm='', x='ds .69; rbu .80 .2; rbu .80 -.2; 2tt .46 .42'), m='pale')
ship('khukri-class', '0:4 .2:4 .72:5 1:8', 'p .1 .9; fl .01 .16; b .17 .73 .76 3.4; 2ak630 .22 .3 120; f .34 .41 .48 5; b .50 .73 .9 3; br .57 .72 .78 3.6; lat .53 11; bar2@.9 .53; band@.75 .645; 2cans2@1.5 .77 .24 14; ak176 .86; boats .40 2.4', m='pale')
ship('gumdoksuri-class', '0:3 .6:3.4 1:6', 'b .12 .40 .8 2; 2cans2@.8 .20 .16 90; b40 .32 0 180; b .38 .73 .9 2.8; br .50 .72 .78 3; tow .46 .57 .5 6; ds .52; pole .485 4; mk75@.95 .84', m='pale')
ship('ching-chiang-class', '0:2.8 .6:3.2 .8:4.2 1:6', 'p .3 .9; b .18 .72 .7 2.6; 2cans2@.8 .24 .2 90; f .33 .39 .4 2.4; b .44 .71 .72 2.4; br .52 .70 .68 2.8; lat .47 8; nav .47; ds@.8 .58; mk75@.95 .83; oer35@.8 .13 0 180; boats .29 2.6 .36')
ship('cyclone-class', '0:2.4 .6:2.8 1:4.8', 'b .22 .72 .74 2.2; br .50 .71 .66 2.8; lat .455 8; nav .455; b .28 .40 .5 1.4; mg@1.2 .82; mg@1.2 .20 0 180; 2mg .42 .34 100; rhib .08', transom=.92)
ship('river-class-opv', '0:5 .24:5 .72:6 1:9', 'p .3 .88; fl .01 .20; b .32 .73 .84 3.6; f .39 .45 .4 5; 2jib@.6 .27 .26 160; b .50 .73 .9 3.2; br .57 .72 .82 3.6; lat .535 9; nav .535; ds .64; mil .84; rhib .29 .3; rhib .29 -.3', m='rn', deck='rndeck')
ship('harry-dewolf-class', '0:6.6 .26:6.6|9 .74:9.6 1:12.6', 'p .3 .86; fl .01 .16; hg .17 .30 .88 6; b .30 .73 .9 4.6; f .38 .44 .4 6; b .46 .72 .9 4; br .56 .71 .92 4; tow .50 .565 .34 8; nav@1.3 .535; ds .62; jib@.8 .24 .3 150; mil .84; boats .35 1.6')
ship('hayabusa-class', '0:2.6 .6:3 1:4.8', 'b .14 .38 .7 1.4; 2cans2@.8 .18 .16 150; b .38 .73 .78 2.4; br .50 .71 .7 2.6; lat .455 7; nav .455; f .30 .35 .4 1.4; mk75@.95 .83; 2mg@.9 .42 .3 90', **J)
ship('hamina-class', '0:2.6 .6:3 1:4.8', 'b .16 .72 .84 2.2; br .48 .69 .72 2.4; tow .42 .56 .5 5; ds .49; b57@.95 .82; box4@.6 .22 0 180', m='nato')
ship('skjold-class', '0:3.6 .7:3.8 1:4.6', 'b .16 .74 .7 2.4; br .48 .70 .56 2.4; tow .42 .55 .4 5; ds@.8 .49; mk75@.95 .83', m='jungle', cat=(3, 5.2, 2.2, 1, .7))
ship('hauk-class', '0:1.8 .6:2.2 1:3.8', 'b .38 .68 .6 1.8; br .46 .66 .5 2; lat .43 5.5; nav@.8 .43; b40@.95 .82; mg .32 0 180; 2box1@.62 .22 .2 150; 2box1@.62 .10 .2 150; 2cans1@.8 .62 .42 6; dir@.5 .57', m='nato')
ship('tiger-class-fac', '0:2.2 .6:2.6 1:4.6', 'b .36 .72 .6 2.2; br .50 .69 .52 2.4; lat .455 7; nav .455; ds@.7 .56; mk75@.95 .83; b40@.95 .09 0 180; exo@.7 .30 .12 50; exo@.7 .21 -.12 -50', m='pale')
ship('gepard-class-fac', '0:2.4 .6:2.8 1:5', 'b .32 .72 .62 2.2; br .50 .69 .54 2.6; lat .455 8; nav .455; ds .57; mk75@.95 .83; ram@.8 .08; exo@.75 .27 .12 50; exo@.75 .19 -.12 -50', m='pale')
ship('pegasus-class', '0:3.4 .6:3.8 1:5.6', 'b .28 .70 .66 2.4; br .48 .67 .6 2.6; pole .44 6; ds .53; f .30 .37 .36 1.6; mk75@.95 .80; 2harp@.75 .09 .22 160', transom=.9)
ship('hai-ou-class', '0:1.2 .6:1.5 1:2.6', 'b .36 .68 .56 1.1; br .46 .65 .48 1.4; pole .43 3.4; nav@.45 .43; 2box1@.55 .20 .26 10; mg@.8 .78; mg@.8 .06 0 180')
ship('saar4-class', '0:2.2 .6:2.6 1:4.8', 'b .52 .76 .6 2.2; br .60 .74 .52 2.4; lat .565 7; bar@.8 .565; ds@.7 .65; mk75@.95 .85; phx@.9 .06; harp@.75 .44 .1 60; harp@.75 .38 -.1 -60; gab@.9 .28 .14 30; gab@.9 .20 -.14 -30', m='navyd')
ship('saar45-class', '0:2.2 .6:2.6 1:4.8', 'b .46 .76 .62 2.2; br .60 .74 .54 2.4; tow .52 .59 .42 6; d3@.7 .555; ds@.7 .65; phx@.9 .85; mk75@.95 .07 0 180; harp@.75 .40 .1 60; harp@.75 .35 -.1 -60; v .16 .24 .5; gab@.9 .29 .14 30', m='navyd')
ship('ambassador-mk3', '0:3 .6:3.4 1:5.8', 'b .14 .40 .8 1.6; 2harp@.75 .24 .16 80; ram@.8 .33; b .40 .73 .86 2.6; br .52 .72 .74 2.8; tow .46 .57 .5 7; d3@.8 .52; ds@.8 .61; phx@.9 .10; mk75@.95 .84', m='pale')
ship('roussen-class', '0:3 .6:3.4 1:5.8', 'b .14 .40 .78 1.6; 2exo@.75 .22 .16 100; ram@.8 .33; b .40 .73 .84 2.6; br .52 .72 .74 2.8; lat .47 7; d3@.8 .47; ds@.8 .60; mk75@.95 .84', m='pale')
ship('kilic-class', '0:2.8 .6:3.2 1:5.6', 'b .34 .73 .74 2.4; br .52 .72 .66 2.6; tow .44 .54 .46 6; d3@.8 .49; stir@.6 .62; mk75@.95 .84; b40@.95 .08 0 180; harp@.75 .28 .14 70; harp@.75 .20 -.14 -70', m='pale')

# ---------- replenishment ships ----------
OI = dict(fine=.30, transom=.92, deck='rndeck')
def aor(br, aft, st, fnl, x='', m='navy', hull='0:9 .8:9 .9:11 1:13.5', **k):
    """bridge block | after block | replenishment stations | funnel"""
    b0, b1 = br; a0, a1 = aft; bw = f'b {b0} {b1} .92 9; br {b0 + .012} {b1 - .006} .96 4.6; tow {b0 + .02} {b0 + .05} .24 11; nav {b0 + .035}; ds {b1 - .03}'
    ship(k.pop('ids'), hull, f'p .06 .94 -4; fl .01 {a0 - .012:.3f}; hg {a0} {a0 + .07:.3f} .9 8; b {a0 + .06:.3f} {a1} .9 10; f {fnl} .3 9; {bw}; ' + ' ; '.join(f'ras@{s[1] if isinstance(s, tuple) else 1} {s[0] if isinstance(s, tuple) else s}' for s in st) + '; ' + x, m=m, az=-52, el=20, **{**OI, **k})
aor((.70, .80), (.14, .30), (.38, .46, .54, .62), '.24 .285', 'boats .26 6 .46; b .82 .90 .7 1.6', ids='supply-class')
aor((.12, .19), (.13, .24), (.33, .42, .51, .60, .69), '.20 .235', 'cargo .30 .74 5 .5 1.2; boats .22 6 .46; b .86 .92 .6 2', ids='henry-j-kaiser-class', hull='0:9 .8:9.4 .9:12 1:14')
aor((.79, .87), (.15, .27), (.36, .45, .54, .63, .71), '.21 .25', 'cargo .32 .76 5 .5 1.4; boats .24 6 .46', ids='john-lewis-class', hull='0:10 .82:10 .9:13 1:15')
aor((.72, .82), (.14, .30), (.38, .47, .56, .65), '.24 .285', 'cargo .34 .70 4 .5 2.4; boats .78 6 .46; b .84 .90 .6 2', ids='lewis-and-clark-class', hull='0:11 .82:11 .9:13 1:15')
aor((.70, .81), (.14, .29), (.37, .46, .55, .63), '.23 .28', '2ak630 .28 .3 90; 2ak630 .80 .32 60; boats .74 6 .46; tow .20 .23 .2 9', ids='type-901', hull='0:10 .82:10 .9:12 1:14')
aor((.68, .79), (.15, .30), (.40, .50, .60), '.24 .285', '2ak230 .86 .26 30; 2ak230 .29 .28 120; boats .72 6 .46', ids='type-903')
aor((.66, .78), (.16, .29), (.38, .47, .56), '.23 .275', 'phx .84; phx .285 0 180; boats .71 6 .46; ball@.8 .20', ids='mashu-class')
aor((.62, .75), (.16, .28), (.37, .46, .55), '.22 .265', 'boats .68 6 .46; kdish .25', ids='towada-class', hull='0:7 .8:7 .9:9 1:11')
aor((.64, .77), (.16, .30), (.39, .48, .57), '.24 .285', 'phx .84; phx .29 0 180; 2b40@.9 .30 .34 90; boats .70 6 .46; crot .80; crot .27 0 180', ids='panshih')
aor((.74, .84), (.13, .28), (.38, .48, .58), '.22 .27', 'phx .88; phx .27 0 180; 2mil@.8 .73 .4 90; boats .24 6 .46; ds .25', ids='tide-class', m='rn')
aor((.70, .80), (.14, .32), (.42, .58), '.26 .305', '2mg .31 .4 90; 2mg .79 .4 60; crane .47; crane .53; cargo .38 .64 3 .6 2.4 orange; boats .27 6 .46; b .84 .9 .6 1.6', ids='berlin-class', m='pale', hull='0:7.6 .8:7.6 .9:10 1:12')
aor((.62, .76), (.15, .25), (.34, .44, .54), '.20 .24', 'b40 .83; 2mg .75 .4 60; crot@.8 .24 .3 90; boats .67 6 .46', ids='durance-class', m='pale', hull='0:7 .8:7 .9:9 1:11')
aor((.76, .86), (.14, .29), (.39, .50, .61), '.23 .275', '2b40@.9 .87 .24 30; 2b40@.9 .28 .3 120; boats .26 6 .46; ball@.9 .81', ids='jacques-chevallier-class', m='pale')
ship('boris-chilikin-class', '0:8 .3:8|6.6 .78:6.6|9 1:12', 'p .05 .95 -4; fl .01 .09; b .10 .29 .9 9; f .20 .26 .34 9; br .27 .30 .8 3; king .40; king .52; king .64; ras@.9 .46; ras@.9 .58; b .70 .79 .92 8; br .71 .785 .96 4.4; tow .72 .745 .24 11; nav .73; t2o .93; t2o .105 0 180; 2ak630 .28 .3 90; 2ak630 .78 .32 60; boats .24 6 .44', m='pale', az=-52, el=20, **OI)
aor((.68, .78), (.14, .28), (.38, .48, .58), '.22 .265', '2ak630 .84 .26 30; 2ak630 .27 .3 120; jib .33 .3 90; boats .72 6 .46', ids='deepak-class', m='pale')
aor((.74, .85), (.13, .29), (.39, .50, .61), '.23 .275', 'phx .88; phx .28 0 180; boats .26 6 .46; ds .26', ids='soyang', m='pale')
aor((.64, .77), (.17, .29), (.39, .50), '.23 .28', '2b40 .29 .3 120; b40 .83; boats .70 5 .46', ids='cheonji-class', m='pale', hull='0:6 .8:6 .9:8 1:10')
aor((.71, .82), (.15, .30), (.41, .51, .61), '.24 .285', 'boats .75 6 .46; cargo .37 .44 1 .5 2 orange', ids='cantabria', m='pale')
aor((.78, .88), (.26, .42), (.50, .60), '.36 .405', 'gk .92; gk .41 0 180; 2mil@.8 .43 .4 90; crane .70; cargo .64 .75 2 .6 2.4 orange; boats .37 6 .46; apar@1.1 .83; well .7', ids='karel-doorman-jss', hull='0:11 .85:11 .92:13 1:15')
aor((.76, .87), (.14, .29), (.39, .50, .61), '.23 .275', 'crane .70; boats .26 6 .46; ds .26; tow .80 .83 .3 13', ids='vulcano', m='pale')

# ---------- minelayers and mine hunters ----------
ship('uraga-class', '0:8 .3:8 .8:8.4 1:12', 'p .1 .9 -3; well .5; fl .01 .20; hg .21 .31 .88 7; b .29 .70 .88 5.4; 2f .36 .42 .2 7 .3; b .52 .69 .9 4.4; br .57 .685 .92 3.6; lat .53 12; ball@.6 .47; nav .53; ds .63; mk75 .83; boats .46 5 .46; crane .33', az=-48)
ship('wonsan-class', '0:5 .2:5 .72:5.6 1:8.6', 'p .1 .9; mines .02 .15; b .18 .72 .78 3.4; 2b40@.9 .28 .24 100; f .37 .43 .46 5; b .50 .71 .9 3; br .57 .70 .8 3.4; lat .53 11; kdish@.8 .53; ds .635; mk75 .85; 2tt .46 .42; boats .40 2.6', m='pale')
ship('nampo-class', '0:5.4 .2:5.4 .72:6 1:9', 'p .1 .9; fl .03 .18; mines .02 .14; b .20 .72 .86 3.6; f .36 .42 .46 5; b .50 .71 .9 3.2; br .57 .70 .84 3.6; tow .505 .57 .42 9; d3@.8 .54; ds .64; v .76 .80 .3; mk75 .87; 2tt .46 .42; boats .40 2.6', m='pale')
ship('min-jiang-class', '0:2.4 .55:2.6 1:4.4', 'mines .02 .30; b .38 .74 .8 2; br .48 .72 .72 2.2; lat .45 6; nav .45; f .38 .43 .34 1.8; mg@1.1 .83', transom=.95)
ship('alesha-class', '0:4.6 .3:4.6 .72:5.2 1:7.8', 'p .1 .9; mines .02 .22; b .30 .74 .78 3.2; f .42 .48 .34 5; b .52 .73 .82 3; br .59 .72 .72 3.2; lat .555 11; bar .555; dir@.8 .63; 2t2o@.01 .5; t2o@.9 .83; jib@.6 .26 .2 150; jib@.6 .26 -.2 210; jib@.6 .92; boats .45 2.8', m='pale')
ship('hameenmaa-class', '0:4 .7:4.4 1:6.8', 'p .1 .9; mines .02 .22; rack; b .26 .74 .84 3; f .36 .42 .4 3.6; b .50 .73 .86 2.6; br .57 .72 .78 3; tow .505 .57 .42 7; d3@.75 .54; ds@.8 .64; v .285 .325 .4; 2rbu@.7 .765 .24 0; b57@.95 .85; 2mg .45 .38 90; boats .40 2.2', m='nato')
ship('type-918', '0:4.2 .3:4.2 .72:4.8 1:7.6', 'p .1 .9; mines .02 .24; b .28 .72 .76 3; f .38 .44 .34 4; b .50 .71 .8 2.8; br .57 .70 .72 3; lat .53 10; nav .53; 2ak230@.01 .5; ak230 .85; ak230 .26 0 180; jib@.55 .22 .2 160; boats .42 2.6', m='pale')
ship('carlskrona', '0:7 .75:7 1:10', 'p .08 .9 -2.4; fl .02 .20; b .22 .74 .9 4.6; f .36 .42 .4 6; b .52 .73 .88 3.4; br .58 .72 .8 3.4; lat .54 11; kdish@.8 .54; ds .65; b40 .85; b40 .235 0 180; boats .44 3', m='pale')
ship('soya', '0:5 .3:5 .7:5.6 1:8.4', 'p .08 .9; fl .02 .20; mines .02 .2; b .22 .72 .8 3.6; f .36 .43 .42 5.4; b .52 .71 .84 3; br .58 .70 .76 3.2; lat .54 11; bar .54; dir@.9 .64; three .85; 2mg .28 .34 110; tt@.9 .33; boats .40 2.8')
MH = dict(az=-46, el=18, transom=.9)
def mhc(ids, gun, fn='.40 .47 .4 3', aft='jib@.45 .08 .2 170; jib@.45 .08 -.2 190; drum@.7 .17', hull='0:3.6 .42:3.6|5.6 .8:6 1:7.6', x='', **k):
    """minehunter: raised forecastle, bridge a little ahead of the middle, a low sweep deck with cranes behind"""
    ship(ids, hull, f'p .1 .9 -1.6; {aft}; b .26 .44 .66 3.4; b .43 .72 .82 2.4; f {fn}; br .53 .71 .74 2.6; lat .49 8; nav .49; ds@.7 .61; {gun}; {x}', **{**MH, **k})
mhc('avenger-class', '2mg .47 .40 90; 2mg .74 .3 60', fn='.38 .45 .42 5', x='boats .34 2 .4', hull='0:4 .36:4|6 .8:6.6 1:9')
mhc('osprey-class', '2mg .74 .3 60', fn='.38 .46 .44 3.6', x='rhib@.8 .30 .3')
mhc('tripartite-class', 'mg@1.2 .83', x='rhib@.7 .32 .28', m='pale')
mhc('hunt-class', 'mil@.9 .82', x='rhib@.7 .33 .3; 2mg@.8 .46 .38 90', m='rn', deck='rndeck')
mhc('sandown-class', 'mil@.9 .82', hull='0:3.4 .42:3.4|5.6 .8:6 1:7.8', x='2mg@.8 .48 .38 90', m='rn', deck='rndeck')
mhc('segura-class', 'mg@1.2 .82', hull='0:3.4 .42:3.4|5.6 .8:6 1:7.8', m='pale')
mhc('frankenthal-class', 'mg@1.2 .83', fn='.36 .43 .4 3', x='rhib@.7 .22 .26; kdish@.5 .46', m='pale')
mhc('lerici-class', 'mg@1.2 .83; mg@1.1 .24 0 180', x='kdish@.5 .40', m='pale')
mhc('sugashima-class', 'mg@1.3 .84', fn='.36 .43 .4 4', x='rhib@.7 .30 .3', hull='0:3 .38:3|5 .8:5.6 1:7.6')
mhc('awaji-class', 'mg@1.3 .84', fn='.36 .42 .4 4', x='rhib@.7 .30 .3; ball@.4 .47', hull='0:3.4 .38:3.4|5.4 .8:6 1:8')
mhc('yaeyama-class', 'mg@1.3 .84', fn='.37 .44 .42 4.6', x='boats .32 2 .42', hull='0:3.8 .38:3.8|5.8 .8:6.4 1:8.6')
mhc('ganggyeong-class', 'mg@1.2 .83', x='rhib@.7 .30 .28', m='pale')
mhc('yangyang-class', 'mg@1.2 .83', fn='.37 .44 .4 3.6', x='rhib@.7 .30 .3; crane@.5 .12', m='pale')
mhc('alexandrit-class', 'ak630@.9 .83', hull='0:3.6 .40:3.6|6 .8:6.4 1:8.6', fn='.37 .44 .42 3.4', x='rhib@.8 .18 0; tow .47 .52 .36 5', m='pale')
ship('natya-class', '0:3.4 .3:3.4 .7:4 1:6.4', 'p .1 .9; drum@.8 .10; jib@.5 .05 .2 170; jib@.5 .05 -.2 190; ak230@.85 .24 0 180; b .28 .70 .76 2.8; f .36 .43 .4 3; b .48 .69 .82 2.4; br .54 .68 .7 2.6; lat .50 9; nav .50; dir@.7 .60; 2rbu@.8 .75 .22 0; ak230@.9 .84; boats .40 2', m='pale', **MH)
ship('type-081', '0:3.4 .3:3.4 .7:4 1:6.6', 'p .1 .9; drum@.8 .12; jib@.5 .06 .2 170; jib@.5 .06 -.2 190; b .26 .70 .78 2.8; f .36 .43 .42 3.4; b .48 .69 .84 2.4; br .54 .68 .74 2.6; lat .50 8; nav .50; ds@.7 .61; ak230@.9 .83; boats .40 2', B=9.6, m='pale', **MH)
ship('oksoy-class', '0:4.4 .8:4.4 1:5.2', 'b .30 .82 .7 2.4; br .52 .80 .62 2.6; tow .46 .52 .3 4; nav .49; jib@.45 .10 .2 170; jib@.45 .10 -.2 190; drum@.7 .16 ; 2box1@.6 .42 .2 60; mg .88; 2f .30 .36 .16 2 .3', cat=(3.4, 5, 2.6, 1, .82), m='nato', az=-42, el=20)
ship('koster-class', '0:3.2 .4:3.2|5 .8:5.4 1:7', 'p .1 .9 -1.4; b .26 .42 .66 3; b .41 .72 .84 2.2; br .52 .71 .76 2.4; f .40 .46 .4 2.6; lat .48 7; nav .48; ds@.7 .60; b40@.9 .83; jib@.45 .10 .2 170; drum@.7 .18', m='nato', **MH)
ship('city-class', '0:4.6 .24:4.6|7 .8:7.4 1:10', 'p .3 .9 -2.2; crane@.5 .05; rhib@.9 .12 .22; rhib@.9 .12 -.22; b .25 .74 .9 4.4; hg .25 .30 .86 4.4; f .36 .41 .3 3.6; b .50 .73 .92 3.2; br .57 .72 .9 3.6; tow .50 .57 .44 8; ds .63; ball@.5 .53; b40 .85; 2mg .76 .34 60; boats .44 3 .47', m='pale', az=-46, el=19)

# ---------- rescue and salvage ----------
RS = dict(az=-48, el=20, transom=.92)
def dsv(L_, m='white'): body([(-L_ * .5, .3, .3, 1.6), (-L_ * .42, 1.2, 1.2, 1.7), (L_ * .36, 1.3, 1.3, 1.7), (L_ * .5, .5, .6, 1.6)], m, 18); cyl((0, 0, 2.6), (0, 0, 3.6), .6, m, n=14); box(0, 0, .3, L_ * .6, 2.2, .5, 'gun')
GEAR.update(dsv=L_(dsv, 11), dsvo=L_(dsv, 11, 'orange'), dsvy=L_(dsv, 8, 'yellow'), pad=lambda: (cyl((0, 0, 0), (0, 0, .5), 7.4, 'flight', n=28), cyl((0, 0, .5), (0, 0, .56), 5.2, 'white', n=28), cyl((0, 0, .56), (0, 0, .6), 4.7, 'flight', n=28), cyl((-1, 0, -4), (-1, 0, 0), 1.4, 'navy', n=14)))
AFT.update({'dsv', 'dsvo', 'dsvy', 'pad'})
ship('pigeon-class', '0:6.4 .85:6.4 1:7.4', 'b .50 .78 .8 3; br .60 .78 .74 3.2; b .52 .60 .5 3; lat .56 10; nav .56; 2f .46 .52 .12 6 .36; king@.7 .36; king@.7 .20; dsv .28; fl .02 .14; boats .66 2 .44; 2mg .82 .34 40', cat=(7.9, 9.1, 4.6, 1, .84), hb=0, **RS)
ship('safeguard-class', '0:4.6 .42:4.6|7 .8:7.4 1:10', 'p .1 .9 -2; aframe .03; jib@.9 .34 0 150; drum .16; drum .24; b .40 .72 .84 3; br .54 .70 .82 3.4; f .44 .49 .4 5; lat .52 11; nav .52; mil@.7 .67 .3 60; king@.7 .80; boats .47 2.6', **RS)
ship('chihaya', '0:8 .75:8 1:11.4', 'p .1 .9 -3; fl .01 .20; b .24 .34 .9 5; b .40 .74 .94 6; king@.8 .37; dsv .36; f .42 .48 .4 6; br .58 .73 .96 4; tow .52 .57 .34 10; nav .55; ball@.9 .50; crane .28; boats .65 5 .46', **RS)
ship('chiyoda', '0:8.4 .75:8.4 1:12', 'p .1 .9 -3; fl .01 .20; b .23 .33 .92 6; b .40 .75 .94 6.6; king@.8 .36; dsvo .36; tow .42 .47 .44 7; br .59 .74 .97 4.2; tow .52 .58 .36 11; nav .56; ball@.9 .50; crane .27; boats .66 5 .46', **RS)
ship('type-926', '0:7 .75:7 1:11', 'p .1 .9 -3; fl .01 .17; aframe@1.3 .20 0 -90; dsvo .26; jib .33 .3 150; b .36 .72 .94 6; f .39 .45 .42 6; br .56 .71 .96 4; tow .50 .55 .34 10; nav .53; ball@.8 .47; ds .64; boats .64 5 .46', m='pale', **RS)
ship('cheonghaejin', '0:6.4 .72:6.4 1:9.4', 'p .1 .9 -2.4; aframe@1.3 .03; dsvy .12; jib .22 .3 150; b .28 .72 .92 4.6; fl .28 .44; f .46 .51 .4 5; br .57 .71 .92 3.6; lat .54 10; nav .54; ds .64; mg .80; boats .60 3.4 .46', m='pale', **RS)
ship('tongyeong-class', '0:5 .40:5|7.6 .75:8 1:11', 'p .1 .9 -2.4; aframe@1.2 .02; jib@1.1 .28 .28 160; drum .10; drum .17; b .34 .73 .9 4; fl .02 .001; f .42 .48 .42 5; br .56 .72 .94 3.6; tow .50 .555 .4 8; nav .53; ds .64; ram@.01 .5; mg .79; boats .47 3 .46', m='pale', **RS)
def kommuna(L, B):
    """Two separate hulls with open water between them, joined only at the ends and by four gantries."""
    for c in S2:
        with at(0, c * 6.7, 0):
            h = Fleet(L, 5.2, '0:4.4 .85:4.6 1:5.8', m='navyd', fine=.4, transom=.8); [h.item(t) for t in ('p .1 .9 -1.4', 'b .10 .24 .7 2.6 cream', 'b .60 .72 .7 2.6 cream', 'boats .17 2 .1')]
            for u in (.28, .42, .56, .70):
                x = h.x(u); tube([(x, 0, 4.4), (x, -c * 3.2, 19)], .5, 'navy')
    X = lambda u: (u - .5) * L
    for u in (.28, .42, .56, .70): tube([(X(u), -3.5, 19), (X(u), 3.5, 19)], .55, 'navy')
    [tube([(X(.28), k * 3.5, 19), (X(.70), k * 3.5, 19)], .5, 'navy') for k in S2]; cyl((X(.49), 0, 19), (X(.49), 0, 7.6), .16, 'gun', n=6)
    for a, b in ((.02, .09), (.76, .90)): box((X(a) + X(b)) / 2, 0, 3.6, X(b) - X(a), 13.4, 1.6, 'navyd'); box((X(a) + X(b)) / 2, 0, 4.45, X(b) - X(a), 13.4, .12, 'deck')
    with at(X(.83), 0, 4.5): blk(-6, 5, 11, 0, 5, 'cream', f=.8, b=.5, s=.5); blk(-3, 4.4, 8, 5, 7.6, 'cream', f=1, s=.6); box(4.3, 0, 6.6, .4, 7, 1, 'glass'); cyl((-4.6, 0, 5), (-4.6, 0, 11), 1.1, 'navyd', n=16); cyl((0, 0, 7.6), (0, 0, 17), .22, 'navyd', n=8)
    with at(X(.49), 0, 4.2): dsv(11, 'yellow')
MODELS['kommuna'] = dict(fn=lambda: kommuna(96, 18.6), ids=['kommuna'], size=96, side='side', az=-46, el=24, roll=0, plat=[])
ship('igor-belousov', '0:6.6 .5:6.6|9 .8:9.4 1:12', 'p .1 .9 -3; jib@1.3 .12 .26 170; king@.8 .28; dsvo .24; dsvy .40; b .46 .80 .94 5; b .56 .80 .9 3; br .62 .79 .96 4; tow .56 .61 .36 9; nav .59; ball@.8 .52; f .48 .53 .3 5; 2ds .50 .3; pad .90 0 0; boats .60 5 .46', m='pale', **RS)
ship('belos', '0:5 .45:5|9 .8:9.6 1:12', 'p .1 .9 -2.4; jib@1.6 .30 .3 170; aframe@1.4 .04; dsvo .14; b .43 .82 .94 6; b .52 .82 .9 3.4; br .62 .81 .96 4; tow .56 .61 .3 8; nav .585; 2f .46 .50 .12 9 .36; pad@1.1 .90; boats .62 5 .46', m='pale', **RS)
ship('swift-rescue', '0:4.6 .48:4.6|8 .8:8.6 1:11', 'p .1 .9 -2.4; aframe@1.4 .03; dsvo .13; jib@1.2 .34 .3 170; b .44 .82 .94 5.4; br .60 .81 .96 4; tow .54 .59 .3 8; nav .57; 2f .47 .51 .12 6 .34; pad@.9 .90; boats .60 4 .46', B=18, m='white', deck='red', **RS)
ship('ins-nistar', '0:6 .42:6|9 .8:9.6 1:12.4', 'p .1 .9 -3; aframe@1.4 .03; dsvo .14; jib@1.5 .32 .3 170; b .40 .80 .94 6; b .50 .80 .9 3.4; br .60 .79 .96 4; tow .53 .59 .34 10; nav .57; ball@.8 .48; 2f .43 .47 .12 9 .36; pad@1.1 .90; 2ak630@.9 .46 .4 110; boats .60 5 .46', m='pale', **RS)
# ---------- intelligence and tracking ----------
IN = dict(az=-48, el=19)
ship('type-815', '0:7.6 .75:7.6 1:11', 'p .1 .9 -3; fl .01 .18; hg .19 .29 .9 6; b .28 .74 .9 5; ball@1.9 .40; f .46 .51 .4 7; ball@1.7 .55; br .62 .73 .92 4; lat .60 13; ball@1.0 .67; ak230 .85; 2mg .34 .42 100; boats .46 5 .46', m='pale', **IN)
ship('vishnya-class', '0:6 .3:6 .72:6.6 1:10', 'p .1 .9 -2.4; b .14 .74 .88 4; ball@1.2 .22; ball@1.2 .32; f .37 .43 .4 5; lat .48 16; bar .48; lat .30 9; br .58 .73 .9 4; lat .55 11; ds .66; ball@.8 .64; ak630 .83; ak630 .09 0 180; boats .42 4', m='pale', **IN)
ship('yuriy-ivanov-class', '0:6.4 .3:6.4 .72:7 1:10.4', 'p .1 .9 -2.4; fl .02 .001; b .16 .74 .9 4.6; tow .24 .30 .5 6; ball@1.1 .27; f .38 .44 .42 5; tow .48 .54 .5 11; ball@.9 .51; br .60 .73 .94 4; ball@.9 .67; ball@.7 .20; 2mg .82 .24 40; 2mg .14 .3 140; boats .42 4 .46', m='pale', **IN)
ship('balzam-class', '0:6.4 .3:6.4 .72:7 1:10.4', 'p .1 .9 -2.4; b .12 .74 .88 4.4; ball@1.9 .28; ball@1.7 .47; f .36 .42 .4 6; lat .53 16; lat .22 10; br .60 .73 .9 4; bar .53; ak630 .83; jib@.7 .07 .2 160; boats .43 4', m='pale', **IN)
ship('pueblo', '0:3 .55:3|4.8 .8:5.2 1:7.6', 'p .1 .9 -1.4; b .12 .44 .78 2.6; f .22 .27 .3 4.4; b .40 .60 .84 2.6; br .44 .58 .72 2.8; lat .42 13; bar .42; pole .30 9; lat .70 8; b .60 .72 .5 1.4; 2mg .16 .3 120; boats .28 2.6 .4', az=-46, el=19)
ship('liberty', '0:9 .22:9|7 .74:7|9.6 1:12.4', 'p .05 .95 -3.4; b .40 .60 .9 6; b .42 .58 .8 3; br .52 .59 .84 3; f .46 .50 .3 7; pole .57 14; kdish@2.0 .30; pole .34 12; pole .72 16; pole .80 14; lat .20 13; b .06 .14 .6 3; king@.7 .24; king@.7 .68; 2mg .90 .24 40; 2mg .55 .44 100; boats .50 4.4 .44', **IN)
ship('marjata', '0:10 .8:10.6 1:12.6', 'p .1 .9 -4; b .06 .50 .92 4.6; ball@2.6 .16; ball@2.6 .32; b .46 .90 .96 6; b .54 .88 .92 3.4; br .70 .87 .96 4; tow .60 .67 .3 9; ball@1.2 .56; nav .64; 2f .48 .52 .12 7 .34; boats .60 6 .46', fine=.62, m='pale', transom=1.02, **IN)
ship('oste-class', '0:5 .3:5 .72:5.6 1:8.6', 'p .1 .9 -2; b .12 .74 .86 4; tow .22 .29 .56 5; ball@1.5 .255; f .33 .38 .36 5; tow .42 .50 .56 7; ball@1.7 .46; br .58 .73 .9 3.6; lat .55 10; nav .55; boats .40 3.4', m='pale', **IN)
ship('dupuy-de-lome', '0:6 .3:6 .72:6.8 1:10', 'p .1 .9 -2.4; fl .02 .19; b .22 .74 .9 4.6; ball@1.6 .29; f .37 .42 .4 5; ball@1.6 .49; tow .53 .58 .34 11; nav .56; br .61 .73 .94 4; ball@.7 .67; 2mg .80 .28 50; boats .42 4 .46', m='pale', **IN)
ship('ssv-33', '0:12 .72:12.6 1:19', 'p .06 .94 -5; fl .01 .11; hg .12 .20 .8 7; b .18 .76 .84 6; ball@4.6 .26; b .30 .74 .74 5; tow .37 .43 .44 16; ball@1.5 .40; f .46 .52 .4 10; tow .55 .60 .4 18; ball@2.2 .68; topsail .575; ball@1.6 .49; br .69 .755 .8 5; ak176 .86; ak176 .155 0 180; 2ak630 .78 .3 50; 2ak630 .22 .36 120; boats .45 8 .44', m='pale', az=-50, el=18)
SW = dict(hb=0, az=-44, el=21)
ship('hibiki-class', '0:10.4 .8:10.4 1:11', 'b .34 .84 .86 5; br .62 .83 .9 4; b .40 .60 .7 3; f .44 .50 .5 5; lat .57 10; nav .57; ball@.7 .52; fl .02 .30; jib@.8 .33 .3 160; drum@1.2 .31; boats .60 3 .46', cat=(6.4, 11.4, 9, .96, .8), **SW)
ship('victorious-class', '0:9.6 .8:9.6 1:10.2', 'b .36 .84 .8 4.4; br .62 .83 .86 3.8; f .42 .47 .4 5; tow .55 .61 .3 6; pole .58 6; nav .58; aframe@1.2 .03; drum@1.5 .14; drum@1.2 .24; boats .56 3 .44', cat=(6.2, 10.8, 8.4, .96, .8), m='white', **SW)
ship('impeccable', '0:10.4 .8:10.4 1:11', 'b .34 .86 .84 5; br .64 .85 .88 4; b .40 .62 .7 2.6; f .44 .49 .44 5; tow .56 .62 .3 6; pole .59 6; nav .59; aframe@1.4 .03; drum@1.6 .13; drum@1.3 .23; jib@.9 .30 .3 160; boats .60 3.4 .46', cat=(6.6, 10.8, 9, .96, .82), m='white', **SW)
def xband(r=9, h=13): blk(-r * .7, r * .7, r * 1.5, 0, h * .55, 'white', f=.6, b=.6, s=.5); box(0, 0, h * .55 + .6, r * 1.1, r * 1.3, 1.2, 'navyd'); box(-r * .1, 0, h * .55 + r * .72, r * .7, r * 1.4, r * 1.25, 'white'); box(r * .27, 0, h * .55 + r * .72, .3, r * 1.22, r * 1.08, 'navyd')
def bigdish(r=6, el=38):
    cyl((0, 0, -.4), (0, 0, r * .9), r * .34, 'white', n=20); box(-.2, 0, r * 1.0, r * .5, r * 1.0, r * .5, 'white')
    with at(.4, 0, r * 1.3, pitch=el): dish(r, 'white')
GEAR.update(xband=xband, bigdish=bigdish); AFT.update({'xband', 'bigdish'})
ship('howard-o-lorenzen', '0:9 .6:9|11 .85:11.4 1:14', 'p .06 .94 -4; xband@.9 .16 0 180; xband@1.05 .36 0 180; b .50 .80 .9 7; f .52 .56 .36 9; br .68 .79 .96 4.4; b .60 .79 .8 3; tow .60 .65 .3 11; nav .63; ball@1.2 .74; ball@1.0 .57; crane .46; boats .60 7 .46', m='white', deck='rndeck', transom=1, **IN)
ship('yuan-wang-class', '0:9 .75:9 1:13', 'p .05 .95 -3.6; fl .01 .12; b .15 .30 .84 5; bigdish .22; b .32 .72 .9 7; bigdish@1.1 .37; f .43 .47 .4 9; bigdish .52; br .60 .71 .92 5; lat .575 14; ball@.9 .66; bigdish@.8 .81; boats .44 6 .46', m='white', deck='rndeck', **IN)
ship('elettra', '0:5.4 .36:5.4|7.6 .75:8 1:10.6', 'p .1 .9 -2; fl .02 .22; crane@.9 .26; b .30 .76 .92 4; f .34 .39 .36 6; ball@1.5 .46; br .60 .75 .94 3.8; tow .53 .58 .36 9; nav .56; ball@.9 .67; 2mg .80 .3 50; boats .46 3.4 .46', m='pale', **IN)
ship('ins-dhruv', '0:10 .75:10.6 1:14', 'p .06 .94 -4; fl .01 .13; hg .14 .21 .8 7; b .20 .76 .9 5; ball@3.2 .28; f .36 .41 .4 9; ball@4.2 .48; b .54 .75 .88 4; br .62 .745 .94 4.4; tow .56 .61 .36 12; ball@1.2 .67; nav .59; 2ak630 .23 .34 110; boats .40 7 .46', m='pale', **IN)

# ---------- coast guards ----------
def cg(ids, hull, spec, u=.80, col='red', two=None, m='white', deck='deck', w=.045, **k):
    """white hull with the service's slash on the bow; two = second colour behind it"""
    st = f'stripe {u} {w} {col}' + (f'; stripe {u - .028} .016 {two}' if two else ''); ship(ids, hull, st + '; ' + spec, m=m, deck=deck, **k)
US = dict(col='orange', two='blue')
OPV = lambda gun, aft='fl .02 .20; hg .21 .32 .86 5.4', fn='f .38 .44 .42 5', mast='tow .50 .56 .42 9; nav .53', x='': f'p .1 .9 -2.2; {aft}; b .30 .73 .9 3.6; {fn}; b .48 .72 .92 3; br .565 .71 .9 3.6; {mast}; ds .635; {gun}; {x}'
cg('legend-class', '0:5.4 .2:5.4|5.8 .72:6.6 1:10', OPV('b57 .85; phx .285 0 180', x='2mg .78 .3 60; boats .44 3 .46; d3@.8 .53; dir@.8 .67', aft='fl .02 .19; hg .20 .31 .9 6'), **US)
cg('hamilton-class', '0:5 .25:5|6.4 .74:7 1:10.4', 'p .1 .9 -2.4; fl .02 .24; phx .05 0 180; b .26 .74 .84 3.6; 2f .35 .41 .22 5 .25; hg .26 .34 .7 4.6; b .50 .72 .86 3; br .57 .71 .8 3.4; lat .53 13; sps40@.9 .53; stir@.9 .64; mk75 .85; 2mil@.7 .74 .34 70; boats .45 3.4', **US)
cg('sentinel-class', '0:2.6 .5:2.8 .8:3.6 1:5.2', 'b .20 .74 .8 2.2; br .46 .71 .76 2.8; pole .50 7; nav .50; ds@.7 .60; rhib .06; mil@.9 .82; 2mg .30 .32 100', u=.78, transom=.95, **US)
cg('famous-class', '0:4.6 .24:4.6|6 .74:6.6 1:9.4', 'p .1 .9 -2.2; fl .02 .23; hg .24 .34 .84 4.6; b .32 .73 .88 3.4; f .40 .46 .42 4.4; b .50 .72 .9 3; br .57 .71 .86 3.4; lat .53 10; nav .53; crot@.9 .64; mk75 .85; 2mg .76 .3 60; boats .44 3 .46', **US)
cg('reliance-class', '0:3.6 .34:3.6|5 .74:5.6 1:8.4', 'p .1 .9 -1.8; fl .06 .32; b .34 .72 .86 3.2; br .50 .70 .84 3.6; lat .46 10; nav .46; mil@.9 .82; 2mg .74 .3 70; jib@.6 .36 .36 150; boats .42 3', **US)
cg('heritage-class', '0:5.2 .22:5.2|6.4 .74:7 1:10.2', OPV('b57 .85; mil@.9 .325 0 180', aft='fl .02 .21; hg .22 .32 .88 5.6', x='2mg .76 .3 60; boats .44 3 .46; d3@.9 .53'), **US)
JP = dict(col='blue', u=.79)
JW = dict(az=-48, el=19)
cg('shikishima-class', '0:8 .28:8 .72:8.6 1:12.6', 'p .06 .92 -3; fl .01 .16; hg .17 .30 .92 7; b .28 .74 .92 4.6; f .37 .43 .42 7; b .47 .73 .94 4; br .58 .72 .94 4; tow .50 .56 .4 13; bar@.9 .53; ds .65; ds@.8 .45; oer35 .84; oer35@.95 .70 0 0; 2mg .78 .3 40; boats .42 4.4 .46', **JP, **JW)
cg('reimei-class', '0:8 .28:8 .72:8.6 1:12.6', 'p .06 .92 -3; fl .01 .16; hg .17 .31 .94 7.4; b .29 .75 .94 5; f .37 .43 .44 7; b .46 .74 .95 4.2; br .57 .73 .95 4.2; tow .49 .555 .44 13; nav .53; bar@.8 .50; ds .66; ds@.8 .44; oer35 .85; oer35@.95 .71; 2mg .79 .3 40; boats .41 4.4 .46', **JP, **JW)
cg('tsugaru-class', '0:6 .28:6 .72:6.6 1:10', 'p .1 .9 -2.4; fl .02 .24; hg .25 .35 .88 5.4; b .33 .74 .9 3.8; f .41 .47 .42 5; b .52 .73 .92 3; br .59 .72 .9 3.6; lat .555 11; bar@.8 .555; ds .66; b40 .85; mg .77; boats .46 3 .46', **JP, **JW)
cg('hida-class', '0:5 .28:5 .72:5.6 1:8.8', 'p .1 .9 -2.2; fl .02 .26; b .28 .73 .86 3.4; f .36 .43 .46 4; b .47 .72 .88 3; br .55 .71 .86 3.6; tow .49 .54 .4 9; nav .52; ds .63; b40 .83; mg .765; boats .42 3 .45', **JP, **JW)
cg('kunigami-class', '0:5 .28:5 .72:5.6 1:8.8', 'p .1 .9 -2.2; fl .02 .27; b .29 .72 .86 3.2; f .37 .43 .44 4.4; b .48 .71 .88 2.8; br .55 .70 .86 3.4; tow .49 .54 .36 8; nav .52; ds .62; mg@1.1 .81; crane@.6 .30; boats .42 3 .45', **JP, **JW)
cg('hateruma-class', '0:5 .28:5 .72:5.6 1:8.6', 'p .1 .9 -2.2; fl .02 .27; b .28 .73 .9 3.2; 2f .35 .41 .2 4 .3; b .46 .72 .9 3; br .54 .71 .9 3.6; tow .485 .535 .4 8; nav .51; ds .62; mil .82; crane@.6 .30; boats .42 3 .46', **JP, **JW)
CN_ = dict(col='blue', two='red', u=.81)
cg('zhaotou-class', '0:9 .28:9 .72:9.6 1:14', 'p .06 .92 -3.4; fl .01 .17; hg .18 .30 .9 7.4; b .28 .74 .92 5; f .37 .43 .42 7.6; b .46 .73 .94 4.4; br .57 .72 .94 4.4; tow .49 .55 .42 14; bar@.9 .52; ds .65; ds@.9 .45; ak176 .85; 2ak630 .77 .28 40; 2mg .30 .4 120; boats .41 5 .46', **CN_, **JW)
cg('type-818', '0:5.4 .22:5.4 .72:6.2 1:10', 'p .06 .9 -2.4; fl .01 .17; hg .18 .30 .88 5.8; b .28 .74 .94 4.4; f .37 .43 .46 5; b .49 .73 .94 4; br .585 .725 .84 4; tow .55 .62 .44 9; fregat@.7 .585; stir@.8 .66; ak176 .87; 2ak630 .28 .36 120; boats .45 3.4 .47', L=134, B=16, **CN_, **JW)
cg('shucha-class', '0:4.6 .3:4.6 .72:5.2 1:8.4', 'p .1 .9 -2; b .24 .72 .86 3.4; f .34 .41 .46 4.6; b .47 .71 .88 3; br .55 .70 .86 3.4; lat .51 9; nav .51; ds .62; mg .82; jib@.6 .12 .2 170; rhib .16; boats .41 3 .45', L=88, B=12, **CN_, **JW)
TW_ = dict(col='blue', two='red', u=.80)
cg('chiayi-class', '0:7 .26:7 .72:7.6 1:11.4', 'p .08 .92 -2.8; fl .01 .19; hg .20 .32 .92 6.4; b .30 .74 .92 4.4; f .39 .45 .42 6; b .48 .73 .94 3.8; br .58 .72 .94 4; tow .50 .56 .42 11; nav .535; ds .65; box4@.8 .83; 2mil@.8 .77 .3 50; boats .43 4 .46', **TW_, **JW)
cg('yilan-class', '0:6.4 .26:6.4 .72:7 1:10.6', 'p .08 .92 -2.6; fl .01 .20; hg .21 .32 .9 6; b .30 .74 .9 4; f .39 .45 .42 5.6; b .49 .73 .92 3.6; br .58 .72 .92 3.8; tow .505 .56 .4 10; nav .54; ds .65; b40 .84; boats .43 4 .46', **TW_, **JW)
ship('anping-class', '0:3.8 .7:4 1:5.4', 'b .14 .40 .8 2.2; b .38 .74 .84 2.8; br .52 .71 .68 2.8; tow .46 .54 .5 6; nav .50; pole .49 4; box4@.6 .42; rhib .08; mg@1.1 .82; mg .30 .3; mg .30 -.3', cat=(4, 5, 2.4, 1, .82), L=65, B=14.8, m='white', az=-46, el=20)
KR_ = dict(col='blue', two='yellow', u=.80)
cg('sambongho-class', '0:7 .28:7 .72:7.6 1:12', 'p .08 .92 -2.8; fl .01 .18; hg .19 .30 .9 6.4; b .28 .73 .9 4.4; f .37 .43 .42 6; b .47 .72 .92 4; br .57 .71 .92 4; tow .49 .55 .4 12; bar@.8 .52; ds .64; b40 .84; 2mg .77 .3 50; 2mg .30 .38 120; boats .42 4.4 .46', **KR_, **JW)
cg('tae-pyung-yang-class', '0:6 .28:6 .72:6.6 1:10.4', 'p .08 .92 -2.6; fl .01 .20; hg .21 .32 .88 5.6; b .30 .73 .9 4; f .38 .44 .42 5; b .48 .72 .92 3.4; br .575 .71 .9 3.6; lat .53 11; nav .53; ds .64; b40 .84; 2mg .77 .3 50; boats .43 3.6 .46', L=112, B=15, **KR_, **JW)
NO_ = dict(col='blue', two='red', u=.81)
cg('svalbard', '0:6.6 .26:6.6|9 .74:9.6 1:12.6', 'p .3 .88 -2.8; fl .01 .20; hg .21 .32 .9 6; b .30 .74 .92 4.6; f .38 .44 .42 6; b .47 .73 .94 4; br .57 .72 .94 4; tow .50 .56 .36 9; d3@.9 .53; ds .64; b57 .85; crane@.8 .335; boats .42 4 .46', m='navy', deck='rndeck', **NO_, **JW)
cg('jan-mayen-class', '0:8 .26:8|10.4 .74:11 1:14.6', 'p .3 .88 -3.2; fl .01 .20; hg .21 .32 .92 7; b .30 .74 .94 5; f .38 .44 .42 6.4; b .47 .73 .95 4.4; br .57 .72 .95 4.4; tow .50 .56 .36 10; d3 .53; ds .65; ball@.7 .46; b57@1.1 .85; crane .335; boats .42 4.4 .46', m='navy', deck='rndeck', **NO_, **JW)
RU_ = dict(col='blue', two='red', u=.81)
cg('okean-class', '0:6 .26:6|7.6 .74:8.4 1:11.6', 'p .3 .88 -2.6; fl .02 .24; hg .25 .35 .9 5.6; b .33 .74 .92 4; f .41 .47 .42 5; b .50 .73 .94 3.4; br .59 .72 .94 3.6; tow .52 .575 .4 10; bar@.8 .55; dir@.8 .66; ak176 .85; 2mg .77 .3 50; boats .45 3 .46', m='navyd', **RU_, **JW)
cg('rubin-class', '0:3.6 .3:3.6 .72:4.2 1:7', 'p .1 .9 -1.8; fl .10 .30; rhib .04; b .32 .73 .84 2.8; f .37 .44 .42 3; b .47 .72 .86 2.4; br .55 .71 .84 3; tow .49 .54 .4 7; bar@.6 .515; dir@.6 .64; ak630 .84; 2mg .34 .36 110; boats .42 2.2 .44', B=11, m='navyd', **RU_, **JW)
PH_ = dict(col='blue', two='red', u=.80)
cg('teresa-magbanua-class', '0:5 .28:5 .72:5.6 1:8.8', 'p .1 .9 -2.2; fl .02 .24; hg .25 .33 .82 4.6; b .31 .72 .86 3.2; f .38 .44 .44 4.4; b .48 .71 .88 2.8; br .55 .70 .86 3.4; tow .49 .54 .36 8; nav .52; ds .62; ds@.8 .46; mil@.8 .82; boats .42 3 .45', **PH_, **JW)
cg('parola-class', '0:2.6 .5:2.8 .8:3.4 1:5', 'b .22 .74 .78 2.2; f .28 .34 .4 1.6; br .46 .71 .74 2.8; pole .49 7; nav .49; ds@.7 .60; rhib .10; mg@1.1 .82; 2mg .32 .3 100', **{**PH_, 'u': .78})
IN_ = dict(col='orange', two='blue', u=.80)
cg('samarth-class', '0:5.4 .26:5.4 .72:6 1:9.4', OPV('mil .84', x='2mg .77 .3 60; boats .44 3 .46; dir@.7 .67', aft='fl .02 .21; hg .22 .33 .86 5.4'), **IN_, **JW)
cg('vikram-class', '0:5.2 .26:5.2 .72:5.8 1:9.2', OPV('mil .84', x='2mg .77 .3 60; boats .44 3 .46; ball@.4 .46', aft='fl .02 .22; hg .23 .33 .84 5.2', fn='f .38 .44 .44 4.6', mast='lat .53 10; nav .53'), **IN_, **JW)
cg('ivan-papanin-class', '0:7 .24:7|9.6 .74:10.2 1:13.4', 'p .3 .88 -2.8; fl .10 .24; box4@1.3 .05 .22 180; box4@1.3 .05 -.22 180; hg .25 .34 .9 6; b .32 .74 .94 4.6; f .41 .47 .42 5; b .50 .73 .95 4; br .59 .72 .95 4; tow .52 .575 .36 10; bar@.8 .55; dir@.8 .66; ak176 .85; 2mg .77 .3 50; crane@.9 .35; boats .45 4 .46', m='pale', **RU_, **JW)

# ---------- ships of the Tonkin Gulf, Dong Hoi, Karachi, Sirte and Amami ----------
old('sumner-class', '_sumner'); old('p-6-class', '_p6'); old('combattante-ii', 'kaman-class')
ship('galveston-class', '0:5 .3:5|6.4 .7:7 .88:9 1:11', 'p .1 .92 -3; p .1 .92 -5; fl .01 .06; b .10 .24 .6 5; arm@1.3 .165; b .25 .80 .7 4.6; f .43 .47 .3 11; f .55 .59 .3 11; b .28 .40 .5 4; big4f@1.25 .305 0 180; big4f@1.25 .365 0 180; lat .50 20; sps40 .50; b .60 .73 .56 5; br .64 .72 .5 5.6; lat .625 19; bar .625; lat .40 16; d3 .40; dir@1.1 .70; t3@1.15 .80; mk6 .745 .0; boats .49 3 .44 navyd')
ship('r-class-destroyer', '0:3.2 .5:3.4|5.4 .7:5.8 1:8', 'p .1 .92; t1@.85 .06 0 180; b .11 .20 .42 2.4; t1@.85 .165 0 180; rack; 2tt .30 0; 2tt .40 0; b .44 .52 .4 2.6; f .50 .555 .36 7; lat .46 8; b .57 .70 .6 2.6; lat .575 15; bar@.7 .575; br .61 .68 .46 3.6; dir@.8 .655; b .70 .78 .44 2.2; t1@.85 .75; t1@.85 .845; mg .46 .3; mg .46 -.3; boats .50 3 .44 navyd', m='rn')
ship('type-062', '0:2 .6:2.4 1:3.8', 'p .15 .85 -1.2; b .40 .62 .54 2; br .48 .60 .46 2.2; pole .47 6; nav .47; ak230@1.1 .74; ak230@1.1 .28 0 180; mil@.55 .36 0 180; mil@.55 .65; rack')
JS = {**JP, **JW, 'u': .79}
cg('amami-class', '0:3.4 .3:3.4 .72:4.2 1:6.8', 'p .1 .9 -1.8; well .5; rhib .06; b .20 .72 .8 2.6; f .32 .40 .44 3; b .45 .71 .82 2.4; br .53 .70 .8 3; tow .47 .52 .4 7; nav .49; ds .62; mil@.9 .82; boats .30 2.4 .42', L=56, B=7.5, **JS)
cg('mihashi-class', '0:2.8 .5:3 .8:3.6 1:5.2', 'b .20 .74 .78 2; f .26 .34 .42 1.8; br .44 .70 .72 2.8; pole .46 7; nav .46; ds@.7 .58; rhib@.9 .09; mil@.9 .82', L=43, B=7.5, **JS)
cg('bizan-class', '0:2.8 .5:3 .8:3.6 1:5.2', 'b .18 .74 .8 2; f .24 .33 .42 1.8; br .43 .69 .74 2.9; tow .42 .47 .3 5; nav .45; ds@.7 .57; band@.3 .64; rhib@.9 .08; mil@1.0 .82; boats .30 2 .4', L=46, B=7.5, **JS)
def spyship(L, B):
    s = Fleet(L, B, '0:1.6 .55:1.5 .8:2.2 1:3.6', m='navy', deck='wood', keel=.8, transom=.95)
    for t in 'b .10 .34 .7 1.9 cream; br .13 .30 .62 2.0 cream; pole .32 6 cream; nav .30; b .40 .44 .34 .7 cream; b .52 .57 .4 .8 cream; pole .74 5 cream; pole .06 3.4 cream'.split(';'): s.item(t.strip())
    x = s.x(0); [box(x - .06, k * .95, .85, .1, 1.7, 1.5, 'navyd') for k in S2]; box(x - .1, 0, .85, .06, .1, 1.5, 'black'); [tube([(s.x(.32), 0, 7.2), (s.x(.74), 0, 6.6), (s.x(.98), 0, 3.9)], .05, 'gun')]
    for i, u in enumerate((.62, .655, .69)): cyl((s.x(u), -.8, 2.0), (s.x(u), -.8, 2.9), .3, 'orange' if i % 2 else 'navyd', n=14)
    [cyl((s.x(.36 + i * .028), k * B * .44, 2.1), (s.x(.36 + i * .028), k * B * .44, 2.35), .34, 'orange', .3, n=14) for i in range(6) for k in S2]; return s
if os.path.exists(f'{DATA}/nk-spy-ship.json'): MODELS['nk-spy-ship'] = dict(fn=lambda: spyship(29.68, 4.66), ids=['nk-spy-ship'], size=29.68, side='side', az=-128, el=20, roll=0, plat=[])
def tench():
    with at(s=95 / 93.6): OLD['balao-class']['fn']()
    with at(-10.5, 0, 2.2, yaw=180, s=1.1): GEAR['three']()
    with at(9.6, 0, 6.2, s=.8): GEAR['mg']()
    with at(-1.2, 0, 6.2, yaw=180, s=.8): GEAR['mg']()
if os.path.exists(f'{DATA}/tench-class.json'): MODELS['tench-class'] = dict(OLD['balao-class'], fn=tench, ids=['tench-class'], size=95, plat=[])


# ===== 圖鑑補完：WWII 主力艦／巡洋艦／驅逐艦 + LCAC（純遊戲/科普，僅公開百科等級規格，數值抽象化） =====
GEAR.update(t4=L_(tur, 4, 8.4, 7.6, 2.9, 8.0, .19, sp=1.45))
CA = dict(deck='wood', fine=.40, transom=.55, az=-48, el=19)
DD = dict(deck='wood', fine=.46, transom=.60, az=-48, el=20)

# 美國快速戰艦：9×16" 三聯主砲塔 ×3（前二後一）
for _i in ('north-carolina-class', 'south-dakota-class'):
    ship(_i, '0:7 .25:7.6 .62:9 .82:11.2 1:15',
         'p .07 .93 -3; t3@1.9 .14; t3@1.9 .215; b .27 .70 .5 5; dir@1.3 .30 0 180; f .40 .45 .3 13; tow .35 .40 .2 16; pole .375 22; tow .54 .59 .28 20; sps49 .56; dir@1.3 .60; 2t2@.9 .37 .36 100; 2t2@.9 .45 .38 90; 2t2@.9 .55 .36 80; b .60 .67 .4 4; t3@1.9 .80; boats .48 5 .3 navyd; fl .01 .08',
         m='navy', **BB)

# 德國戰艦（沙恩霍斯特級）：9×11" 三聯 ×3
ship('scharnhorst-class', '0:6.6 .25:7 .6:8.4 .82:10.6 1:14',
     'p .07 .93 -3; t3@1.7 .14; t3@1.7 .215; b .27 .70 .5 5; dir@1.3 .30 0 180; tow .35 .41 .2 18; pole .38 16; f .47 .53 .32 15; 2t2@.85 .44 .34 90; 2t2@.85 .56 .32 80; b .62 .69 .4 4; t3@1.7 .80; king@.7 .64; boats .47 5 .3 navyd', m='navy', **BB)

# 日本戰艦（長門級）：8×16" 雙聯主砲塔 ×4（前二後二），高塔式艦橋
ship('nagato-class', '0:6.8 .25:7.2 .6:8.6 .82:10.6 1:14',
     'p .06 .94 -3; t26@1.9 .15; t26@1.9 .225; b .28 .66 .52 4; tow .35 .44 .16 26; pole .40 14; f .49 .55 .34 15; f .60 .65 .3 12; 2t2@.8 .42 .32 90; 2t2@.8 .55 .3 85; b .70 .76 .4 3; t26@1.9 .80; t26@1.9 .875; king@.7 .92; boats .47 5 .3 navyd', m='ijn', **BB)

# 英國戰鬥巡洋艦（胡德號）：8×15" 雙聯 ×4（前二後二），修長
ship('hms-hood', '0:6.4 .25:7 .6:8 .8:9.6 1:13',
     'p .06 .94 -3; t26@1.9 .13; t26@1.9 .20; b .26 .60 .46 4; f .34 .39 .3 13; tow .44 .50 .22 18; pole .47 16; f .56 .61 .28 12; 2t2@.75 .40 .3 90; 2t2@.75 .52 .3 85; b .66 .72 .4 4; t26@1.9 .80; t26@1.9 .87; king@.7 .47; boats .46 5 .3 navyd', m='navy', **BB)

# 英國戰艦（英王喬治五世級）：10×14"，四聯前後 + 前方超射雙聯
ship('king-george-v-class', '0:6.6 .25:7 .6:8.4 .82:10.4 1:14',
     'p .07 .93 -3; t4@1.6 .13; t2@1.0 .205; b .26 .66 .5 5; dir@1.3 .29 0 180; tow .37 .44 .24 18; pole .41 16; f .47 .52 .3 13; f .58 .63 .28 11; 2t2@.8 .42 .34 90; 2t2@.8 .55 .32 85; b .72 .78 .4 3; t4@1.6 .82; dir@1.3 .63; boats .49 5 .3 navyd', m='navy', **BB)

# 法國戰艦（黎希留級）：8×15"，兩座四聯全在艦艏
ship('richelieu-class', '0:6.6 .25:7 .6:8.6 .82:10.8 1:14.4',
     'p .07 .90 -3; t4@1.7 .14; t4@1.7 .24; b .32 .70 .52 5; dir@1.3 .35 0 180; tow .41 .48 .26 18; pole .44 16; f .53 .60 .34 16; 2t2@.8 .64 .34 90; 2t2@.8 .74 .3 80; b .82 .88 .4 3; king@.7 .92; boats .70 5 .3 navyd; fl .90 .98', m='navy', **BB)

# 美國重巡（巴爾的摩級）：9×8" 三聯 ×3
for _i in ('baltimore-class', 'des-moines-class'):
    ship(_i, '0:6 .25:6.4 .62:7.4 .84:9.4 1:12.6',
         'p .08 .92 -3; t3@1.4 .15; t3@1.4 .22; b .28 .68 .5 4.4; dir@1.1 .30 0 180; f .40 .45 .3 12; tow .37 .42 .2 14; pole .40 18; f .52 .57 .28 11; tow .56 .60 .24 14; 2t2@.8 .44 .34 90; 2t2@.8 .56 .32 85; b .66 .72 .38 3; t3@1.4 .80; dir@1.1 .62; boats .49 4.4 .3 navyd', m='navy', **CA)

# 美國輕巡（克里夫蘭級）：12×6" 三聯 ×4（前二後二）
ship('cleveland-class', '0:5.6 .25:6 .62:7 .84:9 1:12',
     'p .08 .92 -3; t3@1.15 .15; t3@1.15 .215; b .28 .66 .48 4.2; dir@1.0 .29 0 180; f .39 .44 .3 11; tow .36 .41 .2 13; pole .39 17; f .51 .56 .28 10; 2t2@.75 .44 .32 90; 2t2@.75 .55 .3 85; b .64 .70 .38 3; t3@1.15 .78; t3@1.15 .85; dir@1.0 .60; boats .48 4 .3 navyd', m='navy', **CA)

# 日本驅逐艦（陽炎級）：6×5" 雙聯 ×3（前一後二）+ 魚雷
ship('kagero-class', '0:4 .6:4.6 1:7.4',
     'p .1 .9; t2@.9 .14; b .22 .64 .52 3; br .34 .62 .5 3.6; f .40 .45 .34 9; pole .43 11; f .56 .60 .3 7; 2tt .50 0; t2@.9 .74; t2@.9 .84; boats .30 2.6 .36 navyd', m='ijn', **DD)

# 英國驅逐艦（部族級 1936）：8×4.7" 雙聯 ×4（前二後二）+ 魚雷
ship('tribal-1936', '0:4 .6:4.6 1:7.4',
     'p .1 .9; t2@.9 .14; t2@.9 .21; b .27 .64 .5 3; br .36 .62 .5 3.4; f .44 .50 .34 9; pole .47 11; f .58 .62 .3 7; 2tt .53 0; t2@.9 .75; t2@.9 .84; boats .31 2.6 .36 navyd', m='navy', **DD)

# 德國魚雷快艇（S-boot/E-boat）：低舷、艏部魚雷發射管、艉部機砲
ship('s-boot', '0:2.2 .6:2.6 1:4.4',
     'b .24 .72 .6 2.2; br .46 .70 .5 2.2; pole .43 5; tt .10 .14; tt .10 -.14; mg@.9 .20 0 180; b40@.9 .82; boats .30 1.6 .36', m='navy', transom=.9)

# 美國飛彈巡防艦（法拉格特級 1958/DLG）：艏 5" 砲 + 格狀桅 + 艉飛彈發射架
ship('farragut-1958', '0:4.4 .25:4.8 .7:5.6 1:8.6',
     'p .1 .9; five .14; b .24 .70 .56 4; br .34 .68 .6 4; f .44 .49 .4 10; lat .41 16; sps49 .41; pole .47 12; tow .54 .59 .34 13; arm@1.1 .80; b .64 .70 .4 3; boats .34 3 .36 navyd', m='navy')

# 美國輕型航艦（獨立級 CVL，巡洋艦改裝）：全通甲板 + 右舷小島 + 艉升降機
flat('independence-cvl', 9, 14, (9, 12),
     [(9.5, 4, 'b .50 .60 1 4; br .56 .59 .9 3; pole .55 9; dir .58; lat .545 10')],
     '2b40:-2 .90 .3 40; 2b40:-2 .10 .3 140; 2b40:-2 .50 .55 80; five:-2 .95 0',
     bow=(.7, .72), lifts=((.74, 0, 11, 11), (.28, 0, 11, 11)),
     air='j .05 .30 5 2 0; j .07 .32 5 -4 0', m='navy', dk='flight')

# LCAC 氣墊登陸艇：浮力箱體 + 貨艙甲板 + 圍裙 + 艉部兩具導管風扇
def _lcac():
    m = 'navyd'
    box(.5, 0, 1.0, 12, 6.6, 1.8, m)
    box(.5, 0, 2.05, 11.2, 6.2, .4, 'deck')
    box(.5, 0, .15, 12.8, 7.4, .6, 'black')
    for k in S2:
        box(1.5, k * 2.9, 3.1, 7, 1.0, 1.6, m); box(4.4, k * 2.9, 4.0, 1.4, .9, .5, 'glass')
    box(6.9, 0, 1.8, .6, 5.4, 1.0, 'gun')
    for k in S2:
        with at(-5.6, k * 2.4, 2.9):
            cyl((0, 0, 0), (-1.4, 0, 0), 1.9, 'gun', n=22); cyl((-1.4, 0, 0), (-1.6, 0, 0), 1.9, 'navyd', n=22)
            [cyl((-.7, 0, 0), (-.7, math.cos(a) * 1.6, math.sin(a) * 1.6), .12, 'steel', n=6) for a in [math.radians(d) for d in range(0, 360, 45)]]
        box(-7.4, k * 2.4, 3.4, .1, 1.1, 1.6, 'gun')
if os.path.exists(f'{DATA}/lcac.json'):
    MODELS['lcac'] = dict(fn=_lcac, ids=['lcac'], size=27, side='side', az=-52, el=24, roll=0, plat=[])
