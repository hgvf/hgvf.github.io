"""Tanks, fighting vehicles, guns and rocket launchers from around the world, built from a few parametric parts. Metres; x = 0 is the middle of the hull, the nose points to +X."""
from land_air import *

# ---------- shared parts ----------
def hull(L, W, h, G, n=6, wr=.37, tw=.5, gl=.24, nz=.55, rear=.08, bel=.45, skirt=None, SK=None, era=None, first=None, last=None, zf=.72, fender=True, grille=True, lamp=True, gaps=None, drum=0):
    """Tracked hull: L long, W wide, deck at h. gl = glacis length as a share of L; skirt = None, 'thin' or 'thick'."""
    X = L / 2; yi = W / 2 - tw - .08; tz = max(.95, zf + .3)
    prism([(-X + .3, bel), (-X, bel + .4), (-X + rear * L * .5, h), (X - gl * L, h), (X - .12, nz + .22), (X, nz), (X - .5, bel), (-X + .5, bel)], -yi, yi, G)
    a, b = first or X - 1.25, last or -X + 1.15; road = [a - (a - b) * i / (n - 1) for i in range(n)] if not gaps else gaps
    zz = lambda x: h if x < X - gl * L else h + (nz + .22 - h) * (x - X + gl * L) / (gl * L - .12)
    for s in S2:
        if fender:
            q = min(X - .15, X - gl * L + (h - tz) / max(.05, h - nz - .22) * (gl * L - .12)) if h > tz else X - .2
            prism([(-X, tz), (-X + rear * L * .5, h), (X - gl * L, h), (q, tz + .06), (X - .1, tz - .06), (X - .1, tz - .12)], s * yi, s * (W / 2 - (.06 if skirt else 0)), G)
        belt(X - .62, -X + .55, zf, zf - .04, .3 if zf > .6 else .26, s * (W / 2 - tw / 2 - .05), tw, road, wr, G)
        if skirt: prism([(-X + .2, .72), (-X + .1, tz + .2), (X - gl * L * .6, tz + .2), (X - .35, tz), (X - .3, .75)], s * (W / 2 - .06), s * W / 2, SK or G); [box(-X + .9 + i * (L - 1.6) / 6, s * (W / 2 + .01), .95, .04, .02, .42, 'gun') for i in range(7)]
        if skirt == 'thick': [box(X - .95 - i * .78, s * (W / 2 + .03), 1.0, .74, .1, .56, era or G) for i in range(4)]
        if lamp: cyl((X - .5, s * yi * .82, zz(X - .5) + .1), (X - .38, s * yi * .82, zz(X - .5) + .08), .1, 'cream', n=12)
    if drum:
        for s in S2: cyl((-X - .12, s * .15, h - .1), (-X - .12, s * 1.0, h - .1), .27, G)
    if grille: [box(-X + rear * L * .5 + .35 + i * .17, 0, h + .01, .07, yi * 1.5, .03, 'black') for i in range(7)]
    if era:
        for i in range(3):
            for j in range(-3, 4): x = X - gl * L + .35 + i * .42; box(x, j * yi / 3.6, zz(x) + .05, .37, yi / 4, .09, era)
def cup(x, y, z, m, r=.34, h=.24, gun=True, l=1.3):
    cyl((x, y, z - .05), (x, y, z + h), r, m); gun and mg(x + .15, y, z + h + .16, l=l)
def eye(x, y, z, m, a=.42, b=.42, c=.36): box(x, y, z, a, b, c, m); box(x + a / 2 + .01, y, z + .01, .02, b * .72, c * .62, 'glass')
def poly(w, k=1): return [(x, -y * k) for x, y in w] + [(x, y * k) for x, y in reversed(w)]
def slab(w, z0, z1, m, k=.88, dx=0):
    """Welded turret: half outline w = [(x, half width) …] from rear to front, narrower by k at the top."""
    rings(m, [[(x, y, z0) for x, y in poly(w)], [(x * .96 + dx, y, z1) for x, y in poly(w, k)]])
def basket(x, w, z, m='sandd', l=.5, h=.45): box(x - l / 2, 0, z, l, w, h, m)
def brake(x, z, r, up=0, m='gun', double=True):
    cyl((x - .75, 0, z), (x, 0, z), r * 1.75, m, r * 1.6)
    for i in range(2 if double else 1): box(x - .22 - i * .28, 0, z, .1, r * 4.4, r * 2.2, 'black')
def gun2(x, z, tip, r, m, pitch=0, jacket=.45, mb=1, mant=.3):
    """Howitzer barrel from trunnion x, z to a tip, raised by pitch degrees, with recoil jacket and muzzle brake."""
    d = tip - x
    with at(x, 0, z, pitch=pitch):
        cyl((-.4, 0, 0), (.25, 0, 0), mant, m, mant * .8); cyl((0, 0, 0), (d * jacket, 0, 0), r * 1.7, m); cyl((d * jacket * .9, 0, 0), (d, 0, 0), r, m, r * .92); mb and brake(d, 0, r); cyl((.1, 0, r * 2.4), (d * jacket * .7, 0, r * 2.4), r * .8, m)
        cyl((d - .01, 0, 0), (d + .02, 0, 0), r * .6, 'black')

# ---------- turrets: z is the ring height, returns nothing ----------
def t_dome(G, z, r=1.3, h=.75, x=0, era=None, wedge=0, snork=1, luna=1):
    """Low round turret of the T-64/72/80/90 line."""
    cast_turret(x, r, z, h, G); S = era or G
    if wedge:
        for s in S2:
            rings(S, [[(x + .15, s * r * 1.12, z + a), (x + r * 1.55, s * .32, z + a), (x + r * .95, s * .3, z + a), (x + .1, s * r * .75, z + a)] for a in (.06, h * .82)]); [box(x - .35 - i * .42, s * r * 1.02, z + h * .5, .38, .22, h * .55, S) for i in range(2)]
    elif era:
        for s in S2:
            for i in range(6):
                with at(x, 0, 0, yaw=s * (17 + i * 15)): box(r * .98, 0, z + h * .38, .16, .3, h * .42, S)
    for s in S2:
        for i in range(4):
            with at(x, 0, 0, yaw=s * ((62 if wedge else 98) + i * 9)): cyl((r * (1.05 if not era else 1.12), 0, z + h * .5), (r * 1.22, 0, z + h * .72), .045, 'steel', n=10)
    cup(x - .1, -.5, z + h * .88, G, .36); cup(x - .1, .52, z + h * .88, G, .32, gun=False); eye(x + .55, .42, z + h * .96, G)
    if luna: box(x + r * .82, -.42, z + h * .6, .3, .34, .3, G); box(x + r * .82 + .16, -.42, z + h * .6, .02, .24, .2, 'glass')
    if snork: cyl((x - r * .95, -.9, z + h * .35), (x - r * .95, .9, z + h * .35), .13, G)
def t_weld(G, z, w, h, k=.88, bask=None, sm=4, eyes=True, cit=False, B='sandd', side=0, mgx=0):
    """Flat-sided welded turret with sights, hatches and stowage. w is the half outline from rear to front."""
    slab(w, z, z + h, G, k); xr, yr = w[0]; xf, yf = w[-1]; ym = max(y for _, y in w)
    if bask: basket(xr + .05, yr * 1.7, z + h * .55, B, bask)
    cup(-.2 + mgx, .5, z + h, G, .34, .14); cup(-.25 + mgx, -.55, z + h, G, .38, .2, gun=False)
    if eyes: eye(.75, -.6, z + h + .12, G, .5, .46, .3)
    if cit: cyl((.15, .45, z + h), (.15, .45, z + h + .3), .19, G); eye(.18, .45, z + h + .42, G, .34, .36, .32)
    if side: [box((xr + xf) / 2 - .5, s * ym * .97, z + h * .5, side, .24, h * .55, G) for s in S2]
    if sm: [smoke(.1, s * ym * .96, z + h * .62, s, sm) for s in S2]
def t_wedge(G, z, w, h, tip, A=None, **o):
    """Welded turret with arrowhead add-on armour whose point lies at x = tip."""
    t_weld(G, z, w, h, **o); xf, yf = w[-1]; ym = max(y for _, y in w); A = A or G
    for s in S2: rings(A, [[(xf - .9, s * ym, z + .04), (tip - .5, s * .4, z + .04), (xf - .2, s * .36, z + .04), (xf - .9, s * ym * .7, z + .04)], [(xf - .8, s * ym * 1.08, z + h * .48), (tip, s * .4, z + h * .48), (xf - .2, s * .36, z + h * .48), (xf - .8, s * ym * .7, z + h * .48)], [(xf - .7, s * ym * .9, z + h * .96), (tip - .6, s * .4, z + h * .92), (xf - .2, s * .36, z + h * .96), (xf - .7, s * ym * .6, z + h * .96)]])
def t_auto(G, z, x=.2, w=.75, h=.6, cal=.035, tip=2.8, k=.8, atgm=0, l=1.5, twin=0):
    """Small autocannon turret; twin adds the 30 mm next to a 100 mm gun."""
    slab([(x - l / 2, w * .85), (x + l * .2, w), (x + l / 2, w * .45)], z, z + h, G, k); eye(x + .1, .32, z + h + .1, G, .32, .3, .24); cup(x - .3, -.25, z + h, G, .28, .1, gun=False); cyl((x + l * .35, 0, z + h * .5), (x + l * .62, 0, z + h * .52), .13, G)
    cyl((x + l * .5, 0, z + h * .52), (tip, 0, z + h * .6), cal, 'gun' if cal < .05 else G); cal < .05 and cyl((tip - .3, 0, z + h * .59), (tip, 0, z + h * .6), cal * 1.7, 'gun'); twin and cyl((x + l * .5, -.16, z + h * .5), (tip - .5, -.16, z + h * .57), .032, 'gun')
    for s in S2: smoke(x + .15, s * w * .92, z + h * .55, s, 3)
    if atgm: [cyl((x - .75, s * (w + .1), z + h * .85), (x + .45, s * (w + .1), z + h * .87), .085, 'army') for s in (S2 if atgm > 1 else (-1,))]

# ---------- tanks ----------
def tankm(ids, L, W, H, G, tur, plat=None, gx=None, gr=.095, gz=None, evac=True, h=None, total=None, up=.06, **k):
    """L hull length, W width, H roof height, total length with the gun forward. tur(G, z) draws the turret on the ring at z."""
    total = total or L; tip = total - L / 2; h = h or H * .6
    def go():
        with at((L - total) / 2):
            hull(L, W, h, G, **k); tur(G, h); z = gz or h + (H - h) * .5; cannon(gx or 1.35, z, tip, gr, G, up=up, evac=(gx or 1.35) + (tip - (gx or 1.35)) * .5 if evac else None)
    model(ids, total, plat=plat)(go)

SOV = dict(n=6, wr=.37, gl=.25, nz=.5, skirt='thin', drum=1, bel=.45)
tankm('t-64', 6.54, 3.42, 2.17, 'green', lambda G, z: t_dome(G, z, 1.28, .78), total=9.23, **{**SOV, 'wr': .27})
tankm('t-80', 7.0, 3.4, 2.2, 'green', lambda G, z: t_dome(G, z, 1.3, .8, era='brick'), total=9.9, era='brick', **{**SOV, 'wr': .33})
tankm('t-90', 6.86, 3.78, 2.23, 'green', lambda G, z: (t_dome(G, z, 1.3, .8, era='brick', wedge=1, luna=0), [box(1.25, s * .62, z + .45, .2, .3, .28, 'red') for s in S2]), total=9.63, era='brick', **{**SOV, 'skirt': 'thick'})
tankm('t-84', 7.09, 3.78, 2.22, 'nato', lambda G, z: (t_dome(G, z, 1.34, .82, era='army', wedge=1, luna=0), basket(-1.25, 1.9, z + .45, 'army', .5)), total=9.72, era='army', **{**SOV, 'skirt': 'thick', 'wr': .33})
tankm('pt-91', 6.95, 3.59, 2.19, 'nato', lambda G, z: t_dome(G, z, 1.3, .78, era='army'), total=9.67, era='army', **SOV)
tankm('type-96', 6.33, 3.45, 2.3, 'jungle', lambda G, z: t_wedge(G, z, [(-1.5, .95), (.3, 1.25), (1.25, .6)], .74, 2.0, bask=.55, cit=False), total=9.33, era='army', **{**SOV, 'n': 5, 'wr': .4})
tankm('type-99', 7.6, 3.7, 2.35, 'jungle', lambda G, z: t_wedge(G, z, [(-1.7, 1.1), (.3, 1.42), (1.35, .6)], .78, 2.35, A='nato', bask=.6, cit=True), total=11, era='army', **{**SOV, 'skirt': 'thick'})
tankm('al-khalid', 6.9, 3.5, 2.4, 'sand', lambda G, z: t_wedge(G, z, [(-1.5, 1.0), (.3, 1.3), (1.25, .6)], .78, 2.1, bask=.5, cit=True), total=10.07, era='sandd', **{**SOV, 'skirt': 'thick'})
tankm('karrar', 6.9, 3.6, 2.4, 'desert', lambda G, z: t_wedge(G, z, [(-1.6, 1.05), (.3, 1.35), (1.25, .6)], .78, 2.1, bask=.6, cit=True), total=9.5, era='sandd', **{**SOV, 'skirt': 'thick'})
tankm('m2020', 7.4, 3.6, 2.5, 'sand', lambda G, z: (t_wedge(G, z, [(-2.0, 1.1), (.3, 1.38), (1.35, .6)], .82, 2.3, bask=.4, cit=True), [cyl((-.7, -1.5, z + .5 + i * .24), (.6, -1.5, z + .53 + i * .24), .1, 'army') for i in range(2)]), total=10.5, h=1.5, **{**SOV, 'n': 7, 'wr': .34, 'skirt': 'thick', 'drum': 0})
tankm('type-59', 6.04, 3.27, 2.4, 'green', lambda G, z: (cast_turret(.1, 1.36, z, .82, G), cup(-.15, .5, z + .7, G, .33, .24, gun=False), cup(-.1, -.52, z + .7, G, .3, .2), box(1.05, -.55, z + .68, .22, .34, .34, 'gun'), box(1.17, -.55, z + .68, .02, .26, .26, 'glass')), total=9, gr=.088, h=1.42, n=5, wr=.42, gl=.2, nz=.75, gaps=[2.0, .85, -.1, -1.05, -2.0], drum=1, evac=False)
def t34():
    G = 'green'
    with at(-.35):
        prism([(-2.75, .45), (-3.0, .85), (-2.35, 1.5), (1.35, 1.5), (2.95, .75), (2.75, .5)], -.95, .95, G)
        for s in S2:
            prism([(-2.95, .95), (-2.4, 1.48), (1.35, 1.48), (2.45, .98), (2.9, .9), (2.9, .84), (-2.95, .88)], s * .95, s * 1.45, G); belt(2.45, -2.5, .66, .6, .27, s * 1.22, .5, [1.75, .78, -.2, -1.15, -2.0], .4, G); cyl((-1.9 + (s > 0) * .2, s * 1.42, 1.25), (-.7, s * 1.42, 1.25), .16, G); cyl((.5, s * 1.42, 1.25), (1.2, s * 1.42, 1.25), .14, G)
        [box(-1.4 - i * .16, 0, 1.52, .07, 1.3, .03, 'black') for i in range(6)]; box(1.95, .42, 1.3, .5, .55, .12, 'army'); cyl((1.95, -.45, 1.22), (2.2, -.45, 1.2), .15, G); cyl((2.15, -.45, 1.2), (2.6, -.45, 1.17), .03, 'gun')
        body([(-.95, .3, .2, 1.72, 3), (-.75, .75, .36, 1.8, 3), (.1, .95, .42, 1.84, 3), (.9, .85, .4, 1.82, 3), (1.3, .4, .26, 1.78, 3)], G, 26); cup(-.1, .42, 2.2, G, .3, .22, gun=False); cyl((.35, -.35, 2.2), (.35, -.35, 2.3), .28, G); cyl((-.55, 0, 2.18), (-.55, 0, 2.32), .16, G); cannon(1.2, 1.86, 3.75, .07, G, up=.03, mantlet=.24)
