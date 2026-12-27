"""Sniper rifles, submachine guns and pistols, grenade launchers, mortars and towed guns of the third
thin-category batch. Small arms: inside `gun(L)` x runs from the butt (0) to the muzzle (L), z = 0 is
the bore. Everything is in metres; outlines follow public photographs."""
import math, kit
from kit import *
from gear import S2, tripod, INF
from smallarms import gun, brl, rod, slab, grip, mag, trig, post, rail, bip, scope, reddot, slots, brake
from armor import gun2
from systems import tracked, wheels8
MODELS = {}
def model(ids, size, side='side', az=-58, el=14, roll=0, plat=None):
    def wrap(fn): MODELS[ids.split()[0]] = dict(fn=fn, ids=ids.split(), size=size, side=side, az=az, el=el, roll=roll, plat=(plat or '').split()); return fn
    return wrap
kit.MAT.update({'ger': ('5d6064', .1, .7, 0), 'khaki': ('8a7d55', .12, .8, 0), 'tan': ('b49a6e', .1, .75, 0), 'odg': ('4d5238', .1, .75, 0)})

# ---------- bolt-action and semi-automatic sniper rifles ----------
def bolt(L, k=1.0, st='poly', rc='gun', fore=None, sc=True, bp=True, thumb=False, chassis=False, brk=0, magh=.05, br=.0095, fl=.0, cheek=True, sup=0, semi=False):
    """Long rifle: stock 0–.34k, action .34k–.6k, forend to .85k, free barrel to L."""
    a, b, f = .34 * k, .6 * k, .86 * k; fore = fore or st
    if chassis: slab([(a, .02), (0, .02), (0, -.075), (.03, -.075), (.18, -.035), (a, -.03)], .03, st); box(.02, 0, .03, .04, .03, .03, st); rod(.03, a, .0, .009, rc)
    elif thumb: slab([(a, .022), (a - .05, -.03), (a - .06, -.12), (a - .1, -.12), (a - .11, -.04), (.04, -.06), (0, -.105), (0, .028), (.1, .04)], .036, st); slab([(a - .085, -.035), (a - .065, -.035), (a - .07, -.09), (a - .09, -.09)], .04, 'black')
    else: slab([(a, .024), (a, -.03), (a - .03, -.05), (a - .07, -.11), (a - .11, -.105), (a - .1, -.05), (.03, -.085), (0, -.085), (0, .028), (.12, .036 if cheek else .028)], .036, st)
    box((a + b) / 2, 0, 0, b - a, .034, .052, rc); slab([(a, -.026), (b, -.026), (b - .02, -.05), (a + .02, -.05)], .036, fore if not chassis else st)
    if not semi: cyl((a + .1 * k, 0, .022), (a + .1 * k, -.045, .022), .005, 'steel', n=8); sph(a + .1 * k, -.048, .022, .01, 'black')
    else: box(a + .12 * k, -.018, .012, .05, .004, .02, 'black')
    trig(a + .07 * k, z=-.05, w=.06, h=.03); mag(a + .16 * k, -.045, .06, magh, 0, 'black', floor='black')
    slab([(b, .02), (f, .016), (f, -.03), (b, -.045)], .04, fore if not chassis else st)
    if chassis: rail(b, f, .03, st); slots(b + .03, f - .03, 6, .021, -.005, .02)
    brl(b, L - fl, br, 'gun', br * .85)
    if fl: cyl((L - fl, 0, 0), (L, 0, 0), br * 2.4 if sup else br * 1.6, 'black' if sup else 'gun', n=14)
    if brk: brake(L - brk, L, br * 1.6, 3)
    if sc: scope(a - .01, b + .07 * k, .075, .021)
    if bp: bip(f - .04, -.03, .2 * k, .1)
@model('m24-sws', 1.15)
def m24():
    with gun(1.092): bolt(1.092, 1.0, 'odg')
@model('m40-rifle', 1.17)
def m40():
    with gun(1.12): bolt(1.12, 1.0, 'olive', magh=.03)
@model('m110-sass', 1.18)
def m110():
    with gun(1.18): bolt(1.18, .92, 'tan', 'tan', chassis=True, semi=True, magh=.1, fl=.18, sup=1)
@model('l96a1', 1.22)
def l96():
    with gun(1.18): bolt(1.18, 1.0, 'olive', thumb=True, magh=.08)
@model('awm', 1.3)
def awm():
    with gun(1.27): bolt(1.27, 1.05, 'olive', thumb=True, magh=.07, brk=.09, br=.011)
@model('tac-50', 1.5)
def tac50():
    with gun(1.448): bolt(1.448, 1.2, 'black', chassis=False, brk=.12, br=.014, magh=.08)
@model('hecate-ii', 1.42)
def hecate():
    with gun(1.38): bolt(1.38, 1.1, 'green', chassis=True, brk=.13, br=.014, magh=.09, rc='green')
@model('trg', 1.18)
def trg():
    with gun(1.15): bolt(1.15, .98, 'olive', chassis=True, magh=.07)
