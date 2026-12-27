"""Unmanned aircraft and loitering munitions, land / naval / airborne radars, a jammer truck and air-dropped bombs.
Aircraft fly toward +X with the wing span along Y; radars stand on z = 0. Everything is in metres."""
import kit
from strike import *
from gear import ural, VIEW
from land_air import truck_wheels
MODELS = {}
def model(ids, size, side='side', az=-52, el=17, roll=0, plat=None, air=False):
    def wrap(fn): MODELS[ids.split()[0]] = dict(fn=fn, ids=ids.split(), size=size, side=side, az=az, el=el, roll=roll, air=air, plat=(plat or '').split()); return fn
    return wrap
kit.MAT.update({'dgrey': ('9aa3a8', .08, .6, 0), 'dlight': ('c2c8c9', .06, .6, 0), 'dsand': ('b9ab8a', .1, .7, 0), 'dblue': ('6f8494', .08, .6, 0), 'ddark': ('3f474d', .06, .65, 0), 'foam': ('d9d5c6', .1, .9, 0), 'face': ('c8c2ae', .05, .7, 0), 'faced': ('57606a', .08, .7, 0), 'gaas': ('8c7a4e', .08, .5, .3)})

# ---------- long-endurance aircraft ----------
def store(x, y, z, l, r, m='gun', nm=None):
    cyl((x - l / 2, y, z), (x + l * .36, y, z), r, m, n=12); cyl((x + l * .36, y, z), (x + l / 2, y, z), r, nm or m, r * .3, n=12)
    for k in range(4):
        with at(x - l * .36, y, z, roll=45 + k * 90): box(0, 0, r * 1.7, l * .14, r * .25, r * 1.5, m)
def leg(x, y, z0, z1, r, m): tube([(x, y * .35, z0), (x - .05, y, z1)], r * .28, m); tyre(x - .05, y + (.001 if y >= 0 else -.001), z1, r, r * .55, m)
def uav(L, W, m, r, bulb=1.35, wx=.05, c=1.0, c1=.45, sw=.25, wz=.6, dih=.03, tail='v', th=.17, eng='push', nb=3, stores=(), ball=.75, winglet=0, gear_=True, wheel=.028, mast=None, extra=None):
    """L length, W span, r fuselage radius. wx: wing leading edge (share of L from the middle), c / c1 root / tip chord, sw tip sweep, tail v | inv | h | vf."""
    h = L / 2; R = r * bulb
    body([(h, r * .1, r * .1, r * .1), (h - L * .025, R * .62, R * .55, r * .12), (h - L * .08, R * .95, R * .95, r * .15), (h - L * .17, R, R * 1.05, r * .15), (h - L * .28, r * 1.02, r * 1.05, r * .03), (-L * .12, r, r, 0), (-L * .34, r * .8, r * .85, 0), (-h + L * .06, r * .5, r * .55, 0)], m, 26)
    x = L * wx; z = r * wz; y0 = r * .5; tip = W / 2
    wings((x, x - c, y0, z, c * .15), (x - sw, x - sw - c1, tip, z + W * dih * .5, c1 * .12), m)
    if winglet: [fin((x - sw, x - sw - c1, s * tip, z + W * dih * .5, .05), (x - sw - c1 * .4, x - sw - c1 * 1.1, s * (tip + winglet * .25), z + W * dih * .5 + winglet, .035), m) for s in S2]
    tx = -h + L * .16; tc = L * .11; H = L * th
    if tail in 'v inv vf'.split():
        up = -1 if tail == 'inv' else 1
        for s in S2: wing((tx, tx - tc, s * r * .3, up * r * .3, tc * .1), (tx - tc * .55, tx - tc * 1.2, s * H * .95, up * H, tc * .07), m)
        if tail == 'vf': fin((tx, tx - tc, 0, -r * .3, tc * .1), (tx - tc * .5, tx - tc * 1.1, 0, -H * .7, tc * .06), m)
        if tail == 'inv': fin((tx, tx - tc, 0, -r * .3, tc * .1), (tx - tc * .4, tx - tc, 0, -H * .55, tc * .06), m)
    elif tail == 'h': fin((tx, tx - tc, 0, r * .3, tc * .1), (tx - tc * .6, tx - tc * 1.2, 0, H * 1.2, tc * .07), m); wings((tx, tx - tc, 0, H * 1.15, tc * .1), (tx - tc * .4, tx - tc * 1.1, H * 1.2, H * 1.15, tc * .07), m)
    if eng == 'push': cyl((-h + L * .08, 0, 0), (-h + L * .02, 0, 0), r * .58, 'gun', r * .4); prop(-h, 0, 0, L * .1, nb, 'black'); [box(-L * .28, s * r * .86, r * .35, L * .07, r * .2, r * .5, 'black') for s in S2]
    if eng == 'turbo': body([(-L * .17, .05, .05, r * 1.35), (-L * .2, r * .48, r * .42, r * 1.3), (-L * .38, r * .4, r * .4, r * .9)], m); cyl((-L * .165, 0, r * 1.35), (-L * .175, 0, r * 1.35), r * .34, 'black'); prop(-h, 0, 0, L * .12, nb, 'gun'); cyl((-h + L * .08, 0, 0), (-h + L * .01, 0, 0), r * .55, m, r * .35)
    if ball: sph(h - L * .16, 0, -R * .85, r * ball * .62, 'gun'); sph(h - L * .152, 0, -R * .98, r * ball * .4, 'glass')
    for y, l, d, q in stores:
        for s in S2: box(x - c * .5, s * y, z - d * .8, c * .5, d * .5, d * 1.6, m); store(x - c * .45, s * y, z - d * 2.0, l, d, q)
    if gear_:
        for s in S2: leg(-L * .06, s * r * 2.6, -r * .6, -r * 2.5, L * wheel, m)
        leg(h - L * .22, .001, -r * .8, -r * 2.5, L * wheel * .85, m)
    if mast: cyl((h - L * .3, 0, r), (h - L * .3, 0, r + mast), .03, 'gun')
    extra and extra(L, r)
def fly(ids, L, W, *a, **k): return model(ids, max(L, W * .62), **AIR)(lambda: uav(L, W, *a, **k))
fly('wing-loong', 9.05, 14, 'dlight', .45, bulb=1.3, c=1.05, c1=.5, sw=.35, tail='vf', th=.15, stores=((2.0, 1.7, .11, 'army'),), wheel=.03)
fly('wing-loong-ii', 11, 20.5, 'dgrey', .55, bulb=1.45, c=1.3, c1=.55, sw=.45, tail='v', th=.17, eng='turbo', stores=((2.0, 1.9, .16, 'army'), (3.3, 1.8, .13, 'gun'), (4.6, 1.6, .1, 'cream')), winglet=.7)
fly('ch-4', 8.5, 18, 'dblue', .42, bulb=1.35, c=.95, c1=.42, sw=.2, tail='v', th=.2, stores=((1.7, 1.6, .1, 'cream'), (2.9, 1.5, .09, 'cream')))
fly('orion-uav', 8, 16, 'white', .36, bulb=1.15, c=.85, c1=.4, sw=.3, wz=.1, tail='v', th=.17, nb=2, stores=((1.3, 1.4, .1, 'army'),))
fly('hermes-450', 6.1, 10.5, 'dgrey', .28, bulb=1.0, c=.68, c1=.4, sw=0, wz=1.0, dih=0, tail='v', th=.16, nb=2, stores=((1.2, .9, .13, 'dgrey'),))
fly('shahed-129', 8, 16, 'dsand', .4, bulb=1.18, c=.8, c1=.42, sw=0, wz=.95, dih=0, tail='v', th=.18, stores=((1.2, 1.2, .09, 'army'), (2.0, 1.2, .09, 'army')))
fly('shahed-149', 10.6, 21, 'dsand', .52, bulb=1.42, c=1.25, c1=.5, sw=.4, tail='v', th=.19, eng='turbo', nb=4, stores=((1.9, 1.5, .1, 'army'), (2.9, 1.5, .1, 'army'), (3.9, 1.5, .1, 'army')))
fly('anka', 8.6, 17.5, 'dlight', .44, bulb=1.2, c=.98, c1=.45, sw=.2, wz=.7, tail='v', th=.18, stores=((2.2, 1.0, .09, 'army'), (3.2, 1.0, .09, 'army')))
fly('mq-1', 8.23, 14.8, 'jet', .42, bulb=1.32, c=.86, c1=.36, sw=.12, wz=-.3, dih=.05, tail='inv', th=.17, nb=2, stores=((2.0, 1.65, .09, 'black'),))
def h900(L, r): body([(L * .18, .05, .05, r * 1.0), (L * .12, r * .6, r * .45, r * 1.0), (0, r * .6, r * .4, r * 1.0), (-L * .08, .05, .05, r * .9)], 'cream')
fly('hermes-900', 8.3, 15, 'cream', .4, bulb=1.18, c=.85, c1=.42, sw=.15, wz=.9, tail='v', th=.19, nb=2, stores=((1.9, 1.4, .15, 'dgrey'),), extra=h900)