model('t-34', 6.75)(t34)
def t14():
    G = 'green'; X = 8.7 / 2
    with at(-1.0):
        hull(8.7, 3.5, 1.65, G, n=7, wr=.36, gl=.3, nz=.75, skirt='thick', drum=0); box(-2.9, 0, 1.75, 2.2, 3.1, .26, G)
        for s in S2: box(1.0, s * 1.72, 1.45, 4.6, .18, .5, G); box(-3.0, s * 1.75, 1.35, 2.3, .06, .62, 'gun')
        slab([(-2.2, 1.15), (.2, 1.5), (1.7, .75), (2.1, .35)], 1.68, 2.62, G, .72); box(-.5, 0, 2.78, 1.7, 1.3, .3, G); eye(.35, .75, 2.78, G); cyl((-.6, -.3, 2.9), (-.6, -.3, 3.1), .22, G); eye(-.5, -.3, 3.2, G, .4, .4, .36); mg(-.4, .1, 3.2)
        for s in S2: [cyl((-.8 + i * .42, s * 1.35, 1.92), (-.45 + i * .42, s * 1.62, 1.98), .12, 'gun') for i in range(4)]; box(.6, s * 1.2, 2.25, .5, .1, .34, 'black')
        cannon(1.9, 2.12, 6.35, .1, G, up=.05, mantlet=.27)
model('t-14', 10.7)(t14)
tankm('type-15', 6.9, 3.3, 2.5, 'jungle', lambda G, z: t_wedge(G, z, [(-1.7, 1.0), (.3, 1.3), (1.25, .55)], .76, 1.95, bask=.5, cit=True), total=9.2, h=1.5, gr=.085, n=6, wr=.33, gl=.26, nz=.7, skirt='thin')
tankm('leclerc', 6.88, 3.6, 2.53, 'nato', lambda G, z: t_wedge(G, z, [(-2.3, 1.3), (.5, 1.4), (1.6, .75)], .8, 2.15, bask=.35, B='army', cit=True, side=2.4), total=9.87, evac=False, h=1.55, n=6, wr=.35, gl=.25, nz=.75, skirt='thick')
tankm('leopard-1', 7.09, 3.37, 2.62, 'nato', lambda G, z: (body([(-1.5, .7, .3, z + .42, 3), (-.9, 1.05, .42, z + .42, 3), (.2, 1.2, .44, z + .42, 3), (1.0, .85, .36, z + .4, 3), (1.35, .4, .24, z + .4, 3)], G, 26), basket(-1.4, 1.6, z + .42, 'army', .5), cup(-.2, .45, z + .84, G, .32, .12), cup(-.15, -.5, z + .84, G, .34, .14, gun=False), eye(1.0, -.02, z + .95, G, .4, .5, .4), [smoke(.0, s * 1.12, z + .5, s, 4) for s in S2]), total=9.54, h=1.55, gr=.082, n=7, wr=.33, gl=.22, nz=.8, skirt='thin')
tankm('challenger-2', 7.7, 3.52, 2.49, 'sand', lambda G, z: (t_weld(G, z, [(-2.35, 1.2), (.1, 1.45), (1.95, .7), (2.1, .4)], .8, .8, bask=.4, B='sandd', cit=True, side=2.2), box(1.6, 0, z + .82, .9, .4, .2, G)), total=11.5, h=1.5, n=6, wr=.4, gl=.22, nz=.85, skirt='thick', gx=1.9)
def merk():
    G = 'sandd'; L = 7.6
    with at(-.72):
        hull(L, 3.72, 1.62, G, n=6, wr=.39, gl=.42, nz=.8, skirt='thin', grille=False); box(-3.95, 0, 1.15, .35, 2.6, .7, 'sand')
        slab([(-2.6, 1.35), (-.5, 1.72), (1.5, 1.2), (2.35, .35)], 1.66, 2.55, G, .62, dx=-.15); [box(-2.95, y * .3, 2.0, .3, .06, .5, 'gun') for y in range(-4, 5)]
        for s in S2: [box(-1.7 + i * .9, s * (1.62 - abs(i - 1) * .12), 1.95, .84, .12, .5, 'sand') for i in range(3)]; box(.15, s * 1.45, 2.3, .4, .2, .3, 'cream'); smoke(.9, s * 1.2, 2.2, s, 3)
        cup(-.6, .4, 2.5, G, .36, .16); eye(.45, -.4, 2.62, G, .5, .5, .36); cyl((-.2, .75, 2.5), (-.2, .75, 2.78), .16, G); eye(-.15, .75, 2.9, G, .3, .32, .3); mg(1.2, 0, 2.42, l=1.0); cannon(2.0, 2.02, 5.24, .1, G, up=.06, evac=3.7, mantlet=.28)
model('merkava', 9.04)(merk)
tankm('k1', 7.48, 3.6, 2.25, 'jungle', lambda G, z: t_weld(G, z, [(-1.8, 1.1), (.4, 1.45), (1.7, .7), (1.85, .5)], .74, .82, bask=.5, B='army', cit=True), total=9.67, gr=.085, h=1.45, n=6, wr=.35, gl=.25, nz=.75, skirt='thick')
tankm('k2', 7.5, 3.6, 2.4, 'jungle', lambda G, z: t_wedge(G, z, [(-2.4, 1.2), (.5, 1.45), (1.6, .7)], .78, 2.25, bask=.35, B='army', cit=True, side=2.2), total=10.8, h=1.5, evac=True, n=6, wr=.35, gl=.25, nz=.75, skirt='thick')
tankm('altay', 7.7, 3.9, 2.6, 'sand', lambda G, z: t_wedge(G, z, [(-2.4, 1.25), (.5, 1.5), (1.6, .75)], .84, 2.2, bask=.4, cit=True, side=2.4), total=10.3, h=1.58, n=7, wr=.33, gl=.25, nz=.8, skirt='thick')
tankm('type-74-tank', 6.7, 3.18, 2.25, 'jungle', lambda G, z: (cast_turret(-.1, 1.4, z, .78, G), basket(-1.4, 1.5, z + .4, 'army', .4), cup(-.2, .45, z + .7, G, .32, .16), cup(-.2, -.5, z + .7, G, .34, .18, gun=False), box(1.1, -.7, z + .45, .2, .45, .45, 'gun'), box(1.22, -.7, z + .45, .02, .36, .36, 'glass')), total=9.41, gr=.082, h=1.4, n=5, wr=.42, gl=.25, nz=.75)
tankm('type-90-tank', 7.55, 3.43, 2.34, 'jungle', lambda G, z: t_weld(G, z, [(-2.2, 1.25), (1.5, 1.35), (1.75, 1.2)], .8, .95, bask=.35, B='army', cit=True), total=9.76, h=1.48, n=6, wr=.35, gl=.24, nz=.8, skirt='thin')
tankm('type-10-tank', 7.0, 3.24, 2.3, 'jungle', lambda G, z: t_wedge(G, z, [(-2.2, 1.25), (.5, 1.4), (1.4, .8)], .78, 2.05, bask=.35, B='army', cit=True, side=2.4), total=9.49, h=1.48, n=5, wr=.38, gl=.25, nz=.8, skirt='thin')
tankm('arjun', 7.6, 3.85, 2.32, 'jungle', lambda G, z: t_weld(G, z, [(-2.1, 1.25), (1.3, 1.55), (1.6, 1.35)], .8, .92, bask=.5, B='army', cit=True), total=10.19, h=1.5, n=7, wr=.32, gl=.24, nz=.8, skirt='thin')
tankm('ariete', 7.59, 3.61, 2.45, 'nato', lambda G, z: t_weld(G, z, [(-2.2, 1.15), (.4, 1.45), (1.7, .75), (1.85, .5)], .82, .84, bask=.4, B='army', cit=True), total=9.52, h=1.55, n=7, wr=.32, gl=.24, nz=.8, skirt='thin')
tankm('cm-11', 6.95, 3.63, 2.9, 'jungle', lambda G, z: (slab([(-1.75, .85), (-.5, 1.25), (.6, 1.2), (1.5, .6)], z - .02, z + .5, G, 1.02), slab([(-1.8, .87), (-.5, 1.28), (.6, 1.23), (1.5, .62)], z + .48, z + .95, G, .74), basket(-1.75, 1.7, z + .5, 'army', .5), cup(-.2, -.5, z + .95, G, .4, .24), eye(.7, -.5, z + 1.05, G), [smoke(.1, s * 1.25, z + .55, s, 4) for s in S2]), total=9.3, gr=.085, h=1.72, n=6, wr=.36, gl=.22, nz=1.0, gx=1.6)
tankm('tam', 6.78, 3.29, 2.42, 'olive', lambda G, z: t_weld(G, z, [(-1.5, .95), (.2, 1.2), (1.35, .5)], .72, .78, bask=.6, B='army'), total=8.23, gr=.082, h=1.62, n=6, wr=.31, gl=.34, nz=.75)
def amx13():
    G = 'nato'
    with at(-.72):
        hull(4.88, 2.51, 1.25, G, n=5, wr=.29, tw=.36, gl=.3, nz=.6, zf=.62, bel=.38); body([(-1.5, .45, .2, 1.35, 3), (-.9, .85, .22, 1.36, 3), (.3, .85, .22, 1.36, 3), (.7, .4, .15, 1.34, 3)], G); slab([(-1.9, .6), (.2, .78), (.9, .4)], 1.5, 2.08, G, .75); cup(-.5, .35, 2.05, G, .28, .24, gun=False); box(-1.5, 0, 1.75, .7, 1.1, .4, 'army'); cannon(.8, 1.78, 3.9, .062, G, up=.05, mantlet=.2); brake(3.9, 1.83, .06, m=G, double=False); [smoke(-.2, s * .8, 1.75, s, 2) for s in S2]
model('amx-13', 6.36)(amx13)
def strv():
    G = 'nato'; L = 7.04
    with at(-.98):
        X = L / 2; prism([(-X + .2, .5), (-X, 1.1), (-X + .15, 1.7), (-.6, 1.9), (X - .35, .95), (X, .75), (X - .6, .5)], -1.2, 1.2, G)
        for s in S2: prism([(-X, 1.0), (-X + .1, 1.55), (-.4, 1.7), (X - .5, 1.0), (X - .5, .9)], s * 1.2, s * 1.72, G); belt(X - .75, -X + .6, .75, .72, .33, s * 1.52, .6, [2.0, .9, -.6, -1.8], .42, G); [box(-2.6 + i * .95, s * 1.78, 1.25, .9, .1, .55, 'army') for i in range(5)]; cyl((X - .3, s * .85, 1.05), (X - .15, s * .85, 1.03), .12, 'cream', n=12)
        cup(-1.1, .5, 1.82, G, .4, .28); eye(-.5, -.45, 1.95, G, .4, .5, .26); [box(-2.0 - i * .22, 0, 1.78, .1, 1.7, .03, 'black') for i in range(6)]; prism([(X - 1.4, 1.2), (X + .1, .98), (X + .12, .9), (X - 1.4, 1.0)], -.3, .3, G); cannon(1.6, 1.28, 5.45, .085, G, up=.02, evac=3.8, mantlet=.2); [box(X + .15, 0, .62, .04, 2.2, .06, 'gun')]
model('strv-103', 9)(strv)

# ---------- tracked fighting vehicles ----------
def trackm(ids, L, W, h, G, top, size=None, plat=None, **k):
    size = size or L
    def go():
        with at((L - size) / 2): hull(L, W, h, G, **{**dict(tw=.34, wr=.3, zf=.66, grille=False), **k}); top(G, h)
    model(ids, size, plat=plat)(go)
