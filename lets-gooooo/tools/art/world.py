"""Aircraft, helicopters and drones from around the world, one line per type. Lengths along the body are fractions of the length measured from the nose; everything else is in metres."""
import math
from land_air import *
import land_air as la, kit
import strike, modern  # their models are reused by like()

def like(ids, base, size, paint={}, extra=None, plat=None, **v):
    """Same airframe as an existing model: scaled to `size`, repainted, with optional extra parts."""
    m = {**strike.MODELS, **modern.MODELS, **MODELS}[base]
    def fn():
        with at(s=size / m['size']): m['fn']()
        for a, b in paint.items():
            if a in kit.BUF: p, q = kit.BUF.pop(a); o = kit.BUF.setdefault(b, ([], [])); n = len(o[0]); o[0].extend(p); o[1].extend([n + i for i in f] for f in q)
        extra and extra()
    model(ids, size, plat=plat, **{**dict(side=m['side'], az=m['az'], el=m['el'], air=m['air']), **v})(fn)

def store(kind, x, y, z, l, r=None):
    if kind == 'a': aam(x, y, z, l, 'white', r or .08)
    elif kind == 't': tank(x, y, z, l, r or .28, 'jet')
    elif kind == 'b': bodyat(y, [(x + l / 2, .03, .03, z), (x + l * .28, r or .18, r or .18, z), (x - l * .2, r or .18, r or .18, z), (x - l / 2, .06, .06, z)], 'army', 12)
    elif kind == 'c': bodyat(y, [(x + l / 2, .04, .04, z), (x + l * .4, r or .2, r or .2, z), (x - l / 2, r or .2, r or .2, z)], 'cream', 12); wing((x + l * .05, x - l * .1, y - 3 * (r or .2), z, .05), (x + l * .05, x - l * .1, y + 3 * (r or .2), z, .05), 'cream')
def jet(ids, L, W, G='jet', r=.75, h=.8, nose='r', nl=.1, nc='cream', cn=.2, cl=.13, two=0, inlet='side', ix=.36, iw=.36, ih=.55, iz=-.1, wg=(.36, .72, .66, .74), wz=0, dz=0, wt=.22, lerx=None, vg=None, tl=(.78, .95, .92, 1.0, .5), tz=0, fn=(.68, .92, .92, 1.0, 3.0), nf=1, fy=.0, cant=0, can=None, ne=1, nr=.5, ny=.55, spine=0, loads=(), belly=(), side=None, plat=None):
    X = lambda f: L * (.5 - f)
    def go():
        for _, y in belly:
            for s in S2: bodyat(s * y, [(X(.5), .85, 1.0, -1.3, 4), (X(.72), .9, 1.0, -1.2, 4), (X(.84), .8, .8, -1.0, 4)], G); bodyat(s * y, [(X(.5) + .05, .7, .82, -1.3, 4), (X(.5) - .3, .7, .82, -1.3, 4)], 'black'); nozzle(X(.835), s * y, -1.0, .78, 1.8)
        if nose == 'i':
            body([(X(0), r * .7, h * .7, 0), (X(.12), r * .9, h * .9, 0), (X(.35), r, h, 0), (X(.72), r, h, 0), (X(.96), nr * 1.12, nr * 1.12, .05)], G); cyl((X(0) - .02, 0, 0), (X(0) + .03, 0, 0), r * .58, 'black', n=26)
            if nl: body([(X(0) + nl * L, .02, .02, 0), (X(0) + nl * L * .4, r * .25, r * .25, 0), (X(0), r * .36, r * .36, 0)], 'army', 14)
        else:
            d = -.12 * h if nose == 'd' else 0
            body([(X(0), .02, .02, d), (X(nl * .5), r * .36, h * .34, d * .8), (X(nl), r * .56, h * .54, d * .4)], nc, 18)
            body([(X(nl), r * .56, h * .54, d * .4), (X(nl + .08), r * .78, h * .78, 0), (X(.33), r, h, 0), (X(.7), r * (1.0 if ne == 1 else 1.05), h * .86, 0), (X(.95), (nr * 1.12 if ne == 1 else r * .8), (nr * 1.12 if ne == 1 else h * .4), 0)], G)
        c = L * cl * (1.35 if two else 1); a = X(cn - .06); body([(a, .04, .04, h * .62), (a - c * .25, r * .5, h * .5, h * .74), (a - c * .6, r * .56, h * .7, h * .84), (a - c, r * .4, h * .5, h * .8)], 'canopy', 16); body([(a - c * .98, r * .4, h * .52, h * .78), (X(.5), r * .34, h * (.4 + spine), h * .74), (X(.78), .08, .1, h * .7)], G, 14)
        for s in S2:
            if nose != 'i' and inlet in ('side', 'dsi'): y = r + iw * .45; bodyat(s * y, [(X(ix), iw, ih, iz, 3), (X(ix + .1), iw * 1.02, ih * 1.02, iz, 3), (X(.7), iw * .7, ih * .8, iz * .5), (X(.92), .08, .1, 0)], G); bodyat(s * y, [(X(ix) + .03, iw * .8, ih * .84, iz, 3), (X(ix) - .2, iw * .8, ih * .84, iz, 3)], 'black')
            if inlet == 'under': y = max(r * .95, ny); bodyat(s * y, [(X(ix), iw, ih, iz - .35, 4), (X(.7), iw * 1.02, ih, iz - .2, 4), (X(.93), nr * 1.1, nr * 1.1, 0)], G); bodyat(s * y, [(X(ix) + .03, iw * .8, ih * .8, iz - .35, 4), (X(ix) - .2, iw * .8, ih * .8, iz - .35, 4)], 'black')
            for k in ((0,) if ne == 1 and s > 0 else (s,) if ne == 2 else ()): nozzle(X(.94), k * ny, .02, nr, L * .055)
            for q in range(1 if nf == 2 or s > 0 else 0):
                y = s * fy if nf == 2 else 0; b, e = (X(fn[0]), X(fn[1]), y, h * (.3 if nf == 2 else .6), .16), (X(fn[2]), X(fn[3]), y + (s * cant if nf == 2 else 0), h * .3 + fn[4], .06); fin(b, e, G)
            if tl: wing((X(tl[0]), X(tl[1]), s * (.03 if tz > h * 1.5 else r * .7), tz, .14), (X(tl[2]), X(tl[3]), s * W / 2 * tl[4], tz, .05), G)
            if can: wing((X(can[0]), X(can[1]), s * r * .8, can[5], .12), (X(can[2]), X(can[3]), s * can[4], can[5], .05), G)
            if lerx is not None: wing((X(lerx), X(wg[1]), s * r * .7, wz + .1, .14), (X(wg[0]), X(wg[1]), s * r * 1.7, wz + .05, .14), G)
            for q in loads: store(q[0], X(q[1]), s * q[2], q[3], *q[4:]) if q[2] or s > 0 else None
        if inlet == 'chin': body([(X(ix), r * .75, h * .45, -h * .95, 3), (X(ix + .15), r * .8, h * .5, -h * .85, 3), (X(.65), r * .7, h * .4, -h * .5, 3)], G); body([(X(ix) + .03, r * .62, h * .33, -h * .95, 3), (X(ix) - .2, r * .62, h * .33, -h * .95, 3)], 'black')
        if vg: wings((X(vg[0]), X(vg[1]), r * .8, wz, wt), (X(vg[2]), X(vg[3]), vg[4], wz, wt * .8), G); wings((X(wg[0]), X(wg[1]), vg[4] * .92, wz, wt * .7), (X(wg[2]), X(wg[3]), W / 2, wz + dz, .06), G)
        else: wings((X(wg[0]), X(wg[1]), r * .8, wz, wt), (X(wg[2]), X(wg[3]), W / 2, wz + dz, .06), G)
    model(ids, L, plat=plat, **{**AIR, **({'side': side} if side else {})})(go)

def flanker(ids, L, G='jetb', two=0, can=0, duck=0, nc='cream', fz=4.1, loads=None, thin=0):
    """Sukhoi Su-27 family: blended body, two separate nacelles, twin fins and a tail sting."""
    def go():
        k = L / 21.94
        with at(s=k):
            if duck:
                rings(G, [[(10.9 - abs(t) * 1.3 - q, t * 1.15, .25 + z) for t, z in ((-1, 0), (-.6, .16), (0, .22), (.6, .16), (1, 0), (0, -.1))] for q in (0, .3)])
                body([(10.7, .5, .1, .25), (9.4, 1.05, .45, .3, 3), (7.6, 1.2, .85, .5, 3), (5.4, 1.2, 1.0, .55, 3), (2, 1.05, .95, .5), (-4, .8, .5, .25), (-8.6, .42, .42, .25), (-10.9, .2, .2, .25)], G); body([(8.3, .1, .05, .9), (7.4, .9, .5, 1.15, 3), (6.2, 1.0, .72, 1.25, 3), (4.8, .8, .55, 1.25, 3), (2, .2, .3, 1.1)], 'canopy')
            else:
                body([(10.9, .02, .02, .2), (9.8, .4, .4, .22), (8.4, .66, .68, .3)], nc); body([(8.4, .66, .68, .3), (6.4, .8, .95, .5), (3.8, .9, 1.0, .5), (0, 1.0, .7, .35), (-4, .7, .4, .2), (-7.8, .3, .3, .2), (-9.8, .16, .16, .2)], G); e = 0 if two else 1.1
                body([(8.0, .05, .05, .9), (7.1, .46, .5, 1.2), (5.6 + e * .3, .56, .74, 1.35), (3.6 + e, .44, .56, 1.3), (1.0 + e, .1, .2, 1.0)], 'canopy'); e and body([(4.9, .4, .5, 1.2), (2.0, .4, .45, 1.0), (-3, .2, .25, .6)], G)
            for s in S2:
                rings(G, [[(3.0, s * .75, .1), (3.0, s * 1.95, .1), (2.4, s * 1.95, -1.15), (2.4, s * .75, -1.15)], [(-2, s * .7, .2), (-2, s * 1.9, .2), (-2, s * 1.85, -.9), (-2, s * .75, -.9)], [(-7.4, s * .75, .3), (-7.4, s * 1.85, .3), (-7.4, s * 1.8, -.6), (-7.4, s * .8, -.6)]])
                rings('black', [[(3.04, s * .86, 0), (3.04, s * 1.85, 0), (2.46, s * 1.85, -1.05), (2.46, s * .86, -1.05)], [(2.9, s * .86, 0), (2.9, s * 1.85, 0), (2.3, s * 1.85, -1.05), (2.3, s * .86, -1.05)]])
                nozzle(-7.3, s * 1.3, -.12, .6, 1.4); wing((7.4, -2.4, s * .7, .42, .16), (2.2, -2.6, s * 1.9, .3, .2), G); fin((-3.8, -7.2, s * 2.1, .4, .2), (-6.8, -8.2, s * 2.1, fz, .08), G); wing((-5.6, -8.4, s * 2.1, 0, .16), (-8.4, -9.6, s * 4.9, -.05, .06), G)
                can and wing((4.6, 3.2, s * 1.1, .5, .12), (3.0, 2.5, s * 3.1, .5, .05), G)
                for q in loads or (('a', -2.2, 7.3, .1, 2.9), ('a', -1.4, 5.6, -.4, 3.6, .11), ('a', -.6, 4.0, -.55, 3.6, .11)): store(q[0], q[1], s * q[2], *q[3:]) if q[2] or s > 0 else None
            wings((2.4, -4.0, 1.8, .3, .32), (-2.4, -4.2, 7.3, .14, .08), G)
    model(ids, L, **AIR)(go)