def booms(L, W, m, r, wx=.08, c=1.0, c1=.6, sw=.1, by=.12, tail='h', eng='push', nb=3, noseL=.0, stores=(), sq=2, wz=.7, ball=.8, wheel=.03, dih=0, extra=None, gear_=True, th=.13):
    """Twin tail booms; tail h (stabiliser between the fins), hi (stabiliser on top), a (inverted V)."""
    h = L / 2; x = L * wx; z = r * wz; b = L * by; rear = -L * .12 if eng != 'tw' else -L * .16
    body([(h, r * .12, r * .12, 0, sq), (h - L * .03, r * .6, r * .55, 0, sq), (h - L * .1, r * .96, r * .96, 0, sq), (h - L * .3, r, r * 1.05, 0, sq), (rear + L * .05, r * .95, r, 0, sq), (rear, r * .6, r * .66, 0, sq)], m, 24)
    wings((x, x - c, 0, z, c * .15), (x - sw, x - sw - c1, W / 2, z + W * dih * .5, c1 * .12), m)
    tx = -h + L * .13; tc = L * .11; H = L * th
    for s in S2:
        cyl((x - c * .2, s * b, z), (tx - tc * .8, s * b, z * .8), L * .011, m, n=10)
        if tail != 'a': fin((tx, tx - tc, s * b, z * .8 - (H * .35 if tail == 'h' else 0), .05), (tx - tc * .5, tx - tc * 1.12, s * b, z * .8 + H, .04), m)
    if tail == 'h': wing((tx - tc * .15, tx - tc * .95, -b, z * .85, .05), (tx - tc * .15, tx - tc * .95, b, z * .85, .05), m)
    if tail == 'hi': wing((tx - tc * .5, tx - tc * 1.15, -b * 1.25, z * .8 + H, .05), (tx - tc * .5, tx - tc * 1.15, b * 1.25, z * .8 + H, .05), m)
    if tail == 'a': [wing((tx, tx - tc, s * b, z * .8, .05), (tx - tc * .3, tx - tc * 1.15, 0, z * .8 + b * 1.05, .05), m) for s in S2]
    if eng == 'push': cyl((rear, 0, 0), (rear - L * .035, 0, 0), r * .55, 'gun'); prop(rear - L * .045, 0, 0, b * .88, nb, 'black')
    if eng == 'tw':
        for s in S2: body([(x + c * .95, r * .2, r * .2, z), (x + c * .8, r * .55, r * .55, z), (x - c * .6, r * .5, r * .5, z), (x - c * 1.5, r * .15, r * .15, z)], m) if 0 else bodyat(s * b, [(x + c * .95, r * .2, r * .2, z), (x + c * .78, r * .58, r * .58, z), (x - c * .6, r * .5, r * .52, z), (x - c * 1.6, r * .2, r * .2, z)], m); prop(x + c * 1.0, s * b, z, L * .085, nb, 'black')
    if ball: sph(h - L * .13, 0, -r * .95, r * ball * .55, 'gun'); sph(h - L * .122, 0, -r * 1.08, r * ball * .36, 'glass')
    for y, l, d, q in stores:
        for s in S2: box(x - c * .5, s * y, z - d * .8, c * .5, d * .5, d * 1.6, m); store(x - c * .45, s * y, z - d * 2.0, l, d, q)
    if gear_:
        for s in S2: leg(-L * .03, s * r * 2.3, -r * .5, -r * 2.4, L * wheel, m)
        leg(h - L * .2, .001, -r * .8, -r * 2.4, L * wheel * .85, m)
    extra and extra(L, r)
def fly2(ids, L, W, *a, **k): return model(ids, max(L, W * .62), **AIR)(lambda: booms(L, W, *a, **k))
fly2('tb-001', 10, 20, 'dgrey', .42, wx=.1, c=1.15, c1=.5, sw=.35, by=.17, tail='hi', eng='tw', stores=((3.0, 1.7, .13, 'army'), (4.2, 1.6, .1, 'cream')), th=.16)
fly2('mohajer-6', 7.5, 10, 'dlight', .36, wx=.04, c=.85, c1=.75, by=.13, tail='hi', sq=5, stores=((1.55, 1.1, .09, 'army'), (2.4, 1.1, .09, 'army')))
fly2('heron', 8.5, 16.6, 'dlight', .4, wx=.06, c=.95, c1=.5, sw=.15, by=.13, tail='h', nb=2, th=.12)
fly2('albatross-uav', 5.3, 8.6, 'white', .3, wx=.08, c=.7, c1=.5, by=.14, tail='h', nb=2)
fly2('liutyi', 4.4, 6.7, 'ddark', .24, wx=.1, c=.62, c1=.5, by=.13, tail='a', nb=2, ball=0, wheel=.026)

@model('akinci', 12.4, **AIR)
def akinci():
    G = 'dgrey'; L = 12.2; h = L / 2
    body([(h, .06, .06, .1), (h - .3, .5, .45, .12), (h - 1.0, .78, .82, .2), (h - 2.4, .82, .95, .25), (1.0, .72, .75, .1), (-2.4, .6, .62, .1), (-5.0, .3, .36, .15), (-h, .1, .14, .2)], G, 28); sph(h - 1.7, 0, -.72, .34, 'gun'); sph(h - 1.6, 0, -.86, .22, 'glass')
    wings((1.5, -.35, .5, .1, .34), (1.35, -.25, 2.7, .75, .3), G); wings((1.35, -.25, 2.7, .75, .3), (.75, .1, 10.0, .45, .09), G); [fin((.75, .1, s * 10.0, .45, .05), (.35, -.1, s * 10.15, 1.1, .04), G) for s in S2]
    for s in S2:
        bodyat(s * 2.7, [(3.1, .12, .12, .7), (2.85, .3, .32, .7), (1.2, .36, .42, .72), (-.9, .2, .26, .7), (-1.5, .05, .05, .7)], G); box(2.7, s * 2.7, .36, .3, .36, .16, 'black'); prop(3.25, s * 2.7, .7, 1.15, 5); wing((-4.0, -5.5, s * .2, .2, .16), (-5.1, -6.0, s * 2.0, 2.1, .09), G)
        for y, l, d, q in ((1.6, 2.6, .17, 'army'), (4.2, 3.0, .15, 'cream'), (5.6, 1.7, .11, 'gun')): box(.6, s * y, .3, 1.0, .08, .4, G); store(.6, s * y, .0, l, d, q)
        leg(-.6, s * 1.6, -.3, -1.45, .34, G)
    leg(h - 2.9, .001, -.6, -1.45, .28, G)

@model('kizilelma', 14.6, **AIR)
def kizilelma():
    G = 'dgrey'
    body([(7.25, .03, .03, 0), (6.5, .28, .24, 0), (5.2, .62, .5, .05), (3.2, 1.05, .74, .08, 2.6), (0, 1.2, .8, .05, 3), (-3.4, 1.1, .72, .05, 3), (-5.8, .72, .58, .05)], G, 30); body([(7.25, .03, .03, 0), (6.5, .29, .25, 0), (5.9, .44, .36, .02)], 'jetd', 30); nozzle(-5.8, 0, .05, .52, .9)
    wings((1.6, -4.4, 1.0, .02, .3), (-2.9, -4.9, 5.0, .05, .07), G); wings((4.2, 2.6, .8, .25, .12), (2.9, 2.3, 2.3, .4, .05), G)
    for s in S2: fin((-2.5, -5.3, s * 1.0, .4, .16), (-4.9, -6.3, s * 2.0, 2.5, .05), G); body([(3.5, .02, .3, -.15), (3.3, .34, .42, -.1), (1.6, .4, .5, -.05), (-.5, .1, .2, 0)], G) if 0 else prism([(3.7, .45), (3.3, -.55), (.4, -.6), (.4, .45)], s * .85, s * 1.35, G); box(3.42, s * 1.1, -.05, .1, .42, .8, 'black'); wing((-1.6, -1.8, s * 3.6, -.05, .04), (-1.6, -1.8, s * 3.6 + .01, -.05, .04), G); store(-1.4, s * 3.2, -.35, 2.9, .09, 'white', 'cream'); box(-1.6, s * 3.2, -.14, 1.2, .08, .34, G); leg(-1.4, s * 1.1, -.5, -1.6, .3, G)
    sph(5.1, 0, .55, .16, 'glass'); box(4.6, 0, -.52, .5, .3, .16, 'glass'); leg(4.0, .001, -.5, -1.6, .24, G)