def hatches(z, m, xs, y=.45): [box(x, s * y, z + .02, .75, .6, .05, m) for x in xs for s in S2]
trackm('bmp-2', 6.74, 3.15, 1.62, 'green', lambda G, z: (t_auto(G, z, -.1, .85, .48, .032, 2.6, .72, 1), hatches(z, 'army', (-1.7, -2.5))), n=6, gl=.36, nz=.75)
trackm('bmp-3', 7.14, 3.2, 1.7, 'nato', lambda G, z: (t_auto(G, z, .1, 1.0, .58, .062, 3.55, .74, 0, 1.9, 1), hatches(z, 'army', (-1.9, -2.8), .7)), size=7.2, n=6, gl=.3, nz=.75)
trackm('bmd-4', 6.1, 2.9, 1.55, 'green', lambda G, z: t_auto(G, z, -.1, .95, .6, .062, 3.3, .74, 0, 1.9, 1), size=6.4, n=5, gl=.3, nz=.7, wr=.28)
trackm('zbd-04', 7.0, 3.2, 1.75, 'jungle', lambda G, z: (t_auto(G, z, -.2, .98, .62, .062, 3.5, .74, 0, 1.9, 1), hatches(z, 'army', (-2.2, -3.0), .6)), size=7.2, n=6, gl=.3, nz=.8, skirt='thin')
trackm('marder', 6.79, 3.24, 2.0, 'nato', lambda G, z: (cyl((.3, 0, z), (.3, 0, z + .35), .62, G), box(.3, 0, z + .5, 1.0, 1.1, .34, G), cyl((.6, 0, z + .78), (2.6, 0, z + .82), .035, 'gun'), box(.4, 0, z + .78, .9, .34, .24, G), cyl((-.2, .7, z + .62), (.9, .7, z + .64), .09, 'army'), smoke(.6, -.62, z + .5, -1, 6), hatches(z, 'army', (-1.4, -2.3))), n=6, gl=.38, nz=.8, wr=.3, skirt='thin')
trackm('puma', 7.6, 3.7, 2.15, 'nato', lambda G, z: (slab([(-1.3, .95), (.7, 1.05), (1.5, .4)], z, z + .62, G, .72), eye(.3, -.6, z + .75, G), cyl((-.4, .4, z + .6), (-.4, .4, z + .85), .2, G), eye(-.35, .4, z + .95, G, .36, .36, .3), cyl((1.2, .2, z + .3), (3.4, .2, z + .36), .036, 'gun'), box(1.1, .2, z + .3, .7, .24, .24, G), box(.0, -1.15, z + .35, 1.4, .26, .3, 'army'), [box(-2.6 + i * 1.1, s * 1.86, 1.35, 1.0, .1, .8, G) for i in range(5) for s in S2]), n=6, gl=.32, nz=.9, wr=.33, skirt='thick')
trackm('k21', 6.9, 3.4, 1.85, 'jungle', lambda G, z: (t_auto(G, z, .1, 1.0, .66, .04, 3.3, .74, 0, 1.9), [box(-.1, 1.12, z + .4, 1.3, .24, .34, 'army')]), n=6, gl=.32, nz=.85, skirt='thin')
trackm('cv90', 6.8, 3.2, 1.75, 'nato', lambda G, z: (slab([(-1.6, 1.0), (.6, 1.05), (1.3, .5)], z, z + .72, G, .78), eye(.3, -.5, z + .85, G), cup(-.4, .4, z + .72, G, .32, .14, gun=False), cyl((1.0, 0, z + .38), (3.55, 0, z + .46), .045, 'gun'), cyl((3.3, 0, z + .45), (3.58, 0, z + .46), .075, 'gun'), box(1.1, 0, z + .38, .5, .5, .4, G), [smoke(.4, s * .95, z + .45, s, 3) for s in S2], basket(-1.6, 1.6, z + .4, 'army', .4)), size=6.9, n=7, gl=.36, nz=.75, wr=.28, skirt='thin')
trackm('type-89-ifv', 6.8, 3.2, 1.75, 'jungle', lambda G, z: (t_auto(G, z, .1, .95, .66, .036, 3.1, .76, 0, 1.8), [box(-.1, s * 1.12, z + .42, 1.55, .26, .34, 'army') for s in S2]), n=6, gl=.32, nz=.8, skirt='thin')
def namer():
    G = 'sandd'; hull(7.6, 3.7, 1.95, G, n=6, wr=.39, tw=.5, gl=.4, nz=.9, skirt='thin', grille=False); blk(-3.4, 1.4, 3.3, 1.9, 2.4, G, f=.8, b=.2, s=.3)
    for s in S2: [box(-2.7 + i * 1.05, s * 1.88, 1.5, .98, .12, .7, 'sand') for i in range(5)]; box(.4, s * 1.4, 2.35, .4, .2, .3, 'cream'); smoke(1.0, s * 1.2, 2.3, s, 3)
    cyl((-.4, .3, 2.4), (-.4, .3, 2.7), .2, G); box(-.3, .3, 2.85, .6, .5, .34, G); mg(-.1, .3, 3.0, l=1.4); cup(-1.6, -.4, 2.4, G, .4, .12, gun=False); box(-3.85, 0, 1.25, .3, 2.5, .9, 'sand')
model('namer', 7.6)(namer)

# ---------- wheeled fighting vehicles ----------
def wheeled(ids, L, W, h, G, xs, top, r=.55, size=None, bel=.55, nz=1.0, gl=.24, rear=.1, ws=.85, plat=None, wind=True, tw=.36, hub=None):
    """Boat-shaped armoured car. xs are axle positions."""
    size = size or L; X = L / 2
    def go():
        with at((L - size) / 2):
            prism([(-X + .25, bel), (-X, bel + .5), (-X + rear, h), (X - gl * L, h), (X - .05, nz), (X, nz - .15), (X - .7, bel)], -W * .34, W * .34, G)
            for s in S2:
                prism([(-X, r * 2 + .06), (-X + rear, h), (X - gl * L, h), (X - .2, nz + .05), (X - .1, nz - .06), (X - .4, r * 2 - .02)], s * W * .34, s * W / 2 * .97, G); [tyre(x, s * (W / 2 - tw / 2), r, r, tw, hub or G) for x in xs]; cyl((X - .35, s * W * .4, nz + .16), (X - .2, s * W * .4, nz + .13), .1, 'cream', n=12)
                for i in range(3): box(-X + .9 + i * L * .17, s * W * .487, h - .32, L * .14, .03, .3, 'army')
            if wind: [box(X - gl * L + .28, s * .45, h - .06, .34, .5, .2, 'glass') for s in S2]
            top(G, h)
    model(ids, size, az=-48, plat=plat)(go)
A8 = lambda a, b, c, d: [a, b, c, d]
wheeled('btr-80', 7.7, 2.9, 1.95, 'green', [2.55, 1.2, -.7, -2.1], lambda G, z: (cyl((.8, 0, z), (.8, 0, z + .08), .8, 'army'), cyl((.8, 0, z + .06), (.8, 0, z + .5), .7, G, .46), box(1.25, 0, z + .3, .5, .5, .24, 'army'), eye(.8, -.35, z + .55, G, .24, .24, .2), cyl((1.4, 0, z + .3), (3.0, 0, z + .42), .04, 'gun'), cyl((1.4, -.18, z + .28), (2.2, -.18, z + .34), .026, 'gun'), smoke(.3, -.5, z + .35, -1, 3), hatches(z, 'army', (-.6, -1.7), .55)), r=.57)
wheeled('zbl-08', 8.0, 3.0, 2.0, 'jungle', [2.7, 1.25, -1.0, -2.5], lambda G, z: t_auto(G, z, -.3, .85, .62, .033, 2.7, .74, 2, 1.7), r=.58)
wheeled('vbci', 7.6, 2.98, 2.2, 'nato', [2.6, 1.2, -.6, -2.2], lambda G, z: (t_auto(G, z, .2, .8, .72, .03, 2.7, .76, 0, 1.5), eye(-.1, -.1, z + .95, G)), r=.6, gl=.2, nz=1.25)
wheeled('boxer', 7.93, 2.99, 2.25, 'nato', [2.75, 1.35, -.75, -2.3], lambda G, z: (box(-1.7, 0, z + .08, 4.2, 2.7, .2, G), [box(-1.7, s * 1.47, 1.8, 4.3, .08, .95, G) for s in S2], cyl((.9, .4, z), (.9, .4, z + .35), .22, G), box(1.0, .4, z + .5, .6, .5, .36, G), mg(1.2, .4, z + .62), smoke(.6, -.8, z + .2, -1, 4)), r=.62, gl=.2, nz=1.35)
wheeled('cm-32', 7.0, 2.7, 2.15, 'jungle', [2.45, 1.1, -.75, -2.1], lambda G, z: (cyl((.4, 0, z), (.4, 0, z + .3), .4, G), box(.5, 0, z + .5, .8, .6, .42, G), mg(.7, 0, z + .72), cyl((.8, .2, z + .5), (1.5, .2, z + .52), .07, 'gun'), [smoke(.5, s * .35, z + .5, s, 3) for s in S2], hatches(z, 'army', (-1.4, -2.3), .5)), r=.56)
def gunturret(G, z, w, h, tip, total=0, r=.082, k=.85, bask=.45, cit=True, x=1.2, evac=1, B='army'):
    t_weld(G, z, w, h, k, bask=bask, B=B, cit=cit); cannon(x, z + h * .5, tip, r, G, up=.05, evac=x + (tip - x) * .45 if evac else None, mantlet=.24)
wheeled('amx-10rc', 6.24, 2.95, 1.75, 'nato', [1.75, .1, -1.55], lambda G, z: (gunturret(G, z, [(-1.6, .95), (.4, 1.15), (1.2, .6)], .78, 5.9, evac=0), brake(5.9, z + .44, .08, m='gun'), eye(.95, .75, z + .5, G, .4, .3, .34)), r=.58, size=9.0, gl=.3, nz=1.05)
wheeled('type-16', 7.1, 2.98, 1.85, 'jungle', [2.4, 1.05, -.75, -2.2], lambda G, z: gunturret(G, z, [(-2.1, 1.15), (.5, 1.35), (1.4, .7)], .86, 4.9), r=.57, size=8.45)
wheeled('centauro', 7.4, 2.94, 1.8, 'nato', [2.55, 1.0, -.65, -2.45], lambda G, z: (gunturret(G, z, [(-1.8, 1.05), (.3, 1.3), (1.3, .6)], .82, 4.85), brake(4.85, z + .46, .08, m='gun')), r=.6, size=8.55)

# ---------- self-propelled anti-aircraft guns ----------
def dual(G, y, x, z, tip, r=.045, pitch=14, m=None):
    with at(x, 0, z, pitch=pitch):
        for s in S2: box(0, s * y, 0, 1.2, .34, .55, m or G); cyl((.5, s * y, 0), (1.3, s * y, 0), r * 2, G); cyl((1.2, s * y, 0), (tip, s * y, 0), r, 'gun'); cyl((tip - .3, s * y, 0), (tip, s * y, 0), r * 1.9, 'gun')
def adish(x, z, w, h, m='nato', yaw=0):
    with at(x, 0, z, yaw=yaw): cyl((0, 0, -.45), (0, 0, 0), .1, m); rings(m, [[(-.12 - q * .06, -w / 2, -h * .1), (-.12 - q * .06, w / 2, -h * .1), (.05 - q * .1, w / 2, h * .9), (.05 - q * .1, -w / 2, h * .9)] for q in (0, 1)]); box(.3, 0, .1, .5, .06, .06, 'gun')
def spaa(ids, L, W, h, G, tw, th, dy, radar, front, r=.045, tip=4.0, size=None, plat=None, gz=.5, **k):
    def top(G, z):
        blk(-1.75, 1.15, tw, z, z + th, G, f=.35, b=.15, s=.14); dual(G, dy, .2, z + th * gz, tip, r); cup(-.4, .35, z + th, G, .32, .1, gun=False)
        if front: cyl((1.0, 0, z + th * .5), (1.35, 0, z + th * .52), .42, 'radome', .4); cyl((1.34, 0, z + th * .52), (1.42, 0, z + th * .52), .3, 'cream', .1)
        radar(G, z + th)
    trackm(ids, L, W, h, G, top, size=size, plat=plat, **k)

spaa('gepard', 7.1, 3.37, 1.6, 'nato', 2.5, 1.15, 1.42, lambda G, z: (adish(-1.75, z + .55, 1.9, .5, G), cyl((-1.75, 0, z - .05), (-1.75, 0, z + .55), .1, 'steel')), 1, size=7.68, n=7, wr=.33, gl=.24, nz=.85, zf=.72, skirt='thin')
spaa('type-87-spaag', 6.7, 3.18, 1.5, 'jungle', 2.4, 1.15, 1.4, lambda G, z: (adish(-1.6, z + .5, 1.6, .5, G), cyl((-1.6, 0, z - .05), (-1.6, 0, z + .5), .1, 'steel'), cyl((-.6, -.6, z), (-.6, -.6, z + .5), .3, G)), 1, size=7.99, n=5, wr=.4, gl=.25, nz=.8, zf=.72)
spaa('pgz-09', 6.7, 3.2, 1.65, 'jungle', 2.4, 1.15, 1.38, lambda G, z: (adish(-1.55, z + .6, 1.8, .55, G), cyl((-1.55, 0, z - .05), (-1.55, 0, z + .6), .1, 'steel')), 1, size=7.2, n=6, wr=.33, gl=.3, nz=.85)
spaa('k30-biho', 6.77, 3.0, 1.75, 'jungle', 2.1, 1.0, 1.24, lambda G, z: (adish(-1.4, z + .75, 1.3, .5, G), cyl((-1.4, 0, z - .05), (-1.4, 0, z + .75), .1, 'steel'), eye(.6, 0, z + .2, G, .5, .7, .45), [box(-.3, s * 1.62, z - .1, 1.5, .4, .42, 'army') for s in S2]), 0, r=.035, tip=3.4, n=6, wr=.3, gl=.3, nz=.85)
def shilka():
    G = 'green'; hull(6.54, 3.12, 1.35, G, n=6, wr=.33, tw=.36, gl=.22, nz=.8, zf=.66); blk(-2.0, 1.3, 2.9, 1.35, 2.15, G, f=.5, b=.3, s=.25)
    with at(1.05, 0, 1.8, pitch=13):
        box(-.1, 0, 0, .7, .9, .55, 'gun')
        for y in (-.26, .26):
            for z in (-.15, .15): cyl((.2, y, z), (1.1, y, z), .07, 'gun'); cyl((1.1, y, z), (2.15, y, z), .035, 'gun')
    cyl((-1.55, 0, 2.1), (-1.55, 0, 2.75), .12, G)
    with at(-1.45, 0, 3.0, pitch=8): dish(.55, G)
    cup(-.3, .7, 2.12, G, .34, .1, gun=False); [box(-2.4 - i * .2, 0, 1.38, .1, 1.7, .03, 'black') for i in range(4)]