def big(ids, L, W, G='jet', r=1.7, h=None, zt=.9, wz=0, wg=(.34, .5, .52, .58), wt=.8, dz=0, tl=(.86, .95, .94, .99, .36), tz=.8, fh=6, fnx=(.78, .93, .93, 1.0), ttail=0, eng=(), nose='c', dome=None, root=None, pods=(), extra=None, bub=0, sweep2=None, vg=None, delta=0):
    """Bombers, airliner-sized aircraft, propeller transports. eng: (kind, y, x offset ahead of the wing, radius, length); kind 'j' = jet pod, 'p' = propeller."""
    X = lambda f: L * (.5 - f); h_ = h or r
    def lead(y): t = min(1, (y - r * .6) / (W / 2 - r * .6)); return X(wg[0]) + (X(wg[2]) - X(wg[0])) * t, wz + dz * t
    def go():
        body([(X(0), r * .1, h_ * .1, -h_ * .2), (X(.012), r * .45, h_ * .45, -h_ * .16), (X(.045), r * .82, h_ * .84, -h_ * .05), (X(.1), r, h_, 0), (X(.6), r, h_, 0), (X(.8), r * .72, h_ * .72, h_ * zt * .3), (X(.985), r * .18, h_ * .24, h_ * zt * .75)], G, 26)
        if nose == 'g': body([(X(0) + .06, r * .1, h_ * .1, -h_ * .2), (X(.012) + .05, r * .5, h_ * .5, -h_ * .16), (X(.035), r * .77, h_ * .78, -h_ * .08)], 'glass', 26)
        if nose == 'r': body([(X(0) + .06, r * .1, h_ * .1, -h_ * .2), (X(.012) + .05, r * .5, h_ * .5, -h_ * .16), (X(.035), r * .77, h_ * .78, -h_ * .08)], 'cream', 26)
        def at_(f):  # half width, half height, centre z of the nose at fraction f
            P = [(0, .1, .1, -.2), (.012, .45, .45, -.16), (.045, .82, .84, -.05), (.1, 1, 1, 0)]
            for (a, *p), (b, *q) in zip(P, P[1:]):
                if f <= b: return [u + (v - u) * (f - a) / (b - a) for u, v in zip(p, q)]
        def arc(f, a0, a1): w, t, c = at_(f); A = [math.radians(a0 + (a1 - a0) * k / 8) for k in range(9)]; return [(X(f), r * w * m * math.cos(q), h_ * (c + t * m * math.sin(q))) for m, B in ((1.05, A), (.8, A[::-1])) for q in B]
        rings('glass', [arc(.03, 40, 140), arc(.045, 24, 156), arc(.062, 30, 150)])
        if vg: wings((X(vg[0]), X(vg[1]), r * .6, wz, wt), (X(vg[2]), X(vg[3]), vg[4], wz, wt * .7), G); wings((X(wg[0]), X(wg[1]), vg[4] * .92, wz, wt * .6), (X(wg[2]), X(wg[3]), W / 2, wz + dz, wt * .2), G)
        else: wings((X(wg[0]), X(wg[1]), r * .6, wz, wt), (X(wg[2]), X(wg[3]), W / 2, wz + dz, wt * .22), G)
        top = h_ * .7 + fh; fin((X(fnx[0]), X(fnx[1]), 0, h_ * .6, wt * .7), (X(fnx[2]), X(fnx[3]), 0, top, wt * .3), G)
        if tl: z = top - .1 if ttail else tz; wings((X(tl[0]), X(tl[1]), .15, z, wt * .4), (X(tl[2]), X(tl[3]), W / 2 * tl[4], z + (0 if ttail else .2), wt * .16), G)
        for s in S2:
            for kd, y, dx, er, el in eng:
                x, z = lead(y); z -= er * (1.35 if wz >= 0 and kd == 'j' else .1 if kd == 'p' else 1.2); x += dx
                bodyat(s * y, [(x, er * .84, er * .84, z), (x - el * .2, er, er, z), (x - el * .7, er * .86, er * .86, z), (x - el, er * .55, er * .55, z)], G if kd != 'jw' else 'white', 20)
                if kd == 'p': prop(x + .3, s * y, z, er * 3.2, 4)
                else: cyl((x + .03, s * y, z), (x - .1, s * y, z), er * .7, 'black', n=22); cyl((x - el + .05, s * y, z), (x - el - .15, s * y, z), er * .45, 'gun', n=16); fin((x - el * .35, x - el * .95, s * y, z + er * .6, wt * .2), (x - el * .6, x - el * 1.1, s * y, z + er * 1.7, wt * .2), G)
            if root: bodyat(s * (r + root * .55), [(X(.3), root, root * 1.1, -.05), (X(.4), root * 1.1, root * 1.15, -.1), (X(.6), root * .9, root * .9, -.05), (X(.67), root * .55, root * .55, 0)], G); bodyat(s * (r + root * .6), [(X(.3) + .05, root * .72, root * .8, -.05), (X(.3) - .3, root * .72, root * .8, -.05)], 'black'); cyl((X(.665), s * (r + root * .55), 0), (X(.68), s * (r + root * .55), 0), root * .5, 'gun', n=18)
            for x, y, l, pr, m in pods: bodyat(s * y, [(X(x) + l / 2, .05, .05, wz - pr), (X(x) + l * .3, pr, pr, wz - pr), (X(x) - l * .3, pr, pr, wz - pr), (X(x) - l / 2, .05, .05, wz - pr)], m, 14)
        if dome: x, dr, dz_ = dome; cyl((X(x), 0, dz_), (X(x), 0, dz_ + dr * .14), dr, 'cream', dr * .92, n=48); cyl((X(x), 0, dz_ - dr * .12), (X(x), 0, dz_), dr * .92, 'cream', dr, n=48); [tube([(X(x) + dr * k, s * r * .5, h_ * .85), (X(x), s * r * .3, dz_)], .16, G) for k in (.3, -.4) for s in S2]
        extra and extra(X)
    model(ids, L, **AIR)(go)

# ---------- fighters and attack aircraft ----------
A2 = lambda x, y, l=2.9, z=-.35: ('a', x, y, z, l)
like('j-7', 'mig-21', 14.88, {'metal': 'jet', 'desert': 'jet'})
jet('j-8', 21.39, 9.34, 'jet', r=.72, h=.85, ne=2, nr=.45, ny=.48, ix=.36, iw=.34, ih=.6, wg=(.42, .78, .74, .79), tl=(.8, .93, .93, .98, .62), tz=-.25, fn=(.66, .93, .9, 1.0, 3.3), loads=(A2(.62, 3.0), A2(.6, 2.0), ('t', .55, 0, -1.15, 5, .3)))
flanker('su-27', 21.9, 'jetb'); flanker('j-11', 21.9, 'jet', nc='jetd', fz=4.2); flanker('j-15', 22.28, 'roc', can=1, nc='jetd', loads=(('a', -2.2, 7.2, .1, 2.8), ('c', -1.2, 4.6, -.6, 5.0, .2)))
flanker('j-16', 21.9, 'jetd', two=1, nc='jetd', loads=(('a', -2.2, 7.2, .1, 2.8), ('a', -1.2, 5.4, -.45, 3.9, .12), ('c', -.8, 3.7, -.7, 4.6, .2))); flanker('su-33', 21.19, 'jetb', can=1, nc='white')
flanker('su-34', 23.34, 'jetb', can=1, duck=1, loads=(('a', -2.2, 7.3, .1, 2.9), ('b', -1.0, 5.4, -.5, 2.8, .2), ('b', -.8, 3.8, -.6, 3.2, .24))); flanker('su-35', 21.9, 'jetd', nc='jetd', fz=3.9)
jet('j-20', 21.2, 13.01, 'stealth', r=1.0, h=.95, nc='stealth', nl=.12, cn=.2, cl=.17, inlet='side', ix=.33, iw=.5, ih=.6, iz=-.15, wg=(.42, .87, .74, .85), wt=.24, tl=None, can=(.3, .43, .43, .47, 3.6, .3), fn=(.8, .93, .9, .98, 2.2), nf=2, fy=1.5, cant=.9, ne=2, nr=.55, ny=.62)
jet('j-35', 17.3, 11.5, 'stealth', r=.9, h=.85, nc='stealth', nl=.12, ix=.32, iw=.45, ih=.6, wg=(.4, .78, .66, .72), tl=(.78, .95, .93, 1.0, .66), fn=(.68, .88, .85, .93, 2.3), nf=2, fy=1.35, cant=.9, ne=2, nr=.47, ny=.55, lerx=.24)
jet('jh-7', 22.32, 12.8, 'roc', r=.8, h=1.0, nc='jetd', two=1, ix=.34, iw=.38, ih=.7, wg=(.4, .62, .64, .74), wz=.75, dz=-.5, wt=.3, tl=(.76, .92, .92, 1.0, .6), fn=(.66, .92, .92, 1.0, 3.7), ne=2, nr=.48, ny=.52, loads=(A2(.66, 6.3, 2.7, .3), ('c', .56, 3.4, -.05, 5.2, .2), ('t', .55, 0, -1.4, 5.6, .34)))
jet('q-5', 15.65, 9.68, 'jet', r=.62, h=.7, nc='jet', nl=.1, cn=.24, ix=.29, iw=.3, ih=.5, wg=(.34, .58, .72, .8), tl=(.78, .9, .94, 1.0, .52), fn=(.66, .9, .92, 1.0, 2.7), ne=2, nr=.38, ny=.4, loads=(('t', .58, 2.6, -.6, 3.4, .25), ('b', .55, .5, -.95, 2.0, .17)))
jet('su-7', 16.8, 9.31, 'metal', r=.75, h=.78, nose='i', nl=.05, cn=.22, wg=(.38, .62, .75, .83), tl=(.78, .9, .95, 1.0, .5), fn=(.66, .9, .94, 1.0, 2.9), nr=.55, loads=(('t', .52, .5, -1.05, 4.6, .3), ('b', .62, 2.4, -.45, 2.2, .18)))
jet('su-15', 19.56, 9.43, 'metal', r=.72, h=.8, nc='army', nl=.12, ix=.34, iw=.38, ih=.62, wg=(.4, .78, .76, .82), tl=(.82, .93, .95, 1.0, .56), tz=-.1, fn=(.68, .93, .93, 1.0, 3.2), ne=2, nr=.46, ny=.5, loads=(('a', .64, 3.4, -.45, 4.0, .14), ('t', .6, .5, -1.05, 4.0, .26)))
like('su-17', '_su-22', 19.02)
jet('su-25', 15.53, 14.36, 'jungle', r=.6, h=.85, nose='d', nl=.08, nc='jungle', cn=.2, cl=.1, ix=.32, iw=.42, ih=.5, iz=.15, wg=(.38, .6, .48, .57), wz=.55, dz=-.4, wt=.3, tl=(.82, .95, .88, .96, .32), tz=.35, fn=(.72, .92, .88, .97, 3.0), ne=2, nr=.4, ny=1.05, loads=(('t', .5, 2.4, -.15, 4.4, .28), ('b', .52, 3.6, -.1, 1.8, .2), ('b', .52, 4.7, -.12, 1.8, .2), ('a', .52, 6.0, -.1, 2.1)))
jet('su-57', 20.1, 14.1, 'jetb', r=1.05, h=.8, nc='jetd', nl=.1, inlet='under', ix=.36, iw=.6, ih=.5, ny=1.5, wg=(.36, .78, .7, .77), wt=.26, tl=(.76, .92, .95, 1.0, .74), fn=(.72, .88, .86, .94, 1.9), nf=2, fy=1.9, cant=.8, ne=2, nr=.6, lerx=.2)
jet('mig-15', 10.1, 10.09, 'metal', r=.68, h=.76, nose='i', nl=0, cn=.26, cl=.16, wg=(.3, .58, .7, .84), wz=-.05, dz=-.25, tl=(.86, .97, 1.0, 1.05, .37), tz=2.0, fn=(.58, .9, .93, 1.08, 2.4), nr=.42, loads=(('t', .5, 2.7, -.45, 2.8, .2),))
like('mig-25', 'mig-31', 23.82, {'jetb': 'jet', 'jetd': 'jet'}); like('mig-27', 'mig-23', 17.08, {'desert': 'jungle', 'cream': 'jungle'})
jet('mig-29', 17.32, 11.36, 'jetb', r=.72, h=.85, nc='cream', inlet='under', ix=.4, iw=.45, ih=.55, ny=1.05, wg=(.42, .7, .62, .7), wt=.24, tl=(.78, .93, .95, 1.02, .68), fn=(.66, .86, .86, .95, 2.9), nf=2, fy=1.55, cant=.25, ne=2, nr=.5, lerx=.24, loads=(A2(.6, 4.4), A2(.58, 3.4), ('a', .56, 2.4, -.5, 4.0, .11), ('t', .6, 0, -1.1, 4.2, .33)))
def _yak28(X):
    for s in S2: bodyat(s * 2.9, [(X(.3), .42, .5, -.35), (X(.4), .5, .56, -.35), (X(.62), .48, .5, -.3), (X(.76), .36, .36, -.25)], 'metal'); cyl((X(.3) + .03, s * 2.9, -.35), (X(.3) - .1, s * 2.9, -.35), .36, 'black', n=20); aam(X(.52), s * 4.7, -.5, 3.8, 'white', .13)