@model('psg1', 1.26)
def psg1():
    with gun(1.23):
        bolt(1.23, 1.0, 'black', semi=True, magh=.14, bp=False, br=.009); box(.5, 0, .02, .44, .038, .062, 'gun')
        for s in S2: tube([(.88, s * .01, -.04), (.86, s * .09, -.33)], .007, 'gun')
@model('ssg-69', 1.16)
def ssg69():
    with gun(1.14): bolt(1.14, .97, 'green', magh=.02)
@model('sv-98', 1.22)
def sv98():
    with gun(1.2): bolt(1.2, 1.0, 'black', chassis=True, magh=.07, rc='black', fl=.0)
@model('vss', .92)
def vss():
    with gun(.894):
        slab([(.24, .025), (.2, -.07), (.16, -.07), (.17, -.02), (.03, -.07), (0, -.07), (0, .02), (.08, .028)], .034, 'lamin'); slab([(.21, -.06), (.24, -.06), (.26, -.035), (.22, -.035)], .034, 'black'); box(.38, 0, 0, .3, .034, .056, 'gun'); trig(.33, z=-.03); mag(.42, -.026, .05, .1, 0, 'black', floor='black')
        body([(.53, .021, .026, 0), (.62, .022, .027, 0)], 'lamin', 14); cyl((.6, 0, .006), (.894, 0, .006), .022, 'black', n=16); scope(.26, .5, .08, .016, y=.02)
@model('ksvk', 1.45)
def ksvk():
    """Bullpup: the action sits in the butt behind the grip."""
    with gun(1.42, z=.33):
        slab([(0, .03), (.42, .03), (.44, -.04), (.42, -.08), (.05, -.09), (0, -.06)], .046, 'black'); grip(.5, z=-.04, h=.1, w=.03, m='black'); trig(.58, z=-.04); mag(.24, -.07, .08, .1, 0, 'black', floor='black')
        slab([(.42, .03), (.82, .02), (.82, -.04), (.44, -.04)], .044, 'black'); brl(.82, 1.32, .013); brake(1.3, 1.42, .022, 3); post(.98, .06); rail(.2, .78, .05, 'black'); scope(.3, .72, .1, .022); bip(.78, -.03, .25, .14)
@model('qbu-88', .95)
def qbu88():
    with gun(.92):
        slab([(0, .02), (.36, .03), (.38, -.04), (.33, -.07), (.04, -.08), (0, -.06)], .04, 'polyg'); slab([(.36, .03), (.62, .02), (.62, -.035), (.38, -.04)], .04, 'polyg'); slab([(.4, -.04), (.47, -.04), (.47, -.12), (.4, -.1)], .03, 'polyg'); trig(.45, z=-.045)
        mag(.2, -.07, .05, .1, .01, 'black', floor='black'); brl(.62, .92, .0085); post(.8, .045); scope(.15, .5, .09, .018); bip(.62, -.03, .2, .1); box(.3, 0, .05, .16, .02, .03, 'polyg')
@model('k14', 1.17)
def k14():
    with gun(1.15): bolt(1.15, .98, 'black', chassis=True, magh=.07)

# ---------- submachine guns ----------
def smg(L, rec=(.18, .46), h=.05, m='gun', stock='fold', mx=.33, mh=.17, mc=.01, mm='black', gx=.25, gm='poly', side=0, top=0, shroud=0, sup=0, wood=None):
    a, b = rec; box((a + b) / 2, 0, 0, b - a, .036, h, m)
    if stock == 'fold': [tube([(a, s * .016, .0), (.04, s * .016, -.01), (0, s * .016, -.03), (0, s * .016, -.09), (.03, s * .016, -.1)], .005, 'gun') for s in S2]; box(.01, 0, -.06, .02, .04, .09, 'black')
    elif stock == 'solid': slab([(a, .02), (a, -.03), (.03, -.08), (0, -.08), (0, .02)], .034, wood or gm)
    elif stock == 'tube': rod(0, a, -.005, .012, 'gun'); box(.01, 0, -.035, .02, .036, .07, 'gun')
    grip(gx, z=-h / 2, h=.09, w=.028, m=gm); trig(gx + .07, z=-h / 2, w=.06, h=.03)
    if side: box(mx, -.1, 0, .03, .17, .03, mm)
    elif not top: mag(mx, -h / 2, .036, mh, mc, mm, t=.022, floor='black')
    if shroud: cyl((b - .02, 0, 0), (b + shroud, 0, 0), .025, m, n=16); [box(b + .02 + i * shroud / 6, s * .025, 0, .012, .004, .02, 'black') for i in range(6) for s in S2]
    brl(b, L - sup, .009); sup and cyl((L - sup, 0, 0), (L, 0, 0), .024, 'black', n=16); post(b - .02, .04); box(a + .03, 0, h / 2 + .01, .02, .02, .02, 'gun')
    if wood: slab([(b, -.02), (b - .12, -.02), (b - .12, -.06), (b - .02, -.07)], .036, wood)
@model('mp7', .65)
def mp7():
    with gun(.638):
        smg(.638, (.16, .42), .07, 'poly', 'tube', .29, .14, 0, 'poly', .29); rail(.18, .42, .045, 'black'); reddot(.3, .05); slab([(.42, -.035), (.36, -.035), (.36, -.1), (.38, -.1)], .03, 'poly')