model('shilka', 6.54)(shilka)

# ---------- self-propelled guns ----------
def spgm(ids, L, W, h, G, w, th, tip, r=.11, total=None, pitch=6, mb=1, plat=None, jacket=.4, tx=None, k=.86, evac=0, mgun=True, b=.3, extra=None, **o):
    """w: half outline of the turret (rear to front); tip: muzzle distance from the trunnion."""
    total = total or L
    def go():
        with at((L - total) / 2):
            hull(L, W, h, G, **{**dict(n=6, wr=.33, tw=.42, gl=.28, nz=.85, zf=.7, grille=False), **o}); slab(w, h, h + th, G, k); x = tx or w[-1][0] - .1; basket(w[0][0] + .05, w[0][1] * 1.6, h + th * .5, 'army', b, th * .5); cup(-.4 + w[0][0] * .2, -.6, h + th, G, .36, .14, gun=mgun); cup(-.4 + w[0][0] * .2, .6, h + th, G, .33, .1, gun=False); eye(x - .7, .7, h + th + .08, G, .36, .36, .28)
            gun2(x, h + th * .46, x + tip, r, G, pitch, jacket, mb, .32); [smoke(x - .8, s * w[-2][1] * .92, h + th * .7, s, 3) for s in S2]; tube([(L / 2 - .7, -.25, h * .75), (L / 2 - .5, 0, h + .55)], .05, 'gun'); tube([(L / 2 - .7, .25, h * .75), (L / 2 - .5, 0, h + .55)], .05, 'gun')
            if evac: c = math.cos(math.radians(pitch)); cyl((x + tip * .62 * c, 0, h + th * .46 + tip * .62 * math.sin(math.radians(pitch))), (x + tip * .72 * c, 0, h + th * .46 + tip * .72 * math.sin(math.radians(pitch))), r * 1.7, G)
            extra and extra(G, h, th)
    model(ids, total, plat=plat)(go)
spgm('2s1', 7.26, 2.85, 1.6, 'green', [(-2.6, .9), (-1.0, 1.25), (.2, .85), (.5, .4)], .68, 3.4, .075, total=7.4, pitch=4, k=.78, evac=1, n=7, wr=.3, tw=.36, gl=.36, nz=.75, mgun=False, tx=.3, b=.01)
spgm('2s3', 7.0, 3.25, 1.75, 'green', [(-3.2, 1.1), (-1.6, 1.4), (-.1, 1.2), (.45, .5)], 1.05, 4.4, .095, total=7.8, pitch=4, k=.8, evac=1, n=6, wr=.35, gl=.33, nz=.8, b=.01)
spgm('2s19', 7.15, 3.38, 1.5, 'green', [(-2.4, 1.4), (.8, 1.45), (1.5, .9)], 1.4, 6.7, .1, total=11.9, pitch=5, k=.86, evac=1, n=6, wr=.36, gl=.24, nz=.75, skirt='thin')
spgm('2s35', 7.2, 3.4, 1.55, 'green', [(-2.9, 1.35), (.6, 1.42), (1.4, .8)], 1.45, 7.4, .1, total=12.5, pitch=5, k=.82, n=6, wr=.36, gl=.24, nz=.75, skirt='thin', b=.01)
spgm('pzh-2000', 7.9, 3.58, 1.65, 'nato', [(-3.4, 1.4), (.3, 1.55), (1.2, 1.15), (1.45, .8)], 1.4, 7.1, .11, total=11.7, pitch=6, k=.88, evac=1, n=7, wr=.33, tw=.5, gl=.25, nz=.9, skirt='thin')
spgm('as-90', 7.2, 3.5, 1.65, 'nato', [(-3.1, 1.35), (.4, 1.5), (1.15, .8)], 1.35, 5.6, .1, total=9.9, pitch=6, k=.88, evac=1, n=6, wr=.36, gl=.26, nz=.9)
K9 = dict(n=6, wr=.33, tw=.46, gl=.27, nz=.9, evac=1, pitch=6, k=.88)
spgm('k9', 7.44, 3.4, 1.65, 'jungle', [(-3.3, 1.3), (.4, 1.45), (1.2, .85)], 1.4, 7.1, .105, total=12, **K9)
spgm('firtina', 7.44, 3.5, 1.65, 'sand', [(-3.3, 1.3), (.4, 1.45), (1.2, .85)], 1.4, 7.1, .105, total=12, **K9)
spgm('krab', 7.44, 3.6, 1.65, 'nato', [(-3.1, 1.35), (.4, 1.5), (1.15, .8)], 1.35, 7.2, .105, total=12.1, **K9)
spgm('plz-05', 7.0, 3.4, 1.6, 'jungle', [(-3.0, 1.35), (.4, 1.45), (1.2, .8)], 1.4, 7.1, .105, total=11.6, **{**K9, 'k': .84})
spgm('type-99-spg', 7.0, 3.2, 1.6, 'jungle', [(-3.2, 1.35), (.5, 1.45), (1.2, .8)], 1.45, 7.0, .105, total=11.3, n=7, wr=.31, tw=.42, gl=.27, nz=.9, pitch=6, k=.9, evac=1)
def openspg(ids, L, W, G, n, tip, r, total, mb, deck=1.35, cab=True, tx=-1.6, plat=None, jacket=.35, pitch=9, wr=.34):
    """Open-mounted heavy gun on a tracked chassis with a recoil spade."""
    def go():
        with at((L - total) / 2):
            hull(L, W, deck, G, n=n, wr=wr, tw=.5, gl=.2, nz=.8, zf=.72, grille=False, fender=True); X = L / 2
            if cab: blk(X - 2.4, X - .5, W * .86, deck, deck + .95, G, f=.5, b=.1, s=.15); box(X - .62, 0, deck + .55, .1, W * .6, .32, 'glass')
            box(tx, 0, deck + .3, 1.8, 1.3, .6, G); [box(tx + .1, s * .75, deck + .7, 1.3, .16, .9, G) for s in S2]; gun2(tx + .2, deck + .95, tx + tip, r, G, pitch, jacket, mb, .34); box(-X - .35, 0, .8, .2, W * .82, .95, 'army'); [tube([(-X + .2, s * .8, 1.2), (-X - .35, s * .8, .9)], .08, 'steel') for s in S2]; box(tx - 1.2, .9, deck + .35, .8, .5, .5, 'army')
    model(ids, total, plat=plat)(go)
openspg('2s7', 10.5, 3.38, 'green', 7, 11.0, .14, 13.2, 0, deck=1.4, tx=-3.6, wr=.36)
openspg('koksan', 7.0, 3.27, 'olive', 5, 11.0, .12, 14.9, 1, deck=1.4, cab=False, tx=-1.9, wr=.4)

# ---------- trucks ----------
def truck(G, L, xs, W=2.6, cab='fwd', ch=2.75, r=.58, deck=1.35, cw=1.9, X0=None):
    """8x8 or 6x6 chassis; cab over engine unless 'nose'."""
    X = L / 2; truck_wheels(xs, W / 2 - .22, r, .42, G); box(0, 0, deck - .3, L - .4, W * .42, .34, 'army'); f = X - .1; b = f - cw; w = W / 2 - .02
    if cab == 'nose':
        prism([(f - 1.35, 1.0), (f - 1.35, 1.75), (f - .15, 1.62), (f, 1.45), (f, .85), (f - 1.2, .85)], -w * .62, w * .62, G); b, f = f - 1.35 - cw * .82, f - 1.3; [prism([(X - 1.95, 1.05), (X - 1.6, 1.42), (X - .35, 1.42), (X - .1, 1.0), (X - .3, 1.0), (X - .55, 1.24), (X - 1.45, 1.24), (X - 1.7, 1.0)], s * w * .62, s * w, G) for s in S2]; [box(X - .09, 0, 1.0 + i * .13, .03, w * 1.0, .06, 'black') for i in range(4)]
    m = .95; rings(G, [[(b, -w, m), (f, -w, m), (f, w, m), (b, w, m)], [(b, -w, 1.85), (f + .02, -w, 1.85), (f + .02, w, 1.85), (b, w, 1.85)], [(b + .04, -w * .9, ch), (f - .32, -w * .9, ch), (f - .32, w * .9, ch), (b + .04, w * .9, ch)]])
    rings('glass', [[(f - .02 - q * .3, -w * .82, 1.95 + q * (ch - 2.1)), (f - .02 - q * .3, w * .82, 1.95 + q * (ch - 2.1)), (f + .03 - q * .3, w * .82, 1.95 + q * (ch - 2.1)), (f + .03 - q * .3, -w * .82, 1.95 + q * (ch - 2.1))] for q in (0, 1)])
    for s in S2: box((b + f) / 2 - .05, s * (w * .97), 2.2, cw * .42, .06, .46, 'glass'); cyl((X - .1, s * w * .78, 1.12), (X + .01, s * w * .78, 1.12), .1, 'cream', n=12)
    box(X - .02, 0, .78, .18, W * .94, .24, 'army'); return b
def tubes(x, z, ny, nz, l, r, G, pitch=32, gap=2.35, tip='black', frame=1, yaw=0):
    with at(x, 0, z, pitch=pitch, yaw=yaw):
        for i in range(ny):
            for k in range(nz): y, u = (i - (ny - 1) / 2) * r * gap, r * 1.2 + k * r * gap; cyl((0, y, u), (l, y, u), r, G, n=14); cyl((l - .01, y, u), (l + .03, y, u), r * .78, tip, n=12)
        if frame:
            for q in (.12, .5, .88): box(l * q, 0, r * 1.2 + (nz - 1) * r * gap / 2, .1, ny * r * gap + .08, nz * r * gap + .1, 'army')
        box(l * .4, 0, -.1, l * .75, ny * r * gap * .7, .16, 'army')
def pods(x, z, G, l, w, h, rows, pitch=28, n=2, tip='black', r=.12):
    """n launch boxes side by side; rows = (across, up) tube mouths in each."""
    with at(x, 0, z, pitch=pitch):
        for i in range(n):
            y = (i - (n - 1) / 2) * (w + .08); box(l / 2, y, h / 2, l, w, h, G); [box(l * q, y, h / 2, .07, w + .05, h + .05, 'army') for q in (.05, .35, .65, .95)]
            for a in range(rows[0]):
                for b in range(rows[1]): cyl((l - .01, y + (a - (rows[0] - 1) / 2) * w / rows[0], h * (b + .5) / rows[1]), (l + .03, y + (a - (rows[0] - 1) / 2) * w / rows[0], h * (b + .5) / rows[1]), r, tip, n=12)
        box(l * .45, 0, -.1, l * .8, w * n * .7, .16, 'army')
def jacks(xs, y=1.2, r=.07): [(cyl((x, s * y, .05), (x, s * y, 1.0), r, 'steel'), cyl((x, s * y, 0), (x, s * y, .07), .22, 'gun')) for x in xs for s in S2]
def mlrs(ids, L, G, xs, load, W=2.7, plat=None, base=-.28, size=None, **k):
    def go():
        b = truck(G, L, xs, W, **k); X = L / 2; c = L * base; cyl((c, 0, 1.2), (c, 0, 1.6), .7, 'army'); prism([(c - .75, 1.5), (c + .75, 1.5), (c + .5, 2.85), (c - .5, 2.4)], -.42, .42, G); load(G, c); [box((b + L * base) / 2 + .3, s * W * .38, 1.35, 1.3, .5, .55, 'army') for s in S2]
    model(ids, size or L, az=-48, plat=plat)(go)
mlrs('bm-21', 7.35, 'green', [2.45, -1.4, -2.6], lambda G, x: tubes(x - 1.0, 1.75, 10, 4, 3.0, .075, G, 30), W=2.5, cab='nose', ch=2.5, r=.55)
mlrs('bm-27', 9.63, 'green', [3.4, 1.2, -1.2, -3.4], lambda G, x: tubes(x - 1.6, 1.75, 5, 3, 4.6, .14, G, 26), W=2.8, ch=2.7, r=.62)
mlrs('bm-30', 12, 'green', [4.6, 3.1, -1.8, -3.4], lambda G, x: (tubes(x - 2.2, 1.85, 4, 3, 7.4, .19, G, 24), jacks([-3.0 + .4], 1.4)), W=3.05, ch=2.8, r=.68)
mlrs('phl-03', 12, 'jungle', [4.6, 3.1, -1.8, -3.4], lambda G, x: (tubes(x - 2.2, 1.85, 4, 3, 7.4, .19, G, 24), jacks([-2.6], 1.4)), W=3.05, ch=2.9, r=.68)
mlrs('phl-16', 12, 'jungle', [4.6, 3.1, -1.8, -3.4], lambda G, x: (pods(x - 1.8, 1.9, G, 7.0, 1.3, 1.2, (2, 2), 26, r=.23), jacks([-2.6], 1.4)), W=3.05, ch=3.0, r=.68)
mlrs('k239', 9, 'jungle', [3.5, 2.0, -1.5, -3.0], lambda G, x: (pods(x - 1.6, 1.8, G, 4.6, 1.15, .95, (3, 2), 26, r=.13), jacks([-2.2], 1.25)), W=2.7, ch=2.95, r=.6)
mlrs('pinaka', 10.2, 'nato', [4.0, 2.5, -1.6, -3.2], lambda G, x: (pods(x - 1.7, 1.8, G, 5.0, .95, 1.35, (2, 3), 28, r=.13), jacks([-2.3], 1.25)), W=2.7, ch=2.85, r=.62)
mlrs('astros-ii', 7.8, 'nato', [2.7, -1.2, -2.6], lambda G, x: pods(x - 1.2, 1.75, G, 4.2, 1.15, .95, (4, 2), 26, r=.08), W=2.8, ch=2.75, r=.62)
mlrs('rt-2000', 10.3, 'jungle', [4.0, 2.4, -1.6, -3.1], lambda G, x: (pods(x - 1.6, 1.8, G, 4.6, .8, .95, (3, 2), 26, n=3, r=.12), jacks([-2.3], 1.25)), W=2.7, ch=3.05, r=.62)
def tos():
    G = 'green'; hull(6.9, 3.59, 1.35, G, n=6, wr=.37, gl=.25, nz=.5, skirt='thin', drum=0); cyl((-.6, 0, 1.35), (-.6, 0, 1.75), 1.0, G); tubes(-1.9, 1.95, 8, 3, 3.6, .135, G, 18, 2.3); [box(-.5, s * 1.4, 2.4, 2.4, .1, 1.0, G) for s in S2]; mg(.9, -.8, 1.7)