big('yak-28', 21.6, 12.5, 'metal', r=.62, h=.72, wz=.35, wg=(.36, .6, .56, .66), wt=.3, dz=-.3, tl=(.86, .95, .97, 1.02, .4), tz=1.4, fh=2.5, fnx=(.7, .92, .92, 1.0), nose='r', extra=_yak28)
jet('yak-38', 16.37, 7.32, 'ednavy', r=.72, h=.85, nc='ednavy', nl=.1, cn=.17, cl=.1, ix=.26, iw=.32, ih=.65, wg=(.4, .62, .62, .72), wz=.1, dz=-.25, tl=(.78, .92, .92, 1.0, .5), fn=(.68, .9, .92, 1.02, 2.4), nr=.36, spine=.25, loads=(('b', .55, 2.2, -.5, 2.6, .18), ('a', .56, 3.0, -.4, 2.1)))
like('f-2', 'f-16c', 15.52, {'jet': 'ednavy', 'jetd': 'jetd'})
jet('f-1', 17.86, 7.88, 'jungle', r=.6, h=.78, nc='black', nl=.12, ix=.36, iw=.3, ih=.48, wg=(.42, .64, .62, .67), wz=.6, dz=-.4, tl=(.78, .92, .9, .98, .6), fn=(.68, .88, .88, .96, 3.0), ne=2, nr=.36, ny=.4, loads=(('c', .54, 2.0, -.2, 4.0, .18), A2(.56, 3.95, 2.8, .2), ('t', .55, 0, -1.1, 4.4, .28)))
jet('kf-21', 16.9, 11.2, 'jetd', r=.85, h=.85, nc='jetd', ix=.36, iw=.42, ih=.55, wg=(.42, .74, .64, .7), tl=(.78, .94, .92, 1.0, .64), fn=(.68, .87, .85, .93, 2.4), nf=2, fy=1.35, cant=.8, ne=2, nr=.46, ny=.55, lerx=.26, loads=(A2(.58, 5.4, 2.9, .0), A2(.56, 3.6)))
jet('fa-50', 13.14, 9.45, 'jet', r=.58, h=.72, nc='jetd', two=1, ix=.36, iw=.3, ih=.45, wg=(.42, .72, .62, .7), tl=(.78, .94, .92, 1.0, .58), fn=(.66, .88, .88, .96, 2.9), nr=.44, lerx=.26, loads=(A2(.6, 4.72, 2.8, .05), ('b', .56, 2.8, -.45, 2.2, .16), ('t', .56, 0, -1.0, 4.2, .28)))
jet('tejas', 13.2, 8.2, 'jet', r=.6, h=.75, nc='jetd', ix=.34, iw=.3, ih=.5, wg=(.36, .86, .8, .88), wt=.24, tl=None, fn=(.6, .92, .88, .97, 2.7), nr=.45, loads=(A2(.68, 3.3), ('t', .6, 1.8, -.5, 4.0, .26), ('t', .58, 0, -1.0, 3.6, .26)))
big('vulcan', 29.59, 30.3, 'nato', r=1.45, wg=(.24, .82, .78, .88), wt=1.5, tl=None, fh=5.2, fnx=(.74, .94, .92, 1.0), nose='c', extra=lambda X: [(box(X(.255), s * 3.0, 0, .5, 2.2, .9, 'black'), [cyl((X(.8), s * y, .1), (X(.86), s * y, .1), .5, 'gun', n=18) for y in (2.4, 3.9)]) for s in S2])
# ---------- bombers, patrol, transport ----------
for i, G in (('tu-16', 'metal'), ('h-6', 'jet')): big(i, 34.8, 33, G, r=1.25, wg=(.3, .5, .6, .67), wt=.7, dz=-.5, tl=(.84, .94, .95, 1.0, .36), fh=5.4, fnx=(.74, .92, .93, 1.0), nose='g' if i == 'tu-16' else 'r', root=1.05, pods=((.62, 7.0, 6, .5, G),) + (() if i == 'tu-16' else ((.45, 5.0, 6.6, .32, 'white'), (.5, 9.0, 6.6, .32, 'white'))), zt=.7)
big('tu-22', 41.6, 23.17, 'metal', r=1.15, wg=(.42, .66, .7, .77), wt=.6, tl=(.84, .95, .96, 1.0, .42), tz=-.2, fh=6.2, fnx=(.72, .92, .92, 1.0), nose='c', zt=.4, pods=((.72, 5.6, 7, .5, 'metal'),), extra=lambda X: [(bodyat(s * 1.55, [(X(.72), .8, .85, 1.7), (X(.8), .95, .95, 1.7), (X(.93), .85, .85, 1.7)], 'metal'), cyl((X(.72) + .04, s * 1.55, 1.7), (X(.72) - .2, s * 1.55, 1.7), .66, 'black', n=22), nozzle(X(.925), s * 1.55, 1.7, .78, 2.2)) for s in S2])
jet('tu-128', 30.06, 17.53, 'metal', r=1.0, h=1.1, nc='army', nl=.1, cn=.17, cl=.09, two=1, ix=.36, iw=.6, ih=.85, wg=(.4, .62, .64, .74), wz=.1, wt=.4, tl=(.82, .93, .95, 1.0, .5), tz=-.1, fn=(.66, .9, .92, 1.0, 4.4), ne=2, nr=.6, ny=.66, loads=(('a', .56, 5.2, -.6, 5.4, .16), ('a', .53, 3.6, -.6, 5.4, .16)))
like('tu-142', 'tu-95', 53.08, {'metal': 'jet'})
jet('tu-160', 54.1, 55.7, 'cream', r=1.5, h=1.6, nc='cream', nl=.07, cn=.12, cl=.05, inlet='none', wg=(.46, .56, .66, .7), vg=(.22, .72, .46, .68, 9.6), wt=1.0, tl=(.8, .9, .92, .97, .24), tz=5.2, fn=(.7, .92, .9, .99, 9), ne=2, nr=.8, ny=2.7, belly=((-1, 2.6), (-1, 4.4)))
big('il-28', 17.65, 21.45, 'jet', r=.82, wg=(.32, .5, .38, .48), wt=.45, tl=(.84, .95, .92, .99, .34), tz=1.1, fh=3.8, fnx=(.72, .92, .9, 1.0), nose='g', zt=.6, eng=(('j', 3.4, 1.6, .62, 6.0),), pods=((.42, 10.5, 3.6, .32, 'jet'),))
big('il-38', 40.19, 37.4, 'jet', r=1.65, wg=(.29, .42, .33, .39), wt=.7, dz=1.0, wz=-.9, tl=(.89, .97, .93, .99, .32), tz=.9, fh=5.2, fnx=(.77, .93, .9, .98), eng=(('p', 5.0, 2.6, .62, 6.0), ('p', 10.2, 2.4, .62, 5.4)), extra=lambda X: (cyl((X(1.0) + 2, 0, 1.4), (X(1.0) - 3.2, 0, 1.4), .3, 'jet', .16, n=12), sph(X(.17), 0, -1.6, 1.2, 'cream', .9)))
for i, G, d in (('il-76', 'jet', None), ('kj-2000', 'jet', (.6, 7.0, 6.2)), ('y-20', 'navyd', None)): big(i, 46.6 if i != 'y-20' else 47, 50.5 if i != 'y-20' else 50, G, r=2.4 if i != 'y-20' else 2.7, wz=2.0, dz=-1.3, wg=(.33, .5, .5, .57), wt=1.1, tl=(.88, .97, .96, 1.01, .34), ttail=1, fh=7.4, fnx=(.79, .94, .92, 1.0), eng=(('j', 6.6, 2.2, 1.05, 5.4), ('j', 11.2, 2.0, 1.05, 5.4)), nose='g' if i == 'il-76' else 'r', dome=d, extra=lambda X: [bodyat(s * 2.3, [(X(.38), .3, .5, -1.8), (X(.44), 1.0, 1.0, -1.8), (X(.58), 1.0, 1.0, -1.8), (X(.66), .3, .5, -1.7)], 'jet') for s in S2])
big('p-1', 38, 35.4, 'ednavy', r=1.9, wz=-.8, dz=1.3, wg=(.34, .5, .54, .59), wt=.9, tl=(.87, .96, .95, 1.0, .36), fh=6.6, fnx=(.76, .93, .92, 1.0), eng=(('j', 5.0, 1.6, .75, 3.4), ('j', 9.0, 1.5, .75, 3.4)), extra=lambda X: cyl((X(.98), 0, 1.6), (X(1.0) - 2.6, 0, 1.7), .26, 'ednavy', .16, n=12))
big('c-2', 43.9, 44.4, 'jetb', r=2.4, wz=1.9, dz=-1.0, wg=(.34, .5, .52, .58), wt=1.0, tl=(.88, .97, .96, 1.01, .36), ttail=1, fh=7.2, fnx=(.79, .94, .92, 1.0), eng=(('j', 7.0, 3.0, 1.6, 6.4),), extra=lambda X: [bodyat(s * 2.3, [(X(.36), .3, .5, -1.7), (X(.42), .9, 1.0, -1.7), (X(.56), .9, 1.0, -1.7), (X(.62), .3, .5, -1.6)], 'jetb') for s in S2])
big('kj-500', 36, 38, 'jet', r=1.9, wz=1.6, wg=(.36, .5, .4, .47), wt=.9, tl=(.88, .97, .93, 1.0, .32), tz=1.6, fh=7.0, fnx=(.76, .94, .92, 1.0), eng=(('p', 5.2, 2.4, .7, 5.4), ('p', 10.4, 2.0, .7, 5.0)), nose='r', dome=(.52, 4.0, 4.4))
jet('gripen', 14.1, 8.4, 'jet', r=.6, h=.75, nc='jetd', nl=.12, cn=.21, ix=.32, iw=.3, ih=.5, wg=(.4, .84, .76, .82), tl=None, can=(.28, .4, .4, .46, 2.4, .3), fn=(.66, .94, .9, .99, 2.9), nr=.46, loads=(A2(.68, 4.25, 2.8, .0), A2(.62, 2.9, 3.6), ('t', .58, 0, -1.05, 4.2, .3)))
jet('viggen', 16.4, 10.6, 'nato', r=.75, h=.95, nc='black', nl=.1, cn=.21, ix=.28, iw=.4, ih=.62, wg=(.42, .8, .82, .9), wz=-.25, tl=None, can=(.3, .48, .46, .52, 2.75, .45), fn=(.6, .9, .92, 1.0, 3.6), nr=.62, loads=(('c', .62, 2.6, -.6, 4.4, .22), A2(.68, 3.9), ('t', .6, 0, -1.3, 5, .36)))
jet('draken', 15.35, 9.42, 'jet', r=.62, h=.75, nc='black', nl=.08, cn=.2, ix=.26, iw=.42, ih=.45, iz=0, wg=(.52, .88, .82, .9), wz=0, lerx=.28, tl=None, fn=(.58, .92, .9, 1.0, 2.6), nr=.5, spine=.1, loads=(A2(.66, 2.4), ('t', .62, .45, -.95, 3.8, .27)))
jet('lansen', 14.94, 13, 'nato', r=.72, h=.85, nc='black', nl=.08, cn=.2, cl=.14, two=1, ix=.3, iw=.26, ih=.45, wg=(.34, .58, .56, .68), wz=-.4, wt=.3, tl=(.86, .97, .97, 1.03, .34), tz=.5, fn=(.68, .92, .92, 1.0, 3.1), nr=.45, loads=(('c', .5, 3.2, -.75, 4.0, .22), ('t', .55, 0, -1.2, 4.2, .3)))
jet('tornado', 16.72, 13.91, 'jet', r=.75, h=.95, nc='jetd', nl=.12, two=1, ix=.36, iw=.42, ih=.65, wg=(.42, .58, .56, .64), wz=.55, vg=(.32, .66, .44, .64, 2.0), tl=(.74, .92, .92, 1.0, .5), fn=(.6, .9, .9, 1.0, 4.2), ne=2, nr=.44, ny=.48, loads=(('t', .5, 3.0, -.2, 5.2, .36), ('c', .56, .55, -1.2, 5.0, .24)))
jet('alpha-jet', 13.23, 9.11, 'nato', r=.58, h=.8, nc='nato', nl=.07, cn=.18, two=1, ix=.36, iw=.36, ih=.42, iz=-.15, wg=(.38, .6, .6, .68), wz=.55, dz=-.5, wt=.24, tl=(.82, .95, .94, 1.0, .47), tz=.1, fn=(.7, .9, .9, 1.0, 2.6), nr=.2, loads=(('t', .52, 2.3, -.35, 3.4, .22), ('b', .54, 3.3, -.3, 1.8, .15)))
jet('amx', 13.23, 8.87, 'jet', r=.62, h=.8, nc='jetd', nl=.09, cn=.2, cl=.12, ix=.36, iw=.3, ih=.45, iz=.1, wg=(.38, .62, .58, .67), wz=.5, dz=-.3, wt=.26, tl=(.8, .94, .92, 1.0, .58), fn=(.68, .9, .9, 1.0, 2.9), nr=.42, loads=(A2(.6, 4.45, 2.8, .2), ('b', .52, 2.6, -.25, 2.2, .18), ('t', .52, 1.7, -.5, 3.6, .25)))
like('kfir', 'dagger', 15.65, {'jetb': 'desert', 'jet': 'desert'}, lambda: [wing((3.3, 2.0, s * .8, .45, .1), (2.2, 1.6, s * 1.9, .45, .05), 'desert') for s in S2]); like('cheetah', 'mirage-iii', 15.55, {'metal': 'jet', 'jetb': 'jet'}, lambda: [wing((3.3, 2.0, s * .8, .45, .1), (2.2, 1.6, s * 1.9, .45, .05), 'jet') for s in S2])
jet('mirage-iv', 23.5, 11.85, 'nato', r=.85, h=.95, nc='cream', nl=.09, cn=.16, cl=.08, ix=.3, iw=.45, ih=.7, wg=(.36, .84, .82, .87), wt=.32, tl=None, fn=(.58, .92, .9, 1.0, 3.9), ne=2, nr=.5, ny=.55, loads=(('t', .62, 2.9, -.7, 6.4, .42), ('c', .56, 0, -1.4, 5.4, .26)))
jet('jaguar', 16.83, 8.69, 'nato', r=.6, h=.8, nose='d', nc='nato', nl=.1, cn=.22, ix=.38, iw=.32, ih=.5, wg=(.44, .64, .64, .72), wz=.7, dz=-.3, tl=(.8, .93, .92, 1.0, .52), fn=(.68, .88, .88, .97, 2.9), ne=2, nr=.36, ny=.42, loads=(('t', .54, 2.2, -.2, 4.4, .29), ('b', .56, 3.3, -.15, 2.2, .18), ('a', .56, 2.9, 1.1, 2.7)))
jet('super-tucano', 11.38, 11.14, 'jungle', r=.48, h=.68, nose='d', nc='jungle', nl=.08, cn=.3, cl=.15, two=1, inlet='none', wg=(.36, .54, .42, .52), wz=-.35, dz=.3, wt=.22, tl=(.87, .97, .91, .98, .42), tz=.3, fn=(.76, .92, .9, 1.0, 2.0), nr=.06, loads=(('b', .42, 2.0, -.75, 1.8, .16), ('b', .42, 3.0, -.7, 1.8, .16), ('b', .42, 0, -1.0, 1.8, .16)))
_st = MODELS['super-tucano']; _f = _st['fn']; _st['fn'] = lambda: (_f(), prop(5.55, 0, -.02, 1.2, 5, 'black'), [cyl((4.6, s * .42, -.05), (4.2, s * .56, -.12), .1, 'gun') for s in S2])
big('c-390', 35.2, 35.05, 'jet', r=2.0, wz=1.6, dz=-1.0, wg=(.36, .52, .5, .56), wt=.9, tl=(.88, .97, .96, 1.01, .34), ttail=1, fh=6.4, fnx=(.79, .94, .92, 1.0), eng=(('j', 5.4, 2.4, 1.1, 4.8),), extra=lambda X: [bodyat(s * 1.9, [(X(.38), .3, .4, -1.4), (X(.44), .7, .8, -1.4), (X(.58), .7, .8, -1.4), (X(.64), .3, .4, -1.3)], 'jet') for s in S2])
big('a400m', 45.1, 42.4, 'jetd', r=2.6, wz=2.1, dz=-1.2, wg=(.35, .5, .45, .52), wt=1.1, tl=(.88, .97, .95, 1.0, .4), ttail=1, fh=7.4, fnx=(.79, .94, .92, 1.0), eng=(('p', 6.6, 3.0, .75, 6.0), ('p', 12.6, 2.8, .75, 5.6)), nose='r', extra=lambda X: [bodyat(s * 2.5, [(X(.36), .3, .5, -1.8), (X(.42), .9, 1.0, -1.8), (X(.58), .9, 1.0, -1.8), (X(.66), .3, .5, -1.7)], 'jetd') for s in S2])
big('atlantic', 31.75, 36.3, 'jet', r=1.45, h=1.8, wz=-.2, dz=1.1, wg=(.34, .48, .38, .44), wt=.8, tl=(.87, .97, .92, 1.0, .33), tz=1.3, fh=6.2, fnx=(.76, .92, .91, 1.0), eng=(('p', 5.0, 2.8, .7, 6.4),), nose='g', extra=lambda X: (cyl((X(.99), 0, 1.5), (X(1.0) - 3.2, 0, 1.6), .24, 'jet', .14, n=12), sph(X(.24), 0, -1.9, .9, 'cream', .7)))
jet('kaan', 21, 14, 'jetd', r=1.05, h=1.0, nc='jetd', nl=.12, ix=.33, iw=.52, ih=.65, wg=(.4, .76, .64, .72), wt=.26, tl=(.76, .94, .94, 1.0, .66), fn=(.68, .87, .85, .94, 2.6), nf=2, fy=1.65, cant=1.1, ne=2, nr=.58, ny=.66, lerx=.24)
big('a330-mrtt', 58.8, 60.3, 'jet', r=2.82, wz=-1.6, dz=2.4, wg=(.32, .5, .56, .61), wt=1.3, tl=(.87, .96, .95, .99, .32), tz=1.2, fh=8.6, fnx=(.78, .92, .92, .99), eng=(('j', 9.4, 3.2, 1.5, 6.6),), pods=((.56, 21, 4.0, .4, 'white'),), extra=lambda X: (cyl((X(.86), 0, -1.2), (X(1.0) - 1, 0, -2.6), .22, 'white', n=12), wings((X(.97), X(.99), .1, -2.4, .08), (X(.98), X(1.0), 1.4, -1.7, .06), 'white')))
jet('lightning', 16.84, 10.62, 'metal', r=.68, h=1.15, nose='i', nl=.05, nc='army', cn=.22, cl=.12, wg=(.36, .62, .84, .86), wt=.26, tl=(.8, .92, .97, 1.0, .44), tz=-.55, fn=(.64, .9, .9, .98, 3.0), nr=.5, spine=.2, loads=(('a', .3, .85, -.2, 3.2, .11), ('t', .45, 0, -1.45, 5.0, .42)))
jet('buccaneer', 19.33, 13.41, 'ednavy', r=.95, h=1.0, nc='jetd', nl=.09, cn=.19, cl=.12, two=1, ix=.3, iw=.55, ih=.55, iz=0, wg=(.36, .58, .5, .6), wz=0, wt=.34, tl=(.86, .96, .92, 1.0, .32), tz=3.4, fn=(.74, .92, .88, 1.0, 2.8), ne=2, nr=.4, ny=1.35, loads=(('c', .5, 3.4, -.6, 4.2, .22), ('t', .5, 5.0, -.4, 3.6, .24)))