@model('p90', .52)
def p90():
    """Bullpup with the magazine lying along the top."""
    with gun(.505):
        slab([(0, .03), (.38, .03), (.44, .0), (.44, -.04), (.33, -.05), (.32, -.12), (.26, -.12), (.25, -.06), (.17, -.06), (.17, -.12), (.11, -.12), (.1, -.05), (0, -.06)], .05, 'black'); box(.27, 0, .05, .32, .046, .035, 'glass'); [cyl((.13 + i * .03, 0, .05), (.15 + i * .03, 0, .05), .006, 'brass', n=8) for i in range(9)]
        brl(.44, .505, .008); box(.33, 0, .08, .08, .03, .04, 'black'); cyl((.32, 0, .1), (.36, 0, .1), .014, 'glass', n=12)
@model('ump', .7)
def ump():
    with gun(.69): smg(.69, (.18, .5), .06, 'poly', 'fold', .4, .16, .0, 'poly', .3); rail(.2, .5, .04, 'black')
@model('thompson', .88)
def thompson():
    with gun(.856):
        smg(.856, (.25, .5), .05, 'gun', 'solid', .4, .17, 0, 'gun', .32, wood='beech'); slab([(.5, -.02), (.62, -.02), (.62, -.06), (.52, -.07)], .036, 'beech'); [cyl((.56 + i * .012, 0, 0), (.565 + i * .012, 0, 0), .014, 'gun', n=12) for i in range(10)]; box(.83, 0, 0, .05, .03, .03, 'gun')
@model('mp40', .85)
def mp40():
    with gun(.833): smg(.833, (.2, .52), .045, 'gun', 'fold', .44, .2, 0, 'gun', .32, gm='black'); box(.47, 0, -.04, .05, .04, .03, 'gun'); box(.8, 0, -.018, .04, .02, .014, 'gun')
@model('sten', .78)
def sten():
    """A steel tube, a side magazine and a frame stock."""
    with gun(.762):
        cyl((.15, 0, 0), (.48, 0, 0), .024, 'gun', n=16); tube([(.15, 0, .0), (.02, 0, .01), (0, 0, -.06), (.02, 0, -.09), (.12, 0, -.04)], .007, 'gun'); trig(.24, z=-.024); slab([(.22, -.024), (.25, -.024), (.25, -.07), (.22, -.07)], .02, 'gun')
        box(.42, -.1, 0, .03, .17, .03, 'gun'); cyl((.42, -.03, 0), (.42, -.016, 0), .02, 'gun', n=12); cyl((.48, 0, 0), (.6, 0, 0), .02, 'gun', n=16); [box(.5 + i * .02, s * .02, 0, .01, .003, .014, 'black') for i in range(5) for s in S2]; brl(.6, .762, .009); post(.75, .03)
@model('ppsh-41', .86)
def ppsh():
    with gun(.843):
        slab([(.28, .024), (.28, -.03), (.03, -.085), (0, -.08), (0, .02), (.1, .03)], .036, 'beech'); box(.42, 0, .0, .3, .036, .05, 'gun'); cyl((.5, 0, .0), (.79, 0, .0), .024, 'gun', n=16); [box(.53 + i * .035, s * .024, .0, .014, .004, .02, 'black') for i in range(7) for s in S2]; brl(.78, .843, .0085); box(.82, 0, .02, .03, .03, .04, 'gun'); trig(.32, z=-.03)
        cyl((.385, -.025, -.1), (.385, .025, -.1), .095, 'gun', n=28)
@model('pp-19-bizon', .68)
def bizon():
    with gun(.66):
        smg(.66, (.18, .45), .05, 'gun', 'fold', .4, .0, 0, 'black', .27, top=1); cyl((.25, 0, -.05), (.56, 0, -.05), .033, 'black', n=18); [cyl((.26 + i * .05, 0, -.05), (.27 + i * .05, 0, -.05), .035, 'gun', n=18) for i in range(6)]; box(.2, 0, .03, .05, .03, .02, 'gun')
@model('kriss-vector', .64)
def vector():
    with gun(.617):
        slab([(.12, .03), (.46, .03), (.5, .0), (.5, -.07), (.44, -.1), (.36, -.06), (.24, -.06), (.22, -.11), (.16, -.11), (.14, -.03), (.12, -.03)], .045, 'black'); smg(.617, (.12, .2), .05, 'black', 'fold', .32, .2, 0, 'black', .2, gm='black'); rail(.16, .46, .045, 'black')
@model('mac-10', .55)
def mac10():
    with gun(.548): box(.37, 0, 0, .27, .05, .1, 'gun'); smg(.548, (.3, .45), .05, 'gun', 'tube', .3, .14, 0, 'black', .3); cyl((.45, 0, .0), (.548, 0, .0), .022, 'black', n=16)