def flying_wing(L, W, m, pts, hump, inlet=None, noz=None, bumps=(), gear_=True):
    """pts: half outline (x, y) from nose along the leading edge to the tip and back along the trailing edge to the centre line."""
    t = L * .012; R = []
    for z, k, q in ((-t * 1.4, .985, 1), (-t * .2, 1, 1), (t * .9, .985, 1)): R.append([(x * k, y * k, z) for x, y in pts] + [(x * k, -y * k, z) for x, y in pts[::-1] if y > 0])
    rings(m, R); a, w, hh = hump
    body([(a[0], .02 * L, .01 * L, 0), (a[0] - L * .08, w * .5, hh * .55, 0), (a[0] - L * .28, w, hh, 0), (a[1] + L * .22, w * .95, hh * .9, 0), (a[1], w * .7, hh * .2, 0)], m, 30)
    if inlet: x, wd, ht = inlet; rings('black', [[(x, -wd, hh * .8), (x, wd, hh * .8), (x - L * .02, wd * .8, hh * .8 + ht), (x - L * .02, -wd * .8, hh * .8 + ht)], [(x - L * .05, -wd, hh * .8), (x - L * .05, wd, hh * .8), (x - L * .06, wd * .8, hh * .8 + ht), (x - L * .06, -wd * .8, hh * .8 + ht)]]); body([(x - L * .03, wd * 1.05, ht * 1.1, hh * .8), (x - L * .16, wd * 1.1, ht * 1.2, hh * .75), (x - L * .36, wd * .8, ht * .3, hh * .6)], m, 26)
    if noz: x, wd = noz; box(x, 0, hh * .35, L * .05, wd, hh * .35, 'black')
    for x, y, r in bumps: [body([(x, .02, .02, 0), (x - r, r * .9, r * .5, 0), (x - r * 3, r, r * .6, 0), (x - r * 5, .05, .05, 0)], m) if 0 else bodyat(s * y, [(x, .02, .02, 0), (x - r, r * .8, r * .55, .0), (x - r * 2.6, r * .9, r * .6, .0), (x - r * 4.6, .05, .05, .0)], m) for s in S2]
    if gear_: [leg(-L * .08, s * W * .11, -L * .02, -L * .12, L * .026, m) for s in S2]; leg(L * .24, .001, -L * .02, -L * .12, L * .022, m)
def fw(ids, L, W, *a, **k): return model(ids, max(L, W * .7), **AIR)(lambda: flying_wing(L, W, *a, **k))
fw('gj-11', 12.2, 14.4, 'dgrey', [(6.0, 0), (.2, 3.6), (-3.0, 7.2), (-4.4, 7.05), (-2.5, 3.4), (-5.6, 1.1), (-4.6, 0)], ((5.6, -4.4), 1.5, .85), inlet=(2.7, .75, .42), noz=(-4.3, 1.6))
fw('s-70', 14, 19.8, 'dblue', [(6.9, 0), (.6, 4.2), (-3.6, 9.9), (-5.0, 9.7), (-3.4, 4.4), (-6.3, 1.8), (-5.4, 0)], ((6.4, -5.4), 1.9, 1.05), inlet=(3.4, 1.0, .5), noz=(-5.6, 2.2))
fw('neuron', 9.5, 12.5, 'ddark', [(4.7, 0), (-.4, 3.4), (-3.0, 6.25), (-3.9, 6.05), (-2.0, 3.0), (-4.5, 1.0), (-3.6, 0)], ((4.4, -3.6), 1.25, .75), inlet=(2.2, .7, .36), noz=(-3.7, 1.4))
fw('rq-170', 5.6, 11.6, 'dlight', [(2.7, 0), (1.5, 1.6), (-1.2, 5.8), (-1.9, 5.7), (-1.0, 2.2), (-2.5, .9), (-2.4, 0)], ((2.5, -2.3), .95, .72), inlet=(1.75, .5, .22), noz=(-2.2, 1.0), bumps=((1.3, 1.35, .34),))

@model('wz-7', 16.2, **AIR)
def wz7():
    G = 'dlight'; h = 7.16
    body([(h, .05, .05, .1), (h - .4, .62, .55, .15), (h - 1.6, .92, 1.0, .25), (h - 3.0, .92, .98, .22), (1.0, .72, .75, 0), (-4.4, .62, .62, 0), (-h + .2, .4, .45, .05)], G, 28); nozzle(-h + .4, 0, .05, .42, .6)
    wings((2.8, .9, .6, -.1, .3), (-1.7, -2.7, 12.4, .55, .1), G); wings((-5.0, -6.3, .2, 2.3, .16), (-.9, -1.9, 8.0, .42, .09), G); fin((-4.0, -6.7, 0, .3, .24), (-5.0, -6.6, 0, 2.4, .12), G)
    body([(-1.2, .05, .1, 1.1), (-1.5, .5, .42, 1.05), (-3.4, .48, .42, .85), (-5.0, .2, .2, .5)], G); cyl((-1.22, 0, 1.08), (-1.5, 0, 1.08), .4, 'black'); [leg(.3, s * 1.2, -.4, -1.6, .3, G) for s in S2]; leg(4.6, .001, -.6, -1.6, .26, G); box(4.4, 0, -.78, 1.0, .6, .12, 'glass')

@model('wz-8', 11.6, **AIR)
def wz8():
    G = 'ddark'
    rings(G, [[(5.75, 0, 0), (2.4, .7, -.1), (-1.0, 1.4, -.12), (-4.9, 3.3, -.05), (-5.6, 3.25, -.05), (-5.3, 0, -.18), (-5.6, -3.25, -.05), (-4.9, -3.3, -.05), (-1.0, -1.4, -.12), (2.4, -.7, -.1)], [(5.6, 0, .04), (2.4, .62, .12), (-1.0, 1.25, .16), (-4.9, 3.2, .05), (-5.55, 3.15, .05), (-5.3, 0, .2), (-5.55, -3.15, .05), (-4.9, -3.2, .05), (-1.0, -1.25, .16), (2.4, -.62, .12)]])
    body([(5.7, .03, .03, 0), (4.4, .3, .24, .05), (2.0, .62, .48, .1), (-2, .82, .62, .12), (-5.2, .8, .5, .12)], G, 28); [cyl((-5.1, s * .38, .12), (-5.7, s * .38, .12), .22, 'gun', .3, n=20) for s in S2]; [cyl((-5.71, s * .38, .12), (-5.7, s * .38, .12), .24, 'black', n=18) for s in S2]
    for s in S2: fin((-3.4, -5.5, s * 3.15, .02, .14), (-5.0, -5.8, s * 3.25, 1.35, .05), G); leg(-2.4, s * 1.3, -.2, -1.2, .24, G)
    leg(3.0, .001, -.2, -1.2, .2, G); [box(1.6 - i * 1.3, 0, .62 + (.04 * i), .5, .5, .04, 'gun') for i in range(3)]

@model('tu-141', 14.4, **AIR)
def tu141():
    G = 'dlight'; h = 7.16
    body([(h, .02, .02), (h - .8, .13, .13), (h - 2.0, .34, .34), (h - 3.2, .46, .46)], 'cream', 26); body([(h - 3.2, .46, .46), (2.0, .52, .52), (-3.4, .52, .52), (-5.2, .4, .4), (-h + 1.0, .3, .3)], G, 26); [cyl((x, 0, 0), (x + .08, 0, 0), .53, 'gun', n=26) for x in (1.6, -1.2)]
    wings((-1.0, -5.0, .4, -.12, .2), (-4.4, -5.4, 1.94, -.12, .06), G); wings((4.6, 3.8, .3, .05, .1), (4.0, 3.6, 1.05, .05, .05), G); fin((-2.9, -5.9, 0, .4, .3), (-5.2, -6.6, 0, 2.2, .1), G)
    body([(-2.2, .05, .05, .98), (-2.4, .36, .36, .95), (-4.8, .38, .38, .9), (-6.6, .3, .3, .85)], G); cyl((-2.22, 0, .97), (-2.5, 0, .97), .3, 'black'); nozzle(-6.6, 0, .85, .28, .5); wings((-5.4, -6.3, .1, 1.3, .08), (-5.8, -6.4, 1.0, 1.3, .05), G); cyl((-h + 1.0, 0, 0), (-h, 0, 0), .28, 'orange', .1); [box(3.0, s * .5, .1, 1.0, .06, .3, 'red') for s in S2]

# ---------- loitering munitions ----------
SM = dict(az=-50, el=30)
def pusher(x, r, R, z=0, nb=2): cyl((x + r * .9, 0, z), (x, 0, z), r, 'gun'); prop(x - r * .35, 0, z, R, nb, 'black')
@model('chien-hsiang', 2.0, **AIR)
def chienhsiang():
    G = 'dgrey'; body([(.75, .012, .012), (.68, .06, .06), (.5, .1, .1), (-.3, .1, .1), (-.52, .06, .06)], G); body([(.75, .012, .012), (.68, .061, .061), (.56, .092, .092)], 'black'); wings((.3, -.5, .06, 0, .06), (-.28, -.52, 1.0, 0, .025), G)
    for s in S2: fin((-.26, -.52, s * .96, -.12, .02), (-.34, -.53, s * .96, .14, .015), G); box(-.44, s * .5, .03, .06, .5, .01, 'gun')
    pusher(-.56, .055, .2)