# ---------- helicopters ----------
def helo(ids, L, D, nb=4, G='army', kind='util', bl=.42, w=1.0, h=1.05, ch=None, wing_=0, trot=1.4, ntr=4, fen=0, sponson=0, wheels=1, dual=0, tri=0, gunx=0, loads=(), nose=None, turret=None, radome=0, cl=1.0, finh=1.6, stab=1.5, plat=None):
    """bl: cabin length as a fraction of the body length L; kind 'attack' has stepped tandem cockpits, 'util' and 'big' a glazed nose; dual: coaxial rotors."""
    def go():
        n = L / 2; b = n - L * bl; z = .1; hm = h * 1.75
        if kind == 'attack':
            body([(n, .1, .14, -.35), (n - .6, w * .55, h * .42, -.3), (n - 1.8, w * .8, h * .62, -.15), (n - 3.6, w, h * .95, 0), (b, w * .95, h * .95, .1), (b - 1.4, w * .4, h * .45, .4), (-n + .9, w * .2, h * .24, .6), (-n + .2, .1, .16, .7)], G)
            body([(n - 1.0, .04, .05, .1), (n - 1.7, w * .5, h * .5, .35, 3), (n - 2.5, w * .52, h * .55, .45, 3), (n - 2.9, w * .5, h * .4, .5, 3)], 'glass'); body([(n - 2.5, .1, .1, .7), (n - 3.1, w * .52, h * .55, .85, 3), (n - 4.0, w * .54, h * .55, .9, 3), (n - 4.6, w * .4, h * .4, .85, 3)], 'glass')
        else:
            body([(n, w * .2, h * .25, -.35), (n - .5, w * .62, h * .62, -.25), (n - 1.4, w * .92, h * .92, -.05, 3), (n - 2.6, w, h, 0, 3), (b, w, h, 0, 3), (b - L * .1, w * .5, h * .55, .35), (-n + .9, w * .2, h * .24, .6), (-n + .2, .1, .16, .7)], G)
            body([(n - .28, w * .4, h * .3, .1, 3), (n - .7, w * .74, h * .5, .22, 3), (n - 1.5 * cl, w * .95, h * .6, .3, 3), (n - 2.3 * cl, w * .97, h * .55, .32, 3)], 'glass'); [box(x, s * w * 1.0, .3, .5, .05, .5, 'glass') for s in S2 for x in [n - 3.3 * cl - i * 1.0 for i in range(int((L * bl - 3.4) / 1.0) + 0)]]
        rx = n - L * bl * .62 if kind != 'attack' else n - L * .36; body([(rx + 1.7, w * .3, .2, hm * .56, 3), (rx + .9, w * .62, .42, hm * .62, 3), (rx - 1.6, w * .6, .42, hm * .62, 3), (rx - 2.8, w * .25, .2, hm * .5)], G); top = hm + .55
        for s in S2:
            cyl((rx + 1.55, s * w * .42, hm * .62), (rx + 1.72, s * w * .42, hm * .62), w * .24, 'black', n=16); cyl((rx - 1.6, s * w * .62, hm * .6), (rx - 2.2, s * w * .8, hm * .62), .2, 'gun', n=14)
            if wing_: wing((rx + .3, rx - .9, s * w * .8, -.05, .16), (rx + .05, rx - .85, s * wing_, -.25, .1), G)
            for q in loads:
                if q[0] == 'p': cyl((rx + .55, s * q[1], -.65), (rx - 1.1, s * q[1], -.65), .27, 'army', n=16); cyl((rx + .56, s * q[1], -.65), (rx + .5, s * q[1], -.65), .22, 'black', n=16)
                elif q[0] == 'm': [cyl((rx + .5, s * q[1] + j * .12, -.55 - i * .22), (rx - 1.0, s * q[1] + j * .12, -.55 - i * .22), .08, 'olive', n=10) for i in (0, 1) for j in (-1, 1)]
                else: store(q[0], rx - .2, s * q[1], -.6, *q[2:])
            if sponson: body_ = bodyat(s * (w + .3), [(rx - .2, .1, .15, -.75), (rx - 1.0, sponson, .4, -.75), (rx - 2.6, sponson, .4, -.75), (rx - 3.4, .1, .15, -.7)], G)
            if stab: wing((-n + 2.0, -n + 1.3, 0, .62, .08), (-n + 1.8, -n + 1.25, s * stab, .62, .05), G)
            if wheels: q = w + (.15 if not sponson else .3); tube([(rx - 1.2, s * w * .8, -h * .6), (rx - 1.3, s * q, -h - .45)], .06, 'steel'); tyre(rx - 1.3, s * q, -h - .45, .32, .18)
            else: tube([(rx + 1.9, s * (w + .25), -h - .3), (rx + 1.5, s * (w + .25), -h - .5), (rx - 2.4, s * (w + .25), -h - .5)], .05, 'gun'); [tube([(x, s * w * .6, -h * .8), (x, s * (w + .25), -h - .5)], .045, 'gun') for x in (rx + .9, rx - 1.4)]
        if wheels: tube([(n - 1.6, 0, -h * .5), (n - 1.7, 0, -h - .45)], .06, 'steel'); tyre(n - 1.7, .06, -h - .45, .24, .16)
        if dual: rotor(rx, top, D / 2, 3, a0=12); rotor(rx, top + 1.15, D / 2, 3, a0=48)
        else: rotor(rx, top, D / 2, nb)
        zt = .7 + finh
        if fen: cyl((-n + .55, -.16, 1.0), (-n + .55, .16, 1.0), .85, G, n=26); cyl((-n + .55, -.18, 1.0), (-n + .55, .18, 1.0), .66, 'black', n=26); [box(-n + .55, 0, 1.0, .1, .4, 1.25, 'gun')]; fin((-n + 1.3, -n + .1, 0, 1.5, .12), (-n + .5, -n - .3, 0, 1.5 + finh * .7, .06), G)
        elif dual: [fin((-n + 1.7, -n + .4, s * stab, -.1, .08), (-n + 1.5, -n + .3, s * stab, 1.7, .06), G) for s in S2]
        else: fin((-n + 1.5, -n + .1, 0, .5, .16), (-n + .5, -n - .3, 0, zt, .08), G); trotor(-n + .1, .28, zt - .1, trot, ntr)
        if turret: x = n - 1.3; sph(x, 0, -h * .75, .3, 'gun'); cyl((x, 0, -h * .8), (x + turret, 0, -h * .86), .05, 'gun', n=10)
        if nose == 'ball': sph(n - .1, 0, -.25, .3, 'black')
        if radome: cyl((n - 1.8, 0, -h - .02), (n - 1.8, 0, -h - .42), radome, 'cream', radome * .9, n=30)
        if gunx: cyl((n - 2.6, w * 1.02, -.5), (n - 1.0, w * 1.02, -.52), .07, 'gun', n=10)
    model(ids, max(L, D), plat=plat, **HEL)(go)