@model('sterling-smg', .7)
def sterling():
    with gun(.686):
        cyl((.15, 0, 0), (.55, 0, 0), .025, 'black', n=16); [cyl((.38 + i * .025, 0, 0), (.39 + i * .025, 0, 0), .027, 'gun', n=16) for i in range(7)]; tube([(.15, 0, -.01), (.05, 0, .0), (0, 0, -.06), (.06, 0, -.08), (.15, 0, -.04)], .007, 'gun'); grip(.2, z=-.025, h=.09, w=.026, m='black'); trig(.27, z=-.025)
        box(.4, -.1, 0, .035, .16, .03, 'black'); brl(.55, .686, .009); post(.6, .035)
@model('qcw-05', .52)
def qcw05():
    with gun(.5):
        slab([(0, .025), (.3, .03), (.34, .0), (.34, -.04), (.28, -.05), (.27, -.11), (.21, -.11), (.2, -.05), (.04, -.06), (0, -.05)], .045, 'polyg'); mag(.12, -.055, .04, .14, .015, 'black', floor='black'); cyl((.3, 0, 0), (.5, 0, 0), .028, 'black', n=18); box(.18, 0, .05, .1, .025, .03, 'black')
@model('beretta-m12', .66)
def m12():
    with gun(.645): smg(.645, (.2, .48), .055, 'gun', 'fold', .33, .17, .0, 'gun', .27); slab([(.38, -.03), (.44, -.03), (.44, -.1), (.39, -.09)], .03, 'poly')
@model('pm-9', .42)
def pm9():
    with gun(.399): box(.22, 0, 0, .25, .045, .06, 'gun'); grip(.2, z=-.03, h=.1, w=.03, m='poly'); trig(.27, z=-.03); mag(.2, -.11, .03, .06, 0, 'black'); slab([(.34, -.03), (.38, -.03), (.38, -.09), (.35, -.09)], .03, 'poly'); brl(.345, .399, .009); box(.28, 0, .04, .04, .02, .02, 'gun')

# ---------- pistols ----------
def pistol(L, sh=.032, fr='black', sl='gun', gx=.03, gh=.11, rake=.03, open_=False, ham=True, tog=False, comp=0):
    """Slide along the top, frame and grip below; x from the back of the slide."""
    if tog: rod(0, L * .55, .0, .012, sl); [cyl((L * .1 + i * .04, -.015, .012), (L * .1 + i * .04, .015, .012), .012, sl, n=12) for i in range(2)]; brl(L * .5, L, .009)
    elif open_: box(L * .3, 0, 0, L * .6, .03, sh, sl); box(L * .8, 0, .006, L * .4, .03, sh * .55, sl); brl(L * .55, L, .009)
    else: box(L / 2, 0, 0, L, .03, sh, sl); [box(.012 + i * .007, s * .0155, .0, .003, .002, sh * .8, 'black') for i in range(5) for s in S2]
    slab([(0, -sh / 2), (L * .8, -sh / 2), (L * .8, -sh / 2 - .015), (gx + .06, -sh / 2 - .016), (gx + .04 - rake, -sh / 2 - gh), (gx - .02 - rake, -sh / 2 - gh), (gx - .01, -sh / 2)], .028, fr)
    trig(gx + .07, z=-sh / 2 - .012, w=.045, h=.025); ham and box(.002, 0, sh / 2 - .004, .01, .01, .014, 'gun'); box(L - .01, 0, sh / 2 + .004, .006, .006, .008, 'gun'); box(.012, 0, sh / 2 + .004, .008, .016, .008, 'gun')
    comp and box(L + comp / 2, 0, 0, comp, .03, sh, sl)
P_ = dict(az=-60, el=12)
@model('m1911', .24, **P_)
def m1911():
    with gun(.216, z=.12, pitch=0): pistol(.216, .033, 'beech', 'gun', .035, .1, .02)
@model('beretta-92', .24, **P_)
def b92():
    with gun(.217, z=.12, pitch=0): pistol(.217, .034, 'black', 'gun', .035, .11, .025, open_=True)
@model('glock', .22, **P_)
def glock():
    with gun(.204, z=.12, pitch=0): pistol(.204, .03, 'black', 'gun', .035, .11, .03, ham=False)
@model('p226', .22, **P_)
def p226():
    with gun(.196, z=.12, pitch=0): pistol(.196, .036, 'black', 'gun', .035, .11, .025)
@model('p320', .22, **P_)
def p320():
    with gun(.203, z=.12, pitch=0): pistol(.203, .032, 'tan', 'tan', .035, .11, .03, ham=False)
@model('makarov', .18, **P_)
def makarov():
    with gun(.1615, z=.1, pitch=0): pistol(.1615, .03, 'black', 'gun', .025, .095, .015)
@model('tt-33', .21, **P_)
def tt33():
    with gun(.195, z=.12, pitch=0): pistol(.195, .03, 'black', 'gun', .03, .1, .02)
@model('qsz-92', .21, **P_)
def qsz92():
    with gun(.19, z=.12, pitch=0): pistol(.19, .032, 'black', 'gun', .035, .105, .025)
@model('five-seven', .22, **P_)
def fiveseven():
    with gun(.208, z=.12, pitch=0): pistol(.208, .032, 'black', 'black', .035, .12, .03, ham=False)
@model('hi-power', .21, **P_)
def hipower():
    with gun(.199, z=.12, pitch=0): pistol(.199, .032, 'beech', 'gun', .035, .1, .02)
