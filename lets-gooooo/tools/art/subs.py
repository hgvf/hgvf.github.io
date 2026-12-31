"""Submarines built from one table: hull, sail, planes and tail come from ships.boat(); the extras below add what tells the classes apart."""
from ships import *
from ships import boat, SUB

def hatches(L, z, u0, u1, n, y, r, m='subd', rows=2):
    X = lambda u: (u - .5) * L
    for i in range(n):
        for k in (S2 if rows == 2 else (0,)): x = X(u0 + (u1 - u0) * (i + .5) / n); cyl((x, k * y, z - .4), (x, k * y, z + .12), r, 'gun', n=16); cyl((x, k * y, z + .1), (x, k * y, z + .22), r * .82, m, n=16)
def turtle(L, R, u0, u1, h, w, m):
    """Raised missile deck behind the sail."""
    X = lambda u: (u - .5) * L; e = .035
    body([(X(u0 - e), .3, .3, R * .72), (X(u0), w, h * .7, R * .72), (X(u0 + e), w, R * .28 + h, R * .72), (X(u1 - .01), w, R * .28 + h, R * .72), (X(u1 + .015), w * .8, R * .2 + h * .6, R * .72), (X(u1 + .04), .3, .3, R * .72)], m, 24)
def screws(L, R, n, y=.42):
    X = lambda u: (u - .5) * L
    for i in range(n):
        k = (i - (n - 1) / 2) * 2 / max(1, n - 1); a = k * R * y; cyl((X(.17), a * 1.1, -R * .15), (X(.035), a, -R * .15), R * .07, 'gun', n=10); cyl((X(.03), a, -R * .15), (X(.042), a, -R * .15), R * .1, 'brass', n=10)
        for q in range(5):
            with at(X(.034), a, -R * .15, roll=q * 72): box(0, 0, R * .22, .3, R * .16, R * .4, 'brass')
def jet(L, R):
    """Shrouded pump-jet instead of an open screw."""
    X = lambda u: (u - .5) * L; cyl((X(.045), 0, 0), (X(-.004), 0, 0), R * .52, 'gun', R * .44, n=24); cyl((X(-.004), 0, 0), (X(-.006), 0, 0), R * .36, 'black', n=20); cyl((X(-.02), 0, 0), (X(.0), 0, 0), R * .03, 'gun', R * .16, n=14)
def hull(L, R, m='sub', sail=(.6, .7, 5, 2), deck=None, n=1, jetty=False, pod=False, dome=False, win=False, hump=0, wide=None, **k):
    """deck=(u0, u1, tubes per row, height, rows); n = shafts; pod = towed-array pod on the fin; dome = sonar dome on the bow casing."""
    X = lambda u: (u - .5) * L
    if wide: twin_hull(L, *wide, m, sail)
    else: boat(L, R, m=m, sail=sail, prop=n == 1 and not jetty, hump=hump, **k)
    if n > 1: screws(L, wide[0] * .8 if wide else R, n)
    if jetty: jet(L, R)
    if deck:
        a, b, c, h, *r = deck; r = r[0] if r else 2; h and turtle(L, R, a - .012, b + .012, h, R * (.62 if r == 2 else .4), m); hatches(L, R + h - .06 if h else R * .985, a, b, c, R * .27, min(R * .2, (b - a) * L / c * .42), 'gun' if m == 'subd' else 'subd', r)
    if pod: z = R * 1.3; body([(X(.03) - R * .5, .1, .1, z), (X(.035), R * .16, R * .16, z), (X(.07), R * .19, R * .19, z), (X(.09), R * .1, R * .1, z), (X(.1), .05, .05, z)], m, 16)
    if dome: sph(X(.93), 0, R * .82, R * .32, 'gun', R * .42)
    if win: a, b, h, w = sail; box(X(b) - 1.6, 0, R + h - .8, 1.0, w * .72, .6, 'glass')
