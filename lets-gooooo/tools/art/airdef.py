"""Ground-based air and missile defence systems: a launch vehicle or trailer with its missiles raised."""
from strike import *
from modern import trailer
from armor import jacks, eye
from kit import tyre

def tubes(L, r, ys, zs, G, D='army', cap='cream', square=False, rings_=5, x0=-.4):
    """A raised pack of launch canisters along +x, round or square."""
    for y in ys:
        for z in zs:
            if square: box(x0 + L / 2, y, z, L, r * 2, r * 2, G); box(x0 + L + .03, y, z, .06, r * 1.65, r * 1.65, cap); [box(x0 + .2 + q * (L - .4) / (rings_ - 1), y, z, .09, r * 2.12, r * 2.12, D) for q in range(rings_)]
            else: cyl((x0, y, z), (x0 + L, y, z), r, G, n=22); cyl((x0 + L - .02, y, z), (x0 + L + .14, y, z), r * 1.07, D, n=22); cyl((x0 + L + .13, y, z), (x0 + L + .17, y, z), r * .92, cap, n=22); [cyl((x0 + .1 + q * (L - .5) / (rings_ - 1), y, z), (x0 + .22 + q * (L - .5) / (rings_ - 1), y, z), r * 1.1, D, n=22) for q in range(rings_)]
def rams(x0, x1, z1, w=.6, z0=1.6): [tube([(x0, s * w, z0), (x1, s * w, z1)], .13, 'steel') for s in S2]
def legs(xs, y=1.45): [(box(x, s * (y - .1), .8, .26, .5, 1.0, 'steel'), cyl((x, s * (y + .12), 0), (x, s * (y + .12), .12), .32, 'gun')) for x in xs for s in S2]
def sam(ids, L, G, wheels, pitch, pack, hut=1.5, pivot=(-1.6, 1.8), ram=None, spine=4.8):
    def f():
        kamaz(G, wheels, L); X = L / 2; box(-1.0, 0, 1.45, L - 3.2, 2.4, .26, G)
        if hut: box(X - 2.95, 0, 2.1, hut, 2.4, 1.15, G); box(X - 2.95, -1.21, 2.1, hut * .7, .03, .7, 'army')
        legs((X - 3.9, -X + .5)); x = -X - pivot[0]
        with at(x, 0, pivot[1], pitch=pitch): pack(); box(spine / 2, 0, -.12, spine, 1.3, .2, 'army')
        if ram: rams(x + ram[0], x + ram[1], ram[2])
    model(ids, L, az=-48)(f)

sam('s-300', 11.6, 'green', (4.6, 3.1, -2.2, -3.7), 88, lambda: tubes(7.2, .46, (-.56, .56), (.4, 1.46), 'green'), pivot=(-.5, 1.6), ram=(2.8, .4, 4.6))
sam('s-350', 11.0, 'green', (4.2, 2.7, -2.2, -3.6), 88, lambda: tubes(5.4, .24, (-.98, -.42, .42, .98), (.3, .84, 1.38), 'green', square=True), pivot=(-.6, 1.6), ram=(2.4, .4, 3.8))
sam('s-500', 14.6, 'green', (6.0, 4.6, -1.8, -3.2, -4.6), 86, lambda: tubes(8.6, .66, (-.76, .76), (.6, ), 'green', rings_=6), pivot=(-.6, 1.7), ram=(3.4, .5, 5.4))
sam('samp-t', 10.6, 'nato', (4.0, 2.5, -2.0, -3.4), 88, lambda: tubes(5.3, .27, (-.93, -.31, .31, .93), (.35, .97), 'nato', square=True), pivot=(-.6, 1.6), ram=(2.4, .4, 3.8))
sam('hq-9', 11.4, 'brick', (4.4, 2.9, -2.1, -3.6), 88, lambda: tubes(6.8, .42, (-.52, .52), (.4, 1.36), 'brick'), pivot=(-.5, 1.6), ram=(2.8, .4, 4.4))
sam('hq-22', 11.0, 'army', (4.2, 2.7, -2.1, -3.5), 58, lambda: tubes(6.6, .44, (-.52, .52), (.4, 1.42), 'army', square=True), pivot=(-.9, 1.7), ram=(3.0, 1.3, 4.0))
sam('l-sam', 11.6, 'nato', (4.6, 3.1, -2.2, -3.7), 88, lambda: tubes(6.8, .38, (-.88, 0, .88), (.4, 1.24), 'nato', square=True), pivot=(-.5, 1.6), ram=(2.8, .4, 4.4))
sam('km-sam', 10.4, 'nato', (4.0, 2.5, -1.9, -3.3), 88, lambda: tubes(5.0, .27, (-.93, -.31, .31, .93), (.35, .97), 'nato', square=True), pivot=(-.6, 1.6), ram=(2.4, .4, 3.7))
sam('iris-t-slm', 10.0, 'nato', (3.8, 2.4, -1.8, -3.1), 88, lambda: tubes(3.9, .21, (-.75, -.25, .25, .75), (.35, .85), 'nato', square=True, rings_=4), pivot=(-.7, 1.6), ram=(2.0, .4, 3.0), spine=3.4)
sam('thaad', 12.0, 'sand', (4.9, 3.4, -2.4, -3.8), 40, lambda: tubes(6.4, .30, (-.99, -.33, .33, .99), (.45, 1.13), 'sand', 'sandd', square=True), pivot=(-1.3, 1.9), ram=(3.0, 1.9, 3.5))
@model('arrow-2', 12, az=-48)
def arrow2():
    trailer('sand', 10); box(3.0, 0, 2.1, 1.7, 2.2, 1.2, 'sand'); box(3.0, -1.11, 2.1, 1.2, .03, .7, 'sandd')
    with at(-3.6, 0, 1.7, pitch=84): tubes(7.2, .47, (-1.04, 0, 1.04), (.35, 1.42), 'sand', 'sandd', square=True); box(3.0, 0, -.3, 6.4, 2.8, .22, 'army')
    rams(-.6, -3.1, 5, .8)