helo('mi-24', 17.5, 17.3, 5, 'jungle', 'attack', bl=.46, w=.95, h=1.1, wing_=3.2, trot=1.95, ntr=3, loads=(('p', 1.9), ('p', 2.5), ('m', 3.15)), turret=1.0, finh=1.8, stab=1.7)
helo('mi-28', 17.0, 17.2, 5, 'jungle', 'attack', bl=.4, w=.8, h=1.05, wing_=2.5, trot=1.9, ntr=4, loads=(('p', 1.6), ('m', 2.4)), turret=1.6, nose='ball', finh=1.7)
helo('mi-26', 33.7, 32, 8, 'jet', 'big', bl=.52, w=1.75, h=1.95, sponson=.45, trot=3.8, ntr=5, finh=3.6, stab=2.6, cl=1.3)
helo('mi-14', 18.4, 21.3, 5, 'ednavy', 'util', bl=.52, w=1.2, h=1.3, sponson=.55, trot=1.95, ntr=3, radome=.75, finh=2.0)
helo('ka-27', 11.3, 15.8, 3, 'ednavy', 'util', bl=.7, w=1.1, h=1.2, dual=1, stab=1.7, radome=.9, cl=.8)
helo('ka-50', 13.5, 14.5, 3, 'stealth', 'attack', bl=.46, w=.75, h=1.05, wing_=3.4, dual=1, loads=(('p', 2.0), ('m', 2.9)), gunx=1, stab=1.5, nose='ball')
helo('z-9', 11.6, 11.93, 4, 'army', 'util', bl=.52, w=.85, h=.95, fen=1, wing_=1.9, loads=(('m', 1.7),), stab=1.5, cl=.85)
helo('z-10', 13.2, 13, 5, 'army', 'attack', bl=.42, w=.62, h=.95, wing_=2.2, trot=1.25, loads=(('p', 1.4), ('m', 2.1)), turret=1.5, nose='ball'); helo('z-19', 11.8, 11.93, 4, 'navyd', 'attack', bl=.42, w=.6, h=.9, fen=1, wing_=2.2, loads=(('p', 1.4), ('m', 2.1)), nose='ball')
helo('z-20', 15.4, 16, 5, 'army', 'util', bl=.5, w=1.1, h=1.0, trot=1.6, finh=1.9, stab=2.0)
helo('tiger', 14.08, 13, 4, 'nato', 'attack', bl=.42, w=.6, h=1.0, wing_=2.2, trot=1.35, ntr=3, loads=(('p', 1.4), ('m', 2.1)), turret=1.5, stab=1.8); helo('a129', 12.28, 11.9, 4, 'nato', 'attack', bl=.42, w=.55, h=.95, wing_=1.9, trot=1.12, ntr=2, loads=(('p', 1.2), ('m', 1.8)), turret=1.4, nose='ball'); helo('t129', 13.45, 11.9, 5, 'jungle', 'attack', bl=.4, w=.57, h=.95, wing_=2.0, trot=1.14, ntr=2, loads=(('p', 1.3), ('m', 1.9)), turret=1.4, nose='ball')
helo('gazelle', 9.53, 10.5, 3, 'nato', 'util', bl=.4, w=.75, h=.85, fen=1, wheels=0, loads=(('m', 1.1),), stab=.9, cl=1.1); helo('alouette-iii', 10.03, 11.02, 3, 'olive', 'util', bl=.42, w=.95, h=.95, trot=.95, ntr=3, finh=.4, cl=1.1, stab=.8)
helo('super-frelon', 19.4, 18.9, 6, 'ednavy', 'big', bl=.52, w=1.25, h=1.35, sponson=.6, trot=2.0, ntr=5, finh=2.0); helo('super-puma', 16.3, 16.2, 4, 'nato', 'util', bl=.54, w=1.1, h=1.1, sponson=.35, trot=1.5, ntr=5, finh=1.8)
helo('nh90', 16.1, 16.3, 4, 'ednavy', 'util', bl=.54, w=1.25, h=1.2, sponson=.35, trot=1.6, finh=1.9, radome=.75); helo('aw101', 19.5, 18.6, 5, 'jet', 'big', bl=.58, w=1.35, h=1.4, sponson=.5, trot=2.0, finh=2.2, radome=.9)
helo('bo-105', 8.56, 9.84, 4, 'nato', 'util', bl=.52, w=.78, h=.85, wheels=0, trot=.95, ntr=2, loads=(('m', 1.3),), finh=1.0, stab=1.1, cl=.75); helo('rooivalk', 16.4, 15.58, 4, 'sand', 'attack', bl=.4, w=.75, h=1.05, wing_=2.9, trot=1.52, ntr=5, loads=(('p', 1.7), ('m', 2.5)), turret=1.5, nose='ball')
helo('prachand', 13.7, 13.3, 4, 'jungle', 'attack', bl=.42, w=.62, h=.98, wing_=2.2, trot=1.3, loads=(('p', 1.4), ('m', 2.1)), turret=1.5, nose='ball'); helo('dhruv', 13.4, 13.2, 4, 'army', 'util', bl=.5, w=.95, h=1.0, wheels=0, trot=1.28, stab=1.4)
helo('surion', 15.0, 15.8, 4, 'nato', 'util', bl=.52, w=1.1, h=1.1, trot=1.6, finh=1.8, sponson=.3); helo('oh-1', 12.0, 11.6, 4, 'army', 'attack', bl=.4, w=.5, h=.9, wing_=1.6, fen=1, loads=(('a', 1.5, 1.6, .06),), stab=1.5)

