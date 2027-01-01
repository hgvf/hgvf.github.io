"""Aircraft and marine engines, tank diesels and naval reactors. Real size in metres, intake toward +X.
Proportions follow published length and diameter; pipes and gearboxes are only suggested."""
import math, kit
from kit import *
from gear import S2, ring
MODELS = {}
def model(ids, size, side='side', az=-50, el=18, roll=0, plat=None):
    def wrap(fn): MODELS[ids.split()[0]] = dict(fn=fn, ids=ids.split(), size=size, side=side, az=az, el=el, roll=roll, plat=(plat or '').split()); return fn
    return wrap
kit.MAT.update({'ti': ('a7a39a', .08, .35, .55), 'hot': ('9a7350', .18, .4, .6), 'blue2': ('56748a', .12, .45, .4), 'castg': ('7d8a72', .1, .7, .1), 'engg': ('6f8a78', .1, .65, 0), 'engw': ('d3d2c8', .06, .55, 0), 'engb': ('4a6684', .08, .6, 0), 'shield': ('8fa0a0', .1, .7, 0), 'lead': ('5e666b', .12, .7, .2)})
A = lambda k, n: k * math.tau / n
def stand(x0, x1, r, z=None):
    """Shop trolley under an engine."""
    z = -(r + .28) if z is None else z; [box((x0 + x1) / 2, s * r * .7, z, abs(x1 - x0) * 1.05, r * .16, r * .14, 'yellow') for s in S2]
    for x in (x0, x1): box(x, 0, z, r * .16, r * 1.5, r * .14, 'yellow'); [tube([(x, s * r * .7, z), (x, s * r * .62, -r * .55)], r * .06, 'yellow') for s in S2]
def face(x, r, n, hub=.3, m='ti', cone=.3, cm='gun', back='black'):
    """Fan or compressor face seen from the front."""
    cyl((x - .02, 0, 0), (x - .01, 0, 0), r * .97, back, n=32)
    for k in range(n):
        a, b = A(k, n), A(k + .62, n); rings(m, [[(x + .0, r * hub * math.cos(a), r * hub * math.sin(a)), (x + .0, r * .95 * math.cos(a), r * .95 * math.sin(a)), (x - r * .1, r * .95 * math.cos(b), r * .95 * math.sin(b)), (x - r * .1, r * hub * math.cos(b), r * hub * math.sin(b))], [(x + .012, r * hub * math.cos(a), r * hub * math.sin(a)), (x + .012, r * .95 * math.cos(a), r * .95 * math.sin(a)), (x - r * .1 + .012, r * .95 * math.cos(b), r * .95 * math.sin(b)), (x - r * .1 + .012, r * hub * math.cos(b), r * hub * math.sin(b))]])
    body([(x - r * .1, r * hub, r * hub), (x + r * cone * .4, r * hub * .72, r * hub * .72), (x + r * cone * .85, r * hub * .3, r * hub * .3), (x + r * cone, .004, .004)], cm, 20)
def lip(x, r, m, w=None): w = w or r * .12; cyl((x - w, 0, 0), (x, 0, 0), r * 1.03, m, r * 1.0, n=36); [cyl((x - .001 + .002 * i, 0, 0), (x + .001, 0, 0), r * .97, 'black', n=36) for i in (0,)]
def pipes(x0, x1, r, n, m='steel', a0=.3, w=None):
    for k in range(n):
        a = a0 + A(k, n) + .25 * (k % 3); c, s = math.cos(a), math.sin(a); d = (x1 - x0) * .08 * (k % 3); tube([(x0 - d, r * 1.0 * c, r * 1.0 * s), (x0 + (x1 - x0) * .2, r * 1.1 * c, r * 1.1 * s), (x0 + (x1 - x0) * .7 + d, r * 1.1 * math.cos(a + .25), r * 1.1 * math.sin(a + .25)), (x1, r * math.cos(a + .25), r * math.sin(a + .25))], w or r * .035, m, 6)
def petals(x, r, l, n, m='gun', out=1.0, r1=None, in_='black'):
    """Variable nozzle of n overlapping flaps, open end toward -X."""
    r1 = r1 or r * .82
    for k in range(n):
        a, b = A(k, n), A(k + .84, n); P = lambda t, q, x_, e=0: (x_, (q + e) * math.cos(t), (q + e) * math.sin(t)); e = r * .06
        rings(m, [[P(a, r, x), P(b, r, x), P(b, r1, x - l), P(a, r1, x - l)], [P(a, r, x, -e), P(b, r, x, -e), P(b, r1, x - l, -e), P(a, r1, x - l, -e)]])
    cyl((x - l * .3, 0, 0), (x - l * .25, 0, 0), r * .86, in_, n=28)
def tailcone(x, r, l, m='hot'): cyl((x, 0, 0), (x - l, 0, 0), r * .5, m, r * .04, n=20)
def gearbox(x, l, r, m='castg'):
    box(x, 0, -r * 1.12, l, r * .75, r * .28, m); [cyl((x + l * u, y * r, -r * 1.15), (x + l * u + l * .3, y * r, -r * 1.15), r * .13, 'gun', n=12) for u, y in ((.4, .22), (.4, -.22), (-.75, .15))]; box(x - l * .1, r * .42, -r * .98, l * .5, r * .2, r * .3, 'gun')
def jet(l, d, ab=.36, nose=.06, n=22, m='ti', c2='steel', c3='hot', noz='pet', np=16, fl=6, waist=.86, gb=1, hub=.32, cone=.35, st=1, pp=9, cm='gun', nm='gun'):
    """Low-bypass turbofan or turbojet: intake case, waisted core, flanges, optional reheat duct and nozzle."""
    r = d / 2; X = lambda u: l * (.5 - u); a = 1 - ab if ab else .86
    cyl((X(nose), 0, 0), (X(0), 0, 0), r * 1.0, c2, r * 1.0, n=36); lip(X(0) + .003, r, 'steel', r * .1); face(X(0) + .012, r, n, hub, cone=cone, cm=cm)
    q = .10 + nose; w = waist * r; cyl((X(q + .12), 0, 0), (X(nose), 0, 0), w * 1.05, m, r * .97, n=36); cyl((X(.52), 0, 0), (X(q + .12), 0, 0), w, m, w, n=36); cyl((X(a), 0, 0), (X(.52), 0, 0), r * .92, c3, w, n=36)
    for i in range(fl): u = q + (a - q) * i / max(1, fl - 1); k = r * (.99 if u > .52 or u < q + .06 else waist + .06); cyl((X(u + .008), 0, 0), (X(u - .008), 0, 0), k, 'gun' if i % 2 else 'steel', n=36)
    pipes(X(.50), X(.14), w, pp); pipes(X(a - .03), X(.5), w * 1.02, max(3, pp - 4), 'copper', 1.1)
    if gb: gearbox(X(.32), l * .22, w)
    if ab:
        e = 1 - .15 - .0; cyl((X(e), 0, 0), (X(a), 0, 0), r * .97, c2 if noz != 'cone' else c3, r * .93, n=36); [cyl((X(a + (e - a) * t + .006), 0, 0), (X(a + (e - a) * t - .006), 0, 0), r * 1.0, 'gun', n=36) for t in (.05, .5, .97)]
        if noz == 'pet': petals(X(e), r * .97, l * .15, np, nm)
        elif noz == 'saw':
            petals(X(e), r * .98, l * .11, np, nm, r1=r * .86)
            for k in range(np):
                with at(roll=k * 360 / np): prism([(X(e + .11), r * .80), (X(e + .15), r * .74), (X(e + .11), r * .88)], -r * .08, r * .08, nm)
        elif noz == 'box': rings(nm, [[(X(e), y * r * .95, z * r * .95) for y, z in ((-1, -.9), (1, -.9), (1, .9), (-1, .9))], [(X(1), y * r * .85, z * r * .42) for y, z in ((-1, -.9), (1, -.9), (1, .9), (-1, .9))]]); box(X(1) - .004, 0, 0, .01, r * 1.5, r * .55, 'black')
        else: cyl((X(e), 0, 0), (X(1), 0, 0), r * .95, c3, r * .8, n=32); cyl((X(1), 0, 0), (X(1) - .01, 0, 0), r * .72, 'black', n=28)
    else: cyl((X(a), 0, 0), (X(.97), 0, 0), r * .9, c3, r * .68, n=32); cyl((X(.97), 0, 0), (X(.972), 0, 0), r * .6, 'black', n=28); tailcone(X(.95), r * .8, l * .06)
    if st: stand(X(.18), X(a - .06), r)
def fan(l, d, m='engw', core=.52, cowl=.42, n=26, c3='hot', long=0, hub=.3, cm='gun', gb=1):
    """High-bypass turbofan: big fan case, slim core, plug nozzle."""
    r = d / 2; X = lambda u: l * (.5 - u); c = core * r; cyl((X(cowl), 0, 0), (X(0), 0, 0), r * (.96 if not long else .98), m, r, n=40); lip(X(0) + .003, r, 'steel', r * .08); face(X(0) + .012, r, n, hub, cone=.45, cm=cm)
    [cyl((X(u + .008), 0, 0), (X(u - .008), 0, 0), r * 1.02, 'steel', n=40) for u in (.1, cowl * .6, cowl - .02)]
    if long: cyl((X(.84), 0, 0), (X(cowl), 0, 0), r * .82, 'steel', r * .96, n=40); [cyl((X(u + .006), 0, 0), (X(u - .006), 0, 0), r * k, 'gun', n=40) for u, k in ((.55, .95), (.68, .9), (.83, .84))]; pipes(X(.75), X(.3), r * .97, 7)
    else: cyl((X(cowl + .002), 0, 0), (X(cowl - .002), 0, 0), r * .92, 'black', n=36); cyl((X(.62), 0, 0), (X(cowl), 0, 0), c * .92, 'steel', c, n=32); cyl((X(.86), 0, 0), (X(.62), 0, 0), c * 1.05, c3, c * .92, n=32); [cyl((X(u + .006), 0, 0), (X(u - .006), 0, 0), c * 1.1, 'gun', n=32) for u in (.48, .62, .74, .85)]; pipes(X(.8), X(.45), c, 9)
    cyl((X(.95), 0, 0), (X(.84), 0, 0), (r * .62 if long else c * .78), c3, (r * .82 if long else c * 1.0), n=32); cyl((X(.95), 0, 0), (X(.952), 0, 0), (r * .56 if long else c * .7), 'black', n=28); tailcone(X(.93), (r if long else c) * .9, l * .1)
    if gb: gearbox(X(.25 if not long else .35), l * .2, r * .98)
    stand(X(.14), X(.72), r)