model('tos-1', 9.5 - 2.2)(tos)
def m270():
    G = 'nato'; hull(6.97, 2.97, 1.35, G, n=6, wr=.31, tw=.5, gl=.12, nz=.95, zf=.7, grille=False); blk(1.35, 3.35, 2.75, 1.3, 2.55, G, f=.55, b=.05, s=.12); rings('glass', [[(3.3 - q * .45, -1.0, 1.75 + q * .62), (3.3 - q * .45, 1.0, 1.75 + q * .62), (3.35 - q * .45, 1.0, 1.75 + q * .62), (3.35 - q * .45, -1.0, 1.75 + q * .62)] for q in (0, 1)]); [box(2.3, s * 1.33, 2.1, .7, .05, .4, 'glass') for s in S2]; cyl((-1.6, 0, 1.35), (-1.6, 0, 1.6), .9, 'army'); pods(-3.2, 1.75, G, 4.0, 1.12, .95, (3, 2), 22, r=.14); box(.9, 0, 1.75, .7, 2.3, .8, 'army')
model('m270', 6.97)(m270)

# ---------- truck-mounted guns ----------
def tgun(ids, L, G, xs, tip, r=.105, W=2.7, total=None, enclosed=False, plat=None, tx=None, pitch=6, **k):
    total = total or L
    def go():
        with at((L - total) / 2):
            truck(G, L, xs, W, **k); X = L / 2; x = tx or -X + 1.7; box(x, 0, 1.5, 2.6, W * .8, .35, G); [box(x + 2.2, s * W * .36, 1.75, 1.2, .55, .85, 'army') for s in S2]
            if enclosed: blk(x - 1.6, x + 1.5, W * .86, 1.65, 3.0, G, f=.45, b=.15, s=.16); gun2(x + 1.2, 2.35, x + tip, r, G, pitch, .3, 1, .3)
            else: [box(x, s * .5, 2.1, 1.6, .16, .9, G) for s in S2]; gun2(x, 2.35, x + tip, r, G, pitch, .3, 1, .28); box(x - .9, 0, 2.2, .8, .7, .5, 'army')
            [tube([(-X + .3, s * .9, 1.1), (-X - .3, s * 1.0, .1)], .1, 'steel') for s in S2]; box(-X - .3, 0, .12, .5, 2.4, .14, 'gun')
    model(ids, total, az=-48, plat=plat)(go)
tgun('archer', 11.0, 'nato', [3.9, -2.2, -3.8], 8.2, W=3.0, total=14.1 - 1.6, r=.105, enclosed=True, tx=-2.8, ch=3.2)
tgun('bohdana', 9.0, 'nato', [2.9, -1.6, -3.0], 8.4, W=2.7, total=10.9, cab='nose', ch=2.9)
tgun('atmos', 9.0, 'olive', [3.2, -1.6, -3.0], 8.4, W=2.6, total=10.4, ch=2.9)
def dana():
    G = 'nato'; L = 8.9; X = L / 2
    with at(-1.05):
        truck_wheels([3.3, 1.8, -1.5, -3.0], 1.25, .62, .44, G); box(-.1, 0, 1.05, 8.3, 1.4, .45, 'army'); blk(1.9, X, 2.9, 1.0, 2.05, G, f=.55, b=0, s=.15); box(3.75, 0, 1.8, .5, 2.2, .2, 'glass')
        for s in S2: blk(-2.1, 1.7, 1.15, 1.25, 2.95, G, f=.7, b=.3, s=.1, y=s * .88); box(-3.4, s * .8, 1.6, 1.9, 1.1, .85, G); cyl((-.2, s * 1.62, .1), (-.2, s * 1.62, 1.2), .1, 'steel')
        gun2(-.4, 2.3, 5.5, .1, G, 5, .4, 1, .28); mg(.2, .9, 3.1); box(-1.6, 0, 2.6, .8, .5, .4, 'army')
model('dana', 11.16, az=-48)(dana)
def g6():
    G = 'sand'; L = 9.2; X = L / 2
    with at(-.65):
        truck_wheels([2.7, -1.0, -3.0], 1.45, 1.05, .55, G); prism([(-X, 1.1), (-X, 2.0), (1.6, 2.0), (X - .9, 1.75), (X, 1.0), (X - .6, .8)], -1.2, 1.2, G); [box(-1.9, s * 1.45, 2.2, 4.4, .55, .12, G) for s in S2]; blk(.9, 2.6, 1.9, 1.9, 2.75, G, f=.45, b=.1, s=.2); box(2.35, 0, 2.4, .3, 1.3, .3, 'glass')
        slab([(-3.6, 1.2), (-.4, 1.45), (.45, .9)], 2.1, 3.35, G, .84); gun2(.3, 2.75, 6.0, .115, G, 6, .35, 1, .32); cup(-1.6, -.6, 3.3, G, .36, .12); [smoke(-.4, s * 1.3, 2.9, s, 4) for s in S2]
model('g6', 10.4, az=-48)(g6)

# ---------- towed guns ----------
def towed(ids, total, G, tip, r=.105, wr=.6, trail=4.4, spread=24, shield=False, mb=1, jacket=.45, pitch=14, bogie=False, apu=False, plat=None, z=1.25, wy=1.05):
    """Split-trail gun in firing position."""
    c = tip * .5 - trail * .5
    def go():
        with at(-c):
            [tyre(x, s * wy, wr, wr, .34, G) for s in S2 for x in ((-.62, .62) if bogie else (0,))]; box(0, 0, .75, .8, wy * 2 - .4, .3, G); cyl((0, 0, .7), (0, 0, 1.0), .4, G); [box(-.1, s * .32, z, 1.0, .12, .85, G) for s in S2]; gun2(0, z + .1, tip, r, G, pitch, jacket, mb, .24)
            for s in S2:
                with at(-.3, s * .45, .62, yaw=180 - s * spread): box(trail / 2, 0, 0, trail, .24, .3, G); box(trail, 0, -.18, .3, .8, .7, 'army')
            if shield: rings(G, [[(.35 + q, -.95, .75), (.35 + q, .95, .75), (.2 + q, .95, 1.95), (.2 + q, -.95, 1.95)] for q in (0, .05)])
            if apu: box(1.1, 0, .72, .8, 1.1, .6, 'army')
            cyl((-.2, .62, z + .2), (.1, .62, z + .2), .12, 'steel'); box(-.2, .7, z + .55, .2, .16, .3, 'gun')
    model(ids, total, plat=plat)(go)
towed('m-46', 11.7, 'green', 7.4, .09, .62, 4.6, 22, shield=True, mb=1, jacket=.3, pitch=12)
towed('g5', 10.8, 'sand', 7.4, .115, .55, 4.2, 24, jacket=.35, bogie=True, apu=True)
towed('fh77', 11.6, 'nato', 6.6, .11, .72, 5.2, 20, jacket=.42, apu=True)
towed('dhanush', 11.6, 'jungle', 7.2, .11, .72, 5.0, 20, jacket=.4, apu=True)
towed('tr-f1', 10, 'nato', 6.3, .105, .6, 4.4, 22, jacket=.4, apu=True)
def d30():
    G = 'green'
    with at(-.8):
        cyl((0, 0, .25), (0, 0, .55), .55, G)
        for a in (60, 180, 300):
            with at(0, 0, .3, yaw=a): box(1.3, 0, 0, 2.6, .24, .22, G); box(2.6, 0, -.1, .3, .5, .16, 'army')
        for s in S2: tyre(-.1, s * .98, .95, .5, .3, G)
        [box(-.1, s * .3, 1.0, .9, .1, .8, G) for s in S2]; gun2(0, 1.15, 4.2, .08, G, 16, .4, 1, .22); rings(G, [[(.4 + q, -.75, .7), (.4 + q, .75, .7), (.3 + q, .75, 1.7), (.3 + q, -.75, 1.7)] for q in (0, .05)])
model('d-30', 6.6)(d30)

# ---------- vehicles, guns and rifles met in the battles of the 1960s to 2010s ----------
def _ratel(G, z):
    rings('glass', [[(2.15 + q * .55, -.62, z + .42 - q * .62), (2.15 + q * .55, .62, z + .42 - q * .62), (2.24 + q * .55, .62, z + .42 - q * .62), (2.24 + q * .55, -.62, z + .42 - q * .62)] for q in (0, 1)]); blk(1.0, 2.35, 1.7, z - .1, z + .5, G, f=.12, b=.1, s=.16); [box(1.9, s * .86, z + .2, .8, .05, .4, 'glass') for s in S2]
    cyl((-.1, 0, z), (-.1, 0, z + .16), .84, G); slab([(-.95, .55), (.1, .78), (.75, .4)], z + .14, z + .72, G, .8); cyl((.6, 0, z + .42), (2.55, 0, z + .52), .038, 'gun'); cyl((2.4, 0, z + .51), (2.58, 0, z + .52), .06, 'gun'); cup(-.35, .25, z + .7, G, .3, .16, gun=False); [smoke(.1, s * .78, z + .4, s, 2) for s in S2]; mg(-2.6, .5, z + .32, l=1.0); hatches(z, 'sandd', (-1.75, -2.45))
wheeled('ratel', 7.21, 2.52, 2.05, 'sand', [2.35, -.95, -2.25], _ratel, r=.6, gl=.2, nz=1.15, wind=False, ws=.95)
def _m4(G, z):
    cast_turret(.15, 1.1, z, .82, G); box(1.2, 0, z + .42, .4, .95, .5, G); cup(-.2, -.4, z + .72, G, .32, .18); cyl((.1, .45, z + .74), (.1, .45, z + .86), .28, G); box(-1.0, 0, z + .4, .5, .9, .4, G)
tankm('m4-sherman', 5.84, 2.62, 2.74, 'olive', _m4, total=6.0, gr=.055, h=1.8, n=6, wr=.27, tw=.42, gl=.2, nz=1.05, zf=.72, bel=.45, evac=False, gx=1.35, rear=.06)
def s60():
    G = 'green'
    for x in (1.75, -1.75): [tyre(x, s * 1.02, .48, .48, .28, G) for s in S2]; box(x, 0, .55, .22, 1.8, .2, G)
    box(0, 0, .58, 4.6, .5, .3, G); [box(0, s * 1.2, .5, .5, 1.7, .22, G) for s in S2]; [cyl((x, y, .0), (x, y, .5), .1, 'steel') for x, y in ((0, 1.95), (0, -1.95), (2.5, 0), (-2.5, 0))]; tube([(2.3, 0, .55), (3.6, 0, .5)], .08, G); cyl((0, 0, .7), (0, 0, 1.0), .75, G)
    [box(-.05, s * .42, 1.35, 1.25, .12, .8, G) for s in S2]; [box(-.55, s * .85, 1.15, .4, .4, .08, 'army') for s in S2]; [cyl((-.1, s * .62, 1.45), (-.1, s * .7, 1.45), .24, 'steel', n=14) for s in S2]
    with at(-.15, 0, 1.6, pitch=32):
        box(-.45, 0, 0, 1.5, .5, .5, G); cyl((.2, 0, 0), (1.6, 0, 0), .13, G); cyl((1.5, 0, 0), (4.35, 0, 0), .062, 'gun', .055); cyl((4.3, 0, 0), (4.75, 0, 0), .1, 'gun', .12, n=16); box(-.35, 0, .42, .5, .3, .5, 'army'); [cyl((-.5 + i * .13, 0, .65), (-.5 + i * .13, 0, .95), .05, 'brass', .035, n=10) for i in range(4)]
    rings(G, [[(.62 + q, -1.0, .95), (.62 + q, 1.0, .95), (.46 + q, 1.0, 1.75), (.46 + q, -1.0, 1.75)] for q in (0, .05)])
model('s-60', 8.5)(s60)
def zpu2():
    G = 'green'; [tyre(-.35, s * .82, .36, .36, .18, G) for s in S2]; box(-.35, 0, .36, .12, 1.5, .1, G); tube([(-.3, 0, .36), (1.55, 0, .3)], .05, G); [tube([(-.3, 0, .34), (-1.1, s * .75, .04)], .045, G) for s in S2]; cyl((0, 0, .36), (0, 0, .62), .2, G); box(-.05, 0, .72, .5, .6, .12, G); [box(0, s * .26, .92, .4, .05, .42, G) for s in S2]; box(-.62, 0, .66, .3, .34, .06, 'army'); box(-.78, 0, .86, .05, .34, .4, 'army')
    with at(0, 0, 1.08, pitch=24):
        box(.05, 0, -.02, .7, .34, .1, G)
        for s in S2: box(0, s * .13, .06, .75, .09, .13, 'gun'); cyl((.35, s * .13, .06), (1.5, s * .13, .06), .03, 'gun'); cyl((.35, s * .13, .06), (1.0, s * .13, .06), .042, 'gun', n=14); cyl((1.45, s * .13, .06), (1.6, s * .13, .06), .032, 'gun', .05, n=14); box(-.05, s * .4, .02, .42, .2, .34, G)
        cyl((-.1, 0, .22), (.1, 0, .22), .1, 'gun', n=14)