# ---------- aircraft flown in the battles of the 1960s to 1990s ----------
def _f105(): [prism([(2.6, -.62), (1.0, -.62), (.8, .3), (1.9, .3)], s * .85, s * 1.55, 'black') for s in S2]; [box(-8.9, s * .5, .1, .9, .1, .9, 'steel') for s in S2]
jet('f-105', 19.61, 10.65, 'jungle', r=.72, h=1.0, nc='black', nl=.1, cn=.21, cl=.12, ix=.44, iw=.34, ih=.5, iz=-.1, wg=(.42, .58, .66, .73), wz=.02, wt=.24, tl=(.82, .92, .95, 1.0, .5), tz=-.55, fn=(.7, .9, .92, 1.0, 3.6), nr=.62, spine=.12, loads=(('t', .5, 2.7, -.95, 5.2, .34), ('b', .52, 0, -1.45, 2.4, .2), ('b', .5, .5, -1.5, 2.4, .2), ('b', .53, 4.0, -.6, 2.4, .2)))
jet('f-5', 14.45, 8.13, 'desert', r=.5, h=.68, nc='desert', nl=.13, cn=.26, cl=.14, ix=.42, iw=.26, ih=.38, iz=0, wg=(.5, .72, .64, .7), wz=-.25, wt=.18, tl=(.82, .93, .92, .98, .52), tz=-.2, fn=(.72, .92, .9, .98, 2.5), ne=2, nr=.34, ny=.36, lerx=.18, loads=(A2(.58, 4.05, 2.8, -.2), ('t', .56, 0, -.95, 4.2, .27), ('t', .56, 2.2, -.6, 4.0, .25)))
jet('f-8', 16.53, 10.87, 'cream', r=.68, h=.85, nc='black', nl=.07, cn=.16, cl=.11, inlet='chin', ix=.12, iw=.5, ih=.45, iz=-.55, ny=.0, wg=(.38, .6, .62, .72), wz=.72, dz=-.35, wt=.3, tl=(.8, .93, .94, 1.0, .5), tz=-.4, fn=(.7, .92, .93, 1.0, 3.3), nr=.5, loads=(('a', .33, 1.02, -.15, 2.9, .09), ('a', .33, 1.0, .3, 2.9, .09)))
jet('super-mystere', 14.13, 10.52, 'metal', r=.66, h=.8, nose='i', nl=0, cn=.2, cl=.13, wg=(.34, .58, .7, .8), wz=-.2, wt=.26, tl=(.8, .92, .94, 1.0, .42), tz=.35, fn=(.66, .9, .93, 1.02, 2.9), nr=.44, loads=(('t', .5, 2.4, -.75, 4.4, .3), ('b', .5, 3.4, -.5, 1.8, .15)))
jet('hunter', 13.98, 10.26, 'nato', r=.66, h=.8, nc='nato', nl=.08, cn=.19, cl=.12, ix=.33, iw=.42, ih=.34, iz=0, wg=(.35, .62, .64, .76), wz=0, wt=.3, tl=(.84, .94, .94, 1.0, .36), tz=1.0, fn=(.7, .93, .92, 1.0, 2.7), nr=.36, loads=(('t', .48, 2.3, -.6, 4.4, .3), ('c', .5, 3.5, -.5, 2.0, .16)))
jet('hf-24', 15.87, 9.0, 'jungle', r=.7, h=.82, nc='jungle', nl=.09, cn=.19, cl=.11, ix=.32, iw=.36, ih=.5, iz=-.05, wg=(.38, .66, .7, .78), wz=-.25, wt=.24, tl=(.82, .94, .94, 1.0, .5), tz=-.35, fn=(.68, .92, .92, 1.0, 3.0), ne=2, nr=.36, ny=.4, loads=(('t', .5, 2.4, -.75, 4.2, .28), ('b', .52, 3.5, -.6, 2.0, .16)))
def _a37(): [bodyat(s * 5.45, [(1.7, .08, .08, .1), (1.2, .3, .3, .1), (-1.0, .3, .3, .1), (-1.7, .06, .06, .1)], 'jungle') for s in S2]; cyl((3.6, .1, .1), (5.1, .1, .15), .05, 'steel'); [cyl((3.3, .3, -.1), (3.9, .3, -.1), .1, 'gun')]
jet('a-37', 8.62, 10.93, 'jungle', r=.72, h=.75, nose='r', nc='jungle', nl=.1, cn=.2, cl=.18, ix=.4, iw=.34, ih=.36, iz=-.25, wg=(.42, .6, .44, .56), wz=-.45, dz=.15, wt=.24, tl=(.84, .96, .9, .98, .4), tz=1.1, fn=(.72, .92, .88, .99, 1.9), ne=2, nr=.24, ny=.8, loads=(('b', .48, 2.2, -.85, 1.7, .16), ('b', .48, 3.1, -.8, 1.7, .16), ('t', .48, 4.0, -.75, 2.4, .22)))
MODELS['a-37']['fn'] = (lambda g: lambda: (g(), _a37()))(MODELS['a-37']['fn'])
MODELS['f-105']['fn'] = (lambda g: lambda: (g(), _f105()))(MODELS['f-105']['fn'])
def _ea6b():
    bodyat(0, [(-6.0, .1, .1, 3.9), (-6.6, .32, .34, 4.0), (-8.4, .3, .32, 4.0), (-9.0, .06, .08, 4.0)], 'jet'); body([(4.6, .1, .1, .7), (4.0, .62, .5, .85), (2.6, .66, .52, .95), (1.4, .3, .3, .8)], 'brass', 16)
    for s in S2:
        for y in (3.0, 5.0): bodyat(s * y, [(2.6, .05, .05, -.95), (2.0, .34, .38, -.95), (-1.4, .34, .38, -.95), (-2.0, .06, .06, -.95)], 'cream'); cyl((2.62, s * y, -.95), (2.7, s * y, -.95), .4, 'gun', n=14)
like('ea-6b', 'a-6e', 18.24, {}, _ea6b)
big('ec-121', 35.41, 38.45, 'jet', r=1.6, wz=-.55, dz=1.5, wg=(.34, .49, .39, .45), wt=.9, tl=(.87, .96, .92, .98, .4), tz=1.4, fh=4.2, fnx=(.8, .93, .92, .99), nose='r', eng=(('p', 4.7, 2.8, .75, 6.0), ('p', 9.4, 2.4, .75, 5.6)), pods=((.42, 18.75, 6, .5, 'jet'),), extra=lambda X: (
    body([(X(.38), .2, .3, 1.4), (X(.42), .75, 1.5, 2.2), (X(.47), .8, 1.7, 2.4), (X(.52), .6, 1.3, 2.1), (X(.56), .1, .3, 1.4)], 'radome', 20), body([(X(.36), .3, .2, -1.6), (X(.41), 1.9, .7, -2.0), (X(.48), 2.1, .85, -2.1), (X(.55), 1.6, .6, -2.0), (X(.6), .2, .2, -1.6)], 'radome', 24), [fin((X(.87), X(.98), s * 5.2, 1.0, .25), (X(.9), X(.985), s * 5.2, 4.8, .1), 'jet') for s in S2]))