@model('walther-p38', .23, **P_)
def p38():
    with gun(.216, z=.12, pitch=0): pistol(.216, .032, 'black', 'gun', .035, .1, .02, open_=True)
@model('luger-p08', .24, **P_)
def luger():
    """Toggle lock rising behind the barrel."""
    with gun(.222, z=.12, pitch=0): pistol(.222, .028, 'beech', 'gun', .04, .1, .045, tog=True)
@model('usp', .21, **P_)
def usp():
    with gun(.194, z=.12, pitch=0): pistol(.194, .033, 'black', 'black', .035, .11, .028, ham=True)

# ---------- grenade launchers ----------
@model('m79', .76)
def m79():
    with gun(.731):
        slab([(.27, .03), (.27, -.03), (.03, -.085), (0, -.085), (0, .03), (.1, .04)], .04, 'beech'); box(.33, 0, 0, .12, .05, .07, 'gun'); trig(.33, z=-.035); slab([(.39, -.025), (.5, -.025), (.5, -.055), (.39, -.05)], .045, 'beech')
        cyl((.39, 0, .005), (.731, 0, .005), .028, 'gun', n=20); cyl((.72, 0, .005), (.733, 0, .005), .022, 'black', n=18); slab([(.43, .035), (.47, .035), (.47, .09), (.45, .09)], .01, 'gun')
def ugl(L, m='black', rifle=True, rm='black', muzzle=False):
    """Under-barrel launcher shown under a short slice of its rifle."""
    if rifle: box(.0, 0, .07, .5, .04, .06, rm); rail(-.24, .24, .105, rm); brl(.25, .5, .008); post(.24, .05, z=.1)
    cyl((-.12, 0, -.0), (L - .12, 0, 0), .028, m, n=20); cyl((L - .13, 0, 0), (L - .12, 0, 0), .02, 'black', n=18); box(-.05, 0, .035, L * .7, .02, .025, m); trig(-.06, z=-.024, w=.05); slab([(-.12, -.02), (-.06, -.02), (-.08, -.11), (-.13, -.11)], .03, m)
    if muzzle: cyl((L - .12, 0, 0), (L - .1, 0, 0), .03, 'gun', n=20)
@model('m203', .55, **INF)
def m203():
    with at(0, 0, .3, pitch=4): ugl(.38)
@model('m320', .55, **INF)
def m320():
    with at(0, 0, .3, pitch=4): ugl(.35, 'black'); slab([(.2, -.04), (.26, -.04), (.26, -.09), (.22, -.09)], .03, 'black')
@model('ag36', .55, **INF)
def ag36():
    with at(0, 0, .3, pitch=4): ugl(.35, 'black', rm='black'); box(-.02, .03, .0, .08, .01, .04, 'gun')
@model('gp-25', .55, **INF)
def gp25():
    with at(0, 0, .3, pitch=4): ugl(.32, 'gun', rm='lamin', muzzle=True); box(-.15, .02, .0, .03, .01, .05, 'gun')
def rgl(L, m='black', st='black', cyl_m='gun', n=6):
    """Six-shot revolver launcher: cylinder behind a short barrel, folding stock."""
    with at(L * .42, 0, -.01): cyl((-.07, 0, 0), (.07, 0, 0), .08, cyl_m, n=24); [cyl((-.071, .05 * math.cos(math.tau * k / n), .05 * math.sin(math.tau * k / n)), (-.072, .05 * math.cos(math.tau * k / n), .05 * math.sin(math.tau * k / n)), .02, 'black', n=12) for k in range(n)]
    cyl((L * .42 + .07, 0, 0), (L, 0, 0), .03, m, n=18); rod(L * .3, L * .42 + .1, .07, .008, m); box(L * .3, 0, .03, .06, .03, .08, m); grip(L * .3, z=-.02, h=.1, w=.03, m=st); trig(L * .35, z=-.02); slab([(L * .55, -.03), (L * .62, -.03), (L * .62, -.11), (L * .57, -.11)], .03, st)
    [tube([(L * .27, s * .015, .02), (.02, s * .015, .0), (0, s * .015, -.06)], .006, 'gun') for s in S2]; box(.01, 0, -.04, .02, .04, .07, st); box(L * .45, 0, .09, .06, .03, .03, 'black')
@model('milkor-mgl', .8)
def mgl():
    with gun(.778): rgl(.778, 'odg', 'black', 'odg')
@model('rg-6', .72)
def rg6():
    with gun(.69): rgl(.69, 'gun', 'black', 'gun')
def agl(L, rl, h, m='gun', box_=(.3, .2, .22), drum=0, belt=1, sight='black', rx=0, tri=.75):
    """Automatic grenade launcher on its tripod."""
    tripod(h, tri)
    with at(rx, 0, h + .18, pitch=6):
        box(-rl / 2 + .1, 0, 0, rl, .16, .18, m); cyl((.1, 0, .0), (L - rl / 2 + .1, 0, 0), .028, m, n=18); cyl((L - rl / 2 + .06, 0, 0), (L - rl / 2 + .1, 0, 0), .04, 'black', n=18); box(-.05, 0, .14, .2, .06, .08, sight); [tube([(-rl + .12, s * .05, .02), (-rl + .02, s * .07, .02), (-rl + .02, s * .07, -.1)], .013, 'black') for s in S2]
        if belt: box(-.1, .26, -.1, box_[0], box_[1], box_[2], 'odg'); tube([(-.1, .16, .02), (-.1, .09, .05)], .03, 'brass')
        if drum: cyl((-.05, -.05, -.15), (-.05, .05, -.15), .11, 'black', n=24)