def centri(l, d, cans=9, m='ti', pipe=.42, cm='steel', scr=1):
    """Centrifugal-compressor jet: fat impeller case, ring of combustion cans, thin jet pipe."""
    r = d / 2; X = lambda u: l * (.5 - u); cyl((X(.10), 0, 0), (X(0), 0, 0), r * .42, 'castg', r * .3, n=26); [cyl((X(a + .10), 0, 0), (X(a), 0, 0), r * k, 'gun' if scr else m, n=36) for a, k in ((.09, .72), (.235, .78))]
    for a, k in ((.09, .73), (.235, .79)):
        for j in range(18): x0, x1 = X(a + .095), X(a + .005); cyl((x0, r * k * math.cos(A(j, 18)), r * k * math.sin(A(j, 18))), (x1, r * k * math.cos(A(j, 18)), r * k * math.sin(A(j, 18))), r * .02, 'steel', n=6)
    cyl((X(.235), 0, 0), (X(.19), 0, 0), r * 1.0, m, n=40); cyl((X(.345), 0, 0), (X(.33), 0, 0), r * .82, 'steel', n=36)
    for j in range(cans):
        with at(roll=(j + .5) * 360 / cans): tube([(X(.21), 0, r * .86), (X(.36), 0, r * .8)], r * .1, m, 10); cyl((X(.36), 0, r * .78), (X(.56), 0, r * .6), r * .2, cm, r * .17, n=16); cyl((X(.42), 0, r * .74), (X(.43), 0, r * .73), r * .21, 'gun', n=16)
    cyl((X(.62), 0, 0), (X(.36), 0, 0), r * .5, 'hot', r * .45, n=30); cyl((X(.6), 0, 0), (X(.57), 0, 0), r * .68, 'gun', n=32); cyl((X(1), 0, 0), (X(.6), 0, 0), r * pipe, 'steel', r * .62, n=30); cyl((X(1), 0, 0), (X(1.002), 0, 0), r * pipe * .9, 'black', n=26); box(X(.06), 0, r * .45, l * .1, r * .4, r * .25, 'castg'); stand(X(.2), X(.62), r * .95)
def cans_(l, d, n=8, ab=0, m='ti', nose=.2, cone=.6, jp=.62):
    """Early axial turbojet: thin compressor, bulge of separate combustion cans, jet pipe."""
    r = d / 2; X = lambda u: l * (.5 - u); cyl((X(.03), 0, 0), (X(0), 0, 0), r * .8, 'castg', r * .78, n=34); face(X(0) + .012, r * .78, 20, .5, cone=cone); cyl((X(.36), 0, 0), (X(.03), 0, 0), r * .68, m, r * .8, n=34); [cyl((X(.06 + i * .04 + .006), 0, 0), (X(.06 + i * .04 - .006), 0, 0), r * (.82 - i * .015), 'steel', n=34) for i in range(8)]
    for j in range(n):
        with at(roll=(j + .5) * 360 / n): body([(X(.62), r * .12, r * .1, r * .72), (X(.56), r * .24, r * .2, r * .76), (X(.42), r * .25, r * .22, r * .76), (X(.36), r * .14, r * .12, r * .68)], 'steel', 14)
    cyl((X(.62), 0, 0), (X(.34), 0, 0), r * .6, 'gun', n=30); cyl((X(.68), 0, 0), (X(.61), 0, 0), r * .92, 'hot', n=34); e = 1 - (.12 if ab else .02); cyl((X(e), 0, 0), (X(.68), 0, 0), r * (jp if not ab else .8), 'steel', r * .85, n=32); [cyl((X(u + .005), 0, 0), (X(u - .005), 0, 0), r * .86, 'gun', n=32) for u in (.69, .78)]
    if ab: petals(X(e), r * .8, l * .12, 14)
    else: cyl((X(e), 0, 0), (X(e) - .012, 0, 0), r * jp * .9, 'black', n=28)
    box(X(.13), 0, -r * .95, l * .16, r * .6, r * .3, 'castg'); pipes(X(.6), X(.1), r * .86, 6, 'copper'); stand(X(.1), X(.66), r)
# ---------- turboprops and turboshafts ----------
def blades(x, R, n, m='black', tip='yellow', sweep=0, w=.1, a0=90, hub=None, sp=1, pitch=30):
    hub = hub or R * .12; body([(x - hub * .9, hub, hub), (x + hub * .3, hub * .92, hub * .92), (x + hub * 1.1, hub * .55, hub * .55), (x + hub * 1.7, .01, .01)], 'steel', 22) if sp else cyl((x - hub * .6, 0, 0), (x + hub * .6, 0, 0), hub, 'steel', n=22)
    for k in range(n):
        with at(x=x, roll=a0 + k * 360 / n):
            def rib(z, c, dy, t, g): ca, sa = math.cos(math.radians(g)), math.sin(math.radians(g)); return [(u * c * sa + v * t * ca, dy + u * c * ca - v * t * sa, z) for u, v in ((-.5, 0), (-.1, 1), (.5, 0), (-.1, -1))]
            S = [(.10, .55, 0, .3), (.3, 1.0, sweep * -.25, .16), (.6, 1.1, sweep * -.1, .1), (.85, .95, sweep * .45, .07), (.95, .8, sweep * .8, .05)]; R_ = [rib(R * z, R * w * c, R * w * dy, R * w * t, 90 - pitch - 34 * (1 - z)) for z, c, dy, t in S]; rings(m, R_)
            rings(tip, [R_[-1], rib(R, R * w * .55, R * w * sweep * 1.1, R * w * .03, 90 - pitch)])
def tprop(l, d, R, n, contra=0, m='steel', gx=.18, sweep=0, w=.1, bm='black', intake='under', ex='rear', c3='hot', off=0):
    """Turboprop: propeller, reduction gearbox, slim core."""
    r = d / 2; X = lambda u: l * (.5 - u); g = r * .95; blades(X(0) + (r * .5 if contra else 0), R, n, bm, sweep=sweep, w=w); contra and blades(X(0) - r * .35, R, n, bm, sweep=sweep, w=w, a0=90 + 180 / n, sp=0)
    x0 = X(0) - (r * .6 if contra else r * .15); cyl((x0 - r * .5, 0, 0), (x0, 0, 0), g * .5, 'castg', g * .3, n=26); cyl((X(gx), 0, 0), (x0 - r * .5, 0, 0), g, 'castg', g * .75, n=30)
    with at(z=-off * r):
        cyl((X(.45), 0, 0), (X(gx + .05), 0, 0), r * .72, m, r * .8, n=30); cyl((X(gx + .055), 0, 0), (X(gx), 0, 0), r * .5, 'gun', n=20); [cyl((X(gx + .05), r * .6 * math.cos(a), r * .6 * math.sin(a)), (X(gx - .01), r * .8 * math.cos(a), r * .8 * math.sin(a)), r * .05, 'steel', n=8) for a in (.7, 2.4, 3.9, 5.5)]
        cyl((X(.62), 0, 0), (X(.45), 0, 0), r * .95, 'steel', r * .75, n=30); cyl((X(.82), 0, 0), (X(.62), 0, 0), r * .75, c3, r * .95, n=30); [cyl((X(u + .006), 0, 0), (X(u - .006), 0, 0), r * k, 'gun', n=30) for u, k in ((.3, .82), (.45, .84), (.62, 1.0), (.74, .9), (.82, .8))]; pipes(X(.75), X(.3), r * .82, 8, 'copper')
        if ex == 'rear': cyl((X(1), 0, 0), (X(.82), 0, 0), r * .6, 'steel', r * .72, n=28); cyl((X(1) - .005, 0, 0), (X(1), 0, 0), r * .54, 'black', n=26)
        else: [tube([(X(gx + .08), s * r * .5, 0), (X(gx + .1), s * r * 1.05, -r * .1), (X(gx + .2), s * r * 1.35, -r * .15)], r * .26, c3, 14) for s in S2]; cyl((X(1), 0, 0), (X(.82), 0, 0), r * .5, 'gun', r * .75, n=26)
    if intake == 'under': body([(X(gx), r * .5, r * .28, -r * 1.05, 3), (X(gx + .14), r * .5, r * .26, -r * .95, 3), (X(gx + .3), r * .3, r * .1, -r * .75, 3)], 'dgrey' if 'dgrey' in kit.MAT else 'jet', 18); box(X(gx) + .004, 0, -r * 1.05, .01, r * .8, r * .38, 'black')
    gearbox(X(.42), l * .16, r * .75)