big('victor', 35.0, 36.58, 'nato', r=1.55, h=1.75, wz=.15, dz=-.9, wg=(.3, .56, .6, .66), wt=1.2, tl=None, fh=4.0, fnx=(.78, .95, .92, 1.0), nose='c', bub=0, extra=lambda X: (
    wings((X(.88), X(1.02), .3, 5.0, .4), (X(.98), X(1.05), 5.0, 5.9, .15), 'nato'), [(box(X(.335), s * 3.2, .05, .8, 2.8, 1.0, 'black'), [cyl((X(.6), s * y, .15), (X(.66), s * y, .15), .5, 'gun', n=18) for y in (2.0, 3.4)], bodyat(s * 9.0, [(X(.5), .1, .1, -.95), (X(.52), .55, .55, -.95), (X(.66), .55, .55, -.95), (X(.72), .1, .1, -.95)], 'nato'), bodyat(s * 12.5, [(X(.52), .1, .1, -1.0), (X(.55), .5, .5, -1.0), (X(.63), .5, .5, -1.0), (X(.66), .3, .3, -1.0)], 'cream')) for s in S2], cyl((X(0) - .5, 0, 1.4), (X(0) + 2.4, 0, 1.6), .08, 'steel')))
like('kc-707', 'kc-135', 46.61, {'jet': 'cream'}, lambda: [(bodyat(s * 19.4, [(-1.2, .1, .1, .4), (-1.7, .42, .42, .4), (-4.6, .42, .42, .4), (-5.4, .1, .1, .4)], 'cream')) for s in S2])

# ---------- the first naval drone and the big one ----------
def rq2():
    G = 'jet'; body([(2.1, .06, .08, -.02), (1.9, .17, .2, 0), (1.2, .19, .24, .02), (-.1, .19, .24, .02), (-.35, .1, .14, .05)], G, 18); sph(1.0, 0, -.32, .17, 'black')
    wings((.55, -.1, .15, .25, .08), (.5, -.08, 2.57, .3, .05), G); [cyl((.25, s * .78, .27), (-2.05, s * .78, .25), .045, G, n=12) for s in S2]; [fin((-1.55, -2.1, s * .78, .24, .06), (-1.75, -2.1, s * .78, .82, .04), G) for s in S2]; wing((-1.65, -2.05, -.78, .27, .05), (-1.65, -2.05, .78, .27, .05), G)
    cyl((-.35, 0, .05), (-.52, 0, .05), .1, 'gun'); box(-.55, 0, .05, .03, .07, .9, 'wood'); [tube([(s_, y, -.18), (s_ - .05, y * 1.8, -.52)], .02, 'steel') for s_, y in ((1.5, 0), (-.1, .18), (-.1, -.18))]; [tyre(s_, y, -.52, .09, .06, 'gun') for s_, y in ((1.45, 0), (-.15, .34), (-.15, -.34))]
model('rq-2', 5.15, **AIR)(rq2)
def rq4():
    G = 'jetd'; body([(7.2, .1, .1, .1), (6.7, .62, .66, .28), (5.6, .82, .95, .42), (4.2, .78, .86, .3), (2.0, .7, .7, 0), (-3.0, .6, .62, 0), (-5.6, .3, .36, .1)], 'radome', 24); body([(3.0, .72, .72, .0), (-3.0, .62, .64, 0), (-5.6, .32, .38, .1)], G, 24)
    body([(-1.2, .4, .3, .9), (-1.9, .62, .55, 1.05), (-4.4, .6, .55, 1.05), (-6.2, .42, .4, .95)], G, 22); cyl((-1.0, 0, 1.1), (-1.3, 0, 1.08), .42, 'black'); cyl((-6.2, 0, .95), (-6.3, 0, .95), .36, 'gun')
    wings((1.0, -.75, .5, -.35, .3), (-.35, -.95, 19.95, .35, .08), 'radome'); [fin((-5.0, -6.4, s * .3, .5, .16), (-6.3, -7.1, s * 1.75, 2.35, .08), G) for s in S2]; body([(4.6, .3, .1, -.5), (4.0, .42, .3, -.62), (2.6, .42, .3, -.62), (2.0, .2, .1, -.55)], G, 16); sph(5.6, 0, -.48, .26, 'black')
model('rq-4', 39.9, **AIR)(rq4)

# ---------- WWII and early piston fighters (one line each) ----------
def pf(ids, L, W, G='olive', radial=0, spin='gun', cockpit=.42, loads=(), plat=None, nc=None):
    """Single-engine piston fighter, nose at +X: cowl/spinner, propeller, bubble/greenhouse canopy, wing, tail."""
    X = lambda f: L * (.5 - f); r = L * .062; h = L * .072; nc_ = nc or G
    def go():
        if radial:
            body([(X(.02), r * .95, r * .95, 0), (X(.12), r * 1.02, r * 1.02, 0), (X(.34), r, h, 0), (X(.66), r * .66, h * .66, 0), (X(.93), .06, h * .3, h * .22)], G, 20)
            cyl((X(.0), 0, 0), (X(.07), 0, 0), r * .9, 'gun', n=24)
        else:
            body([(X(0), r * .26, r * .5, 0), (X(.06), r * .62, h * .82, 0), (X(.24), r, h, 0), (X(.62), r * .68, h * .66, 0), (X(.93), .06, h * .3, h * .22)], G, 20)
        sph(X(-.01), 0, 0, r * .3, spin); prop(X(-.055), 0, 0, L * .19, 3, 'black')
        body([(X(cockpit - .04), .03, .03, h * .55), (X(cockpit), r * .5, h * .46, h * 1.02), (X(cockpit + .12), r * .5, h * .52, h * 1.06), (X(cockpit + .2), r * .28, h * .4, h * .95)], 'canopy', 14)
        body([(X(cockpit + .2), r * .26, h * .42, h * .74), (X(.9), .06, h * .3, h * .5)], G, 10)
        zw = -h * .2
        wings((X(.30), X(.52), r * .82, zw, .12), (X(.37), X(.54), W / 2, zw, .045), G)
        wings((X(.86), X(.97), .12, h * .12, .06), (X(.88), X(.985), W * .17, h * .12, .03), G)
        fin((X(.9), X(1.0), 0, h * .35, .06), (X(.935), X(1.0), 0, h * .35 + L * .08, .03), G)
        for s in S2:
            for q in loads: store(q[0], X(q[1]), s * q[2], q[3], *q[4:]) if q[2] or s > 0 else None
    model(ids, max(L, W), plat=plat, **AIR)(go)

pf('p-51', 9.83, 11.28, 'metal', spin='red')
pf('spitfire', 9.12, 11.23, 'green')
pf('hurricane', 9.84, 12.19, 'green')
pf('bf-109', 8.95, 9.92, 'army')
pf('fw-190', 9.0, 10.51, 'army', radial=1)
pf('f4u', 10.26, 12.5, 'navy', radial=1, spin='navy')
pf('f6f', 10.24, 13.06, 'navy', radial=1, spin='navy')
pf('p-47', 11.0, 12.42, 'olive', radial=1)
pf('p-40-warhawk', 10.16, 11.38, 'olive')
pf('yak-9', 8.55, 9.74, 'jungle')
pf('a6m-zero', 9.06, 12.0, 'jungle', radial=1)
pf('il-2', 11.6, 14.6, 'jungle', cockpit=.46)

# ---------- twin-boom piston / turboprop ----------
def tb(ids, L, W, G='olive', spin='gun', plat=None):
    """Twin-boom layout (P-38, OV-10): central crew nacelle, two engine booms with props, tail joining the booms."""
    X = lambda f: L * (.5 - f); r = L * .05; h = L * .06; by = W * .19
    def go():
        body([(X(.12), r * .4, r * .5, 0), (X(.18), r, h, 0), (X(.42), r, h, 0), (X(.5), r * .5, h * .6, 0)], G, 16)
        body([(X(.17), .02, .02, h * .55), (X(.21), r * .6, h * .5, h), (X(.34), r * .6, h * .55, h * 1.0), (X(.44), r * .4, h * .4, h * .8)], 'canopy', 12)
        wings((X(.30), X(.56), r * .9, -h * .1, .12), (X(.36), X(.54), W / 2, -h * .1, .05), G)
        for s in S2:
            bodyat(s * by, [(X(.06), r * .55, r * .6, 0), (X(.16), r * .85, h * .9, 0), (X(.5), r * .7, h * .7, 0), (X(.92), r * .42, h * .46, h * .1)], G, 16)
            cyl((X(.04), s * by, 0), (X(.12), s * by, 0), r * .72, 'gun', n=16); sph(X(.02), s * by, 0, r * .28, spin); prop(X(-.02), s * by, 0, L * .13, 3, 'black')
            fin((X(.88), X(.99), s * by, h * .3, .06), (X(.92), X(1.0), s * by, h * .3 + L * .08, .03), G)
        wings((X(.9), X(1.0), 0, h * .4, .05), (X(.92), X(1.0), by, h * .4, .04), G)
    model(ids, max(L, W), plat=plat, **AIR)(go)
tb('p-38', 11.53, 15.85, 'metal')
tb('ov-10', 12.67, 12.19, 'jungle')