@model('ags-17', 1.3, **INF)
def ags17():
    agl(.84, .5, .35, 'green', drum=0); cyl((.0, .25, .28), (.0, .25, .5), .14, 'green', n=24)
@model('ags-30', 1.25, **INF)
def ags30(): agl(1.165, .45, .32, 'green', box_=(.25, .18, .18))
@model('qlz-87', 1.05, **INF)
def qlz87():
    """Light enough to fire from its own bipod; shown on the tripod with a drum."""
    agl(.97, .35, .32, 'polyg', drum=1, belt=0, tri=.6); box(.1, 0, .72, .18, .03, .05, 'black')
@model('hk-gmg', 1.2, **INF)
def gmg(): agl(1.09, .55, .36, 'gun', sight='black')
@model('mk47', 1.05, **INF)
def mk47(): agl(.94, .5, .36, 'tan', sight='black'); box(.0, -.12, .75, .2, .1, .14, 'black')
@model('k4-gl', 1.15, **INF)
def k4(): agl(1.072, .55, .36, 'odg')
@model('type-96-agl', 1.05, **INF)
def t96(): agl(.975, .48, .34, 'odg')

# ---------- mortars ----------
def mortar(L, r, br, el=60, m='olive', bp=True, plate='round', pr=None):
    """Tube on a baseplate with a bipod and sight."""
    pr = pr or br
    if plate == 'round': cyl((-.4 * L, 0, 0), (-.4 * L, 0, .05), pr, m, pr * .9, n=28)
    else: box(-.4 * L, 0, .03, pr * 2, pr * 1.6, .06, m)
    cyl((-.4 * L, 0, .05), (-.4 * L, 0, .1), r * 2.5, 'gun', n=20)
    with at(-.4 * L, 0, .08, pitch=el): cyl((0, 0, 0), (L, 0, 0), r * 1.15, m, n=24); cyl((0, 0, 0), (L * .1, 0, 0), r * 1.5, 'gun', n=22); cyl((L - .01, 0, 0), (L + .01, 0, 0), r * .9, 'black', n=20); cyl((L * .45, 0, 0), (L * .5, 0, 0), r * 1.45, 'gun', n=22)
    if bp:
        tx = -.4 * L + L * .5 * math.cos(math.radians(el)); tz = .08 + L * .5 * math.sin(math.radians(el))
        [tube([(tx, 0, tz), (tx + L * .25, s * L * .22, .02)], r * .45, m) for s in S2]; tube([(tx + L * .17, -L * .15, tz * .35), (tx + L * .17, L * .15, tz * .35)], r * .4, m); box(tx - .02, .06, tz - .02, .07, .05, .06, 'gun'); cyl((tx - .04, .09, tz + .04), (tx - .04, .09, tz + .1), .015, 'black')
M_ = dict(az=-50, el=16)
r_ = lambda i, size, *a, **k: model(i, size, **M_)(lambda: mortar(*a, **k))
r_('m224', 1.15, 1.0, .03, .2, 60, 'olive'); r_('m252', 1.45, 1.27, .041, .3, 60, 'olive'); r_('2b14', 1.4, 1.2, .041, .32, 60, 'green'); r_('l16', 1.45, 1.28, .041, .3, 62, 'nato'); r_('m2-mortar', 1.0, .73, .03, .18, 62, 'olive', plate='square'); r_('m1-mortar', 1.3, 1.25, .041, .26, 60, 'olive', plate='square'); r_('brandt-27-31', 1.3, 1.11, .041, .25, 60, 'khaki', plate='square'); r_('soltam-k6', 2.0, 1.75, .06, .45, 58, 'tan')
@model('2s12', 3.2, **M_)
def sani():
    mortar(1.75, .06, .5, 58, 'green')
    with at(-.2, 1.5, 0, yaw=-20): box(0, 0, .55, 1.4, .25, .1, 'green'); [tyre(0, s * .55, .4, .4, .2, 'green') for s in S2]; tube([(.7, 0, .55), (1.3, 0, .4)], .04, 'green')
@model('pm-38', 3.0, **M_)
def pm38():
    mortar(1.86, .06, .5, 58, 'green')
    with at(.2, 1.3, 0): [tyre(0, s * .6, .45, .45, .18, 'green') for s in S2]; cyl((0, -.6, .45), (0, .6, .45), .04, 'gun')