def twin_hull(L, W, H, m, sail):
    """Very wide boats: an oval outer hull."""
    X = lambda u: (u - .5) * L
    body([(X(.01), W * .12, H * .1), (X(.06), W * .42, H * .34), (X(.14), W * .72, H * .66), (X(.24), W * .93, H * .9), (X(.36), W, H), (X(.86), W, H), (X(.93), W * .88, H * .88), (X(.975), W * .6, H * .6), (X(.995), W * .22, H * .22), (X(1), .1, .1)], m, 36)
    a, b, h, w = sail; R = lambda z, k=1, i=0: [(X(a) + i + (X(b) - X(a) - 2 * i) * t, y * w * k, z) for t, y in ((0, 0), (.12, .4), (.35, .5), (.75, .48), (.94, .3), (1, 0), (.94, -.3), (.75, -.48), (.35, -.5), (.12, -.4))]
    rings(m, [R(H * .7, 1.25), R(H + h * .45, 1.1, .3), R(H + h, .8, 1.2)]); [cyl((X(a + (b - a) * t), 0, H + h - .2), (X(a + (b - a) * t), 0, H + h + e), .32, 'gun', n=8) for t, e in ((.4, 3), (.5, 4.4), (.62, 2.2))]
    for k in S2: fin((X(.11), X(.05), k * W * .42, H * .1, .4), (X(.085), X(.05), k * W * .42, H * 1.15, .22), m) if L < 180 and W > 10 else None
    if W <= 10: fin((X(.115), X(.05), 0, H * .2, .4), (X(.09), X(.05), 0, H * 1.5, .22), m)
    wings((X(.1), X(.045), W * .3, 0, .4), (X(.075), X(.045), W * 1.02, 0, .2), m); wings((X(.9), X(.88), W * .7, H * .35, .3), (X(.895), X(.88), W * 1.08, H * .35, .16), m)
def sub(ids, L, R, **k): model(ids, L, **SUB)(lambda: hull(L, R, **k))

RU = dict(m='subd', planes='hull')
# ---------- ballistic- and cruise-missile boats ----------
sub('ohio-ssbn', 170.7, 6.4, sail=(.755, .81, 6.4, 2.2), stern=.24, bow=.1, deck=(.34, .735, 12, 1.0))
sub('columbia-class', 171, 6.5, sail=(.755, .815, 6.2, 2.3), tail='x', stern=.24, bow=.1, jetty=True, deck=(.44, .73, 8, .9))
sub('george-washington-class', 116.3, 5.0, sail=(.68, .765, 5.6, 2.1), stern=.34, bow=.14, deck=(.36, .665, 8, 1.7))
sub('lafayette-ssbn', 129.5, 5.0, sail=(.725, .795, 5.4, 2.0), stern=.32, bow=.12, deck=(.40, .705, 8, 1.1))
sub('franklin-class', 129.5, 5.05, sail=(.72, .79, 5.6, 2.1), stern=.32, bow=.12, deck=(.395, .70, 8, 1.2))
sub('resolution-class', 129.5, 5.05, sail=(.665, .74, 5.4, 2.0), planes='hull', stern=.32, bow=.12, deck=(.34, .64, 8, 1.3))
sub('vanguard-class', 149.9, 6.4, sail=(.715, .785, 5.6, 2.3), planes='hull', stern=.28, bow=.13, jetty=True, deck=(.40, .695, 8, 1.3))
sub('dreadnought-ssbn', 153.6, 6.4, sail=(.70, .785, 5.2, 2.6), planes='hull', tail='x', stern=.27, bow=.12, jetty=True, deck=(.42, .675, 6, 1.2))
sub('redoutable-class', 128, 5.3, sail=(.715, .785, 5.6, 2.1), stern=.33, bow=.12, deck=(.40, .69, 8, 1.4))
sub('triomphant-class', 138, 6.2, sail=(.745, .815, 6.0, 2.2), stern=.28, bow=.12, jetty=True, deck=(.42, .72, 8, 1.6))
sub('yankee-class', 132, 5.8, m='subd', sail=(.705, .785, 5.0, 2.2), stern=.28, bow=.12, n=2, deck=(.38, .685, 8, 1.1))
sub('delta-class', 139, 5.9, m='subd', sail=(.745, .815, 4.8, 2.2), stern=.27, bow=.11, n=2, deck=(.42, .72, 8, 3.0))
sub('typhoon-class', 175, 8, m='subd', sail=(.40, .53, 9, 6.4), wide=(11.5, 8.0), n=2); _ty = MODELS['typhoon-class']['fn']
MODELS['typhoon-class']['fn'] = lambda: (_ty(), hatches(175, 7.95, .56, .87, 10, 2.5, 1.45, 'gun'))
sub('borei-class', 170, 6.7, sail=(.715, .80, 5.4, 2.8), stern=.26, bow=.1, jetty=True, deck=(.40, .69, 8, 1.5), **RU)
sub('type-092', 120, 5.0, m='subd', sail=(.71, .78, 5.2, 2.0), stern=.3, bow=.13, deck=(.44, .69, 6, 2.2))
sub('type-094', 137, 5.9, m='subd', sail=(.745, .81, 5.2, 2.1), stern=.28, bow=.12, deck=(.44, .72, 6, 2.6))
sub('type-096', 150, 6.7, m='subd', sail=(.75, .81, 4.8, 2.2), stern=.27, bow=.11, jetty=True, tail='x', deck=(.44, .73, 8, 1.3))
sub('arihant-class', 111, 5.5, sail=(.68, .77, 4.8, 2.4), stern=.3, bow=.13, deck=(.45, .655, 4, 1.9, 1), **RU)
sub('oscar-class', 155, 7, m='subd', sail=(.50, .68, 5.0, 4.4), wide=(9.1, 7.0), n=2)
sub('belgorod', 184, 7, m='subd', sail=(.565, .715, 5.0, 4.4), wide=(8.2, 7.0), n=2)
def flank(name, L, W, H):
    f = MODELS[name]['fn']; X = lambda u: (u - .5) * L
    def g():
        f()
        for i in range(6):
            for k in S2:
                with at(X(.50 + i * .052) + 2, k * W * .80, H * .63, roll=-k * 40): box(0, 0, 0, L * .04, 2.6, .2, 'gun')
    MODELS[name]['fn'] = g