model('zpu-2', 3.54)(zpu2)
def tpq37():
    G = 'nato'; box(-.4, 0, .95, 5.4, 2.2, .3, 'army'); [tyre(x, s * 1.0, .5, .5, .3, G) for s in S2 for x in (-1.7, -.6)]; tube([(2.2, 0, .9), (3.6, 0, .6)], .1, 'army'); [cyl((x, s * 1.25, 0), (x, s * 1.25, 1.1), .08, 'steel') for s in S2 for x in (2.0, -2.8)]; box(-2.2, 0, 1.6, 1.3, 2.0, 1.0, G); box(-2.2, 0, 2.15, 1.1, 1.7, .1, 'army')
    cyl((.4, 0, 1.1), (.4, 0, 1.5), .8, G)
    with at(.6, 0, 1.5, pitch=18): box(0, 0, 1.3, .5, 2.5, 2.7, G); box(.27, 0, 1.35, .06, 2.2, 2.2, 'radome'); [box(.31, 0, .35 + i * .25, .02, 2.2, .03, 'gun') for i in range(9)]; [box(-.45, s * .8, 1.0, .5, .5, 1.4, 'army') for s in S2]
model('an-tpq-37', 7.0, az=-46, el=16)(tpq37)
def osa8():
    G = 'green'; L = 9.14; X = L / 2; truck_wheels([3.0, .0, -3.0], 1.12, .62, .42, G); prism([(-X, .95), (-X + .15, 1.95), (2.6, 1.95), (X - .25, 1.55), (X, 1.1), (X - .5, .7), (-X + .4, .7)], -1.3, 1.3, G)
    rings('glass', [[(3.0 + q * .55, -1.1, 2.0 - q * .28), (3.0 + q * .55, 1.1, 2.0 - q * .28), (3.06 + q * .55, 1.1, 2.0 - q * .28), (3.06 + q * .55, -1.1, 2.0 - q * .28)] for q in (0, 1)]); [box(-2.2, s * 1.31, 1.4, 2.6, .04, .5, 'army') for s in S2]
    blk(-1.7, 1.0, 2.0, 1.95, 2.6, G, f=.5, b=.3, s=.2)
    for s in S2:
        with at(-.7, s * 1.05, 2.75, pitch=8): [box(0, s * .0, .02 + i * .36, 3.2, .62, .33, 'army') for i in range(3)]; [box(1.61, s * .0, .02 + i * .36, .03, .5, .24, 'black') for i in range(3)]
    with at(.85, 0, 2.75): cyl((0, 0, -.2), (0, 0, .6), .28, G); box(.1, 0, .55, .3, 1.1, 1.2, G); cyl((.25, 0, .6), (.34, 0, .6), .55, 'cream', n=22)
    with at(-.9, 0, 3.55, pitch=6): cyl((0, 0, -.6), (0, 0, 0), .12, 'steel'); rings(G, [[(-.1 + q * .08, -1.1, -.15), (-.1 + q * .08, 1.1, -.15), (.1 + q * .08, 1.1, .5), (.1 + q * .08, -1.1, .5)] for q in (0, 1)])
model('9k33-osa', 9.14, az=-48)(osa8)
def khordad3():
    G = 'sand'; truck(G, 9.4, [3.2, -1.6, -3.1], 2.8, ch=2.95, r=.64); box(-1.6, 0, 1.45, 5.6, 2.5, .3, 'sandd'); cyl((-1.9, 0, 1.55), (-1.9, 0, 1.95), 1.0, G); jacks([1.1, -4.2], 1.3)
    with at(-.6, 0, 2.1, pitch=12): box(0, 0, .55, .35, 2.2, 1.3, G); box(.19, 0, .58, .04, 1.95, 1.1, 'radome')
    with at(-3.2, 0, 2.2, pitch=20):
        box(.6, 0, 0, 3.6, 2.2, .18, G)
        for y in (-.75, 0, .75): box(.9, y, .16, 3.8, .12, .14, 'gun'); cyl((-1.0, y, .45), (3.4, y, .45), .2, 'white', n=18); cyl((3.4, y, .45), (4.4, y, .45), .2, 'white', .03, n=18); [box(-.7, y + a, .45 + b, .5, .5 if a else .03, .03 if a else .5, 'white') for a, b in ((.3, 0), (-.3, 0), (0, .3))]
model('third-khordad', 9.6, az=-48)(khordad3)
RIF = dict(az=-58, el=14)
def ak74():
    with at(-.02, 0, .32, pitch=5):
        box(.0, 0, 0, .27, .035, .06, 'gun'); box(-.02, 0, .035, .25, .03, .025, 'gun'); prism([(-.13, .02), (-.13, -.03), (-.42, -.09), (-.42, .035)], -.018, .018, 'wood'); prism([(-.05, -.02), (-.09, -.02), (-.125, -.12), (-.09, -.13)], -.014, .014, 'wood')
        body([(.33, .02, .03), (.26, .024, .034), (.14, .022, .032)], 'wood', 14); cyl((.13, 0, .035), (.33, 0, .035), .013, 'gun', n=12); cyl((.3, 0, .0), (.46, 0, 0), .009, 'gun', n=12); cyl((.44, 0, 0), (.52, 0, 0), .016, 'gun', n=14); [box(.47 + i * .025, 0, 0, .007, .034, .02, 'black') for i in range(2)]; box(.4, 0, .035, .02, .012, .06, 'gun'); box(.1, 0, .06, .05, .02, .02, 'gun')
        prism([(.105, -.03), (.05, -.03), (.075, -.13), (.135, -.215), (.185, -.195), (.13, -.11)], -.012, .012, 'brick')
model('ak-74', .95, **RIF)(ak74)
def type64():
    with at(-.02, 0, .32, pitch=5):
        box(-.02, 0, 0, .3, .038, .065, 'gun'); prism([(-.16, .03), (-.16, -.03), (-.46, -.075), (-.46, .03)], -.02, .02, 'wood'); prism([(-.08, -.02), (-.12, -.02), (-.155, -.12), (-.12, -.13)], -.015, .015, 'wood'); body([(.38, .02, .026), (.3, .026, .032), (.13, .026, .034)], 'gun', 14)
        cyl((.36, 0, 0), (.5, 0, 0), .011, 'gun', n=12); cyl((.46, 0, 0), (.55, 0, 0), .017, 'gun', n=14); box(.4, 0, .035, .015, .012, .06, 'gun'); box(-.1, 0, .06, .03, .02, .03, 'gun'); prism([(.09, -.03), (.02, -.03), (.03, -.17), (.1, -.165)], -.014, .014, 'gun'); [tube([(.39, s * .01, -.01), (.22, s * .13, -.3)], .008, 'gun') for s in S2]
model('type-64-rifle', .99, **RIF)(type64)
def rockeye():
    body([(1.17, .03, .03), (1.12, .09, .09), (.98, .15, .15), (.8, .167, .167), (-.62, .167, .167), (-.95, .12, .12), (-1.12, .09, .09)], 'white', 26); cyl((1.13, 0, 0), (1.18, 0, 0), .035, 'brass', n=14); [box(x, s * .166, .02, 1.3, .012, .02, 'gun') for s in S2 for x in (.05,)]; cyl((.6, 0, 0), (.64, 0, 0), .17, 'yellow', n=26); [tube([(x - .045, 0, .155), (x, 0, .21), (x + .045, 0, .155)], .011, 'gun') for x in (-.18, .18)]
    for k in range(4):
        with at(-.78, 0, 0, roll=45 + k * 90): prism([(.05, .1), (-.35, .36), (-.42, .36), (-.38, .08)], -.008, .008, 'jet')
model('rockeye', 2.34, az=-50, el=16)(rockeye)

# ---------- 圖鑑補完：更多戰車（公開百科規格；遊戲/科普示意，數值抽象為像素模型）----------
# WWII 德國
tankm('panzer-iv', 5.89, 2.88, 1.9, 'ger', lambda G, z: t_weld(G, z, [(-1.15, 1.0), (1.0, 1.0), (1.15, .55)], .62, sm=0, cit=False, eyes=False, bask=.4, B='ger'), total=7.02, gr=.05, n=8, wr=.22, gl=.18, nz=.6, skirt='thin', SK='ger', h=1.5, up=.03, evac=False)
tankm('tiger-i', 6.32, 3.56, 1.9, 'ger', lambda G, z: t_weld(G, z, [(-1.35, 1.25), (1.25, 1.25), (1.4, .7)], .72, sm=0, cit=False, eyes=False, B='ger'), total=8.45, gr=.062, n=8, wr=.4, gl=.12, nz=.5, h=1.55, up=.03, evac=False)
tankm('tiger-ii', 7.38, 3.76, 2.0, 'ger', lambda G, z: t_weld(G, z, [(-1.6, 1.25), (1.3, 1.3), (1.7, .6)], .78, sm=0, cit=False, eyes=False, B='ger'), total=10.3, gr=.065, n=9, wr=.42, gl=.3, nz=.5, h=1.6, up=.03, evac=False)
tankm('panther-tank', 6.87, 3.42, 1.95, 'ger', lambda G, z: t_weld(G, z, [(-1.45, 1.15), (1.2, 1.2), (1.75, .55)], .6, sm=0, cit=False, eyes=False, B='ger'), total=8.66, gr=.055, n=8, wr=.42, gl=.34, nz=.42, h=1.5, up=.03, evac=False)
# 蘇聯重戰車
tankm('kv-1', 6.75, 3.32, 2.0, 'green', lambda G, z: t_weld(G, z, [(-1.3, 1.1), (1.1, 1.15), (1.3, .6)], .66, sm=0, cit=False, eyes=False, B='green'), total=6.95, gr=.05, n=6, wr=.36, gl=.2, nz=.55, h=1.55, up=.03, evac=False)
tankm('is-2', 6.77, 3.09, 1.8, 'green', lambda G, z: (cast_turret(0, 1.4, z, .78, G), cup(-.2, .4, z + .68, G, .3)), total=9.9, gr=.085, n=6, wr=.4, gl=.18, nz=.42, h=1.5, up=.04, evac=False)
tankm('is-3', 6.9, 3.09, 1.6, 'green', lambda G, z: t_dome(G, z, 1.45, .62, snork=0, luna=0), total=9.85, gr=.085, n=6, wr=.4, gl=.42, nz=.3, h=1.35, up=.04, evac=False)
tankm('t-10', 7.04, 3.52, 1.9, 'green', lambda G, z: t_dome(G, z, 1.5, .7, snork=0, luna=0), total=10.6, gr=.085, n=7, wr=.4, gl=.3, nz=.4, h=1.5, up=.04, evac=False)
# 美國
tankm('m24', 5.03, 2.95, 1.6, 'odg', lambda G, z: (cast_turret(0, 1.15, z, .6, G), cup(-.15, .4, z + .52, G, .28, gun=False)), total=5.6, gr=.05, n=5, wr=.3, gl=.22, nz=.5, h=1.3, up=.03, evac=False)
tankm('m3-stuart', 4.53, 2.24, 1.8, 'odg', lambda G, z: t_weld(G, z, [(-.85, .85), (.75, .85), (.9, .5)], .6, sm=0, cit=False, eyes=False, B='odg'), total=4.53, gr=.03, n=4, wr=.33, gl=.16, nz=.7, h=1.45, up=.02, evac=False)
tankm('m41', 5.8, 3.2, 1.8, 'odg', lambda G, z: (cast_turret(0, 1.3, z, .66, G), cup(-.2, .42, z + .58, G, .3)), total=8.2, gr=.05, n=5, wr=.34, gl=.24, nz=.55, h=1.4, up=.04, evac=False)
tankm('m26', 6.33, 3.51, 1.8, 'odg', lambda G, z: (cast_turret(0, 1.42, z, .72, G), cup(-.2, .45, z + .64, G, .32)), total=8.6, gr=.065, n=6, wr=.33, gl=.28, nz=.5, h=1.5, up=.04, evac=False)
tankm('m47', 6.31, 3.51, 1.9, 'nato', lambda G, z: (cast_turret(.1, 1.5, z, .74, G), cup(-.3, .45, z + .66, G, .32), eye(.7, -.4, z + .8, G)), total=8.5, gr=.065, n=6, wr=.33, gl=.3, nz=.52, h=1.55, up=.04, evac=False)
tankm('m48', 6.42, 3.63, 1.9, 'nato', lambda G, z: (cast_turret(.05, 1.55, z, .8, G), cup(-.25, .45, z + .72, G, .34)), total=8.7, gr=.065, n=6, wr=.35, gl=.34, nz=.55, h=1.55, up=.04, evac=False)
tankm('m60', 6.95, 3.63, 2.0, 'nato', lambda G, z: (cast_turret(.15, 1.5, z, .78, G, .1), cup(-.3, .42, z + .7, G, .34)), total=9.3, gr=.075, n=6, wr=.35, gl=.3, nz=.6, h=1.6, up=.05)
tankm('m551', 6.3, 2.82, 1.7, 'odg', lambda G, z: (cast_turret(0, 1.3, z, .78, G), cup(-.2, .42, z + .7, G, .3)), total=6.3, gr=.11, n=5, wr=.33, gl=.3, nz=.55, h=1.4, up=.03, evac=False)
tankm('m10-booker', 7.0, 3.3, 2.0, 'nato', lambda G, z: t_wedge(G, z, [(-1.8, 1.1), (.2, 1.35), (1.5, .65)], .8, 2.0, bask=.4, B='army', cit=True), total=9.9, gr=.075, n=7, wr=.33, gl=.3, nz=.55, skirt='thin', h=1.6, up=.05)
# 英國
tankm('chieftain', 7.52, 3.5, 1.9, 'nato', lambda G, z: (cast_turret(.1, 1.6, z, .6, G), cup(-.35, .45, z + .54, G, .32)), total=10.8, gr=.075, n=6, wr=.35, gl=.4, nz=.3, h=1.5, up=.03, evac=False)
tankm('challenger-1', 8.33, 3.52, 1.95, 'nato', lambda G, z: t_wedge(G, z, [(-2.3, 1.2), (.1, 1.42), (1.9, .7), (2.05, .4)], .78, 2.2, bask=.4, B='army', cit=True, side=2.2), total=11.5, gr=.075, n=6, wr=.4, gl=.3, nz=.4, skirt='thick', h=1.5, gx=1.9)
tankm('vickers-mbt', 7.56, 3.17, 1.9, 'jungle', lambda G, z: t_weld(G, z, [(-1.4, 1.15), (1.2, 1.2), (1.45, .6)], .6, sm=2, cit=False, B='army', bask=.4), total=9.8, gr=.075, n=6, wr=.33, gl=.3, nz=.55, h=1.5, up=.05)
# 其他
tankm('type-61', 6.3, 2.95, 1.9, 'jungle', lambda G, z: (cast_turret(.1, 1.4, z, .7, G), cup(-.25, .42, z + .62, G, .3)), total=8.19, gr=.05, n=6, wr=.33, gl=.3, nz=.55, h=1.5, up=.04, evac=False)
tankm('tr-85', 6.6, 3.3, 1.8, 'green', lambda G, z: (cast_turret(.05, 1.42, z, .82, G), cup(-.2, .5, z + .74, G, .32)), total=9.0, gr=.072, n=6, wr=.4, gl=.2, nz=.5, h=1.45, up=.04)
tankm('m-84', 6.86, 3.57, 1.6, 'green', lambda G, z: t_dome(G, z, 1.3, .78), total=9.53, gr=.09, **SOV)
tankm('vt-4', 7.0, 3.4, 1.7, 'jungle', lambda G, z: t_wedge(G, z, [(-1.7, 1.05), (.3, 1.35), (1.35, .6)], .8, 2.2, bask=.5, cit=True), total=10.1, era='army', gr=.09, **{**SOV, 'skirt': 'thick'})
tankm('2s25', 7.07, 3.15, 1.6, 'green', lambda G, z: t_dome(G, z, 1.3, .7, snork=0, luna=0), total=9.77, gr=.09, n=7, wr=.33, gl=.3, nz=.5, h=1.3, up=.05)