@model('2b9', 4.4, az=-46, el=16)
def vasilek():
    """Wheeled automatic gun-mortar with its four-round clip."""
    G = 'green'; [tyre(0, s * .75, .4, .4, .2, G) for s in S2]; box(0, 0, .45, .5, 1.3, .2, G); [tube([(-.1, s * .3, .45), (-1.8, s * .5, .05)], .05, G) for s in S2]; [box(-1.85, s * .5, .1, .2, .3, .2, 'army') for s in S2]
    with at(.0, 0, .75, pitch=25): cyl((-.4, 0, 0), (1.8, 0, 0), .05, G, n=20); box(-.1, 0, 0, .7, .2, .2, G); box(-.2, 0, .18, .3, .12, .12, 'black'); [cyl((-.3, -.04 + i * .027, .28), (.05, -.04 + i * .027, .28), .012, 'brass', n=8) for i in range(4)]; cyl((1.78, 0, 0), (1.82, 0, 0), .04, 'black')
@model('2s4', 8.6, az=-46, el=16)
def tyulpan():
    """Tracked carrier with the 240 mm mortar raised over the rear."""
    G = 'green'; tracked(G, 7.94, 3.25, 1.8); box(-.4, 0, 2.0, 3.0, 2.4, .4, G)
    with at(-4.0, 0, .6, yaw=180, pitch=62): cyl((0, 0, 0), (4.7, 0, 0), .19, G, n=26); cyl((0, 0, 0), (.6, 0, 0), .3, 'gun', n=24); cyl((4.68, 0, 0), (4.72, 0, 0), .15, 'black', n=22); [cyl((x, 0, 0), (x + .1, 0, 0), .24, 'gun', n=24) for x in (1.6, 3.2)]
    box(-4.0, 0, .2, 1.4, 1.6, .25, 'army'); [tube([(-3.3, s * .9, .9), (-3.9, s * .4, .3)], .1, 'army') for s in S2]
@model('2s9', 6.4, az=-46, el=16)
def nona():
    G = 'green'; tracked(G, 6.0, 2.63, 1.55); box(-.2, 0, 1.6, 2.2, 1.9, .2, G); cyl((-.6, 0, 1.6), (-.6, 0, 2.05), .95, G, .82, n=8)
    with at(-.2, 0, 1.9, pitch=8): cyl((0, 0, 0), (2.8, 0, 0), .075, G, n=20); cyl((0, 0, 0), (.5, 0, 0), .12, G, n=20); cyl((2.78, 0, 0), (2.82, 0, 0), .065, 'black', n=18)
@model('cardom', 7.4, az=-46, el=18)
def cardom():
    """Eight-wheeled carrier with the recoil mortar in its open rear bay."""
    G = 'tan'; wheels8(G, 7.0, 2.7); box(-1.6, 0, 1.9, 3.2, 2.5, .1, 'army')
    with at(-2.2, 0, 1.95): box(0, 0, .15, 1.2, 1.0, .3, 'gun')
    with at(-2.2, 0, 2.1, pitch=55): cyl((0, 0, 0), (1.75, 0, 0), .075, G, n=20); cyl((0, 0, 0), (.5, 0, 0), .12, 'gun', n=20); cyl((1.73, 0, 0), (1.77, 0, 0), .065, 'black', n=18); box(.6, .14, 0, .3, .1, .12, 'black')
    box(1.9, 0, 1.95, 1.2, 2.2, .3, G)
@model('nemo', 8, az=-46, el=16)
def nemo():
    """Unmanned single-barrel mortar turret on an eight-wheeled carrier."""
    G = 'nato'; wheels8(G, 7.7, 2.8)
    with at(-1.2, 0, 2.0): cyl((0, 0, 0), (0, 0, .25), .9, G, n=24); blk(-.8, .9, 1.6, .25, .95, G, f=.3, s=.1)
    with at(-.8, 0, 2.6, pitch=30): cyl((0, 0, 0), (3.0, 0, 0), .075, G, n=20); cyl((0, 0, 0), (.9, 0, 0), .12, G, n=20); cyl((2.98, 0, 0), (3.02, 0, 0), .065, 'black', n=18)

# ---------- towed guns ----------
def tw(ids, total, G, tip, r=.105, wr=.6, trail=4.4, spread=24, shield=False, mb=1, jacket=.45, pitch=14, bogie=False, apu=False, z=1.25, wy=1.05):
    """Split-trail gun in firing position (same drawing as the armour module's)."""
    c = tip * .5 - trail * .5
    def go():
        with at(-c):
            [tyre(x, s * wy, wr, wr, .34, G) for s in S2 for x in ((-.62, .62) if bogie else (0,))]; box(0, 0, z * .6, .8, wy * 2 - .4, .3, G); cyl((0, 0, z * .56), (0, 0, z * .8), .4, G); [box(-.1, s * .32, z, 1.0, .12, .85 * z / 1.25, G) for s in S2]; gun2(0, z + .1, tip, r, G, pitch, jacket, mb, .24 * max(.5, r / .105))
            for s in S2:
                with at(-.3, s * .45, z * .5, yaw=180 - s * spread): box(trail / 2, 0, 0, trail, .24, .3, G); box(trail, 0, -.18, .3, .8, .7, 'army')
            if shield: rings(G, [[(.35 + q, -wy * .9, z * .6), (.35 + q, wy * .9, z * .6), (.2 + q, wy * .9, z * 1.55), (.2 + q, -wy * .9, z * 1.55)] for q in (0, .05)])
            if apu: box(1.1, 0, .72, .8, 1.1, .6, 'army')
    model(ids, total, az=-52, el=17)(go)