flank('oscar-class', 155, 9.1, 7.0)
sub('charlie-class', 95, 5.0, sail=(.52, .64, 4.0, 2.4), stern=.36, bow=.13, deck=(.75, .91, 4, .5), **RU)
def tall(name, L, R, sail, n, tubes, shafts=2, **k):
    """Missiles stand inside a long sail."""
    a, b, h, w = sail; X = lambda u: (u - .5) * L
    def g():
        hull(L, R, sail=sail, n=shafts, hump=1, **RU, **k); [cyl((X(a + (b - a) * u), y * w, R + h - .3), (X(a + (b - a) * u), y * w, R + h + .22), r, 'gun', n=16) for u, y, r in tubes]
        box(X(b) - 1.4, 0, R + h - .7, .9, w * .6, .6, 'glass')
    model(name, L, **SUB)(g)
tall('golf-class', 98.4, 4.0, (.40, .62, 5.6, 2.8), 3, ((.14, 0, 1.0), (.30, 0, 1.0), (.46, 0, 1.0)), 3, stern=.3, bow=.14)
tall('hotel-class', 114, 4.6, (.46, .65, 5.0, 2.8), 3, ((.14, 0, 1.0), (.30, 0, 1.0), (.46, 0, 1.0)), 2, stern=.3, bow=.13)
tall('sinpo-class', 70, 3.35, (.47, .65, 4.8, 2.6), 1, ((.40, 0, .95),), 1, stern=.3, bow=.15)
tall('hero-kim-kun-ok', 86, 3.5, (.34, .66, 4.8, 3.4), 10, tuple((u, y, .62) for u in (.42, .52) for y in (-.2, .2)) + tuple((u, y, .42) for u in (.14, .22, .30) for y in (-.18, .18)), 2, stern=.3, bow=.15)
def cans(name, L, R, sail, pairs, lift, **k):
    """Launch canisters lying in the casing; `lift` is the pair shown raised."""
    X = lambda u: (u - .5) * L
    def g():
        hull(L, R, sail=sail, n=2, hump=1, **RU, **k)
        for i, u in enumerate(pairs):
            for q in S2:
                with at(X(u), q * R * .44, R * 1.02, pitch=17 if i == lift else 0): cyl((-5.2, 0, .5 if i == lift else 0), (5.2, 0, .5 if i == lift else 0), .95, 'gun', n=18); cyl((5.2, 0, .5 if i == lift else 0), (5.35, 0, .5 if i == lift else 0), .8, 'black', n=18)
    model(name, L, **SUB)(g)