# ---------- 圖鑑補完：裝甲車／輪型載具／自走防空（公開百科規格；遊戲/科普示意）----------
# 輪型甲車（砲塔車）
wheeled('aml', 3.79, 1.97, 1.5, 'sand', [1.0, -1.0], lambda G, z: gunturret(G, z, [(-.75, .6), (.3, .7), (.7, .4)], .5, 3.1, r=.05, bask=.2, cit=False, x=.5), r=.5, size=5.1, gl=.26, nz=.9)
wheeled('ee-9', 5.2, 2.6, 1.7, 'jungle', [1.9, .3, -1.7], lambda G, z: gunturret(G, z, [(-1.1, .85), (.3, .95), (.9, .5)], .6, 4.0, r=.05, bask=.3, cit=False, x=.8), r=.55, size=6.5, gl=.26, nz=1.0)
wheeled('rooikat', 7.1, 2.9, 2.0, 'sand', [2.7, 1.4, -1.0, -2.5], lambda G, z: gunturret(G, z, [(-1.6, 1.0), (.3, 1.15), (1.1, .55)], .72, 4.9, r=.05, bask=.4, x=1.0), r=.62, size=8.8, gl=.24, nz=1.1)
# 輪型 APC
wheeled('ot-64', 7.44, 2.5, 2.0, 'green', [2.6, 1.3, -1.0, -2.4], lambda G, z: (cyl((.6, 0, z), (.6, 0, z + .4), .55, G), box(.7, 0, z + .55, .5, .5, .3, G), mg(.9, 0, z + .7), cup(-.4, .4, z + .5, G, .3)), r=.55, gl=.2, nz=1.1)
wheeled('btr-152', 6.83, 2.32, 1.5, 'green', [2.2, .9, -1.6], lambda G, z: (box(-.6, 0, z + .02, 3.2, 2.0, .08, G), cup(.3, 0, z + .1, G, .26)), r=.52, gl=.28, nz=1.1)
wheeled('humvee', 4.57, 2.16, 1.75, 'sand', [1.5, -1.4], lambda G, z: (box(-.2, 0, z + .02, 2.4, 1.9, .12, G), box(.9, 0, z - .2, .9, 1.7, .5, 'glass'), cup(-.6, 0, z + .1, G, .26, .12)), r=.44, gl=.3, nz=1.0, wind=False)
wheeled('bushmaster', 7.18, 2.5, 2.3, 'sand', [2.3, -2.0], lambda G, z: (box(-.3, 0, z + .02, 4.0, 2.1, .1, G), cup(-.8, 0, z + .1, G, .3), mg(.4, 0, z + .2)), r=.55, gl=.22, nz=1.6, bel=.75)
# 履帶載具
trackm('amx-10p', 5.78, 2.78, 1.3, 'nato', lambda G, z: t_auto(G, z, .1, .7, .55, .03, 2.2, .78, 0, 1.2), size=6.0, n=5, wr=.3, gl=.26, nz=.8)
trackm('bmd-1', 5.4, 2.63, 1.1, 'green', lambda G, z: (cast_turret(0, .95, z, .5, G), cyl((.3, 0, z + .3), (1.9, 0, z + .4), .055, G), cyl((-.3, .2, z + .55), (.1, .2, z + .6), .09, 'army')), size=5.4, n=5, wr=.28, gl=.3, nz=.6)
trackm('btr-50', 7.08, 3.14, 1.3, 'green', lambda G, z: (box(-.3, 0, z + .02, 3.2, 2.4, .1, G), cup(.4, .5, z + .14, G, .3), cup(.4, -.5, z + .14, G, .28, gun=False)), size=7.08, n=6, wr=.3, gl=.24, nz=.7)
trackm('fv432', 5.25, 2.8, 1.3, 'nato', lambda G, z: (box(-.2, 0, z + .02, 3.4, 2.4, .5, G), cup(.6, .5, z + .6, G, .3), mg(.8, .5, z + .72), box(1.4, 0, z - .1, .1, 2.0, .5, 'glass')), size=5.25, n=5, wr=.3, gl=.2, nz=.85)
trackm('fv101', 4.79, 2.24, 1.15, 'jungle', lambda G, z: (cast_turret(0, .9, z, .52, G), cyl((.2, 0, z + .3), (1.8, 0, z + .38), .05, G), cup(-.25, .3, z + .5, G, .24)), size=5.6, n=5, wr=.28, gl=.26, nz=.8)
trackm('kurganets-25', 7.2, 3.2, 1.4, 'green', lambda G, z: (box(-.3, 0, z + .3, 1.6, 1.4, .5, G), cyl((.4, 0, z + .7), (2.3, 0, z + .78), .03, 'gun'), [cyl((-.2, s * .8, z + .6), (.6, s * .8, z + .64), .08, 'army') for s in S2], eye(.5, 0, z + .55, G)), size=7.6, n=6, wr=.33, gl=.24, nz=.85, skirt='thin')
trackm('t-15', 8.7, 3.5, 1.55, 'green', lambda G, z: (box(-.5, 0, z + .4, 1.8, 1.5, .55, G), cyl((.5, 0, z + .82), (2.6, 0, z + .9), .032, 'gun'), [cyl((-.3, s * .85, z + .7), (.7, s * .85, z + .75), .09, 'army') for s in S2], eye(.6, 0, z + .62, G)), size=9.6, n=7, wr=.36, gl=.26, nz=.85, skirt='thick')
# 自走防空（SPAAG）
trackm('m42', 5.82, 3.23, 1.35, 'odg', lambda G, z: (slab([(-.9, 1.0), (.9, 1.0), (1.0, .5)], z, z + .6, G, .8), dual(G, .32, .6, z + .5, 3.8, .05, 8)), size=6.6, n=5, wr=.33, gl=.24, nz=.8)
trackm('m163', 4.86, 2.69, 1.35, 'odg', lambda G, z: (cyl((0, 0, z), (0, 0, z + .4), .7, G), box(.2, -.1, z + .3, .7, .9, .45, G), cyl((.5, .1, z + .35), (1.8, .1, z + .35), .04, 'gun'), cyl((.9, -.55, z + .45), (.9, -.55, z + .7), .16, 'radome'), cup(-.35, .35, z + .4, G, .24)), size=4.86, n=5, wr=.3, gl=.22, nz=.85)
trackm('zsu-37', 5.25, 2.7, 1.25, 'green', lambda G, z: (slab([(-.8, .9), (.7, .9), (.85, .45)], z, z + .55, G, .8), cyl((.5, 0, z + .4), (3.2, 0, z + .5), .035, 'gun'), cup(-.3, .3, z + .55, G, .24, gun=False)), size=6.0, n=6, wr=.33, gl=.24, nz=.8)

# ---------- 圖鑑補完：自走砲／火砲（公開百科規格；遊戲/科普示意）----------
openspg('2s5', 8.33, 3.25, 'green', 6, 8.6, .1, 11.2, 1, deck=1.35, cab=False, tx=-1.4, wr=.36)
openspg('m107', 6.46, 3.15, 'odg', 5, 11.5, .13, 16.0, 0, deck=1.4, cab=False, tx=-1.5, wr=.4)
openspg('m110-spg', 5.72, 3.15, 'odg', 5, 6.8, .17, 10.0, 0, deck=1.4, cab=False, tx=-1.5, wr=.4)
openspg('m7-priest', 6.0, 2.88, 'odg', 6, 3.3, .075, 6.2, 0, deck=1.35, cab=True, tx=-1.0, wr=.33)
spgm('auf1', 6.59, 3.1, 1.6, 'nato', [(-2.8, 1.3), (.4, 1.45), (1.3, .8)], 1.5, 6.2, .1, total=10.25, pitch=6, k=.86, evac=1, n=5, wr=.33, gl=.28, nz=.85)
spgm('m1299', 6.19, 3.15, 1.55, 'nato', [(-2.6, 1.35), (.4, 1.45), (1.2, .85)], 1.4, 8.4, .1, total=13.3, pitch=6, k=.86, evac=1, n=7, wr=.3, gl=.26, nz=.85, skirt='thin')
towed('fh-88', 11.0, 'jungle', 6.8, .11, wr=.6, trail=4.6, spread=22, jacket=.4, apu=True)

# ================= 圖鑑補完：戰車砲與機砲（獨立組件） =================
import math as _m
def _cradle(x0, r, m='army', h=None):
    """Compact trunnion cradle and pedestal under a standalone gun at x0."""
    h = h or r * 3.4
    cyl((x0, 0, -h), (x0, 0, -r * 1.3), r * 1.9, 'gun', r * 2.6, n=26); box(x0, 0, -h - r * .3, r * 6.5, r * 6.5, r * .6, 'gun')
    [box(x0, s * r * 1.8, -r * .4, r * 1.2, r * .5, r * 1.6, m) for s in S2]  # trunnion arms
    cyl((x0 - r * .2, -r * 2.4, -r * .2), (x0 - r * .2, r * 2.4, -r * .2), r * .5, 'gun', n=14)  # trunnion axle

def tankgun(l, cal, breech=.6, mb=0, evac=0, sleeve=0, m='army', bm=None, el=4):
    """Standalone tank / anti-tank gun: breech block, cradle, barrel with optional thermal sleeve,
       bore evacuator (fraction along the tube from the trunnion) and muzzle brake (1 double, 2 multi-baffle, 3 single)."""
    r = cal / 2; bm = bm or m; xb = -l / 2
    box(xb + breech * .5, 0, 0, breech, r * 3.8, r * 3.8, 'gun')  # breech block
    box(xb - .05, 0, 0, .1, r * 2.8, r * 3.0, 'steel'); cyl((xb + breech * .34, 0, 0), (xb + breech * .34 + .05, 0, 0), r * 1.5, 'black', n=16)
    x0 = xb + breech; _cradle(x0 + l * .06, r)
    with at(x0, 0, 0, pitch=el):
        d = l - breech
        [cyl((0, s * r * 1.5, r * .25), (d * .3, s * r * 1.3, r * .25), r * .4, 'gun', n=12) for s in S2]  # recoil cylinders
        box(d * .12, 0, r * 1.5, d * .24, r * 1.1, r * .45, 'gun')  # recoil guard
        if sleeve: cyl((0, 0, 0), (d * .55, 0, 0), r * 1.5, bm, r * 1.4, n=22)  # thermal sleeve
        cyl((0, 0, 0), (d - (r if mb else 0), 0, 0), r, bm, r * .88, n=18)  # tube
        if evac: cyl((d * evac - r * 1.3, 0, 0), (d * evac + r * 1.3, 0, 0), r * 1.8, bm, n=22)  # bore evacuator
        if mb == 1: brake(d, 0, r, double=True)
        elif mb == 2:
            cyl((d - r * 5, 0, 0), (d, 0, 0), r * 1.7, 'gun', n=18); [cyl((d - r * 5 + i * r * .7 - .02, 0, 0), (d - r * 5 + i * r * .7 + .02, 0, 0), r * 2.0, 'steel', n=18) for i in range(6)]
        elif mb == 3: brake(d, 0, r, double=False)
        cyl((d - .01, 0, 0), (d + .02, 0, 0), r * .55, 'black', n=14)