@model('lancet', 1.65, **SM)
def lancet():
    G = 'dgrey'; body([(.82, .02, .02), (.79, .05, .05), (.7, .068, .068)], 'glass'); cyl((.7, 0, 0), (-.62, 0, 0), .07, G, n=22); cyl((.42, 0, 0), (.1, 0, 0), .073, 'jetd', n=22); cyl((-.62, 0, 0), (-.74, 0, 0), .07, 'gun', .04)
    for x, h in ((.28, .42), (-.4, .52)):
        for k in range(4):
            with at(x, 0, 0, roll=45 + k * 90): fin((.07, -.07, 0, .05, .014), (.05, -.05, 0, h, .01), G)
    prop(-.77, 0, 0, .17, 2, 'black')
@model('kub-bla', 1.25, **AIR)
def kub():
    G = 'dgrey'; rings(G, [[(.36, 0, z), (.2, .13 * k, z), (-.18, .6 * k, z * .4), (-.36, .6 * k, z * .4), (-.3, .1, z), (-.3, -.1, z), (-.36, -.6 * k, z * .4), (-.18, -.6 * k, z * .4), (.2, -.13 * k, z)] for z, k in ((-.028, .97), (0, 1), (.028, .97))]); body([(.47, .012, .012), (.42, .05, .045), (.2, .1, .085), (-.2, .1, .085), (-.38, .05, .05)], G); sph(.43, 0, -.02, .03, 'glass')
    for s in S2: fin((-.16, -.38, s * .59, -.02, .016), (-.28, -.4, s * .61, .16, .012), G)
    pusher(-.41, .035, .15)
@model('gerbera', 2.4, **AIR)
def gerbera():
    G = 'foam'; prism([(1.0, 0), (.85, .1), (-.75, .12), (-.8, -.1), (.85, -.1)], -.11, .11, G); wings((.55, -.72, .08, 0, .1), (-.42, -.78, 1.25, 0, .05), G); box(1.0, 0, 0, .06, .12, .1, 'gun'); sph(.78, 0, -.12, .05, 'glass')
    for s in S2: fin((-.4, -.8, s * 1.24, -.18, .03), (-.48, -.8, s * 1.24, .24, .025), G); box(-.72, s * .7, .01, .1, .7, .05, 'dlight'); box(.1, s * .5, .035, .5, .02, .01, 'black')
    pusher(-.84, .06, .24)
@model('harop', 2.6, **AIR)
def harop():
    G = 'dlight'; body([(1.25, .03, .03), (1.15, .1, .1), (.9, .13, .13), (.2, .16, .17), (-.6, .17, .18), (-1.0, .1, .1)], G); wings((.25, -.8, .12, 0, .1), (-.35, -.85, .62, 0, .06), G); wings((-.36, -.72, .62, 0, .05), (-.44, -.72, 1.5, 0, .03), G); wings((1.0, .82, .08, .02, .03), (.94, .82, .36, .02, .02), G); sph(1.0, 0, -.13, .09, 'gun'); sph(1.04, 0, -.16, .06, 'glass')
    for s in S2: fin((-.42, -.86, s * .62, -.14, .03), (-.55, -.88, s * .62, .3, .02), G)
    pusher(-1.05, .08, .3)
@model('harpy', 2.75, **AIR)
def harpy():
    G = 'cream'; body([(1.35, .02, .02), (1.2, .1, .1), (.9, .15, .15)], 'black'); body([(.9, .15, .15), (.3, .17, .17), (-.8, .17, .17), (-1.1, .1, .1)], G); wings((.7, -1.0, .12, 0, .1), (-.45, -1.05, 1.05, 0, .05), G)
    for s in S2: fin((-.35, -1.08, s * 1.04, -.24, .03), (-.5, -1.08, s * 1.04, .28, .025), G); fin((.35, -.1, s * .55, .04, .02), (.28, -.1, s * .55, .24, .015), G); box(-.95, s * .55, .02, .14, .7, .03, 'dgrey')
    pusher(-1.15, .09, .33)
@model('hero-120', 1.4, **SM)
def hero120():
    G = 'dsand'; body([(.7, .02, .02), (.67, .045, .045), (.6, .06, .06)], 'glass'); cyl((.6, 0, 0), (-.5, 0, 0), .062, G, n=22); cyl((-.5, 0, 0), (-.62, 0, 0), .06, 'gun', .035); cyl((.45, 0, 0), (.42, 0, 0), .064, 'yellow', n=22)
    for k in range(4):
        with at(.05, 0, 0, roll=45 + k * 90): fin((.05, -.05, 0, .05, .012), (.03, -.04, 0, .5, .008), G)
        with at(-.42, 0, 0, roll=45 + k * 90): fin((.05, -.06, 0, .05, .012), (.0, -.06, 0, .26, .008), G)
    prop(-.65, 0, 0, .15, 2, 'black')
@model('ababil', 3.0, **AIR)
def ababil():
    G = 'dsand'; body([(1.44, .03, .03), (1.3, .1, .1), (.9, .15, .15), (-.8, .15, .15), (-1.2, .09, .09)], G); wings((-.1, -1.0, .12, -.02, .08), (-.75, -1.05, 1.62, -.02, .04), G); wings((1.0, .72, .1, .04, .04), (.9, .7, .55, .04, .025), G); fin((-.6, -1.2, 0, .1, .05), (-1.0, -1.32, 0, .62, .03), G); sph(.7, 0, -.15, .08, 'glass'); [cyl((x, 0, 0), (x + .04, 0, 0), .156, 'red', n=22) for x in (.55,)]
    pusher(-1.28, .08, .3)
@model('switchblade', 1.15, **SM)
def switchblade():
    G = 'dgrey'
    with at(.1, .02, .24, pitch=10):
        prism([(.25, -.03), (.25, .03), (.2, .04), (-.2, .04), (-.24, .025), (-.24, -.03)], -.036, .036, G); sph(.255, 0, 0, .032, 'glass'); wings((.12, .05, .02, .045, .014), (.11, .05, .34, .05, .01), G); wings((-.13, -.2, .02, -.035, .014), (-.14, -.2, .3, -.035, .01), G); [fin((-.16, -.22, s * .035, .03, .01), (-.18, -.23, s * .06, .12, .008), G) for s in S2]; prop(-.27, 0, 0, .1, 2, 'black')
    with at(-.12, 0, -.2, pitch=26): cyl((-.32, 0, 0), (.32, 0, 0), .06, 'army', n=24); cyl((.3, 0, 0), (.325, 0, 0), .066, 'gun', n=24); cyl((.322, 0, 0), (.33, 0, 0), .05, 'black', n=20); cyl((-.32, 0, 0), (-.28, 0, 0), .066, 'gun', n=24); box(0, 0, .07, .2, .03, .03, 'gun')
    [tube([(.02, 0, -.14), (.16, s * .16, -.4)], .012, 'gun') for s in S2]
@model('sea-baby', 6.1, az=-46, el=22)
def seababy():
    G = 'ddark'; R = []
    for x, w, z0, z1 in ((-2.95, .92, -.3, .42), (-1.0, 1.0, -.38, .44), (1.2, .86, -.36, .5), (2.4, .45, -.2, .58), (3.02, .04, .3, .64)): R.append([(x, -w, z1), (x, -w * .92, 0), (x, -w * .35, z0), (x, w * .35, z0), (x, w * .92, 0), (x, w, z1)])
    rings(G, R); rings('jetd', [[(-2.7, -.7, .43), (1.6, -.6, .5), (1.6, .6, .5), (-2.7, .7, .43)], [(-2.5, -.45, .64), (1.0, -.4, .68), (1.0, .4, .68), (-2.5, .45, .64)]])
    box(-.3, 0, .78, .5, .3, .26, 'gun'); sph(-.05, 0, 1.0, .13, 'gun'); sph(.03, 0, 1.0, .08, 'glass'); [box(-1.5 - i * .5, 0, .69, .36, .5, .08, 'cream') for i in range(2)]; [cyl((-2.4, s * .4, .6), (-2.6, s * .4, 1.5), .02, 'gun', n=6) for s in S2]; cyl((-2.95, 0, -.05), (-3.15, 0, -.08), .2, 'gun', n=16); [cyl((2.55, s * .16, .56), (2.75, s * .13, .56), .05, 'red', n=10) for s in S2]