def shaft(l, d, out='front', sep=0, ex='rear', m='steel', c3='hot', gb=1, box_=0, twin=0, cm='castg'):
    """Turboshaft on a stand. out: which end the drive shaft leaves; sep: inlet particle separator; ex: rear, side or up."""
    r = d / 2; X = lambda u: l * (.5 - u)
    if sep: cyl((X(.10), 0, 0), (X(.02), 0, 0), r * .95, cm, r * .75, n=32); cyl((X(.02), 0, 0), (X(.018), 0, 0), r * .66, 'black', n=28); body([(X(.14), r * .5, r * .4, -r * .9), (X(.05), r * .55, r * .45, -r * .95)], cm, 16)
    else: cyl((X(.08), 0, 0), (X(0), 0, 0), r * .86, cm, r * .8, n=32); face(X(0) + .008, r * .8, 14, .4, 'steel', cone=.25)
    cyl((X(.36), 0, 0), (X(.08), 0, 0), r * .66, m, r * .84, n=32); [cyl((X(.12 + i * .055 + .005), 0, 0), (X(.12 + i * .055 - .005), 0, 0), r * (.86 - i * .04), 'gun', n=32) for i in range(5)]
    cyl((X(.56), 0, 0), (X(.36), 0, 0), r * .92, 'steel', r * .8, n=32); cyl((X(.8), 0, 0), (X(.56), 0, 0), r * .7, c3, r * .9, n=32); [cyl((X(u + .006), 0, 0), (X(u - .006), 0, 0), r * k, 'gun', n=32) for u, k in ((.36, .84), (.56, .97), (.68, .86), (.8, .76))]; pipes(X(.78), X(.12), r * .85, 9, 'copper')
    if ex == 'rear': cyl((X(1), 0, 0), (X(.8), 0, 0), r * .74, 'steel', r * .68, n=28); cyl((X(1) - .004, 0, 0), (X(1), 0, 0), r * .68, 'black', n=26)
    else:
        a = {'side': 0, 'up': 80, 'both': 0}[ex]
        for s in (S2 if ex == 'both' else (1,)):
            with at(roll=a): tube([(X(.82), 0, 0), (X(.9), s * r * .5, 0), (X(.96), s * r * 1.25, 0)], r * .48, 'steel', 18); cyl((X(.96), s * r * 1.25, 0), (X(.962), s * r * 1.29, 0), r * .42, 'black', n=20)
    if out == 'front': cyl((X(0), 0, 0), (X(-.12), 0, 0), r * .13, 'metal', n=16); cyl((X(-.1), 0, 0), (X(-.12), 0, 0), r * .2, 'steel', n=16)
    else: cyl((X(1.08), 0, 0), (X(.8), 0, 0), r * .13, 'metal', n=16); cyl((X(1.1), 0, 0), (X(1.07), 0, 0), r * .22, 'steel', n=16)
    if gb: box(X(.22), 0, r * .98, l * .26, r * .8, r * .32, cm); [cyl((X(.1), y * r, r * 1.05), (X(.02), y * r, r * 1.05), r * .13, 'gun', n=12) for y in (-.24, .2)]; box(X(.3), r * .75, r * .4, l * .14, r * .2, r * .4, 'gun')
    if box_: box(X(-.08), 0, 0, l * .16, r * 1.3, r * 1.5, cm)
    stand(X(.12), X(.72), r)
# ---------- marine gas turbines ----------
def module(l, w, h, r, m='engw', eng='steel', recup=0, coll=1, base='navy', cut=1, pwr=1):
    """Engine on its base frame with the exhaust collector; the near side of the enclosure is left off."""
    box(0, 0, .12, l, w, .24, base); [box(x, 0, .3, .22, w * .7, .2, 'gun') for x in (-l * .3, -l * .05, l * .22)]; z = .35 + r * 1.15
    if cut: box(0, w / 2 - .04, h / 2 + .2, l * .98, .06, h, m); box(0, w * .28, h + .2, l * .98, w * .46, .06, m); [box(l * k, w / 2 - .09, h / 2 + .2, .08, .06, h, 'steel') for k in (-.4, -.2, 0, .2, .4)]
    with at(0, 0, z):
        L = l * .62; x0 = l * .36; cyl((x0 - L * .06, 0, 0), (x0 + L * .06, 0, 0), r * .7, 'steel', r * 1.05, n=32); face(x0 + L * .06 + .01, r * 1.0, 18, .3, 'metal', cone=.5, cm='steel')
        cyl((x0 - L * .42, 0, 0), (x0 - L * .06, 0, 0), r * .66, eng, r * .72, n=32); [cyl((x0 - L * (.1 + i * .06) - .02, 0, 0), (x0 - L * (.1 + i * .06) + .02, 0, 0), r * .78, 'gun', n=32) for i in range(5)]; cyl((x0 - L * .58, 0, 0), (x0 - L * .42, 0, 0), r * .92, 'copper', r * .8, n=32); cyl((x0 - L * .9, 0, 0), (x0 - L * .58, 0, 0), r * 1.0, 'hot', r * .86, n=32); [cyl((x0 - L * u - .02, 0, 0), (x0 - L * u + .02, 0, 0), r * 1.02, 'gun', n=32) for u in (.42, .58, .75, .9)]; pipes(x0 - L * .85, x0 - L * .1, r * .82, 9, 'brass')
        cyl((-l * .62, 0, 0), (x0 - L * .9, 0, 0), r * .16, 'metal', n=16); cyl((-l * .56, 0, 0), (-l * .53, 0, 0), r * .34, 'steel', n=20)
        if coll: box(-l * .32, 0, r * .75, l * .2, r * 2.3, r * 3.2, 'steel'); box(-l * .32, 0, r * 2.4, l * .17, r * 2.0, .12, 'black')
    if recup: [box(-l * .05, 0, h + .75, l * .5, w * .7, 1.0, 'jet')]; [box(-l * .28 + k * l * .115, 0, h + .75, .05, w * .72, 1.04, 'navyd') for k in range(5)]; tube([(l * .25, -w * .2, z + r * .6), (l * .27, -w * .2, h + .75), (l * .2, -w * .2, h + .75)], r * .22, 'steel', 14); tube([(-l * .3, 0, z + r * 2.4), (-l * .3, 0, h + .4)], r * .6, 'steel', 16)
    box(l * .42, -w * .36, .75, l * .07, w * .14, .95, 'navyd'); box(l * .42 + l * .036, -w * .36, .95, .02, w * .1, .3, 'screen')
# ---------- diesels ----------
def vee(n, l, w, h, ang=90, m='castg', head='alu2', turbo=2, fins=0, fans=0, gen=0, block=None, pan='gun', cov=None, base=0, pipe='hot'):
    """V engine, n cylinders a side; flywheel toward -X."""
    a = math.radians(ang / 2); p = l * .86 / n; H = h; z0 = H * .30; ln = H * .52; hw = w * .17; block = block or m
    prism([(-l / 2, z0 - H * .06), (-l / 2, z0 + H * .1), (l / 2, z0 + H * .1), (l / 2, z0 - H * .06), (l * .44, 0), (-l * .44, 0)], -hw * 1.35, hw * 1.35, block); box(0, 0, z0 + H * .16, l * .94, hw * 1.8, H * .22, block)
    for s in S2:
        for i in range(n):
            x = (i - (n - 1) / 2) * p; d = V((0, s * math.sin(a), math.cos(a))); b = V((x, 0, z0 + H * .08)) + d * H * .12; t = b + d * ln * .62
            if fins: cyl(b, t, p * .36, 'gun', n=16); [cyl(b + d * ln * .62 * (k + .3) / 6, b + d * ln * .62 * (k + .6) / 6, p * .47, m, n=16) for k in range(6)]
            else: cyl(b, t, p * .47, block, n=12)
            with at(*(t + d * ln * .12), roll=-s * ang / 2): box(0, 0, 0, p * .92, p * .95 if p * .95 < w * .4 else w * .4, ln * .22, head); box(0, 0, ln * .15, p * .78, p * .6 if p * .6 < w * .26 else w * .26, ln * .1, cov or m); [cyl((x_, p * .2, ln * .18), (x_, p * .2, ln * .24), p * .06, 'gun', n=8) for x_ in (-p * .25, p * .25)]
        with at(0, s * (math.sin(a) * H * .62 + hw * .5), z0 + H * .1 + math.cos(a) * H * .42): cyl((-l * .44, 0, 0), (l * .42, 0, 0), H * .055, pipe, n=14); [tube([(((i - (n - 1) / 2) * p), 0, 0), (((i - (n - 1) / 2) * p), -s * H * .08, H * .06)], H * .03, pipe, 8) for i in range(n)]
    cyl((-l * .43, 0, z0 + H * .42), (l * .43, 0, z0 + H * .42), H * .075, 'steel', n=16); cyl((-l * .56, 0, z0 + H * .06), (-l * .5, 0, z0 + H * .06), H * .3, 'gun', n=30); cyl((-l * .62, 0, z0 + H * .06), (-l * .55, 0, z0 + H * .06), H * .1, 'metal', n=18); cyl((l * .5, 0, z0), (l * .53, 0, z0), H * .16, 'gun', n=24); box(l * .5, 0, z0 + H * .2, l * .06, w * .42, H * .3, block); [cyl((l * .53, s * w * .13, z0 + H * .24), (l * .56, s * w * .13, z0 + H * .24), H * .08, 'steel', n=18) for s in S2]
    for k in range(turbo):
        with at(l * .40 if k < 2 else -l * .4, (1 if k % 2 else -1) * w * .27, z0 + H * .72): cyl((-l * .07, 0, 0), (l * .0, 0, 0), H * .13, 'hot', n=20); cyl((l * .01, 0, 0), (l * .06, 0, 0), H * .15, 'metal', n=20); cyl((l * .06, 0, 0), (l * .1, 0, 0), H * .08, 'gun', n=16)
    for k in range(fans): x = (k - (fans - 1) / 2) * l * .42; cyl((x, 0, z0 + H * .74), (x, 0, z0 + H * .82), w * .24, m, n=30); cyl((x, 0, z0 + H * .82), (x, 0, z0 + H * .83), w * .21, 'black', n=30); [box(x + math.cos(A(j, 9)) * w * .11, math.sin(A(j, 9)) * w * .11, z0 + H * .84, w * .05, w * .05, .02, 'steel') for j in range(9)]; cyl((x, 0, z0 + H * .83), (x, 0, z0 + H * .87), w * .05, 'steel', n=14)
    if gen: cyl((-l * .62, 0, z0 + H * .06), (-l * (.62 + gen), 0, z0 + H * .06), H * .34, 'engb', n=30); [cyl((-l * (.62 + gen * k), 0, z0 + H * .06), (-l * (.63 + gen * k), 0, z0 + H * .06), H * .36, 'gun', n=30) for k in (.1, .9)]; box(-l * (.62 + gen / 2), 0, z0 + H * .44, l * gen * .5, w * .4, H * .14, 'engb')
    if base: box(-l * gen / 2, 0, -.08, l * (1.15 + gen), w * .8, .16, 'navyd')