def autocannon(l, cal, barrels=1, feed=1, mbrake=0, gatling=0, m='gun', spacing=None, recv=.34):
    """Standalone autocannon: receiver, barrel(s), ammo feed / drive. gatling: rotating cluster of barrels."""
    r = cal / 2; xb = -l / 2; sp = spacing or r * 3.2
    box(xb + l * recv * .5, 0, 0, l * recv, r * 4.5, r * 4.5, m)  # receiver
    box(xb - .04, 0, 0, .08, r * 4, r * 4, 'steel')
    x0 = xb + l * recv
    if gatling:
        cyl((x0 - l * .12, 0, 0), (x0, 0, 0), r * 2.6, 'gun', r * 1.6, n=20)  # rotor housing
        for k in range(barrels):
            a = k * _m.tau / barrels; y, z = r * 1.7 * _m.cos(a), r * 1.7 * _m.sin(a)
            cyl((x0 - l * .1, y, z), (l / 2, y, z), r, 'steel', n=8); cyl((l / 2 - .01, y, z), (l / 2 + .02, y, z), r * .5, 'black', n=8)
        cyl((l / 2 - r * 2, 0, 0), (l / 2, 0, 0), r * 2.2, 'gun', n=18)  # muzzle clamp
    else:
        for k in range(barrels):
            y = (k - (barrels - 1) / 2) * sp
            cyl((x0 - l * .04, y, 0), (l / 2 - (r * 2 if mbrake else 0), y, 0), r, 'steel', r * .92, n=12)
            if mbrake: cyl((l / 2 - r * 3.5, y, 0), (l / 2, y, 0), r * 1.5, 'gun', n=12); [box(l / 2 - r * 3.5 + i * r * 1.8, y, 0, .02, r * 2.8, r * 1.2, 'steel') for i in range(2)]
            cyl((l / 2 - .01, y, 0), (l / 2 + .02, y, 0), r * .5, 'black', n=10)
    if feed: box(xb + l * recv * .5, r * 2.8, r * .4, l * recv * .8, r * 1.8, r * 2.4, m)  # feed / drive
    _cradle(xb + l * recv * .7, r * 1.4, h=r * 5.5)

# ---- tank & anti-tank guns ----
tg = lambda i, l, cal, **k: model(i, l * 1.12, az=-50, el=12)(lambda: tankgun(l, cal, **k))
tg('2a20', 6.05, .115, evac=.5, breech=.72)
tg('2a46', 6.0, .125, evac=.5, breech=.72)
tg('2a82', 7.0, .125, breech=.74, sleeve=1)
tg('2a70', 4.0, .10, breech=.5)
tg('2a28', 2.2, .073, breech=.42, m='army')
tg('d-10', 5.61, .10, evac=.8, mb=0)
tg('f-34-gun', 3.16, .0762, breech=.5)
tg('d-56t', 3.4, .0762, mb=2, breech=.46)
tg('l7-gun', 5.46, .105, evac=.55)
tg('l11', 6.6, .12, evac=.5)
tg('l30', 6.6, .12, sleeve=1)
tg('rh-120', 5.28, .12, evac=.5, sleeve=1)
tg('type-10-gun', 5.3, .12, sleeve=1, evac=.5)
tg('zpt-98', 6.0, .125, evac=.5)
tg('cn120-26', 6.2, .12, sleeve=1)
tg('kwk-36', 4.93, .088, mb=1)
tg('kwk-40', 3.6, .075, mb=1)
tg('kwk-42', 5.25, .075, mb=1)
tg('kwk-43', 6.3, .088, mb=1)
tg('75mm-m3', 2.81, .075)
tg('76mm-m1', 3.8, .0762, mb=3)
tg('90mm-m3', 4.6, .09, mb=3)
tg('17-pounder', 4.2, .0762, mb=3)
tg('azp-s-60', 4.39, .057, mb=3, breech=.5, el=16)

# ---- autocannons ----
ac = lambda i, l, cal, **k: model(i, l * 1.12, az=-50, el=12)(lambda: autocannon(l, cal, **k))
ac('2a38', 3.0, .03, barrels=2, spacing=.14)
ac('2a42', 3.03, .03)
ac('2a72', 3.0, .03, recv=.3)
ac('m230', 1.68, .03, recv=.4)
ac('m242', 2.18, .025)
ac('mk44-gun', 2.4, .03)
ac('bushmaster-3', 3.2, .035)
ac('ctas-40', 2.2, .04, recv=.42)
ac('rarden', 2.44, .03, recv=.3)
ac('rh-202', 2.6, .02)
ac('kba', 2.5, .025)
ac('mk-30', 3.0, .03)
ac('m621', 2.2, .02)
ac('m811', 2.5, .02)
ac('gsh-6-23', 1.4, .023, barrels=6, gatling=1)
ac('bofors-l70', 3.5, .04, mbrake=1)

# ================= 圖鑑補完：主動防禦與反應／複合裝甲（組件） =================
PRO = dict(az=-44, el=16)
def _back(w, h, t=.12, m='army'):
    """A section of armour plate to mount add-on protection on; front face toward +X."""
    box(-t * .5, 0, 0, t, w, h, m); [box(-t, s * (w / 2 - .06), 0, t * .6, .06, h * .9, 'gun') for s in S2]

def era_grid(cols, rows, bw, bh, bt=.12, m='army', gap=.03, wedge=0, lip='gun'):
    """Explosive reactive armour: a grid of reactive boxes on a backing plate."""
    W = cols * (bw + gap) + .12; H = rows * (bh + gap) + .12; _back(W, H, m=m)
    for i in range(cols):
        for j in range(rows):
            y = (i - (cols - 1) / 2) * (bw + gap); z = (j - (rows - 1) / 2) * (bh + gap)
            if wedge:
                prism([(0, -bh / 2), (bt * 1.7, -bh / 2), (bt * .7, bh / 2), (0, bh / 2)], y - bw / 2, y + bw / 2, m)
                rings(lip, [[(0, y - bw / 2, z + bh / 2 + t_) for t_ in (0,)] for _ in (0,)]) if 0 else box(bt * .3, y, z + bh / 2, bt * .7, bw, .03, lip)
                [globals().__setitem__('_z', z)]  # noop
            else:
                box(bt * .5, y, z, bt, bw, bh, m); box(bt * 1.02, y, z, .02, bw * .9, bh * .9, lip)
    # mount in actual z: shift boxes by z already applied via center; add frame
    [box(bt * .5, s * W / 2, 0, bt, .05, H, 'gun') for s in S2]

def era_wedge(cols, rows, bw, bh, m='army', gap=.03):
    """Heavy built-in ERA (Kontakt-5 style): wedge-faced blocks."""
    W = cols * (bw + gap) + .12; H = rows * (bh + gap) + .12; _back(W, H, m=m)
    for i in range(cols):
        for j in range(rows):
            y = (i - (cols - 1) / 2) * (bw + gap); z = (j - (rows - 1) / 2) * (bh + gap)
            rings(m, [[(0, y - bw / 2, z - bh / 2), (0, y + bw / 2, z - bh / 2), (0, y + bw / 2, z + bh / 2), (0, y - bw / 2, z + bh / 2)],
                      [(.20, y - bw / 2, z - bh / 2), (.20, y + bw / 2, z - bh / 2), (.07, y + bw / 2, z + bh / 2), (.07, y - bw / 2, z + bh / 2)]])
            box(.1, y, z, .02, bw * .9, bh * .88, 'gun')

def tiles(cols, rows, tw, th, m='sand', shape='sq', bolt=1):
    """Modular applique / composite tiles bolted to a backing plate."""
    W = cols * tw + .12; H = rows * th + .12; _back(W, H, m='army')
    for i in range(cols):
        for j in range(rows):
            y = (i - (cols - 1) / 2) * tw; z = (j - (rows - 1) / 2) * th
            if shape == 'hex':
                hy = y + (th * .5 if (i % 2) else 0)
                rings(m, [[(q, hy + tw * .5 * math.cos(a), z + th * .55 * math.sin(a)) for a in (k * math.tau / 6 for k in range(6))] for q in (0, .07)])
            else:
                box(.04, y, z, .08, tw * .9, th * .9, m)
                if bolt: [box(.085, y + sy * tw * .34, z + sz * th * .34, .02, .03, .03, 'gun') for sy in S2 for sz in S2]

def aps_hardkill(tubes=2, radar=1, vert=0, box_w=.7, tl=.9, m='army', rmount='side'):
    """Hard-kill active protection: a rotating launcher with interceptor tubes and flat radar panels."""
    _back(1.4, 1.2)
    with at(.2, 0, 0):
        cyl((0, 0, -.5), (0, 0, .2), .18, 'gun', n=18)  # pedestal
        box(.1, 0, .35, .4, box_w, .4, m)  # launcher housing
        for k in range(tubes):
            off = (k - (tubes - 1) / 2) * .24
            if vert: cyl((.1, off, .45), (.1, off, .45 + tl), .1, 'gun', n=14); cyl((.1, off, .45 + tl), (.1, off, .45 + tl + .02), .07, 'black', n=12)
            else:
                with at(.1, off, .4, pitch=6): cyl((0, 0, 0), (tl, 0, 0), .11, 'gun', n=14); cyl((tl, 0, 0), (tl + .02, 0, 0), .08, 'black', n=12)
    if radar:
        for s in (S2 if radar > 1 else (1,)):
            with at(.12, s * .5, .35, yaw=s * 34): box(.05, 0, 0, .06, .34, .44, 'faced'); [box(.085, 0, -.14 + q * .07, .02, .3, .02, 'copper') for q in range(5)]

@model('kontakt-1', 1.4, **PRO)
def kontakt1(): era_grid(5, 4, .23, .14, bt=.12, gap=.04, m='army')
@model('kontakt-5', 1.5, **PRO)
def kontakt5(): era_wedge(4, 3, .3, .25, m='olive', gap=.04)
@model('chobham', 1.4, **PRO)
def chobham():
    """Composite laminate block: steel skins over ceramic and elastomer layers, the layers showing on the exposed edges."""
    layers = [('steel', .05), ('cer', .13), ('gun', .03), ('cer', .13), ('gun', .03), ('cer', .13), ('steel', .05), ('rub', .05), ('army', .12)]
    x = -sum(w for _, w in layers) / 2
    for c, w in layers:
        box(x + w / 2, 0, 0, w, 1.3, 1.05, c); x += w  # each layer a full slab; colours differ through the thickness
    [box(x - .02, y, z, .03, .06, .06, 'gun') for y in (-.42, 0, .42) for z in (-.34, .34)]  # bolt heads on the front face
@model('mexas', 1.4, **PRO)
def mexas(): tiles(4, 4, .3, .26, m='sand', shape='sq')
@model('amap', 1.4, **PRO)
def amap(): tiles(4, 4, .3, .28, m='cream', shape='hex', bolt=0)
@model('slat-armor', 1.8, az=-46, el=16)
def slat():
    """Standoff bar (slat/cage) armour: horizontal bars on brackets."""
    _back(1.6, 1.2, m='army')
    for j in range(9): z = (j - 4) * .14; cyl((.34, -.78, z), (.34, .78, z), .02, 'gun', n=8)
    [cyl((0, s * .7, 0), (.36, s * .7, 0), .025, 'gun', n=8) for s in S2]; [box(.18, y, .0, .04, .04, 1.1, 'gun') for y in (-.4, .4)]
@model('trophy', 1.6, **PRO)
def trophy(): aps_hardkill(tubes=1, radar=2, box_w=.8, tl=.5, m='army')
@model('arena', 1.8, az=-44, el=22)
def arena():
    """Arena: a curved rack of vertical launch silos round the turret with a radar on top."""
    _back(1.8, .5, m='army')
    for k in range(9):
        a = -.9 + k * .22; x, y = .3 + .1 * math.cos(a), 1.4 * math.sin(a) * .5
        cyl((x, y, .0), (x, y, .5), .1, 'gun', n=12); cyl((x, y, .5), (x, y, .52), .07, 'black', n=10)
    box(.3, 0, .78, .4, .5, .3, 'gun'); box(.52, 0, .78, .04, .42, .24, 'faced')  # radar
@model('drozd', 1.4, **PRO)
def drozd():
    """Drozd: side banks of short forward-firing mortar tubes."""
    _back(1.2, .8)
    box(.12, 0, 0, .3, 1.0, .5, 'army')
    for k in range(4):
        y = (k - 1.5) * .24
        with at(.25, y, .05, pitch=8): cyl((0, 0, 0), (.5, 0, 0), .08, 'gun', n=12); cyl((.5, 0, 0), (.52, 0, 0), .06, 'black', n=10)
@model('iron-fist', 1.3, **PRO)
def ironfist(): aps_hardkill(tubes=2, radar=1, box_w=.5, tl=.8, m='sand')
@model('quick-kill', 1.4, **PRO)
def quickkill(): aps_hardkill(tubes=4, radar=1, vert=1, box_w=.6, tl=.7, m='army')
@model('strikeshield', 1.4, **PRO)
def strikeshield():
    """AMAP-ADS: very flat hard-kill modules with embedded sensors, close to the hull."""
    _back(1.4, 1.1, m='gun')
    for i in range(3):
        for j in range(3):
            y = (i - 1) * .42; z = (j - 1) * .34; box(.07, y, z, .14, .38, .3, 'stealth'); box(.145, y, z, .02, .3, .22, 'steel')
            box(.15, y - .14, z - .1, .02, .05, .05, 'screen')  # sensor dot
@model('muss', 1.2, **PRO)
def muss():
    """MUSS soft-kill: a warning-sensor head and a bank of multispectral grenade launchers."""
    _back(1.0, .9)
    box(.1, 0, .35, .3, .5, .4, 'army')  # sensor head
    for k in range(4): a = k * math.tau / 4 + .4; box(.26, .2 * math.cos(a), .35 + .18 * math.sin(a), .06, .1, .1, 'glass')
    for k in range(4): y = (k - 1.5) * .18; cyl((.12, y, -.15), (.34, y, -.05), .045, 'gun', n=10)  # launchers
@model('shtora', 1.3, **PRO)
def shtora():
    """Shtora-1: two infrared dazzler emitters and laser-warning receivers."""
    _back(1.2, .6, m='army')
    for s in S2:
        with at(.12, s * .42, .1): cyl((0, 0, 0), (.22, 0, 0), .16, 'gun', n=18); cyl((.22, 0, 0), (.26, 0, 0), .15, 'red', n=18); cyl((.26, 0, 0), (.27, 0, 0), .12, 'orange', n=16)
    for s in S2: box(.1, s * .16, .34, .12, .12, .14, 'gun'); box(.17, s * .16, .34, .02, .08, .1, 'glass')  # laser warning receivers