@model('sky-bow-ii', 9.6, az=-48)
def tk2():
    G = 'nato'; trailer(G, 8.6); box(2.4, 0, 1.95, 1.3, 1.9, .9, G); cyl((-2.6, 0, 1.5), (-2.6, 0, 1.85), .95, 'army', n=26)
    with at(-3.9, 0, 2.0, pitch=45): tubes(5.9, .40, (-.46, .46), (.35, 1.27), G, square=True); box(2.6, 0, -.14, 5.0, 1.8, .2, 'army')
    rams(-1.3, -2.0, 3.9, .7)
@model('sky-bow-iii', 11, az=-48)
def tk3():
    G = 'olive'; trailer(G, 10); box(3.1, 0, 2.05, 1.5, 2.1, 1.1, G); cyl((-3.0, 0, 1.5), (-3.0, 0, 1.85), 1.0, 'army', n=26)
    with at(-4.5, 0, 2.0, pitch=66): tubes(6.0, .42, (-.48, .48), (.4, 1.36), G, 'navyd', square=True); box(2.7, 0, -.12, 5.2, 1.9, .2, 'army')
    rams(-1.7, -3.2, 4.6, .7)
def hawkm(): msl(5.0, .36, nose=.18, m='white', nm='white', tail=(.52, .02, .16, .02, .85), bands=((.70, .012, 'gun'), (.24, .012, 'gun')))
@model('mim-23', 6.4, az=-50, el=15)
def mim23():
    G = 'olive'; box(-.2, 0, .75, 4.0, 1.2, .35, G); [tyre(-.6, s * .95, .5, .5, .3, G) for s in S2]; tube([(1.8, .4, .75), (3.1, 0, .6), (1.8, -.4, .75)], .08, 'army')
    for a in (.7, 2.44, 3.84, 5.58): tube([(.9 * math.cos(a), .6 * math.sin(a), .7), (2.1 * math.cos(a), 1.7 * math.sin(a), .1)], .08, 'steel'); cyl((2.1 * math.cos(a), 1.7 * math.sin(a), 0), (2.1 * math.cos(a), 1.7 * math.sin(a), .1), .26, 'gun')
    cyl((-.2, 0, .9), (-.2, 0, 1.3), .75, G, n=26); box(-.2, 0, 1.5, 1.0, 1.0, .5, G)
    with at(-.2, 0, 1.75, pitch=32):
        box(.2, 0, 0, 1.0, 2.6, .2, G)
        for y, z in ((-1.1, .12), (0, .42), (1.1, .12)):
            box(.2, y, z, 3.4, .14, .18, G)
            with at(.4, y, z + .32): hawkm()
def tracked(G, L, H=1.6):
    X = L / 2; prism([(-X, .65), (-X, H - .15), (-X + .2, H), (X - 1.7, H), (X - .1, 1.05), (X, .85), (X - .6, .5), (-X + .4, .5)], -1.05, 1.05, G)
    for s in S2: prism([(-X, 1.05), (-X + .1, H - .04), (X - 1.7, H - .04), (X - .15, 1.05), (X - .15, .95)], s * 1.05, s * 1.6, G); belt(X - .5, -X + .45, .74, .66, .3, s * 1.32, .42, [X - 1.35 - i * (L - 2.6) / 5 for i in range(6)], .35, G); box(X - 1.2, s * .5, H - .22, .35, .5, .2, 'glass'); cyl((X - .4, s * .85, 1.25), (X - .3, s * .85, 1.23), .1, 'cream', n=14)