@model('warmate', 1.35, **AIR)
def warmate():
    G = 'dlight'; body([(.55, .02, .02), (.52, .05, .05), (.4, .06, .06)], 'glass'); body([(.42, .06, .06), (.1, .062, .065), (-.2, .05, .05), (-.48, .025, .025)], G); wings((.12, -.05, .02, .07, .02), (.09, -.04, .8, .1, .012), G); [wing((-.36, -.48, s * .01, .01, .012), (-.42, -.5, s * .2, .2, .01), G) for s in S2]; pusher(-.52, .025, .14); cyl((.36, 0, 0), (.34, 0, 0), .064, 'yellow', n=20)

# ---------- radars ----------
def baz(G='green', L=11.8):
    truck_wheels([4.7, 3.2, -1.7, -3.2], 1.25, .7, .55, G); box(0, 0, 1.25, L, 1.3, .45, 'army')
    rings(G, [[(3.6, -1.45, 1.35), (6.2, -1.45, 1.35), (6.2, 1.45, 1.35), (3.6, 1.45, 1.35)], [(3.6, -1.45, 2.1), (6.3, -1.42, 2.05), (6.3, 1.42, 2.05), (3.6, 1.45, 2.1)], [(3.7, -1.3, 2.95), (5.75, -1.28, 2.95), (5.75, 1.28, 2.95), (3.7, 1.3, 2.95)]])
    box(6.05, 0, 2.5, .1, 2.3, .6, 'glass'); box(6.3, 0, 1.55, .06, 2, .5, 'army'); [box(5.1, s * 1.38, 2.5, .8, .04, .5, 'glass') for s in S2]; box(-.8, 0, 1.55, 8.4, 2.6, .16, G)
def grid(w, h, nx, ny, m, d=.05, s=.7): [box(0, (i - (nx - 1) / 2) * w / nx, (j - (ny - 1) / 2) * h / ny, d, w / nx * s, h / ny * s, m) for i in range(nx) for j in range(ny)]
@model('nebo-m', 13, az=-42, el=14)
def nebo():
    baz(); box(2.0, 0, 2.2, 2.2, 2.6, 1.2, 'green'); cyl((-2.2, 0, 1.6), (-2.2, 0, 4.0), .5, 'army'); [box(x, s * 1.9, .5, .5, .5, 1.0, 'steel') for x in (.9, -5.2) for s in S2]
    with at(-2.2, 0, 7.4, pitch=8, yaw=12):
        box(-.25, 0, 0, .3, 12.4, 6.2, 'army')
        for j in range(6):
            z = -2.6 + j * 1.04; cyl((.25, -6.3, z), (.25, 6.3, z), .06, 'green', n=6)
            for i in range(14): y = -6.0 + i * .92; cyl((0, y, z), (.75, y, z), .05, 'steel', n=6); cyl((.62, y, z - .36), (.62, y, z + .36), .05, 'cream', n=6)
        box(-.9, 0, -1.4, 1.0, 1.8, 2.0, 'green')
@model('p-14', 34, az=-40, el=14)
def p14():
    G = 'green'; box(0, 0, 1.2, 7.5, 6.5, 2.4, 'conc'); cyl((0, 0, 2.4), (0, 0, 5.0), 1.6, G); box(-1.6, 0, 5.6, 4.0, 4.4, 2.0, G)
    with at(0, 0, 11.4, yaw=8):
        n = 14; H = 5.4; Y = [(-16 + 32 * i / n) for i in range(n + 1)]; c = lambda y, z: (y * y + z * z) / 46 - 1.0; cut = lambda y: H * (1 - (abs(y) / 17.5) ** 3)
        for j in range(9): t = -1 + j / 4; tube([(c(y, t * cut(y)), y, t * cut(y)) for y in Y], .09, 'army', 6)
        for y in Y: tube([(c(y, t * cut(y)), y, t * cut(y)) for t in (-1, -.5, 0, .5, 1)], .07, 'army', 6)
        for s in S2: tube([(-2.4, s * 2.0, -4.6), (c(s * 9, 0), s * 9, 0)], .14, G, 6); tube([(-2.4, s * 2.0, -4.6), (c(s * 6, 3.6), s * 6, 3.6)], .12, G, 6); tube([(-1.0, 0, -5.0), (7.4, s * .3, -.6)], .14, G, 6)
        box(7.5, 0, -.2, .6, 1.8, 1.2, 'gun')
    [tube([(x, y, 2.4), (x * .2, y * .2, 6)], .15, 'army') for x in (-3, 3) for y in (-3, 3)]
@model('kasta-2e', 9.5, az=-46, el=14)
def kasta():
    ural(); box(-1.4, 0, 1.8, 4.2, 2.4, 1.2, 'green'); cyl((-1.4, 0, 2.4), (-1.4, 0, 4.6), .32, 'army'); [tube([(x, s * 1.1, 1.0), (x * 1.1 - .1, s * 2.1, .06)], .07, 'steel') for x in (.4, -3.2) for s in S2]
    for z0 in (5.0, 7.0):
        with at(-1.4, 0, z0, yaw=-10):
            c = lambda y, z: (y * y) / 9 + z * z / 5
            for j in range(7): z = -.85 + j * .283; tube([(c(y, z), y, z) for y in (-2.9, -2.2, -1.4, -.5, .5, 1.4, 2.2, 2.9)], .05, 'army', 6)
            for y in (-2.9, -2.0, -1.0, 0, 1.0, 2.0, 2.9): tube([(c(y, z), y, z) for z in (-.85, -.3, .3, .85)], .05, 'army', 6)
            tube([(0, 0, -.8), (2.0, 0, -.5)], .06, 'green', 6); box(2.1, 0, -.35, .25, .5, .4, 'gun')
    box(-1.5, 0, 6.0, .3, .5, 3.0, 'green')
@model('giraffe', 13, az=-48, el=12)
def giraffe():
    G = 'nato'; truck_wheels([3.3, -1.2, -2.6], 1.15, .62, .5, G); box(0, 0, 1.0, 9.0, 1.1, .35, 'army'); prism([(2.5, 1.0), (2.5, 2.9), (4.2, 2.9), (4.5, 2.0), (4.5, 1.0)], -1.2, 1.2, G); box(4.4, 0, 2.45, .2, 2.1, .7, 'glass'); [box(3.6, s * 1.21, 2.4, .8, .04, .55, 'glass') for s in S2]; box(-1.2, 0, 2.2, 6.0, 2.5, 2.1, G); [box(-3.4 + i * 4.6, s * 1.7, .5, .3, .5, 1.0, 'steel') for i in range(2) for s in S2]; [box(-1.2 + i, 1.26, 2.4, .6, .04, .5, 'army') for i in (-1, 1)]
    tube([(-3.6, 0, 3.2), (-.6, 0, 7.6)], .32, G, 10); tube([(-.6, 0, 7.6), (-2.6, 0, 11.6)], .26, G, 10); cyl((-.6, -.5, 7.6), (-.6, .5, 7.6), .42, 'army'); cyl((-2.6, 0, 11.5), (-2.6, 0, 12.0), .35, 'gun')
    with at(-2.6, 0, 12.6, yaw=-14, pitch=6): box(0, 0, 0, .5, 3.4, 1.1, 'cream'); [box(.27, 0, -.4 + i * .2, .04, 3.2, .1, 'faced') for i in range(5)]; box(-.4, 0, 0, .4, 1.2, .8, G)
@model('ground-master', 10.5, az=-42, el=16)
def gm400():
    G = 'nato'; truck_wheels([3.6, 2.2, -1.6, -3.0], 1.2, .62, .5, G); box(0, 0, 1.0, 10, 1.1, .35, 'army'); prism([(3.3, 1.0), (3.3, 2.9), (4.8, 2.9), (5.0, 2.0), (5.0, 1.0)], -1.2, 1.2, G); box(4.9, 0, 2.45, .2, 2.1, .7, 'glass'); [box(4.2, s * 1.21, 2.4, .7, .04, .55, 'glass') for s in S2]; box(-.9, 0, 1.4, 7.6, 2.5, .3, G); box(2.0, 0, 2.3, 1.6, 2.4, 1.6, G); cyl((-1.8, 0, 1.5), (-1.8, 0, 2.6), .9, 'army'); [box(x, s * 1.8, .5, .4, .5, 1.0, 'steel') for x in (.9, -4.2) for s in S2]
    with at(-1.8, 0, 5.0, yaw=-8, pitch=14): box(-.2, 0, 0, .7, 4.6, 4.4, G); box(.18, 0, 0, .06, 4.3, 4.1, 'face'); [box(.22, 0, -1.9 + i * .345, .04, 4.2, .06, 'gun') for i in range(12)]; box(-.8, 0, -.6, .7, 2.6, 2.2, 'army'); cyl((.0, 0, 2.2), (.0, 0, 2.6), .08, 'gun')