cans('echo-class', 115.4, 4.6, (.545, .65, 4.8, 2.6), (.74, .46, .36, .26), 0, stern=.3, bow=.13)
cans('juliett-class', 85.9, 4.6, (.46, .62, 4.4, 2.8), (.74, .33), 0, stern=.3, bow=.15)

# ---------- nuclear attack boats ----------
sub('nautilus', 97.5, 4.2, sail=(.55, .66, 4.6, 2.4), planes='hull', n=2, hump=1, stern=.3, bow=.15)
sub('skipjack-class', 76.5, 4.8, sail=(.63, .745, 6.4, 2.0), stern=.5, bow=.24)
sub('skate-class', 81.4, 3.8, sail=(.54, .655, 4.8, 2.2), n=2, hump=1, stern=.3, bow=.15)
sub('triton', 136, 5.65, sail=(.44, .585, 6.0, 2.8), planes='hull', n=2, hump=1, stern=.28, bow=.14)
sub('narwhal', 95.7, 5.05, sail=(.655, .74, 6.2, 2.0), stern=.4, bow=.16)
sub('permit-class', 84.7, 4.8, sail=(.67, .74, 4.2, 1.7), stern=.44, bow=.18)
sub('sturgeon-class', 89, 4.8, sail=(.655, .745, 6.4, 1.9), stern=.42, bow=.17)
sub('seawolf-class', 107.6, 6.1, sail=(.665, .755, 5.0, 2.4), planes='hull', stern=.34, bow=.16, jetty=True)
sub('virginia-class', 115, 5.2, sail=(.665, .74, 5.0, 2.2), planes='hull', stern=.3, bow=.12, jetty=True, deck=(.87, .91, 2, 0, 1))
sub('hms-dreadnought', 81, 4.8, sail=(.60, .715, 5.4, 2.1), planes='hull', stern=.44, bow=.2)
sub('swiftsure-class', 82.9, 4.9, sail=(.575, .675, 4.6, 2.1), planes='hull', stern=.32, bow=.15)
sub('trafalgar-class', 85.4, 4.9, sail=(.575, .675, 4.8, 2.1), planes='hull', stern=.32, bow=.15, jetty=True)
sub('astute-class', 97, 5.7, sail=(.60, .705, 5.2, 2.4), planes='hull', stern=.33, bow=.16, jetty=True, hump=1)
sub('rubis-class', 73.6, 3.8, sail=(.63, .735, 5.0, 1.8), stern=.36, bow=.15)
sub('suffren-class', 99.5, 4.4, sail=(.655, .745, 5.0, 1.9), planes='hull', tail='x', stern=.27, bow=.12, jetty=True)
sub('november-class', 107.4, 4.0, sail=(.51, .62, 4.2, 2.6), n=2, hump=1, win=True, stern=.3, bow=.13, **RU)
sub('victor-class', 107.1, 5.2, sail=(.61, .715, 4.0, 2.6), pod=True, stern=.36, bow=.14, **RU)
sub('alfa-class', 81.4, 4.6, sail=(.44, .66, 3.4, 3.4), stern=.42, bow=.2, **RU)
sub('sierra-class', 110, 6.1, sail=(.47, .65, 3.8, 3.8), pod=True, stern=.36, bow=.16, **RU)
sub('akula-class', 110.3, 6.2, sail=(.44, .66, 3.6, 3.6), pod=True, stern=.34, bow=.15, **RU)
sub('yasen-class', 130, 6.2, sail=(.60, .73, 4.2, 3.0), stern=.3, bow=.13, deck=(.465, .585, 4, .3), **RU)
sub('type-091', 106, 5.2, m='subd', sail=(.66, .735, 5.0, 2.0), stern=.34, bow=.15)
sub('type-093', 108.5, 5.5, m='subd', sail=(.645, .73, 4.8, 2.2), stern=.33, bow=.14)
sub('type-095', 122, 6.1, m='subd', sail=(.66, .74, 4.6, 2.3), stern=.32, bow=.13, jetty=True, tail='x')