kit.MAT['alu2'] = ('b4b8b6', .08, .4, .5)
def flat(l, w, h, n=5, m='castg', c2='alu2'):
    """Horizontally opposed two-stroke with two pistons per cylinder: a low, wide block."""
    prism([(-l / 2, 0), (-l / 2, h * .72), (l / 2, h * .72), (l / 2, 0)], -w * .32, w * .32, c2); [cyl((-l * .5, s * w * .4, h * .36), (l * .5, s * w * .4, h * .36), h * .33, m, n=22) for s in S2]; [cyl((-l * .55, s * w * .4, h * .36), (-l * .5, s * w * .4, h * .36), h * .2, 'gun', n=18) for s in S2]; box(0, 0, h * .8, l * .92, w * .36, h * .2, m)
    for i in range(n): x = (i - (n - 1) / 2) * l * .84 / n; [cyl((x, s * w * .12, h * .84), (x, s * w * .12, h * .94), h * .07, 'brass', n=12) for s in S2]; [cyl((x, s * w * .31, h * .72), (x, s * w * .31, h * .8), h * .1, 'steel', n=14) for s in S2]
    cyl((l * .5, 0, h * .5), (l * .62, 0, h * .5), h * .38, m, n=28); cyl((l * .62, 0, h * .5), (l * .70, 0, h * .5), h * .22, 'steel', n=22); cyl((l * .70, 0, h * .5), (l * .71, 0, h * .5), h * .16, 'black', n=20); cyl((-l * .5, 0, h * .5), (-l * .62, 0, h * .5), h * .34, 'hot', n=28); cyl((-l * .62, 0, h * .5), (-l * .7, 0, h * .5), h * .2, 'steel', n=20); [tube([(-l * .45, s * w * .2, h * .9), (l * .45, s * w * .2, h * .9)], h * .04, 'copper') for s in S2]
def deltic():
    """Three crankshafts at the corners of an upside-down triangle, cylinders along its sides."""
    l, R = 3.0, .95; C = [(-R, 1.95), (R, 1.95), (0, .35)]; [cyl((-l / 2, y, z), (l / 2, y, z), .33, 'castg', n=24) for y, z in C]
    for i in range(6):
        x = (i - 2.5) * .46
        for (a, b), (c, d) in ((C[0], C[1]), (C[1], C[2]), (C[2], C[0])): u = V((0, c - a, d - b)).normalized(); p, q = V((x, a, b)) + u * .3, V((x, c, d)) - u * .3; cyl(p, q, .19, 'alu2', n=16); cyl(p + (q - p) * .3, p + (q - p) * .7, .215, 'steel', n=16); cyl(p + (q - p) * .47, p + (q - p) * .53, .25, 'gun', n=16)
    rings('castg', [[(x, y * 1.5, 1.42 + z) for y, z in ((-.95, .85), (.95, .85), (.35, -1.3), (-.35, -1.3))] for x in (l / 2 + .02, l / 2 + .35)]); rings('castg', [[(x, y * 1.4, 1.42 + z) for y, z in ((-.95, .85), (.95, .85), (.35, -1.3), (-.35, -1.3))] for x in (-l / 2 - .02, -l / 2 - .25)])
    cyl((l / 2 + .35, 0, 1.6), (l / 2 + .7, 0, 1.6), .55, 'steel', .4, n=28); cyl((l / 2 + .7, 0, 1.6), (l / 2 + .72, 0, 1.6), .32, 'black', n=24); cyl((-l / 2 - .25, 0, 1.42), (-l / 2 - .5, 0, 1.42), .22, 'metal', n=20); [tube([(-1.3, s * .55, 1.25), (1.35, s * .55, 1.25)], .1, 'hot', 12) for s in S2]; box(0, 0, -.05, 3.8, 1.6, .14, 'navyd'); [box(x, 0, .1, .2, 1.1, .3, 'navyd') for x in (-1.2, 1.2)]
def l60():
    """Six upright cylinders, two pistons in each, a crankshaft above and one below."""
    cyl((-.85, 0, .22), (.85, 0, .22), .22, 'engg', n=22); cyl((-.85, 0, 1.18), (.85, 0, 1.18), .2, 'engg', n=22); box(0, 0, .7, 1.72, .42, .86, 'engg')
    for i in range(6): x = (i - 2.5) * .27; [cyl((x, s * .2, .38), (x, s * .2, 1.04), .11, 'castg', n=14) for s in S2]; cyl((x, -.31, .7), (x, -.38, .7), .05, 'brass', n=10); tube([(x, -.36, .7), (x, -.4, .9), (x + .05, -.36, 1.02)], .012, 'copper')
    box(.95, 0, .7, .22, .6, 1.25, 'engg'); [cyl((1.06, 0, z), (1.12, 0, z), .16, 'gun', n=20) for z in (.25, .75, 1.18)]; body([(-.35, .2, .18, .72), (.5, .2, .18, .72)], 'alu2', 16)
    with at(0, .42, .72): cyl((-.6, 0, 0), (.65, 0, 0), .15, 'alu2', n=18)
    cyl((-.86, 0, .5), (-1.0, 0, .5), .34, 'gun', n=30); cyl((-1.0, 0, .5), (-1.12, 0, .5), .1, 'metal', n=16); tube([(-.7, -.32, .45), (.7, -.32, .45), (.85, -.42, .55)], .07, 'hot', 12)
# ---------- reactors ----------
def reactor(loops=2, r=.95, h=3.6, sg='v', m='engw', shield='shield', pumps=1, prz=1, tall=1.0, integ=0, s2='steel', deck='navyd', rods=9):
    """Schematic compartment: vessel, steam generators, pumps and pressuriser on a shield tank. Public outline only."""
    R = r * 3.3; box(0, 0, -.12, R * 2.1, R * 1.5, .24, deck); cyl((0, 0, 0), (0, 0, h * .42), r * 1.5, shield, n=36); [cyl((0, 0, h * k), (0, 0, h * k + .07), r * 1.56, 'lead', n=36) for k in (.02, .4)]
    cyl((0, 0, h * .3), (0, 0, h * .78), r, s2, n=34); sph(0, 0, h * .78, r, s2, r * .55, half=True, n=30); cyl((0, 0, h * .74), (0, 0, h * .80), r * 1.14, 'gun', n=34); [cyl((r * 1.05 * math.cos(A(k, 18)), r * 1.05 * math.sin(A(k, 18)), h * .79), (r * 1.05 * math.cos(A(k, 18)), r * 1.05 * math.sin(A(k, 18)), h * .84), r * .05, 'steel', n=8) for k in range(18)]
    for k in range(rods): q = 0 if k == 0 else r * .5; a = A(k, max(1, rods - 1)); cyl((q * math.cos(a), q * math.sin(a), h * .84), (q * math.cos(a), q * math.sin(a), h * 1.16), r * .08, m, n=10); cyl((q * math.cos(a), q * math.sin(a), h * 1.16), (q * math.cos(a), q * math.sin(a), h * 1.2), r * .11, 'orange', n=10)
    if integ:
        for k in range(loops): a = A(k + .5, loops); x, y = r * 1.42 * math.cos(a), r * 1.42 * math.sin(a); cyl((x, y, h * .42), (x, y, h * .86), r * .36, m, n=20); sph(x, y, h * .86, r * .36, m, half=True, n=18); cyl((x, y, h * .95), (x, y, h * 1.05), r * .18, 'engb', n=14)
    else:
        for k in range(loops):
            a = math.pi / 2 * (1 if loops == 2 else 0) + A(k, loops) + (math.pi / 4 if loops == 4 else 0); c, s = math.cos(a) * 1.15, math.sin(a) * (.78 if loops > 2 else .72); x, y = R * .72 * c, R * .72 * s; z = h * .5
            if loops == 2: x, y = (R * .72 * (1 if k else -1), 0)
            if sg == 'v': cyl((x, y, h * .12), (x, y, h * .62 * tall), r * .5, m, n=24); cyl((x, y, h * .62 * tall), (x, y, h * .74 * tall), r * .5, m, r * .68, n=24); cyl((x, y, h * .74 * tall), (x, y, h * 1.0 * tall), r * .68, m, n=24); sph(x, y, h * 1.0 * tall, r * .68, m, r * .45, half=True, n=22); tube([(x, y, h * 1.0 * tall + r * .4), (x, y, h * 1.0 * tall + r * .75), (x * .75, y - r * .9, h * 1.0 * tall + r * .75)], r * .13, 'cream', 10)
            else:
                with at(x, y, h * .55, yaw=90 if loops == 2 else 0): cyl((-r * 1.35, 0, 0), (r * 1.35, 0, 0), r * .55, m, n=26); [sph(q * r * 1.35, 0, 0, r * .55, m, n=18) for q in S2]; cyl((0, 0, r * .5), (0, 0, r * .95), r * .3, m, n=18)
                [box(x, y + q * r * .8, h * .2, r * .3, r * .3, h * .4, 'lead') for q in S2]
            u = V((x, y, 0)).normalized(); tube([(u.x * r * .95, u.y * r * .95, z), (x - u.x * r * .4, y - u.y * r * .4, z)], r * .17, 'hot', 12); tube([(u.x * r * .95 - u.y * r * .3, u.y * r * .95 + u.x * r * .3, z * .8), (x - u.x * r * .3 - u.y * r * .4, y - u.y * r * .3 + u.x * r * .4, z * .8)], r * .15, 'blue2', 12)
            if pumps: px, py = (x + u.x * r * .5) * .62 - u.y * r * 1.05, (y + u.y * r * .5) * .62 + u.x * r * 1.05; cyl((px, py, h * .2), (px, py, h * .42), r * .3, 'blue2', n=18); cyl((px, py, h * .42), (px, py, h * .72), r * .22, 'engb', n=18); cyl((px, py, h * .72), (px, py, h * .75), r * .26, 'gun', n=18)
    if prz: x, y = -R * .5, -R * .55; cyl((x, y, h * .15), (x, y, h * .8), r * .33, 'cream', n=20); sph(x, y, h * .8, r * .33, 'cream', half=True, n=18); tube([(x, y, h * .3), (x * .5, y * .5, h * .45)], r * .07, 'steel', 8)