@model('el-m-2080', 13, az=-38, el=16)
def greenpine():
    G = 'sand'; box(-.8, 0, .95, 11.5, 2.4, .35, 'sandd'); [tyre(x, s * 1.05, .55, .55, .4, G) for x in (-5.2, -4.0, 3.6, 4.8) for s in S2]; box(-4.4, 0, 1.9, 2.6, 2.4, 1.6, G); box(4.2, 0, 1.8, 2.2, 2.4, 1.4, G); [box(x, s * 2.1, .5, .5, 1.2, .3, 'steel') for x in (-2.4, 2.2) for s in S2]; [cyl((x, s * 2.6, 0), (x, s * 2.6, .5), .3, 'gun') for x in (-2.4, 2.2) for s in S2]
    with at(.3, -.2, 3.4, yaw=-90 + 50, pitch=22): box(-.4, 0, 0, .9, 9.2, 3.1, G); box(.08, 0, 0, .06, 8.9, 2.85, 'face'); grid_at = [box(.13, -4.2 + i * .7, -1.1 + j * .55, .05, .5, .36, 'faced') for i in range(13) for j in range(5)]; [box(-1.0, s * 2.8, -.2, .6, 1.6, 1.8, 'sandd') for s in S2]
def face_house(faces):
    blk(-2.4, 1.6, 7.0, 0, 6.0, 'navy', f=.9, s=.5)
    with at(1.2, 0, 3.1, pitch=8.6): faces()
    box(-.5, 0, 6.15, 3.4, 5.6, .3, 'navyd'); [cyl((-1.3, s * 2.1, 6.2), (-1.3, s * 2.1, 7.6), .1, 'navyd') for s in S2]
@model('type-346', 8, az=-34, el=14)
def t346():
    def f(): o = lambda k, x: [(x, 2.3 * k * a, 2.3 * k * b) for a, b in ((-1, -.55), (-.55, -1), (.55, -1), (1, -.55), (1, .55), (.55, 1), (-.55, 1), (-1, .55))]; rings('navyd', [o(1.08, -.1), o(1.08, .16)]); rings('dlight', [o(1, .16), o(.96, .4), o(.8, .62), o(.45, .76), o(.05, .8)]); [box(.3, s * 2.42, 0, .1, .1, 1.8, 'gun') for s in S2]
    face_house(f)
@model('fcs-3', 8, az=-34, el=14)
def fcs3():
    def f():
        with at(0, .85, 0): box(0, 0, 0, .3, 3.3, 3.3, 'navyd'); box(.17, 0, 0, .08, 3.0, 3.0, 'face'); [box(.22, 0, -1.3 + i * .29, .03, 2.9, .04, 'gun') for i in range(10)]
        with at(0, -2.1, -.4): box(0, 0, 0, .3, 1.5, 1.5, 'navyd'); box(.17, 0, 0, .08, 1.26, 1.26, 'faced'); [box(.22, -.5 + i * .25, 0, .03, .04, 1.2, 'cream') for i in range(5)]
    face_house(f)