tw('m101', 6.2, 'olive', 3.1, .075, .5, 3.2, 22, shield=True, mb=0, jacket=.4, pitch=10, z=1.05, wy=.95)
tw('m114', 7.4, 'olive', 3.9, .1, .55, 3.8, 22, shield=True, mb=0, jacket=.35, pitch=12)
tw('m198', 11, 'olive', 6.4, .11, .6, 5.0, 22, mb=1, jacket=.3, pitch=14)
tw('fh70', 12.4, 'nato', 6.4, .11, .6, 5.0, 22, mb=1, jacket=.32, pitch=12, apu=True)
tw('2a36', 12.3, 'green', 8.4, .1, .62, 4.6, 22, shield=True, mb=1, jacket=.25, pitch=10)
tw('2a65', 12.7, 'green', 7.6, .11, .62, 4.8, 22, shield=True, mb=1, jacket=.3, pitch=12)
tw('ml-20', 8.2, 'green', 4.6, .1, .62, 4.0, 22, shield=True, mb=1, jacket=.42, pitch=10)
tw('zis-3', 6.0, 'green', 3.4, .05, .45, 2.8, 24, shield=True, mb=1, jacket=.4, pitch=6, z=.95, wy=.8)
tw('d-44', 8.3, 'green', 4.8, .055, .45, 3.2, 22, shield=True, mb=1, jacket=.28, pitch=5, z=.95, wy=.85)
tw('bs-3', 9.4, 'green', 6.0, .065, .5, 3.6, 22, shield=True, mb=1, jacket=.28, pitch=6, z=1.05, wy=.95)
tw('m-30-howitzer', 6.0, 'green', 2.9, .08, .55, 3.0, 22, shield=True, mb=0, jacket=.5, pitch=12, z=1.05, wy=.95)
tw('lefh-18', 6.1, 'ger', 3.0, .07, .6, 3.0, 22, shield=True, mb=0, jacket=.45, pitch=12, z=1.05, wy=.95)
tw('kh179', 10.4, 'nato', 7.1, .11, .6, 4.8, 22, mb=1, jacket=.3, pitch=12)
tw('atags', 12, 'army', 8.1, .11, .62, 5.0, 22, mb=1, jacket=.28, pitch=12, bogie=True, apu=True)
tw('long-tom', 11, 'olive', 7.0, .1, .6, 5.2, 22, mb=0, jacket=.3, pitch=12, bogie=True)
tw('type-91-howitzer', 4.8, 'khaki', 2.6, .07, .6, 2.6, 22, shield=True, mb=0, jacket=.45, pitch=12, z=1.0, wy=.85)
tw('indian-field-gun', 6, 'jungle', 3.9, .07, .5, 3.0, 22, mb=1, jacket=.35, pitch=10, z=1.0, wy=.9)
tw('mod-56', 3.7, 'green', 1.6, .07, .33, 1.8, 26, shield=True, mb=1, jacket=.5, pitch=12, z=.7, wy=.6)
def single(ids, total, G, tip, r, wr, trail, z, plate=False, round_=False, pitch=12, mb=1, jacket=.4, shield=False, bow=False):
    """Single box trail; the 25-pounder sits on its round firing platform, the M102 on a turntable."""
    c = tip * .5 - trail * .5
    def go():
        with at(-c):
            [tyre(0, s * .8, wr, wr, .26, G) for s in S2]; box(0, 0, z * .62, .6, 1.25, .2, G); [box(-.05, s * .28, z, .8, .1, .6, G) for s in S2]; gun2(0, z + .05, tip, r, G, pitch, jacket, mb, .2)
            if bow: tube([(-.2, 0, z * .55), (-trail * .5, 0, z * .95), (-trail, 0, .15)], .1, G)
            else: box(-trail / 2, 0, z * .35, trail, .3, .25, G); box(-trail, 0, .12, .3, .6, .24, 'army')
            if plate: cyl((0, 0, 0), (0, 0, .08), 1.0, 'gun', n=28)
            if round_: cyl((-.1, 0, 0), (-.1, 0, .1), .55, 'gun', n=28); [tube([(-.1, 0, .1), (-.1 + .9 * math.cos(a), .9 * math.sin(a), .02)], .04, G) for a in (0, 2.1, 4.2)]
            if shield: rings(G, [[(.3 + q, -.75, z * .6), (.3 + q, .75, z * .6), (.25 + q, .7, z * 1.35), (.25 + q, -.7, z * 1.35)] for q in (0, .04)])
    model(ids, total, az=-52, el=17)(go)
single('m102', 6.4, 'olive', 3.4, .07, .45, 3.0, .95, round_=True, mb=0, jacket=.3)
single('l118', 7.0, 'nato', 3.9, .07, .48, 3.0, .95, mb=1, jacket=.25, bow=True)
single('25-pounder', 4.8, 'army', 2.5, .06, .55, 2.6, .95, plate=True, mb=1, jacket=.45, shield=True, pitch=10)