@model('buk', 9.3, az=-48)
def buk():
    G = 'green'; tracked(G, 8.4, 1.75); cyl((-.6, 0, 1.75), (-.6, 0, 2.0), 1.25, 'army', n=30); blk(-2.2, .9, 2.0, .95, 2.9, G, f=.35, b=.15, s=.12); body([(1.75, .05, .05, 2.5), (1.6, .42, .36, 2.5), (1.1, .62, .48, 2.5), (.7, .62, .48, 2.5)], 'cream', 24)
    with at(-1.9, 0, 3.05, pitch=12):
        box(.6, 0, 0, 3.4, 2.3, .16, 'army')
        for y in (-1.02, -.34, .34, 1.02):
            box(.3, y, .16, 3.6, .12, .2, G)
            with at(.7, y, .48): msl(5.5, .36, nose=.15, m='cream', nm='cream', tail=(.12, .01, .07, .01, .75), wings_=(.56, .16, .44, .18, .62), bands=((.80, .012, 'gun'), (.22, .012, 'gun')))
@model('tor', 7.5, az=-48)
def tor():
    G = 'green'; tracked(G, 7.5, 1.7); cyl((-.5, 0, 1.7), (-.5, 0, 1.95), 1.25, 'army', n=30); blk(-2.0, 1.0, 1.95, 1.25, 3.35, G, f=.2, b=.12, s=.12); [box(-.5, s * .55, 3.37, 1.7, .75, .06, 'army') for s in S2]
    [box(-1.1 + i * .42, s * .55, 3.42, .3, .6, .04, 'gun') for i in range(4) for s in S2]; box(1.05, 0, 2.6, .25, 1.6, 1.3, G); cyl((1.15, 0, 2.6), (1.24, 0, 2.6), .72, 'cream', n=28); cyl((1.24, 0, 2.6), (1.5, 0, 2.6), .07, 'gun', n=12); box(1.0, 1.05, 2.8, .3, .3, .4, G)
    cyl((-1.8, 0, 3.3), (-1.8, 0, 3.85), .16, 'gun', n=16)
    with at(-1.8, 0, 4.25, pitch=-12): rings(G, [[(.0, -1.15, -.4), (.0, 1.15, -.4), (.25, 1.05, .5), (.25, -1.05, .5)], [(.1, -1.15, -.4), (.1, 1.15, -.4), (.35, 1.05, .5), (.35, -1.05, .5)]])

# ---------- 圖鑑補完：野戰防空（公開百科規格；遊戲/科普示意）----------
@model('tunguska', 7.93, az=-48)
def tunguska():
    G = 'green'; tracked(G, 7.5, 1.8); cyl((-.2, 0, 1.8), (-.2, 0, 2.05), 1.25, 'army', n=28); blk(-1.7, 1.0, 2.4, 2.05, 2.95, G, f=.25, b=.15, s=.12)
    for s in S2:
        with at(.4, s * 1.25, 2.55, pitch=12): cyl((0, 0, 0), (2.8, 0, 0), .05, 'gun'); cyl((0, -.14, 0), (2.8, -.14, 0), .05, 'gun')
        for z in (2.4, 2.65, 2.9): cyl((-.2, s * .95, z), (3.0, s * .95, z), .1, G, n=12); cyl((3.0, s * .95, z), (3.12, s * .95, z), .09, 'cream', n=12)
    cyl((-1.5, 0, 2.95), (-1.5, 0, 3.45), .16, 'gun')
    with at(-1.5, 0, 3.65, pitch=-10): dish(.5, 'army')
@model('9k35', 6.6, az=-48)
def strela10():
    G = 'green'; tracked(G, 6.45, 1.55); box(-.2, 0, 1.7, 1.6, 1.4, .5, G); eye(.4, 0, 1.95, G)
    with at(-.2, 0, 2.1, pitch=18):
        box(0, 0, 0, .6, 1.8, .5, G)
        for y in (-.6, -.2, .2, .6): cyl((.2, y, .1), (2.4, y, .1), .11, 'army', n=12); cyl((2.4, y, .1), (2.52, y, .1), .1, 'cream', n=12)
@model('roland', 6.9, az=-48)
def roland():
    G = 'nato'; tracked(G, 6.7, 1.7); cyl((-.3, 0, 1.7), (-.3, 0, 1.95), 1.0, 'army', n=26); box(-.3, 0, 2.15, 1.5, 1.7, .7, G); eye(.5, 0, 2.4, G)
    for s in S2:
        with at(-.3, s * .78, 2.55, pitch=10): cyl((0, 0, 0), (2.2, 0, 0), .2, G, n=18); cyl((2.2, 0, 0), (2.32, 0, 0), .18, 'cream', n=18)
    cyl((-1.3, 0, 2.5), (-1.3, 0, 2.95), .16, 'gun')