@model('apar', 10.5, az=-28, el=16)
def apar():
    rings('navy', [[(x * k, y * k, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, k in ((0, 2.7), (4.6, 2.2), (4.61, 2.45), (7.0, 1.8), (9.0, 1.2), (9.6, 1.1))])
    for q in (0, 90, 180, 270):
        with at(0, 0, 6.4, yaw=q):
            with at(2.05, 0, 0, pitch=15): o = lambda k, x: [(x, 1.35 * k * a, 1.35 * k * b) for a, b in ((-1, -.45), (-.45, -1), (.45, -1), (1, -.45), (1, .45), (.45, 1), (-.45, 1), (-1, .45))]; rings('navyd', [o(1.12, -.15), o(1.12, .1)]); rings('ddark', [o(1, .1), o(1, .18)]); [box(.2, -.96 + i * .32, 0, .03, .05, 1.9, 'gaas') for i in range(7)]
    cyl((0, 0, 9.6), (0, 0, 10.4), .4, 'navyd'); [box(s * 1.4, 0, 9.75, .1, 2.6, .5, 'navyd') for s in S2]; cyl((0, 0, 10.4), (0, 0, 11.6), .12, 'gun'); [box(2.65, y, 2.2, .08, .7, 1.2, 'gun') for y in (-1.4, 1.4)]
@model('empar', 6, az=-44, el=14)
def empar():
    cyl((0, 0, 0), (0, 0, 1.2), 1.3, 'navy', 1.1, n=30); cyl((0, 0, 1.2), (0, 0, 1.7), 1.45, 'navyd', n=30); box(-.5, 0, 2.6, 1.2, 1.9, 1.8, 'navy')
    with at(.35, 0, 3.6, pitch=28): cyl((-.35, 0, 0), (.1, 0, 0), 1.35, 'navyd', 1.5, n=32); cyl((.1, 0, 0), (.18, 0, 0), 1.42, 'face', n=32); [box(.2, 0, -1.1 + i * .275, .03, 2 * math.sqrt(max(.05, 1.38 ** 2 - (-1.1 + i * .275) ** 2)), .05, 'gun') for i in range(9)]
    box(-.9, 0, 4.3, .7, 2.2, 1.0, 'navy'); box(-1.3, 0, 4.5, .08, 1.6, .5, 'black'); box(.1, 0, 5.25, .3, 2.6, .24, 'cream')
@model('sampson', 7, az=-30, el=10)
def sampson():
    rings('navy', [[(x * k, y * k, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, k in ((0, 1.5), (2.4, 1.05))]); cyl((0, 0, 2.4), (0, 0, 2.9), 1.2, 'navyd', n=30); sph(0, 0, 4.7, 2.1, 'navy', n=34)
    for q in (0, 180):
        with at(0, 0, 4.7, yaw=q, pitch=18): cyl((1.2, 0, 0), (1.98, 0, 0), 1.35, 'navyd', n=8); cyl((1.98, 0, 0), (2.04, 0, 0), 1.24, 'face', n=8); [box(2.06, 0, -.9 + i * .225, .03, 2.0 - abs(i - 4) * .12, .04, 'gun') for i in range(9)]
    cyl((0, 0, 6.8), (0, 0, 7.3), .25, 'navyd')
@model('smart-l', 8.8, az=-40, el=16)
def smartl():
    cyl((0, 0, 0), (0, 0, 1.4), 1.2, 'navy', n=28); cyl((0, 0, 1.4), (0, 0, 2.0), 1.0, 'navyd', n=28); box(-.6, 0, 3.0, 1.6, 2.4, 2.0, 'navyd')
    with at(.5, 0, 4.1, pitch=12):
        rings('black', [[(x, y, z) for y, z in ((-4.2, -1.5), (4.2, -1.5), (4.2, 1.9), (3.7, 2.1), (-3.7, 2.1), (-4.2, 1.9))] for x in (-.35, .1)]); [box(.13, 0, -1.36 + i * .145, .05, 8.1, .06, 'faced') for i in range(24)]; [box(-.7, s * 2.4, .2, .8, .3, 2.6, 'navyd') for s in S2]; box(-.8, 0, .9, .7, 5.4, .4, 'navyd')
@model('el-m-2084', 7.5, az=-40, el=16)
def mmr():
    G = 'sand'; box(-.6, 0, .95, 6.6, 2.4, .3, 'sandd'); [tyre(x, s * 1.05, .5, .5, .35, G) for x in (-1.9, -.8) for s in S2]; tube([(2.6, 0, .9), (3.9, 0, .55)], .12, 'sandd'); box(-2.6, 0, 1.8, 1.8, 2.3, 1.4, G); [cyl((x, s * 1.5, 0), (x, s * 1.5, 1.0), .1, 'steel') for x in (2.2, -3.4) for s in S2]; [box(-3.52, 0, 1.4 + i * .25, .04, 1.8, .1, 'gun') for i in range(4)]; cyl((.9, 0, 1.1), (.9, 0, 1.9), .75, 'sandd')
    with at(.9, 0, 3.7, yaw=-6, pitch=16): box(-.3, 0, 0, .7, 3.3, 3.3, G); box(.08, 0, 0, .06, 3.0, 3.0, 'face'); [box(.13, -1.2 + i * .4, -1.2 + j * .4, .04, .3, .3, 'faced') for i in range(7) for j in range(7)]; [box(-.8, s * .9, -.3, .5, .8, 1.8, 'sandd') for s in S2]
NOSE = dict(az=-40, el=14)
def nose_bay(l, r, m='dgrey', boxes=3):
    cyl((-l, 0, 0), (-l * .45, 0, 0), r * 1.0, m, n=34); cyl((-l * .45, 0, 0), (-l * .4, 0, 0), r * 1.06, 'gun', n=34); [box(-l * .33 + i * l * .09, 0, 0, l * .07, r * 1.1, r * 1.0, 'army' if i % 2 else 'gun') for i in range(boxes)]; cyl((-l * .4, 0, 0), (0, 0, 0), r * .16, 'steel')
def cone(x, l, r, m): body([(x, r, r), (x + l * .3, r * .88, r * .88), (x + l * .62, r * .56, r * .56), (x + l * .88, r * .2, r * .2), (x + l, .01, .01)], m, 32)
@model('zaslon', 4.2, **NOSE)
def zaslon():
    nose_bay(1.6, .75, 'dgrey'); cyl((-.12, 0, 0), (.02, 0, 0), .6, 'gun', n=36); cyl((.02, 0, 0), (.08, 0, 0), .55, 'gaas', n=36)
    for i in range(13):
        z = -.48 + i * .08; w = math.sqrt(max(.002, .53 ** 2 - z * z)); k = max(1, round(w * 2 / .08)); [box(.1, (j - (k - 1) / 2) * .08, z, .03, .045, .045, 'cream' if (i % 4 != 1 or j % 4) else 'copper') for j in range(k)]
    cone(1.0, 1.4, .68, 'cream')
@model('irbis-e', 4.0, **NOSE)
def irbis():
    nose_bay(1.6, .6, 'dblue')
    with at(.1, 0, 0, yaw=-26, pitch=8):
        cyl((-.2, 0, 0), (-.05, 0, 0), .2, 'steel'); cyl((-.05, 0, 0), (.05, 0, 0), .47, 'gun', n=36); cyl((.05, 0, 0), (.08, 0, 0), .45, 'faced', n=36)
        for i in range(12): z = -.4 + i * .073; w = math.sqrt(max(.002, .43 ** 2 - z * z)); box(.09, 0, z, .02, w * 2, .03, 'dlight')
        tube([(.08, .0, .0), (.42, 0, 0)], .025, 'copper'); cyl((.4, 0, 0), (.46, 0, 0), .06, 'gun')
    cone(1.05, 1.3, .55, 'white')
@model('rbe2', 3.4, **NOSE)
def rbe2():
    nose_bay(1.4, .5, 'jetd'); o = lambda k, x: [(x, .42 * k * a, .36 * k * b) for a, b in ((-1, -.5), (-.55, -1), (.55, -1), (1, -.5), (1, .5), (.55, 1), (-.55, 1), (-1, .5))]
    with at(0, 0, 0, pitch=10): rings('gun', [o(1.12, -.16), o(1.12, .0)]); rings('gaas', [o(1, .0), o(1, .04)]); [box(.05, (i - 4.5) * .078, (j - 4) * .072, .02, .05, .045, 'dlight') for i in range(10) for j in range(9) if abs(i - 4.5) / 5.4 + abs(j - 4) / 5.2 < 1.32]
    cone(.8, 1.1, .46, 'jet')
@model('captor', 3.6, **NOSE)
def captor():
    nose_bay(1.5, .52, 'dgrey'); cyl((-.3, 0, 0), (-.1, 0, 0), .18, 'steel'); [box(-.12, s * .3, 0, .12, .06, .5, 'steel') for s in S2]
    with at(.08, 0, 0, yaw=-20, pitch=12):
        cyl((-.05, 0, 0), (.02, 0, 0), .37, 'metal', n=36)
        for i in range(9): z = -.3 + i * .075; w = math.sqrt(max(.002, .35 ** 2 - z * z)); [box(.03, (j - (max(1, int(w * 2 / .09)) - 1) / 2) * .09, z, .02, .06, .014, 'black') for j in range(max(1, int(w * 2 / .09)))]
        [tube([(-.04, s * .2, .12), (-.04, s * .2, .5)], .012, 'copper') for s in S2]
    cone(.95, 1.15, .48, 'cream')
@model('krasukha', 13, az=-50, el=15)
def krasukha():
    baz(); box(1.4, 0, 2.6, 3.0, 2.6, 2.0, 'green'); box(-1.0, 0, 2.2, 1.6, 2.5, 1.2, 'army'); [box(-5.4, s * 1.5, .7, .4, .4, 1.2, 'steel') for s in S2]; box(-3.6, 0, 2.2, 3.2, 2.4, 1.0, 'green'); cyl((-3.6, 0, 2.7), (-3.6, 0, 3.5), .8, 'army'); box(-3.6, 0, 3.9, 1.2, 4.2, .5, 'green')
    for y, z, r in ((-1.55, 4.9, 1.15), (1.55, 4.9, 1.15), (0, 6.4, .8)):
        with at(-3.4, y, z, yaw=-16, pitch=16): dish(r, 'dlight', .4); box(r * .75, 0, 0, .18, .22, .22, 'gun'); tube([(-r * .3, 0, -r * .5), (r * .7, 0, -.05)], .05, 'gun')
    box(-3.7, 0, 5.4, .5, .6, 2.6, 'green')

# ---------- bombs ----------
def bomb(l, d, m='army', nose='ogive', bands=(), tail=True, nm=None, x0=-1.0, x1=1.0):
    """Low-drag body between x0*l/2 and x1*l/2."""
    r = d / 2; a, b = x0 * l / 2, x1 * l / 2; k = b - a; body([(b, r * .12, r * .12), (b - k * .03, r * .3, r * .3), (b - k * .14, r * .68, r * .68), (b - k * .28, r * .95, r * .95), (b - k * .42, r, r), (a + k * .3, r * .94, r * .94), (a + k * .08, r * .7, r * .7), (a, r * .56, r * .56)], nm or m, 30)
    for u, c in bands: cyl((b - k * u, 0, 0), (b - k * u - l * .012, 0, 0), r * 1.03, c, n=30)
def lug(d, *xs): [tube([(x - d * .16, 0, d * .5), (x, 0, d * .68), (x + d * .16, 0, d * .5)], d * .045, 'gun') for x in xs]
@model('kab-500', 3.05, **MS)
def kab500(): cyl((-1.0, 0, 0), (1.15, 0, 0), .175, 'dgrey', n=30); body([(1.15, .175, .175), (1.32, .165, .165), (1.36, .13, .13)], 'dgrey', 30); sph(1.36, 0, 0, .13, 'glass'); cyl((-1.0, 0, 0), (-1.5, 0, 0), .175, 'gun', .13, n=28); cross(-.7, -1.48, -1.2, -1.5, .16, .28, .03, 'dgrey'); cross(1.02, .82, .92, .82, .16, .12, .025, 'dgrey'); [cyl((x, 0, 0), (x + .03, 0, 0), .18, c, n=30) for x, c in ((.55, 'gun'), (-.3, 'gun'), (.72, 'red'))]; lug(.35, -.12, .13)
@model('kab-1500', 4.6, **MS)
def kab1500(): cyl((-1.3, 0, 0), (1.35, 0, 0), .29, 'dgrey', n=32); body([(1.35, .29, .29), (1.6, .24, .24), (1.72, .13, .13)], 'dgrey', 30); cyl((1.7, 0, 0), (2.0, 0, 0), .09, 'gun'); cyl((2.0, 0, 0), (2.2, 0, 0), .13, 'jetd'); sph(2.2, 0, 0, .1, 'glass'); cyl((2.08, 0, 0), (2.18, 0, 0), .22, 'jetd', .22, n=22); cyl((-1.3, 0, 0), (-2.25, 0, 0), .28, 'gun', .22, n=30); cross(-1.0, -1.9, -1.55, -2.0, .26, .42, .045, 'dgrey'); cross(1.5, 1.1, 1.3, 1.1, .26, .2, .04, 'dgrey'); [cyl((x, 0, 0), (x + .05, 0, 0), .3, c, n=32) for x, c in ((.6, 'gun'), (-.6, 'gun'), (.85, 'yellow'))]; lug(.58, -.2, .25)
@model('aasm', 3.1, **MS)
def aasm(): bomb(3.1, .273, 'army', x0=-.42, x1=.74, bands=((.2, 'yellow'),)); body([(1.55, .02, .02), (1.5, .07, .07), (1.35, .1, .1)], 'glass'); cyl((1.36, 0, 0), (1.02, 0, 0), .1, 'dlight', .115, n=24); cross(1.26, 1.06, 1.14, 1.06, .1, .2, .022, 'dlight'); cyl((-.6, 0, 0), (-1.45, 0, 0), .135, 'dlight', n=26); cyl((-1.45, 0, 0), (-1.55, 0, 0), .1, 'gun', .12); cyl((-1.551, 0, 0), (-1.55, 0, 0), .09, 'black'); cross(-.72, -1.4, -1.05, -1.42, .12, .3, .026, 'dlight'); box(-1.0, 0, -.17, .8, .12, .08, 'dlight'); lug(.273, -.1, .2)
@model('spice', 3.6, **MS)
def spice(): bomb(3.6, .457, 'army', x0=-.4, x1=.62, bands=((.2, 'yellow'),)); cyl((1.02, 0, 0), (1.52, 0, 0), .2, 'dlight', .16, n=26); sph(1.52, 0, 0, .15, 'glass'); cyl((1.44, 0, 0), (1.52, 0, 0), .165, 'gun', n=26); cross(1.42, 1.1, 1.2, 1.1, .17, .22, .028, 'dlight'); cyl((-.62, 0, 0), (-1.75, 0, 0), .2, 'dlight', .17, n=26); cross(-.7, -1.1, -.95, -1.15, .18, .3, .03, 'dlight'); cross(-1.35, -1.75, -1.55, -1.76, .16, .32, .03, 'dlight'); lug(.457, -.15, .2)
def paveway(l, d, m, kitm, fold=.32, seeker='ring', bands=('yellow',)):
    bomb(l, d, m, x0=-.45, x1=.5, bands=tuple((.24 + i * .05, c) for i, c in enumerate(bands))); r = d / 2; h = l / 2; cyl((h * .44, 0, 0), (h * .74, 0, 0), r * .56, kitm, r * .5, n=24); cross(h * .72, h * .5, h * .6, h * .5, r * .5, d * .75, d * .07, kitm); cyl((h * .74, 0, 0), (h * .9, 0, 0), r * .26, 'jetd')
    if seeker == 'ring': cyl((h * .86, 0, 0), (h * .95, 0, 0), r * .52, 'gun', n=24); cyl((h * .95, 0, 0), (h, 0, 0), r * .24, 'glass', r * .16, n=16)
    else: cyl((h * .74, 0, 0), (h * .96, 0, 0), r * .42, 'jetd', r * .36, n=22); sph(h * .96, 0, 0, r * .34, 'glass')
    cyl((-h * .42, 0, 0), (-h * .98, 0, 0), r * .62, kitm, r * .56, n=24); cross(-h * .5, -h * .98, -h * .74, -h, r * .5, d * fold * 3, d * .07, kitm); lug(d, -l * .05, l * .06)
model('sudarshan', 2.8, **MS)(lambda: paveway(2.8, .35, 'dgrey', 'dgrey', .45, 'ring', ('red', 'yellow')))
model('paveway-iv', 3.1, **MS)(lambda: paveway(3.1, .273, 'army', 'dgrey', .42, 'dome', ('yellow', 'brick')))
@model('jdam', 3.89, **MS)
def jdam():
    bomb(3.89, .457, 'dgrey', x0=-.52, x1=1.0, bands=((.14, 'yellow'),)); r = .2285
    for k in range(4):
        with at(.35, 0, 0, roll=45 + k * 90): prism([(.75, r * .8), (.55, r * 1.35), (-.75, r * 1.35), (-.95, r * .8)], -.016, .016, 'dgrey')
    cyl((-1.0, 0, 0), (-1.85, 0, 0), .2, 'dlight', .15, n=8); cross(-1.35, -1.85, -1.6, -1.9, .16, .3, .035, 'dlight'); [box(-1.1, 0, s * .17, .2, .12, .05, 'gun') for s in S2]; box(-1.05, 0, .2, .16, .08, .05, 'black'); lug(.457, -.2, .3)
@model('fab-500', 2.47, **MS)
def fab500(): bomb(2.47, .4, 'army', x0=-.86, x1=1.0, bands=((.17, 'gun'), (.45, 'gun'))); cross(-.55, -1.2, -.85, -1.235, .1, .2, .022, 'army'); rings('army', [[(x, .29 * math.cos(k * math.tau / 26) * q, .29 * math.sin(k * math.tau / 26) * q) for k in range(26)] for x, q in ((-.95, 1), (-1.235, 1), (-1.235, .95), (-.95, .95))], cap=False); cyl((1.2, 0, 0), (1.27, 0, 0), .035, 'brass'); lug(.4, -.12, .13)
@model('umpk', 3.0, az=-46, el=26, roll=0)
def umpk():
    bomb(2.47, .4, 'army', x0=-.86, x1=.9); body([(1.5, .02, .02), (1.42, .08, .08), (1.15, .15, .15), (.9, .18, .18)], 'dlight'); cross(-.55, -1.2, -.85, -1.235, .1, .2, .022, 'army')
    box(-.1, 0, .27, 1.9, .22, .14, 'steel'); [box(x, 0, 0, .06, .44, .44, 'gun') for x in (.35, -.5)]; box(.2, 0, .37, .5, .2, .08, 'steel'); wings((.3, .02, .08, .38, .05), (-.05, -.27, 1.25, .42, .03), 'steel'); box(-.95, 0, .26, .7, .1, .1, 'steel'); wings((-1.1, -1.32, .04, .28, .035), (-1.18, -1.34, .42, .3, .025), 'steel'); cyl((-.4, 0, .36), (-.2, 0, .36), .07, 'white', n=14); [fin((-1.1, -1.34, s * .42, .22, .02), (-1.18, -1.36, s * .42, .44, .015), 'steel') for s in S2]
@model('ls-6', 3.2, az=-46, el=26)
def ls6():
    bomb(3.2, .377, 'dgrey', x0=-.7, x1=1.0, bands=((.16, 'yellow'), (.5, 'gun'))); cyl((-.98, 0, 0), (-1.55, 0, 0), .17, 'dlight', .13, n=24); cross(-1.15, -1.54, -1.35, -1.56, .14, .28, .03, 'dlight'); box(-.05, 0, .23, 1.6, .24, .12, 'dlight'); wings((.35, .08, .08, .3, .045), (-.25, -.42, 1.3, .3, .025), 'dlight'); cyl((-1.551, 0, 0), (-1.55, 0, 0), .1, 'black'); [box(.95, s * .13, 0, .1, .04, .1, 'red') for s in S2]
@model('saaw', 1.9, az=-46, el=24)
def saaw():
    prism([(.92, .0), (.86, .05), (.55, .1), (-.75, .1), (-.92, .06), (-.92, -.06), (-.75, -.1), (.55, -.1), (.86, -.06)], -.1, .1, 'white'); sph(.9, 0, 0, .05, 'glass'); wings((.2, .03, .06, .12, .025), (-.02, -.14, .62, .12, .015), 'white'); cross(-.7, -.9, -.8, -.92, .09, .18, .018, 'white'); box(.45, 0, 0, .04, .206, .206, 'yellow'); box(-.3, 0, 0, .03, .206, .206, 'gun'); lug(.2, -.1, .2)
@model('sdb', 1.85, az=-46, el=26)
def sdb():
    body([(.9, .01, .01, 0, 2), (.84, .03, .03, 0, 2), (.6, .07, .07, 0, 2.6), (.42, .085, .085, 0, 4), (-.75, .085, .085, 0, 4), (-.9, .07, .07, 0, 4)], 'dgrey', 28); box(.05, 0, .1, .9, .13, .05, 'dlight')
    for s in S2: wing((.42, .35, s * .05, .125, .014), (-.02, -.1, s * .78, .125, .01), 'dlight'); wing((-.42, -.49, s * .05, .125, .014), (.0, -.08, s * .78, .125, .01), 'dlight')
    cross(-.68, -.86, -.78, -.88, .08, .15, .014, 'dgrey'); box(.36, 0, 0, .03, .176, .176, 'yellow'); lug(.19, .1)
@model('durandal', 2.7, **MS)
def durandal(): r = .1115; body([(1.35, .01, .01), (1.28, .035, .035), (1.05, .08, .08), (.8, r, r)], 'dgrey', 26); cyl((.8, 0, 0), (.0, 0, 0), r, 'dgrey', n=28); cyl((.0, 0, 0), (-.95, 0, 0), r, 'dlight', n=28); cyl((-.95, 0, 0), (-1.35, 0, 0), r * .98, 'army', r * .9, n=28); cross(-.62, -1.1, -.9, -1.12, r * .9, .16, .02, 'dlight'); [cyl((x, 0, 0), (x + .025, 0, 0), r * 1.03, c, n=28) for x, c in ((.62, 'yellow'), (-.02, 'gun'), (-.95, 'gun'), (-.3, 'brick'))]; lug(.223, -.18, .17)
@model('cbu-87', 2.33, **MS)
def cbu87():
    r = .198; body([(1.165, .05, .05), (1.14, .11, .11), (1.02, .165, .165), (.88, r, r)], 'army', 28); cyl((.88, 0, 0), (-.55, 0, 0), r, 'army', n=30); body([(-.55, r, r), (-.78, .15, .15), (-.9, .13, .13)], 'army', 28); cyl((-.9, 0, 0), (-1.1, 0, 0), .13, 'gun', n=20); [cyl((x, 0, 0), (x + .03, 0, 0), r * 1.03, c, n=30) for x, c in ((.72, 'yellow'), (.3, 'gun'), (-.35, 'gun'))]; cyl((1.16, 0, 0), (1.2, 0, 0), .05, 'brass')
    for k in range(4):
        with at(-.55, 0, 0, roll=45 + k * 90): prism([(0, .1), (-.35, .34), (-.6, .34), (-.6, .1)], -.012, .012, 'army')
    [box(0, 0, 0, 0, 0, 0, 'army') for _ in ()]; lug(.396, -.2, .16)