# ---------- early jets ----------
jet('f-100', 15.2, 11.81, 'metal', r=.68, h=.78, nose='i', nl=.04, cn=.22, wg=(.38, .64, .72, .8), tl=(.8, .92, .94, 1.0, .5), tz=-.12, fn=(.66, .9, .92, 1.0, 3.0), nr=.55, loads=(('t', .5, 2.4, -.7, 4.2, .28),))
jet('f-101', 20.55, 12.09, 'metal', r=.82, h=.9, nc='metal', nl=.1, cn=.18, ix=.3, iw=.42, ih=.62, wg=(.4, .66, .72, .8), tl=(.82, .92, .95, 1.0, .4), tz=2.6, fn=(.7, .9, .92, 1.0, 3.6), ne=2, nr=.56, ny=.6)
jet('f-102', 20.84, 11.62, 'metal', r=.8, h=.95, nc='army', nl=.1, cn=.18, ix=.3, iw=.42, ih=.62, wg=(.34, .9, .82, .9), wt=.26, tl=None, fn=(.58, .92, .9, 1.0, 3.4), nr=.5)
jet('f-106', 21.55, 11.67, 'metal', r=.8, h=.95, nc='metal', nl=.1, cn=.18, ix=.32, iw=.44, ih=.62, wg=(.34, .9, .82, .9), wt=.26, tl=None, fn=(.6, .92, .9, 1.0, 3.6), nr=.5)
jet('f9f', 11.3, 11.6, 'ednavy', r=.62, h=.72, nose='i', nl=.03, nc='ednavy', cn=.24, wg=(.34, .62, .78, .88), wz=-.08, tl=(.84, .95, .94, 1.0, .42), tz=.2, fn=(.66, .92, .92, 1.02, 2.4), nr=.5)
jet('etendard-iv', 14.35, 9.6, 'ednavy', r=.62, h=.78, nc='ednavy', nl=.1, cn=.2, ix=.34, iw=.32, ih=.48, wg=(.4, .64, .68, .76), tl=(.8, .92, .92, 1.0, .5), tz=-.1, fn=(.66, .9, .9, 1.0, 2.6), nr=.42, loads=(('b', .5, 2.2, -.5, 2.2, .16),))
jet('t-38', 14.14, 7.7, 'white', r=.42, h=.55, nc='white', nl=.12, cn=.3, cl=.16, ix=.42, iw=.24, ih=.34, wg=(.5, .72, .66, .72), tl=(.82, .94, .92, .98, .5), fn=(.72, .92, .9, .98, 2.0), ne=2, nr=.28, ny=.3)
jet('t-45', 11.97, 9.39, 'white', r=.55, h=.66, nc='white', nl=.1, cn=.26, ix=.36, iw=.3, ih=.44, wg=(.4, .66, .68, .76), tl=(.8, .94, .92, .98, .46), fn=(.7, .9, .9, .98, 2.2), nr=.4)
jet('a-5', 23.11, 16.15, 'ednavy', r=.9, h=1.0, nc='ednavy', nl=.08, cn=.16, ix=.34, iw=.5, ih=.7, wg=(.4, .6, .66, .74), wz=.7, dz=-.3, wt=.3, tl=(.82, .93, .94, 1.0, .5), tz=-.2, fn=(.68, .9, .9, 1.0, 3.6), ne=2, nr=.56, ny=.62)

# ---------- piston / turboprop bombers, patrol and transports ----------
big('meteor-jet', 13.59, 13.11, 'nato', r=.7, h=.8, wz=-.1, wg=(.32, .56, .5, .6), wt=.4, tl=(.84, .95, .92, 1.0, .4), tz=.3, fh=2.6, fnx=(.72, .92, .9, 1.0), nose='c', zt=.5, eng=(('j', 3.0, 1.2, .6, 4.0),))
big('b-17', 22.66, 31.62, 'olive', r=1.1, h=1.2, wz=.1, wg=(.3, .5, .52, .58), wt=.95, tl=(.84, .94, .93, 1.0, .4), tz=.4, fh=4.0, fnx=(.72, .9, .9, 1.0), nose='g', zt=.7, eng=(('p', 5.0, 2.6, .55, 3.2), ('p', 9.6, 2.4, .55, 3.0)))
big('b-29', 30.18, 43.05, 'metal', r=1.5, h=1.6, wg=(.32, .5, .52, .58), wt=1.2, tl=(.85, .95, .94, 1.0, .4), tz=.4, fh=5.0, fnx=(.74, .92, .9, 1.0), nose='g', eng=(('p', 6.4, 3.0, .62, 3.4), ('p', 12.0, 2.8, .62, 3.2)))
big('lancaster', 21.18, 31.09, 'army', r=1.05, h=1.2, wg=(.32, .5, .52, .58), wt=.95, tl=(.84, .94, .94, 1.0, .46), tz=.3, fh=3.4, fnx=(.72, .9, .9, 1.0), nose='g', eng=(('p', 4.6, 2.4, .5, 3.0), ('p', 8.8, 2.2, .5, 2.8)))
big('b-47', 32.6, 35.4, 'metal', r=1.2, h=1.3, wz=1.0, dz=-.8, wg=(.3, .52, .56, .62), wt=1.0, tl=(.84, .94, .94, 1.0, .4), tz=.5, fh=5.4, fnx=(.74, .92, .92, 1.0), nose='r', eng=(('j', 4.4, 1.6, .5, 3.0), ('j', 8.0, 1.4, .5, 3.0), ('j', 12.5, 1.2, .4, 2.4)))
big('b-58', 29.5, 17.3, 'metal', r=.85, h=.95, wg=(.3, .9, .82, .9), wt=.3, tl=None, fh=3.6, fnx=(.6, .92, .9, 1.0), nose='r', zt=.5, eng=(('j', 3.0, 1.0, .5, 3.0), ('j', 6.6, .8, .45, 2.6)))
big('canberra', 19.96, 19.51, 'nato', r=.95, h=1.05, wg=(.32, .5, .44, .52), wt=.6, tl=(.86, .96, .92, 1.0, .36), tz=.4, fh=3.6, fnx=(.74, .92, .9, 1.0), nose='g', zt=.6, eng=(('j', 3.6, 1.4, .75, 4.4),))
big('c-47', 19.43, 28.96, 'metal', r=1.0, h=1.15, wz=-.2, wg=(.32, .5, .5, .57), wt=.9, tl=(.85, .95, .94, 1.0, .4), tz=.2, fh=3.2, fnx=(.74, .92, .9, 1.0), nose='r', eng=(('p', 5.0, 2.4, .55, 3.0),))
big('c-141', 51.29, 48.74, 'metal', r=2.5, wz=2.2, dz=-1.2, wg=(.32, .5, .5, .57), wt=1.3, tl=(.88, .97, .96, 1.01, .36), ttail=1, fh=8.0, fnx=(.79, .94, .92, 1.0), eng=(('j', 7.0, 2.4, 1.2, 5.4), ('j', 12.5, 2.2, 1.2, 5.2)), nose='r')
big('pby', 19.46, 31.7, 'ednavy', r=1.0, h=1.25, wz=1.9, dz=-.4, wg=(.34, .5, .46, .54), wt=.8, tl=(.86, .95, .94, 1.0, .4), tz=.3, fh=3.0, fnx=(.74, .92, .9, 1.0), nose='g', root=1.0, eng=(('p', 4.4, 2.2, .5, 3.0),))
big('pucara', 14.25, 14.5, 'jungle', r=.75, h=.9, wz=-.15, wg=(.34, .52, .48, .56), wt=.5, tl=(.85, .95, .92, 1.0, .4), tz=.3, fh=2.8, fnx=(.74, .92, .9, 1.0), nose='d', eng=(('p', 2.6, 1.6, .42, 2.4),))
pf('pc-21', 11.23, 9.11, 'army', spin='black')
like('e-8', 'kc-135', 46.61, {'jet': 'metal'}, lambda: bodyat(0, [(-2, .1, .1, -1.9), (-3, .5, .9, -2.3), (-14, .5, .9, -2.3), (-15, .1, .1, -1.9)], 'black'))
like('rc-135', 'kc-135', 41.53, {'jet': 'metal'}, lambda: [bodyat(s * 1.7, [(9.5, .3, .5, -.2), (8.5, .7, .9, -.2), (6.5, .7, .9, -.2), (5.5, .2, .4, -.2)], 'cream') for s in S2])
model('ec-130h', 29.79, **AIR)(lambda: (herc('jet', False), tube([(2, 0, 2.7), (-9, 0, 2.7)], .07, 'steel'), [fin((-9, -11, s * 2.0, 2.7, .1), (-9.5, -11, s * 2.0, 5.2, .06), 'gun') for s in S2]))
like('tu-126', 'tu-95', 55.2, {}, lambda: (cyl((-2, 0, 3.4), (-2, 0, 4.0), 4.2, 'cream', 3.9, n=40), cyl((-2, 0, 3.0), (-2, 0, 3.4), 3.9, 'cream', 4.2, n=40)))

# ---------- more helicopters ----------
helo('ah-56', 16.66, 15.6, 4, 'olive', 'attack', bl=.44, w=.72, h=1.0, wing_=2.4, trot=1.5, loads=(('p', 1.6),), turret=1.4, stab=1.8)
helo('as565', 13.68, 11.94, 4, 'ednavy', 'util', bl=.52, w=.9, h=1.0, fen=1, radome=.6, cl=.9, stab=1.4)
helo('aw149', 17.6, 14.6, 5, 'army', 'util', bl=.52, w=1.1, h=1.1, sponson=.3, trot=1.6, finh=1.9)
helo('ka-29', 11.3, 15.9, 3, 'jungle', 'util', bl=.6, w=1.15, h=1.25, dual=1, stab=1.6, cl=.8)
helo('ka-31', 11.3, 15.9, 3, 'ednavy', 'util', bl=.6, w=1.1, h=1.2, dual=1, stab=1.6, radome=1.2, cl=.8)
helo('ch-54', 21.4, 21.95, 6, 'olive', 'big', bl=.3, w=1.0, h=1.5, trot=2.2, finh=2.4, stab=2.0, cl=1.3)
helo('h-34', 14.25, 17.07, 4, 'olive', 'util', bl=.5, w=1.1, h=1.3, trot=1.6, finh=1.6, cl=.9)
helo('h225m', 16.79, 16.2, 5, 'army', 'util', bl=.54, w=1.1, h=1.1, sponson=.35, trot=1.6, finh=1.9)
helo('mi-2', 11.4, 14.5, 3, 'army', 'util', bl=.5, w=.8, h=.95, trot=1.2, finh=1.3, cl=.9)
helo('mi-38', 19.7, 21.1, 6, 'jet', 'big', bl=.52, w=1.3, h=1.4, sponson=.4, trot=2.0, finh=2.1)
helo('mi-4', 16.8, 21.0, 4, 'jungle', 'util', bl=.5, w=1.25, h=1.5, trot=1.8, finh=1.8, cl=1.0)
helo('mi-6', 33.2, 35.0, 5, 'jet', 'big', bl=.5, w=1.8, h=2.0, wing_=5.0, trot=3.6, finh=3.4, stab=2.6, cl=1.3)
helo('oh-58', 10.48, 10.77, 2, 'olive', 'util', bl=.46, w=.6, h=.8, wheels=0, trot=1.0, ntr=2, loads=(('m', 1.0),), stab=1.0, cl=.9)
helo('oh-6', 7.01, 8.03, 4, 'olive', 'util', bl=.5, w=.7, h=.85, wheels=0, trot=.9, ntr=2, stab=.8, cl=.8)
helo('rah-66', 14.28, 11.9, 5, 'stealth', 'attack', bl=.42, w=.6, h=1.0, wing_=2.0, fen=1, loads=(('m', 1.8),), turret=1.2, nose='ball', stab=1.4)
helo('sh-2', 16.03, 13.41, 4, 'ednavy', 'util', bl=.5, w=1.0, h=1.1, trot=1.6, finh=1.6, radome=.6)
helo('t625', 15.87, 13.2, 5, 'army', 'util', bl=.52, w=1.0, h=1.05, trot=1.5, finh=1.7)
helo('uh-72', 13.03, 11.0, 4, 'olive', 'util', bl=.54, w=.95, h=1.0, fen=1, cl=.85, stab=1.3)