@model('rapier-sam', 4.2, az=-50, el=14)
def rapier():
    G = 'olive'; box(0, 0, .72, 3.2, 1.1, .32, G); [tyre(x, s * .98, .5, .5, .3, G) for s in S2 for x in (-.5, .5)]
    cyl((0, 0, .9), (0, 0, 1.35), .48, G, n=22); box(0, 0, 1.55, .8, 1.5, .55, G); eye(.5, 0, 1.7, G, .3, .3, .24)
    for s in S2:
        for z in (1.45, 1.9): cyl((.3, s * .62, z), (2.5, s * .62, z), .085, 'army', n=12); cyl((2.5, s * .62, z), (2.62, s * .62, z), .075, 'cream', n=12)
@model('sky-sabre', 10, az=-48)
def skysabre():
    G = 'nato'; trailer(G, 9)
    with at(-1.0, 0, 1.6, pitch=84):
        tubes(3.2, .13, (-.6, -.2, .2, .6), (.3, .7), G, square=True, rings_=3); box(1.4, 0, -.2, 3.0, 2.0, .2, 'army')

# ================= 圖鑑補完：陸基短程防空（SHORAD） =================
def _shmsl(x, y, z, l=2.9, r=.07, m='white', yaw=0, pitch=12):
    """A small rail-launched air-defence missile (Stinger / Sidewinder class)."""
    with at(x, y, z, yaw=yaw, pitch=pitch):
        cyl((-l / 2, 0, 0), (l / 2 - r * 6, 0, 0), r, m, n=12); cyl((l / 2 - r * 6, 0, 0), (l / 2, 0, 0), r, 'gun', r * .12, n=12)
        cross(-l * .3, -l * .46, -l * .34, -l * .46, r, r * 2.4, .03, m); cross(l * .22, l * .1, l * .18, l * .08, r, r * 2.0, .03, m)

@model('mim-72', 6.0, az=-50, el=14)
def chaparral():
    """MIM-72 Chaparral: an M730 tracked carrier with a turret of four rail-launched missiles."""
    G = 'army'; tracked(G, 5.9, H=1.7)
    with at(-.4, 0, 1.7):
        cyl((0, 0, 0), (0, 0, .45), .72, G, n=22); box(0, 0, .55, 1.4, 1.7, .75, G)  # trainable turret
        box(.4, -.95, .7, .5, .5, .5, 'glass')  # gunner sight
        with at(.1, 0, 1.0, pitch=12):
            for s in S2:
                box(0, s * .55, 0, 2.2, .14, .12, 'gun')  # rail beam
                _shmsl(.2, s * .55, .18, 2.9, .075, m='white')
                _shmsl(.2, s * .55, -.18, 2.9, .075, m='white')

@model('avenger-shorad', 5.0, az=-50, el=14)
def avenger():
    """AN/TWQ-1 Avenger: a HMMWV carrying a turret with two Stinger launch pods and a gun."""
    G = 'army'; L = 4.8; X = L / 2
    for x in (X - 1.1, -X + 1.2):
        for s in S2: tyre(x, s * .92, .5, .5, .34, G)
    prism([(-X, .5), (-X, 1.55), (-X + .7, 1.75), (X - 1.7, 1.75), (X - 1.3, 1.25), (X, 1.15), (X, .55)], -.92, .92, G)
    box(X - 2.0, 0, 1.95, 1.3, 1.7, .5, 'glass')  # cab windscreen
    with at(-.5, 0, 1.85):
        cyl((0, 0, 0), (0, 0, .5), .55, G, n=20); box(0, 0, .75, .9, 1.0, .7, G)  # turret basket
        box(.35, -.7, .95, .9, .18, .18, 'gun'); cyl((.55, -.7, .95), (1.5, -.7, .95), .04, 'gun', n=10)  # .50 cal / gun
        for s in S2:
            with at(.05, s * .78, 1.0, pitch=12):
                box(.0, 0, 0, 1.3, .62, 1.0, G)  # Stinger pod (4 missiles)
                for a in S2:
                    for b in S2: cyl((.62, a * .16, b * .22), (.66, a * .16, b * .22), .08, 'black', n=10); [cyl((-.5 + q * .28, a * .16, b * .22), (-.46 + q * .28, a * .16, b * .22), .1, 'navyd', n=10) for q in range(4)]
        box(.5, .75, 1.5, .5, .4, .5, 'gun')  # FLIR sight