J = dict(az=-46, el=17); P = dict(az=-40, el=14); D_ = dict(az=-48, el=24); N = dict(az=-50, el=30)
def j(i, l, d, **k): model(i, l, **J)(lambda: jet(l, d, **k))
def f(i, l, d, **k): model(i, l, **J)(lambda: fan(l, d, **k))
j('f100', 4.85, 1.18, fl=8, np=15); j('f110', 4.62, 1.18, fl=7, np=12, c3='steel', cm='steel', nm='hot'); j('f101', 4.6, 1.4, ab=.3, n=26, np=12, fl=6, waist=.92); j('f404', 3.91, .89, np=12, fl=6, pp=11, nm='steel'); j('f414', 3.91, .89, np=12, fl=8, pp=8, cm='steel', c2='blue2')
j('f119', 5.16, 1.2, noz='box', fl=7, nm='gun'); j('f135', 5.59, 1.17, noz='saw', np=15, fl=9, c3='steel', nm='gun', n=20); j('j57', 6.2, 1.03, ab=.3, waist=.72, fl=9, np=14, c3='steel', nose=.1); j('j75', 6.0, 1.09, ab=0, waist=.74, fl=9, nose=.1); j('j52', 3.02, .81, ab=0, waist=.8, fl=6, m='castg'); j('j79', 5.3, .99, ab=.4, waist=.78, fl=10, np=24, cone=.7, pp=12, hub=.4, c2='ti'); j('j85', 2.7, .53, ab=.45, fl=6, np=10, cone=.6, hub=.45, waist=.8)
j('tf30', 6.13, 1.24, ab=.42, fl=8, np=18, c2='castg'); f('tf33', 3.6, 1.35, m='castg', core=.66, cowl=.3, n=32, cm='steel'); f('tf34', 2.54, 1.25, m='engw', core=.5, cowl=.36, n=28); j('spey', 5.2, 1.09, ab=.36, fl=9, np=20, c2='castg', c3='steel'); j('rb199', 3.6, .72, ab=.4, np=14, fl=9, waist=.94, c3='copper'); j('ej200', 3.99, .74, ab=.36, np=16, fl=6, c2='blue2', waist=.94, cm='steel'); j('adour', 2.9, .57, ab=.3, np=8, fl=5, c2='engg'); j('olympus-engine', 3.8, 1.05, ab=0, waist=.76, fl=9, c2='castg', hub=.42)
j('atar', 5.9, 1.02, ab=.42, waist=.88, noz='pet', np=2 * 9, fl=5, cone=1.2, hub=.5, cm='steel', c3='steel'); j('m53', 5.07, 1.06, ab=.36, np=10, fl=5, m='steel', nm='hot'); j('m88', 3.54, .7, ab=.34, np=10, fl=6, c3='copper', c2='ti'); f('larzac', 1.18, .6, long=1, m='steel', n=22); j('al-31', 4.99, 1.28, ab=.4, np=16, fl=8, waist=.78, c3='copper', nm='hot'); j('al-41f', 4.99, 1.28, ab=.38, np=16, fl=9, waist=.8, c3='blue2', nm='steel'); j('al-51', 4.9, 1.25, ab=.36, noz='saw', np=16, fl=6, c3='gun', nm='gun', m='steel')
j('al-21', 5.34, 1.03, ab=.42, np=24, fl=11, cone=.5, c2='castg', waist=.8); j('al-7', 6.65, 1.25, ab=.38, np=20, fl=12, waist=.7, nose=.12, c2='castg'); j('rd-33', 4.23, 1.04, ab=.34, np=16, fl=7, c3='hot', nm='steel', waist=.8); j('nk-32', 7.45, 1.7, ab=.3, np=18, fl=11, n=30, c3='steel', nm='hot'); j('nk-25', 7.3, 1.35, ab=.32, np=18, fl=9, n=28, c2='engg'); j('r-11', 4.6, .82, ab=.42, np=12, fl=7, noz='pet', hub=.45, c2='castg', waist=.86); j('r-25', 4.65, .91, ab=.44, np=12, fl=9, hub=.42, c3='copper', waist=.84); j('wp-13', 4.6, .91, ab=.43, np=12, fl=8, hub=.44, c2='engg', c3='steel', waist=.84); j('r-15', 6.3, 1.4, ab=.5, np=24, fl=9, c3='copper', n=18, waist=.8, nm='hot')
model('vk-1', 2.6, **J)(lambda: centri(2.6, 1.27)); model('j47', 3.7, **J)(lambda: cans_(3.7, .94, 8, 0)); model('avon', 3.2, **J)(lambda: cans_(3.2, .9, 8, 0, cone=.5, m='castg'))
j('ai-222', 2.35, .72, ab=0, fl=5, waist=.94, c2='engg'); j('ws-10', 4.9, 1.2, ab=.38, np=16, fl=9, c2='engg', nm='gun'); j('ws-13', 4.14, 1.02, ab=.35, np=16, fl=8, c2='engg', c3='steel'); j('ws-15', 5.05, 1.2, ab=.35, noz='saw', np=16, fl=7, c2='blue2'); f('ws-20', 3.4, 1.9, m='engg', core=.5, cowl=.4, n=22, cm='engw'); f('d-30-engine', 5.4, 1.46, long=1, m='engg', cowl=.3, n=31, cm='castg'); f('f7-ihi', 2.7, 1.4, core=.46, cowl=.44, n=24, m='jet', cm='engw')
j('f3-ihi', 2.0, .56, ab=0, fl=5, c2='engw', waist=.95); j('xf9', 4.8, 1.0, ab=.33, np=16, fl=6, m='metal', c2='metal', c3='blue2', nm='steel', st=1); j('kaveri', 3.49, .91, ab=.34, np=12, fl=6, c3='hot', c2='castg'); j('f124', 2.59, .91, ab=0, fl=4, c2='engw', waist=.95, cm='steel'); j('rm12', 4.04, .88, ab=.35, np=12, fl=7, c3='blue2', nm='steel'); j('rm8', 6.23, 1.4, ab=.38, np=20, fl=8, c2='castg', c3='steel', n=30, waist=.8); j('j402', .75, .32, ab=0, fl=3, gb=0, cone=.9, hub=.5, pp=5, st=1); f('f107', 1.26, .30, long=1, m='steel', n=16, gb=1); j('tri-60', .84, .33, ab=0, fl=4, gb=0, cone=.7, hub=.5, pp=4, m='engw')
@model('pegasus-engine', 3.5, **J)
def pegasus():
    """Four swivelling nozzles: two cold at the front, two hot at the back."""
    r = .61; cyl((1.0, 0, 0), (1.75, 0, 0), r * .95, 'ti', r, n=36); face(1.77, r, 23, .32, cone=.5); cyl((.2, 0, 0), (1.0, 0, 0), r * .95, 'steel', r * .95, n=36); cyl((-.5, 0, 0), (.2, 0, 0), r * .68, 'castg', r * .85, n=34); cyl((-1.3, 0, 0), (-.5, 0, 0), r * .8, 'hot', r * .72, n=34); cyl((-1.55, 0, 0), (-1.3, 0, 0), r * .3, 'steel', r * .78, n=30); [cyl((x - .02, 0, 0), (x + .02, 0, 0), r * k, 'gun', n=36) for x, k in ((1.45, 1.03), (1.0, 1.0), (.2, .98), (-.1, .84), (-.5, .82), (-.9, .84))]; pipes(-.45, .15, r * .82, 9, 'copper'); gearbox(.0, .7, r * .72)
    for x, m in ((.6, 'steel'), (-1.0, 'hot')):
        for s in S2:
            cyl((x, s * r * .7, 0), (x, s * r * 1.35, 0), .27, m, n=24); cyl((x, s * r * 1.3, 0), (x, s * r * 1.4, 0), .3, 'gun', n=24)
            with at(x, s * r * 1.62, 0, pitch=-28): rings(m, [[(q, y * w + s * .0, z * h) for y, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for q, w, h in ((.2, .17, .24), (0, .18, .26), (-.3, .15, .2))]); [box(-.27, 0, z, .12, .28, .02, 'gun') for z in (-.1, 0, .1)]
    stand(1.2, -.9, r, -.95)
@model('j58', 5.4, **J)
def j58():
    """Six big pipes carry air from the compressor straight to the afterburner."""
    jet(5.4, 1.27, ab=.44, np=24, fl=10, c3='hot', waist=.78, cone=.5, nm='hot', pp=4)
    for k in range(6):
        with at(roll=30 + k * 60): tube([(1.15, 0, .5), (.95, 0, .72), (-.55, 0, .74), (-.75, 0, .58)], .115, 'metal', 14); cyl((.2, 0, .725), (.25, 0, .725), .135, 'gun', n=16)
t = lambda i, l, d, R, n, **k: model(i, max(l, R * 1.7), **P)(lambda: tprop(l, d, R, n, **k))
t('t56', 3.71, .69, 2.05, 4, off=.45, w=.15); t('ae2100', 3.0, .73, 2.05, 6, sweep=.9, w=.13, m='ti'); t('nk-12', 6.0, 1.15, 2.8, 4, contra=1, m='engg', w=.1, gx=.2); t('ai-20', 3.1, .84, 2.25, 4, m='engg', w=.13, bm='steel'); t('pt6', 1.75, .48, 1.2, 4, ex='side', w=.13, intake='', m='castg', gx=.14); t('tp400', 3.5, .92, 2.66, 8, sweep=1.4, w=.13, m='ti', gx=.24); t('tpe331', 1.17, .53, 1.15, 4, off=.25, w=.14, m='castg', gx=.3); t('tyne', 2.76, 1.1, 2.4, 4, w=.14, m='castg', gx=.2, bm='steel')
s = lambda i, l, d, **k: model(i, l * 1.12, **J)(lambda: shaft(l, d, **k))
s('t700', 1.17, .40, sep=1, m='ti'); s('t64', 2.0, .5, m='castg', gb=1, ex='rear'); s('t58', 1.4, .53, ex='side', out='rear', m='steel'); s('t53', 1.21, .58, sep=0, m='castg', ex='rear', c3='steel'); s('t55', 1.2, .62, ex='rear', c3='copper', box_=0, m='engg'); s('tv2-117', 2.84, .55, ex='side', out='rear', m='engg', cm='engg'); s('tv3-117', 2.06, .65, ex='side', out='rear', m='steel', sep=1, cm='engg'); s('d-136', 3.72, 1.38, ex='rear', out='rear', m='engg', c3='steel'); s('rtm322', 1.17, .66, sep=1, m='metal', cm='alu2'); s('mtr390', 1.08, .44, sep=0, m='metal', box_=1, cm='alu2', ex='rear'); s('makila', 1.84, .51, ex='up', out='rear', cm='alu2'); s('arriel', 1.17, .47, ex='rear', out='front', box_=1, m='alu2', c3='copper'); s('gem', 1.1, .6, m='castg', box_=1, cm='castg', c3='steel'); s('t406', 1.96, .67, sep=0, m='ti', cm='engw', ex='rear')
@model('agt1500', 2.0, az=-46, el=24)
def agt1500():
    """Tank turbine: inlet plenum, core and the big round recuperator at the back."""
    cyl((.55, 0, .62), (.95, 0, .62), .36, 'castg', .46, n=30); face(.96, .0001, 3) if 0 else cyl((.95, 0, .62), (.96, 0, .62), .42, 'black', n=28); [box(.965, 0, .62 + (i - 2) * .15, .02, .8 - abs(i - 2) * .12, .03, 'steel') for i in range(5)]; cyl((.1, 0, .62), (.55, 0, .62), .4, 'alu2', .36, n=30); [cyl((x, 0, .62), (x + .03, 0, .62), .43, 'gun', n=30) for x in (.5, .3, .1)]; cyl((-.75, 0, .62), (.1, 0, .62), .52, 'hot', n=36); [cyl((-.7 + i * .16, 0, .62), (-.67 + i * .16, 0, .62), .55, 'gun', n=36) for i in range(6)]; cyl((-.95, 0, .62), (-.75, 0, .62), .3, 'castg', .5, n=30); cyl((-1.05, 0, .62), (-.95, 0, .62), .12, 'metal', n=18); box(.3, 0, 1.12, .6, .55, .22, 'castg'); [cyl((.62, y, 1.12), (.75, y, 1.12), .08, 'gun', n=14) for y in (-.15, .15)]
    with at(0, 0, .62): pipes(-.7, .5, .44, 8, 'copper')
    box(-.25, .5, .75, .5, .25, .4, 'steel'); [box(x, 0, .04, .12, .9, .08, 'yellow') for x in (-.6, .5)]; [box(0, s * .4, .04, 1.4, .08, .08, 'yellow') for s in S2]; [tube([(x, s * .4, .08), (x, s * .3, .32)], .035, 'yellow') for x in (-.6, .5) for s in S2]
g = lambda i, l, w, h, r, **k: model(i, l * 1.15, az=-52, el=20)(lambda: module(l, w, h, r, **k))
g('mt30', 8.7, 3.0, 3.2, .95, m='engw'); g('marine-spey', 7.0, 2.4, 2.8, .62, m='cream', eng='castg', base='rn'); g('wr-21', 8.0, 2.7, 3.0, .72, m='engw', recup=1); g('lm500', 3.6, 1.6, 1.7, .38, m='jet'); g('proteus', 3.4, 1.4, 1.5, .5, m='cream', eng='castg', base='rn', coll=1); g('olympus-marine', 9.0, 3.4, 3.8, 1.0, m='rn', eng='castg', base='rndeck')
model('deltic', 4.2, **D_)(deltic); model('l60', 2.2, **D_)(l60)
v = lambda i, n, l, w, h, **k: model(i, l * (1.25 + k.get('gen', 0)), **D_)(lambda: vee(n, l, w, h, **k))
v('avds-1790', 6, 1.78, 1.9, 1.15, ang=90, m='alu2', fins=1, fans=2, turbo=2, block='castg', cov='castg'); v('v-2', 6, 1.56, .86, 1.07, ang=60, m='alu2', turbo=0, block='alu2', cov='alu2', head='steel'); v('v-92', 6, 1.46, .9, .95, ang=60, m='castg', turbo=1, block='castg', cov='engg'); v('dd-71', 4, 1.13, 1.0, 1.15, ang=90, m='engg', head='engg', cov='engg', turbo=2, block='engg'); v('dd-53', 3, .95, .95, .95, ang=90, m='engg', head='engg', cov='alu2', turbo=0, block='engg')
v('mtu-4000', 10, 3.6, 1.6, 2.0, ang=90, m='engw', head='alu2', cov='engw', turbo=4, block='engw', gen=.42, base=1); v('mb-838', 5, 1.5, 1.45, 1.05, ang=90, m='castg', turbo=0, cov='alu2', fans=0); v('mb-873', 6, 1.8, 1.9, 1.05, ang=90, m='castg', turbo=2, fans=2, cov='castg', block='castg'); v('mt-883', 6, 1.45, .97, .74, ang=90, m='alu2', head='metal', cov='castg', turbo=2, block='alu2'); v('mt-881', 4, 1.11, .97, .74, ang=90, m='alu2', head='metal', cov='castg', turbo=1, block='alu2')
model('5tdf', 1.7, **D_)(lambda: flat(1.27, .96, .58, 5)); model('6td', 1.9, **D_)(lambda: flat(1.6, .96, .58, 6, 'engg', 'metal'))
q = lambda i, **k: model(i, k.get('r', .95) * 7.6, **N)(lambda: reactor(**k))
q('s2w', loops=2, sg='h', m='cream', r=.9, h=3.8, rods=7); q('s1b', loops=2, integ=0, sg='v', tall=.8, r=1.1, h=3.6, m='metal', pumps=0, rods=9); q('s5w', loops=2, r=.95, h=3.7, m='engw'); q('s5g', loops=2, r=1.0, h=3.9, pumps=0, tall=1.25, m='engg'); q('s6g', loops=2, r=1.05, h=4.0, m='jet'); q('s6w', loops=4, r=1.05, h=3.8, tall=.95, m='engw'); q('s8g', loops=2, r=1.2, h=4.5, tall=1.3, pumps=1, m='engg'); q('s9g', loops=2, r=1.05, h=3.8, tall=1.1, m='metal', pumps=1, prz=1, rods=7)
q('d2g', loops=2, sg='h', r=1.0, h=3.6, m='jet'); q('a2w', loops=4, sg='v', r=1.0, h=3.9, m='cream', tall=.9); q('a4w', loops=4, r=1.35, h=4.4, m='engw', tall=1.1, rods=13); q('a1b', loops=4, r=1.35, h=4.2, m='metal', tall=1.0, rods=9, prz=1, s2='metal'); q('ok-650', loops=4, integ=1, r=1.1, h=4.0, m='engg', prz=1, shield='castg'); q('ok-550', loops=3, integ=1, r=.85, h=3.0, m='hot', prz=0, shield='castg', rods=5); q('kn-3', loops=4, r=1.25, h=4.2, m='engg', tall=.9, shield='castg', rods=11); q('vm-reactor', loops=4, r=.85, h=3.4, m='castg', tall=.85, shield='castg', rods=6); q('rr-pwr', loops=2, r=1.05, h=3.9, m='rn', shield='rndeck'); q('k15', loops=1, integ=1, r=1.15, h=3.6, m='blue2', shield='engw', prz=1, rods=9)

# ================= 圖鑑補完：活塞、衝壓、船用推進器等 =================
kit.MAT.update({'alu3': ('9fa6a4', .07, .45, .45), 'crank': ('6a6f70', .12, .55, .3)})

def radial(rows, n, d, l, m='alu2', barrel='gun', head='crank', fan=0, cm='steel', fins=6):
    """Air-cooled radial piston engine: rows of cylinders in a star, crankcase hub, prop shaft toward +X."""
    r = d / 2; hub = r * .36; X = lambda u: l * (.5 - u)
    cyl((X(-.1), 0, 0), (X(-.04), 0, 0), r * .18, 'steel', n=18); cyl((X(-.04), 0, 0), (X(.02), 0, 0), r * .12, cm, n=16)  # prop shaft
    cyl((X(.02), 0, 0), (X(.34), 0, 0), hub, m, hub * .92, n=30); cyl((X(.34), 0, 0), (X(.80), 0, 0), hub * .94, m, n=28)
    cyl((X(.80), 0, 0), (X(1.0), 0, 0), hub * .8, cm, hub * .52, n=28)  # supercharger / accessory case
    if fan:
        for k in range(12):
            with at(X(.0), 0, 0, roll=k * 30): box(0, 0, r * .34, .03, r * .1, r * .36, 'steel')
        cyl((X(-.03), 0, 0), (X(.03), 0, 0), r * .14, 'metal', n=16)
    rowu = [.42] if rows == 1 else [.34, .60]
    for ri, u in enumerate(rowu):
        x = X(u); off = (math.pi / n) if ri == 1 else 0
        for k in range(n):
            a = off + k * math.tau / n; c, s = math.cos(a), math.sin(a); base = hub * .95; tip = r * .99
            br = r * math.sin(math.pi / n) * .72; P = lambda q: (x, q * c, q * s)
            cyl(P(base), P(tip * .82), br, barrel, n=12)
            for i in range(fins):
                q = base + (tip * .82 - base) * (.18 + .72 * i / max(1, fins - 1)); cyl((x, (q - .008) * c, (q - .008) * s), (x, (q + .008) * c, (q + .008) * s), br * 1.4, barrel, n=12)
            cyl(P(tip * .82), P(tip), br * 1.2, head, n=12); box(x, tip * c, tip * s, br * 1.1, br * 1.6, br * 1.1, head)
            tube([(x + br * 1.25, base * c, base * s), (x + br * 1.25, tip * .82 * c, tip * .82 * s)], br * .2, 'steel', 6)  # pushrod tube
            with at(x - br * 1.0, tip * .9 * c, tip * .9 * s, roll=math.degrees(a)): tube([(0, 0, 0), (-l * .12, 0, 0)], br * .22, 'hot', 8)  # exhaust stub
    stand(X(.2), X(.78), r)

def ramjet(l, d, spike=1, m='steel', di=.72):
    """Ramjet: intake with centrebody spike, combustor duct, convergent-divergent nozzle."""
    r = d / 2; X = lambda u: l * (.5 - u)
    if spike: body([(X(-.04), .004, .004), (X(.05), r * .2, r * .2), (X(.15), r * .4, r * .4), (X(.2), r * .42, r * .42)], 'gun', 20)
    cyl((X(.12), 0, 0), (X(.16), 0, 0), r * 1.02, 'steel', r * .8, n=34); cyl((X(.16), 0, 0), (X(.80), 0, 0), r, m, n=34)
    [cyl((X(u + .006), 0, 0), (X(u - .006), 0, 0), r * 1.02, 'gun', n=34) for u in (.3, .5, .7)]
    for k in range(4):
        with at(roll=45 + k * 90): box(X(.45), 0, r * 1.02, l * .2, r * .08, r * .14, 'gun')  # fuel manifold
    cyl((X(.80), 0, 0), (X(.90), 0, 0), r, 'hot', r * di, n=32); cyl((X(.90), 0, 0), (X(1.0), 0, 0), r * di, 'hot', r * (di + .1), n=32); cyl((X(1.0), 0, 0), (X(1.004), 0, 0), r * di * .9, 'black', n=28)
    stand(X(.24), X(.76), r)

def multibank():
    """Chrysler A57: five inline-six car engines grouped around a central drive gear."""
    l, R = 1.6, .62; X = lambda u: l * (.5 - u)
    for k in range(5):
        a = math.tau * k / 5 + math.pi / 2; c, s = math.cos(a), math.sin(a); cy, cz = R * .62 * c, R * .62 * s
        with at(0, cy, cz, roll=math.degrees(a) - 90):
            box(0, 0, 0, l * .9, .34, .3, 'crank')
            for i in range(6): box((i - 2.5) * l * .14, 0, .24, l * .1, .24, .2, 'castg')
            tube([(-l * .42, 0, .12), (l * .42, 0, .12)], .04, 'hot', 8)
    cyl((X(.02), 0, 0), (X(.18), 0, 0), R * .5, 'crank', n=26); cyl((X(-.08), 0, 0), (X(.02), 0, 0), R * .18, 'steel', n=18)  # output
    cyl((X(.9), 0, 0), (X(1.0), 0, 0), R * .55, 'gun', R * .4, n=26); [box(X(.5), R * c, R * s, l * .8, .06, .06, 'steel') for a in (0, 2.5, 5) for c, s in [(math.cos(a), math.sin(a))]]
    stand(X(.2), X(.8), R)

def opposed_v(l, d, n=6):
    """Fairbanks-Morse 38: vertical opposed-piston inline diesel, a crankcase top and bottom with finned cylinders between."""
    r = d / 2; X = lambda u: l * (.5 - u)
    box(0, 0, r * .3, l, r * 1.2, r * .6, 'crank'); box(0, 0, r * 2.5, l, r * 1.2, r * .6, 'crank')  # lower & upper crankcases
    for i in range(n):
        x = (i - (n - 1) / 2) * l * .84 / n
        cyl((x, 0, r * .55), (x, 0, r * 2.25), r * .3, 'castg', n=18)  # liner
        for j in range(9): cyl((x, 0, r * (.65 + j * .19)), (x, 0, r * (.70 + j * .19)), r * .42, 'gun', n=18)  # cooling fins
        tube([(x, r * .5, r * .6), (x, r * .5, r * 2.2)], r * .05, 'copper')  # fuel line
        tube([(x, -r * .5, r * .6), (x, -r * .5, r * 2.2)], r * .07, 'hot', 8)  # exhaust riser
    cyl((X(-.02), 0, r * 1.4), (X(-.14), 0, r * 1.4), r * .45, 'gun', r * .3, n=24); cyl((X(-.14), 0, r * 1.4), (X(-.2), 0, r * 1.4), r * .15, 'metal', n=16)  # output shaft / blower
    box(l * .56, 0, r * 1.4, l * .1, r * 1.0, r * 1.6, 'engg')  # gear housing
    [tube([(-l * .45, s * r * .56, r * (.5 if s < 0 else 2.6)), (l * .45, s * r * .56, r * (.5 if s < 0 else 2.6))], r * .09, 'steel', 10) for s in S2]  # manifolds

def twinpac(l, d):
    """PT6T Twin-Pac: two PT6 turboshafts side by side into a combining gearbox."""
    for s in S2:
        with at(0, s * d * .62, 0, yaw=-s * 6): shaft(l, d, out='rear', ex='rear', sep=0, gb=0, m='castg')
    box(l * .5 + .12, 0, 0, .3, d * 1.9, d * .8, 'alu2'); cyl((l * .5 + .27, 0, d * .2), (l * .5 + .5, 0, d * .2), d * .16, 'metal', n=16)

def waterjet(l, d):
    """Kamewa waterjet: intake duct up from the keel, impeller housing, steering/reversing nozzle."""
    r = d / 2; X = lambda u: l * (.5 - u)
    body([(X(.05), r, r, -r * .3), (X(.2), r * .85, r * .85, -r * .1), (X(.42), r * .7, r * .7, 0)], 'metal', 22)
    tube([(X(.1), 0, -r * .2), (X(.05), 0, -r * 1.2)], r * .55, 'steel', 20)  # inlet from keel
    cyl((X(.42), 0, 0), (X(.66), 0, 0), r * .72, 'steel', n=26); face(X(.5), r * .66, 6, .4, 'steel', cone=.3, cm='gun')
    cyl((X(.66), 0, 0), (X(.86), 0, 0), r * .6, 'gun', r * .5, n=24)  # stator/nozzle
    cyl((X(.86), 0, 0), (X(1.0), 0, 0), r * .5, 'metal', r * .42, n=24); cyl((X(1.0), 0, 0), (X(1.02), 0, 0), r * .44, 'black', n=22)
    with at(X(.92), 0, 0): box(0, 0, r * .7, r * .5, r * 1.3, r * .5, 'steel')  # steering deflector
    stand(X(.3), X(.6), r, -r * .4)

def azipod(l, d):
    """Azipod: a steerable podded thruster, motor pod below a strut, propeller at front."""
    r = d / 2
    box(0, 0, r * 2.3, l * .3, r * 1.1, r * 1.6, 'navyd'); cyl((0, 0, r * 1.0), (0, 0, r * 2.6), r * .5, 'steel', n=24)  # strut
    body([(l * .5, r * .18, r * .18), (l * .2, r, r), (-l * .2, r, r), (-l * .48, r * .4, r * .4)], 'cream', 26)  # pod
    blades(l * .5 + r * .2, r * 1.9, 4, 'gun', sweep=.6, w=.12, pitch=34)
    cyl((l * .5, 0, 0), (l * .5 + r * .25, 0, 0), r * .2, 'steel', r * .12, n=18)  # hub cap
    cross(-l * .46, -l * .52, -l * .4, -l * .5, r * .5, r * .3, .03, 'cream')

def pumpjet(l, d):
    """Submarine pump-jet: a shroud ring (cut short at the front so the rotor shows) over rotor and stator vanes, centrebody."""
    r = d / 2; X = lambda u: l * (.5 - u)
    cyl((X(.34), 0, 0), (X(.92), 0, 0), r, 'sub', r * .97, n=40)  # duct shroud, starts behind the rotor
    [cyl((X(u + .01), 0, 0), (X(u - .01), 0, 0), r * 1.02, 'subd', n=40) for u in (.4, .88)]
    cyl((X(.26), 0, 0), (X(.34), 0, 0), r * .9, 'subd', r * .97, n=40)  # inlet lip ring
    body([(X(.06), r * .3, r * .3), (X(.34), r * .4, r * .4), (X(.72), r * .34, r * .34), (X(.98), r * .16, r * .16)], 'gun', 26)  # centrebody / tailcone
    for k in range(11):  # rotor (visible ahead of the shroud)
        with at(X(.36), 0, 0, roll=k * 360 / 11): prism([(-r * .14, r * .38), (r * .16, r * .38), (r * .1, r * .95), (-r * .1, r * .95)], -.012, .012, 'steel')
    for k in range(13):  # stator
        with at(X(.66), 0, 0, roll=k * 360 / 13 + 14): prism([(-r * .14, r * .34), (r * .12, r * .34), (r * .08, r * .96), (-r * .1, r * .96)], -.009, .009, 'gun')
    stand(X(.45), X(.82), r)

def voith():
    """Voith-Schneider cycloidal propeller: a rotor disc with vertical blades hanging below."""
    R, h = 1.1, .9
    cyl((0, 0, 0), (0, 0, .35), R, 'navyd', n=36); cyl((0, 0, -.05), (0, 0, 0), R * 1.08, 'gun', n=36)  # mounting plate
    for k in range(5):
        a = math.tau * k / 5; c, s = math.cos(a), math.sin(a)
        with at(R * .7 * c, R * .7 * s, -h / 2, roll=0): prism([(-.06, -h / 2), (.18, -h / 2), (.18, h / 2), (-.06, h / 2)], -.4, .4, 'steel') if 0 else None
        box(R * .7 * c, R * .7 * s, -h / 2, .5, .1, h, 'steel')  # vertical blade
        cyl((R * .7 * c, R * .7 * s, 0), (R * .7 * c, R * .7 * s, .3), .06, 'gun', n=10)
    cyl((0, 0, .35), (0, 0, .62), R * .3, 'steel', n=24)

def smallflat(l, w, h, n=4, turbo=0, m='alu3'):
    """Small horizontally-opposed aircraft engine (Rotax / Limbach family)."""
    box(0, 0, h * .5, l * .6, w * .4, h * .5, 'crank')
    for s in S2:
        for i in range(n // 2): x = (i - (n // 2 - 1) / 2) * l * .34; cyl((x, s * w * .2, h * .5), (x, s * w * .52, h * .5), h * .26, m, n=16); [cyl((x, s * w * (.3 + j * .07), h * .5), (x, s * w * (.33 + j * .07), h * .5), h * .3, 'gun', n=14) for j in range(3)]; cyl((x, s * w * .52, h * .5), (x, s * w * .56, h * .5), h * .22, 'castg', n=14)
    cyl((l * .32, 0, h * .5), (l * .44, 0, h * .5), h * .34, 'steel', n=24); cyl((l * .44, 0, h * .5), (l * .5, 0, h * .5), h * .14, 'metal', n=16)  # prop flange
    box(0, 0, h * .95, l * .4, w * .3, h * .2, 'steel')  # airbox
    if turbo:
        with at(-l * .3, w * .3, h * .3): cyl((-.06, 0, 0), (.04, 0, 0), h * .16, 'hot', n=16); cyl((.04, 0, 0), (.1, 0, 0), h * .18, 'metal', n=16); cyl((.1, 0, 0), (.14, 0, 0), h * .1, 'gun', n=14)

# ---- radials ----
ra = lambda i, rows, n, d, l, **k: model(i, max(l, d * 1.1), az=-46, el=20)(lambda: radial(rows, n, d, l, **k))
ra('r-1820', 1, 9, 1.38, 1.22, m='crank', barrel='gun')
ra('r-2800', 2, 9, 1.34, 1.56, m='crank')
ra('r-3350', 2, 9, 1.41, 1.93, m='alu2')
ra('bmw-801', 2, 7, 1.29, 2.0, m='crank', fan=1)
ra('ash-82', 2, 7, 1.26, 1.86, m='alu2')
ra('sakae', 2, 7, 1.15, 1.5, m='crank')

# ---- inline/V aero & tank piston ----
va = lambda i, n, l, w, h, **k: model(i, l * 1.2, az=-48, el=22)(lambda: vee(n, l, w, h, **k))
va('merlin', 6, 1.8, .75, 1.05, ang=60, m='alu2', head='steel', cov='alu2', turbo=0, block='castg', fins=0)
va('v-1710', 6, 2.18, .78, 1.0, ang=60, m='alu2', head='steel', cov='alu2', turbo=0, block='castg')
va('m-105', 6, 2.0, .76, 1.0, ang=60, m='alu2', head='steel', cov='alu2', turbo=0, block='castg')
va('db-605', 6, 2.0, .78, 1.0, ang=60, m='alu2', head='gun', cov='castg', turbo=1, block='castg')
va('hl230', 6, 1.3, 1.2, 1.0, ang=60, m='castg', head='engg', cov='castg', turbo=0, block='castg')
va('ford-gaa', 4, 1.3, 1.1, 1.05, ang=60, m='alu2', head='steel', cov='alu2', turbo=0, block='castg')
va('rr-meteor', 6, 1.75, .9, 1.05, ang=60, m='alu2', head='steel', cov='alu2', turbo=0, block='castg')
va('dd-92', 4, 1.3, 1.0, 1.1, ang=90, m='engg', head='engg', cov='engg', turbo=2, block='engg')
model('chrysler-a57', 1.7, az=-46, el=22)(multibank)
model('fm-38', 2.6, az=-44, el=24)(lambda: opposed_v(2.6, .7, 8))

# ---- turbofans ----
f('cf6', 4.8, 2.69, m='engw', core=.42, cowl=.42, n=34, long=0, cm='steel')
f('cfm56', 2.5, 1.73, m='engw', core=.46, cowl=.42, n=30)
f('atf3', 1.37, .85, m='engg', core=.5, cowl=.4, n=22, long=1)
f('ai-25', 1.99, .82, m='engg', core=.54, cowl=.4, n=22)
model('r95-300', 3.2, az=-46, el=17)(lambda: jet(3.2, .44, ab=.3, fl=5, np=10, gb=0, hub=.42, pp=5, cone=.6, m='engg', waist=.88))
model('trdd-50', .85, az=-46, el=17)(lambda: fan(.85, .33, long=1, m='steel', n=16, gb=1))
model('f112', .94, az=-46, el=17)(lambda: fan(.94, .3, long=1, m='steel', n=16, gb=0))
model('f121', .7, az=-46, el=17)(lambda: fan(.7, .26, long=1, m='engw', n=14, gb=0))

# ---- turbojets ----
model('j33', 2.6, az=-46, el=17)(lambda: centri(2.6, 1.27, cans=10))
model('rd-500', 2.3, az=-46, el=17)(lambda: centri(2.3, 1.08, cans=9, m='castg'))
j('j69', 1.12, .57, ab=0, fl=4, gb=0, cone=.6, hub=.48, pp=5, m='castg', waist=.9)
j('arbizon', 1.3, .4, ab=0, fl=4, gb=0, cone=.6, hub=.5, pp=5, m='engg')
j('ktj-3200', 1.1, .38, ab=0, fl=4, gb=0, cone=.6, hub=.48, pp=4, m='steel')
j('tj100', .35, .27, ab=0, fl=3, gb=0, cone=.7, hub=.5, pp=4, m='engw', st=1)
j('tri-40', .5, .29, ab=0, fl=3, gb=0, cone=.7, hub=.5, pp=4, m='engg', st=1)

# ---- turboprops / turboshafts ----
t('tv7-117', 2.14, .68, 1.85, 6, sweep=1.0, w=.13, m='engg', gx=.2)
s('astazou', 1.43, .42, ex='rear', out='front', m='castg', box_=1, cm='castg')
s('turmo', 1.99, .52, ex='side', out='rear', m='castg', cm='castg', c3='steel')
s('t63', 1.0, .48, ex='rear', out='front', box_=1, m='alu2', c3='copper')
s('lhtec-t800', 1.0, .55, sep=1, m='metal', cm='alu2', ex='rear')
s('rr-gnome', 1.4, .53, ex='side', out='rear', m='steel')
s('d-25v', 2.6, 1.1, ex='rear', out='rear', m='engg', c3='steel', gb=1)
model('pt6t', 2.0, az=-44, el=18)(lambda: twinpac(1.7, .48))

# ---- ramjets ----
model('rj43', 4.5, az=-46, el=16)(lambda: ramjet(4.5, .71, spike=1, m='steel'))
model('odin-ramjet', 3.6, az=-46, el=16)(lambda: ramjet(3.6, .42, spike=1, m='steel', di=.78))
model('thor-ramjet', 4.0, az=-46, el=16)(lambda: ramjet(4.0, .56, spike=1, m='steel'))

# ---- marine gas turbine & propulsors ----
g('lm1600', 5.5, 2.1, 2.3, .56, m='jet')
model('azipod', 6.5, az=-44, el=18)(lambda: azipod(6.0, 2.2))
model('pump-jet', 3.6, az=-42, el=16)(lambda: pumpjet(3.4, 2.6))
model('kamewa-waterjet', 3.0, az=-44, el=18)(lambda: waterjet(2.8, 1.1))
model('voith-schneider', 2.6, az=-40, el=26)(voith)

# ---- small flat (UAV) ----
model('rotax-912', .7, az=-46, el=22)(lambda: smallflat(.6, 1.1, .5, 4))
model('rotax-914', .75, az=-46, el=22)(lambda: smallflat(.62, 1.12, .5, 4, turbo=1))
model('limbach-l550', .72, az=-46, el=22)(lambda: smallflat(.58, 1.05, .48, 4, m='castg'))