# ---------- diesel-electric and air-independent boats ----------
sub('type-xxi', 76.7, 3.0, m='navyd', sail=(.52, .68, 3.4, 2.2), planes='hull', n=2, hump=1, stern=.3, bow=.15); _xxi = MODELS['type-xxi']['fn']
# ---------- WWII diesel-electric boats ----------
sub('type-vii', 67.1, 3.0, m='navyd', sail=(.45, .60, 3.6, 2.0), planes='hull', n=2, hump=1, stern=.32, bow=.17, deck=(.18, .86, 10, 2.6))
sub('type-ix', 76.8, 3.3, m='navyd', sail=(.45, .585, 3.8, 2.1), planes='hull', n=2, hump=1, stern=.3, bow=.16, deck=(.16, .88, 12, 3.0))
sub('gato-class', 95.0, 4.0, m='navyd', sail=(.43, .565, 4.2, 2.6), planes='hull', n=2, hump=1, stern=.3, bow=.15, deck=(.15, .9, 12, 3.4))
MODELS['type-xxi']['fn'] = lambda: (_xxi(), [(cyl((u, 0, 6.2), (u, 0, 7.0), .8, 'gun', n=14), [cyl((u + s * .3, k * .22, 6.7), (u + s * 2.1, k * .22, 6.9), .07, 'gun', n=6) for k in S2]) for u, s in ((12.4, 1), (3.4, -1))])
sub('whiskey-class', 76, 3.1, sail=(.50, .62, 3.8, 2.0), n=2, hump=1, win=True, stern=.3, bow=.14, **RU)
sub('romeo-class', 76.6, 3.3, sail=(.495, .63, 4.2, 2.1), n=2, hump=1, dome=True, win=True, stern=.3, bow=.14, **RU)
sub('zulu-class', 90, 3.75, sail=(.49, .625, 4.4, 2.1), n=2, hump=1, win=True, stern=.3, bow=.13, **RU)
sub('quebec-class', 56, 2.55, sail=(.50, .65, 3.6, 1.8), n=2, hump=1, stern=.3, bow=.15, **RU)
sub('type-035', 76, 3.6, sail=(.50, .63, 4.4, 2.1), n=2, hump=1, dome=True, stern=.3, bow=.15, **RU)
sub('tango-class', 91, 4.4, sail=(.50, .65, 4.2, 2.4), n=3, hump=1, dome=True, win=True, stern=.32, bow=.16, **RU)
sub('barbel-class', 66.8, 4.4, sail=(.56, .69, 5.2, 1.9), stern=.48, bow=.24)
sub('tang-class', 81.7, 4.1, sail=(.52, .645, 5.0, 2.0), planes='hull', n=2, hump=1, stern=.3, bow=.14)
sub('oberon-class', 90, 3.9, sail=(.52, .635, 4.6, 2.0), planes='hull', n=2, hump=1, dome=True, stern=.3, bow=.13)
sub('porpoise-class', 88.4, 4.0, sail=(.515, .625, 4.8, 1.9), planes='hull', n=2, hump=1, stern=.3, bow=.13)
sub('victoria-class', 70.3, 3.8, sail=(.57, .70, 4.8, 2.1), planes='hull', hump=1, stern=.38, bow=.18)
sub('yushio-class', 76, 4.9, sail=(.585, .715, 5.4, 1.9), stern=.46, bow=.22)
sub('uzushio-class', 72, 4.95, sail=(.575, .70, 5.2, 1.9), stern=.46, bow=.23)
sub('asashio-class', 88, 4.1, sail=(.52, .635, 4.8, 2.1), planes='hull', n=2, hump=1, stern=.3, bow=.14)
sub('harushio-class', 77.4, 5.0, sail=(.59, .72, 5.6, 2.0), stern=.44, bow=.21)
sub('oyashio-class', 81.7, 4.45, sail=(.635, .755, 5.4, 2.2), hump=1, stern=.32, bow=.15)
sub('taigei-class', 84, 4.55, sail=(.625, .75, 5.2, 2.2), tail='x', hump=1, stern=.3, bow=.15)
sub('type-039', 74.9, 4.2, m='subd', sail=(.53, .68, 4.8, 2.0), stern=.4, bow=.18)
sub('type-039a', 77.6, 4.2, m='subd', sail=(.55, .68, 4.8, 2.2), hump=1, stern=.36, bow=.18)
sub('hangor-class', 76, 4.2, m='subd', sail=(.535, .665, 4.6, 2.0), hump=1, stern=.36, bow=.16)
sub('agosta-class', 67, 3.3, sail=(.53, .665, 4.4, 1.9), planes='hull', hump=1, stern=.36, bow=.16)
sub('narval-class', 78.4, 3.9, sail=(.52, .635, 4.6, 1.9), planes='hull', n=2, hump=1, stern=.3, bow=.14)
sub('scorpene-class', 61.7, 3.1, sail=(.52, .65, 4.4, 1.9), planes='hull', hump=1, stern=.34, bow=.17)
sub('type-206', 48.5, 2.3, m='subd', sail=(.49, .665, 3.8, 1.7), planes='hull', hump=1, dome=True, stern=.32, bow=.17)
sub('type-205', 44.3, 2.3, m='subd', sail=(.49, .665, 3.6, 1.7), planes='hull', hump=1, stern=.32, bow=.17)
sub('kobben-class', 47.2, 2.35, m='subd', sail=(.49, .66, 3.8, 1.7), planes='hull', hump=1, dome=True, stern=.32, bow=.17)
sub('type-214', 65, 3.15, m='subd', sail=(.52, .665, 4.4, 1.9), planes='hull', hump=1, stern=.38, bow=.18)
sub('type-218sg', 70, 3.15, m='subd', sail=(.53, .665, 4.4, 1.9), planes='hull', tail='x', hump=1, stern=.36, bow=.17)
sub('type-212cd', 73, 4.2, m='subd', sail=(.52, .68, 4.6, 2.6), tail='x', hump=1, stern=.38, bow=.19)
sub('dolphin-class', 57.3, 3.4, m='subd', sail=(.52, .68, 4.6, 2.0), planes='hull', hump=1, stern=.38, bow=.18)
sub('ula-class', 59, 2.7, m='subd', sail=(.49, .635, 4.0, 1.8), planes='hull', tail='x', hump=1, stern=.34, bow=.16)
sub('gotland-class', 60.4, 3.1, m='subd', sail=(.53, .675, 4.4, 1.8), tail='x', stern=.36, bow=.17)
sub('vastergotland-class', 48.5, 3.05, m='subd', sail=(.51, .68, 4.2, 1.8), tail='x', stern=.38, bow=.19)
sub('nacken-class', 49.5, 2.85, m='subd', sail=(.52, .68, 4.2, 1.7), tail='x', stern=.38, bow=.19)
sub('sjoormen-class', 51, 3.05, m='subd', sail=(.54, .69, 4.4, 1.7), tail='x', stern=.44, bow=.22)
sub('blekinge-class', 66.1, 3.35, m='subd', sail=(.52, .68, 4.2, 2.4), tail='x', stern=.35, bow=.16)
sub('walrus-class', 67.7, 4.2, sail=(.565, .695, 5.0, 1.9), tail='x', stern=.42, bow=.2)
sub('zwaardvis-class', 66.9, 4.2, sail=(.555, .685, 5.2, 1.9), stern=.45, bow=.22)
sub('hai-lung-class', 66.9, 4.2, sail=(.555, .685, 5.2, 1.9), stern=.44, bow=.21)
sub('collins-class', 77.4, 3.9, sail=(.565, .69, 5.0, 2.0), tail='x', hump=1, stern=.34, bow=.16)
sub('sauro-class', 63.9, 3.4, sail=(.54, .67, 4.6, 1.8), stern=.38, bow=.18)
sub('s-80-class', 81, 3.65, sail=(.565, .685, 4.8, 2.0), planes='hull', stern=.32, bow=.14)
sub('dosan-class', 83.5, 4.4, sail=(.585, .71, 5.0, 2.2), planes='hull', hump=1, stern=.32, bow=.15, deck=(.44, .56, 3, .5))
sub('lada-class', 72, 3.7, m='subd', sail=(.55, .70, 4.4, 2.2), hump=1, stern=.38, bow=.18)
sub('fateh-class', 48, 2.4, sail=(.50, .655, 3.4, 1.7), hump=1, stern=.32, bow=.16, **RU)
sub('ghadir-class', 29, 1.4, sail=(.49, .655, 2.2, 1.2), hump=1, stern=.26, bow=.14, **RU)
