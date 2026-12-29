"""Intercontinental and submarine-launched ballistic missiles. One line each: stages from the tail up, then the nose."""
from modern import *
from gear import MS

def big(L, st, nose='cone', nm='white', bands=(), fins=None, noz=0, lines=(), tip='gun', grid=False):
    """st: [(share of length, diameter, colour)…]; what is left is the nose. nose: cone, ogive, blunt, bus (stepped warhead shroud) or needle (single slim warhead)."""
    x = -L / 2; pr = None
    for k, (f, d, m) in enumerate(st):
        r, e = d / 2, x + f * L
        if pr and abs(pr - r) > .02: cyl((x, 0, 0), (x + abs(pr - r) * 1.6, 0, 0), pr, 'gun', r, n=32); x += abs(pr - r) * 1.6
        elif pr: cyl((x - .012 * L, 0, 0), (x + .006 * L, 0, 0), r * 1.012, 'gun', n=32)
        cyl((x, 0, 0), (e, 0, 0), r, m, n=32); x, pr = e, r
    r, E = pr, L / 2; n = E - x
    S = {'cone': [(0, 1), (.25, .86), (.7, .42), (.93, .13), (1, .02)], 'ogive': [(0, 1), (.3, .95), (.6, .74), (.85, .4), (.96, .16), (1, .02)], 'blunt': [(0, 1), (.4, .97), (.7, .84), (.88, .6), (.97, .28), (1, .03)],
         'bus': [(0, 1), (.22, .98), (.3, .84), (.62, .74), (.86, .36), (.97, .12), (1, .02)], 'needle': [(0, 1), (.16, .52), (.3, .46), (.62, .34), (.92, .1), (1, .02)]}[nose]
    body([(x + n * u, r * k, r * k) for u, k in S], nm, 30); body([(E - n * .1, r * .16, r * .16), (E - n * .02, r * .06, r * .06), (E, .01, .01)], tip, 16)
    R = st[0][1] / 2; T0 = -L / 2
    if noz <= 1: cyl((T0, 0, 0), (T0 - .035 * L, 0, 0), R * .42, 'gun', R * .62, n=24); cyl((T0 - .035 * L, 0, 0), (T0 - .037 * L, 0, 0), R * .54, 'black', n=24)
    else:
        for k in range(noz):
            t = math.tau * (k + .5) / noz; y, z = math.cos(t) * R * .56, math.sin(t) * R * .56; cyl((T0, y, z), (T0 - .03 * L, y, z), R * .2, 'gun', R * .34, n=16); cyl((T0 - .03 * L, y, z), (T0 - .032 * L, y, z), R * .3, 'black', n=16)
    for f, w, m in bands:
        c, rr = 0, R
        for (g, d, _) in st: 
            if f >= c: rr = d / 2
            c += g
        cyl((T0 + f * L, 0, 0), (T0 + (f + w) * L, 0, 0), rr * 1.015, m, n=32)
    for f0, f1, m in lines: [box(T0 + (f0 + f1) / 2 * L, 0, k * R * 1.0, (f1 - f0) * L, .16 * R, .1 * R, m) for k in S2]
    if fins: a, sp = fins; cross(T0 + a * L, T0 + .004 * L, T0 + a * .55 * L, T0 + .004 * L, R * .98, sp, .05 * R, 'gun' if grid else st[0][2])
def icbm(ids, L, st, **k): model(ids, L, **MS)(lambda: big(L, st, **k))

# ---------- United States ----------
icbm('minuteman-iii', 18.2, [(.42, 1.68, 'white'), (.22, 1.32, 'white'), (.13, 1.32, 'green')], nose='ogive', nm='gun', noz=4, bands=((.40, .02, 'gun'), (.63, .015, 'gun')), lines=((.03, .38, 'cream'),))
icbm('minuteman-i', 17, [(.44, 1.68, 'white'), (.236, 1.13, 'white'), (.128, .96, 'green')], nose='needle', nm='gun', noz=4, bands=((.42, .02, 'gun'), (.66, .015, 'gun')), lines=((.03, .4, 'cream'),))
icbm('minuteman-ii', 17.6, [(.425, 1.68, 'white'), (.237, 1.32, 'white'), (.123, .96, 'green')], nose='needle', nm='black', noz=4, bands=((.405, .02, 'gun'), (.645, .015, 'gun')), lines=((.03, .385, 'cream'),))
icbm('peacekeeper', 21.8, [(.38, 2.34, 'jetd'), (.25, 2.34, 'jetd'), (.12, 2.34, 'jetd'), (.06, 2.34, 'gun')], nose='ogive', nm='jetd', bands=((.36, .012, 'cream'), (.62, .012, 'cream')))
icbm('midgetman', 14, [(.42, 1.17, 'olive'), (.26, 1.17, 'olive'), (.12, 1.17, 'olive')], nose='needle', nm='gun', bands=((.40, .015, 'gun'), (.66, .012, 'gun'), (.79, .01, 'gun')))
icbm('titan-i', 31, [(.56, 3.05, 'metal'), (.27, 2.44, 'metal')], nose='needle', nm='gun', noz=2, bands=((.10, .012, 'gun'), (.30, .01, 'gun'), (.53, .03, 'black')), lines=((.05, .5, 'steel'),))
icbm('titan-ii', 31.4, [(.66, 3.05, 'metal'), (.18, 3.05, 'metal')], nose='needle', nm='gun', noz=2, bands=((.08, .01, 'gun'), (.36, .012, 'gun'), (.62, .05, 'gun')), lines=((.05, .6, 'steel'),))
@model('atlas', 25.1, **MS)
def atlas():
    big(25.1, [(.70, 3.05, 'metal'), (.06, 1.9, 'gun')], nose='needle', nm='cream', bands=((.30, .006, 'gun'), (.48, .006, 'gun'))); cyl((-12.4, 0, 0), (-8.0, 0, 0), 2.1, 'metal', 1.62, n=32); [cyl((-12.4, s * 1.5, 0), (-13.3, s * 1.5, 0), .5, 'gun', .8, n=18) for s in S2]; [cyl((-9.5, 0, s * 1.6), (2.6, 0, s * 1.62), .24, 'steel', n=10) for s in S2]
icbm('sentinel', 18.2, [(.42, 1.8, 'white'), (.24, 1.8, 'white'), (.13, 1.6, 'white')], nose='ogive', nm='white', bands=((.40, .015, 'black'), (.64, .012, 'black'), (.2, .03, 'navy')))
icbm('polaris', 9.86, [(.50, 1.37, 'white'), (.26, 1.37, 'white')], nose='blunt', nm='white', noz=4, bands=((.48, .02, 'gun'), (.2, .06, 'black'), (.74, .012, 'gun')))
icbm('poseidon', 10.4, [(.50, 1.88, 'white'), (.24, 1.88, 'white')], nose='blunt', nm='cream', bands=((.48, .02, 'gun'), (.30, .05, 'black'), (.72, .012, 'gun')))
icbm('trident-c4', 10.2, [(.46, 1.88, 'cream'), (.25, 1.88, 'cream')], nose='blunt', nm='cream', bands=((.44, .02, 'gun'), (.70, .015, 'gun'), (.24, .06, 'black')))
icbm('trident-d5', 13.58, [(.50, 2.11, 'jetd'), (.24, 2.11, 'jetd')], nose='blunt', nm='cream', bands=((.48, .018, 'cream'), (.72, .012, 'gun'), (.16, .05, 'black')))
# ---------- Soviet Union and Russia ----------
@model('r-7', 34.2, **MS)
def r7():
    big(34.2, [(.42, 2.15, 'olive'), (.38, 2.6, 'olive')], nose='needle', nm='gun', noz=4, bands=((.78, .012, 'gun'), (.62, .006, 'gun')))
    for k in range(4):
        with at(roll=k * 90): body([(2.4, .12, .12, 1.36), (-2.0, .52, .52, 1.62), (-10.5, 1.12, 1.12, 2.2), (-16.6, 1.36, 1.36, 2.42)], 'green', 24); [cyl((-16.6, y, 2.42 + z), (-17.7, y, 2.42 + z), .3, 'gun', .46, n=12) for y in (-.62, .62) for z in (-.62, .62)]; fin((-15.2, -16.8, 0, 3.6, .1), (-16.0, -16.8, 0, 4.7, .06), 'green')
icbm('r-16', 32, [(.53, 3.0, 'army'), (.26, 2.7, 'army')], nose='needle', nm='gun', noz=6, fins=(.09, 1.1), bands=((.50, .03, 'gun'), (.25, .008, 'gun')))
icbm('r-9', 24.19, [(.56, 2.68, 'army'), (.24, 2.68, 'army')], nose='needle', nm='gun', noz=4, bands=((.53, .05, 'gun'), (.27, .008, 'gun'), (.79, .01, 'gun')), fins=(.07, .7))
icbm('r-36', 32.2, [(.58, 3.0, 'army'), (.24, 3.0, 'army')], nose='needle', nm='gun', noz=6, bands=((.56, .02, 'gun'), (.28, .008, 'gun'), (.76, .008, 'gun')))
icbm('ur-100', 16.97, [(.62, 2.0, 'olive'), (.17, 2.0, 'olive')], nose='needle', nm='gun', noz=4, bands=((.60, .02, 'gun'), (.3, .01, 'gun')))
icbm('rt-2', 21.5, [(.44, 1.84, 'army'), (.21, 1.5, 'army'), (.15, 1.06, 'army')], nose='needle', nm='gun', noz=4, fins=(.09, .5))
icbm('mr-ur-100', 22.5, [(.48, 2.25, 'olive'), (.24, 2.1, 'olive')], nose='bus', nm='olive', bands=((.46, .015, 'gun'), (.70, .012, 'gun')))
icbm('r-36m2', 34.3, [(.60, 3.0, 'army'), (.18, 3.0, 'army')], nose='ogive', nm='army', noz=4, bands=((.58, .012, 'gun'), (.76, .01, 'gun'), (.03, .03, 'gun'), (.32, .006, 'gun')))
icbm('ur-100n', 26, [(.62, 2.5, 'olive'), (.15, 2.5, 'olive')], nose='bus', nm='olive', noz=4, bands=((.60, .015, 'gun'), (.76, .01, 'gun')))
icbm('rt-23', 23.4, [(.40, 2.4, 'green'), (.24, 2.4, 'green'), (.12, 2.4, 'green')], nose='ogive', nm='green', bands=((.38, .015, 'gun'), (.62, .015, 'gun'), (.75, .01, 'gun')))
icbm('rt-21', 18.5, [(.42, 1.79, 'green'), (.24, 1.47, 'green'), (.14, 1.1, 'green')], nose='needle', nm='gun', fins=(.06, .65), grid=True, bands=((.40, .015, 'gun'),))
icbm('topol', 22.3, [(.38, 1.8, 'green'), (.22, 1.55, 'green'), (.18, 1.34, 'green')], nose='needle', nm='green', fins=(.05, .7), grid=True)
icbm('topol-m', 22.7, [(.37, 1.86, 'army'), (.24, 1.61, 'army'), (.14, 1.58, 'army')], nose='ogive', nm='army', bands=((.35, .015, 'gun'), (.60, .012, 'gun')))
icbm('yars', 22.5, [(.37, 2.0, 'army'), (.24, 1.73, 'army'), (.13, 1.7, 'army')], nose='bus', nm='olive', bands=((.35, .015, 'gun'), (.60, .012, 'gun'), (.73, .01, 'gun')))
icbm('rs-26', 17, [(.44, 1.86, 'army'), (.27, 1.7, 'army')], nose='bus', nm='olive', bands=((.42, .015, 'gun'), (.68, .012, 'gun')))
icbm('sarmat', 35.5, [(.56, 3.0, 'jetd'), (.20, 3.0, 'jetd')], nose='ogive', nm='jetd', noz=4, bands=((.54, .012, 'gun'), (.75, .01, 'gun'), (.03, .03, 'gun')))
@model('avangard', 5.4, **MS)
def avangard():
    """The glide vehicle itself; its shape has only been shown in animations."""
    body([(2.7, .05, .03, -.1), (1.6, .42, .22, -.06), (0, .86, .38, 0), (-1.6, 1.16, .5, .04), (-2.5, 1.22, .52, .04), (-2.7, 1.1, .46, .04)], 'jetd', 26); wing((.6, -2.5, .8, -.1, .16), (-1.9, -2.6, 1.9, -.12, .05), 'jetd'); wing((.6, -2.5, -.8, -.1, .16), (-1.9, -2.6, -1.9, -.12, .05), 'jetd'); [fin((-1.5, -2.6, s * .8, .34, .1), (-2.2, -2.7, s * .95, 1.05, .05), 'gun') for s in S2]; body([(2.72, .05, .03, -.1), (2.2, .2, .12, -.08)], 'black', 20)
icbm('r-21', 12.9, [(.76, 1.4, 'green')], nose='needle', nm='gun', noz=4, fins=(.12, .5), bands=((.3, .01, 'gun'), (.55, .01, 'gun')))
icbm('r-11fm', 10.3, [(.70, .88, 'olive')], nose='needle', nm='olive', noz=1, fins=(.12, .62), bands=((.26, .012, 'gun'), (.50, .012, 'gun'), (.69, .015, 'cream')))
icbm('r-13', 11.8, [(.70, 1.3, 'olive')], nose='needle', nm='gun', noz=4, fins=(.10, .55), bands=((.24, .01, 'gun'), (.48, .01, 'gun')))
icbm('r-27', 8.89, [(.72, 1.5, 'green')], nose='cone', nm='gun', bands=((.70, .015, 'gun'), (.34, .012, 'gun')))
icbm('r-29', 13, [(.60, 1.8, 'green'), (.20, 1.8, 'green')], nose='blunt', nm='gun', bands=((.58, .015, 'gun'), (.3, .01, 'gun')))
icbm('r-29r', 14.1, [(.56, 1.8, 'green'), (.22, 1.8, 'green')], nose='bus', nm='cream', bands=((.54, .015, 'gun'), (.3, .01, 'gun')))
icbm('r-39', 16, [(.44, 2.4, 'cream'), (.22, 2.4, 'cream'), (.12, 2.4, 'cream')], nose='blunt', nm='gun', bands=((.42, .018, 'gun'), (.64, .015, 'gun'), (.12, .05, 'black')))
icbm('r-31', 11.06, [(.50, 1.54, 'green'), (.24, 1.54, 'green')], nose='cone', nm='cream', bands=((.48, .018, 'gun'), (.18, .05, 'black'), (.72, .012, 'gun')))
icbm('r-29rm', 14.8, [(.48, 1.9, 'green'), (.26, 1.9, 'green')], nose='bus', nm='gun', bands=((.46, .015, 'gun'), (.72, .012, 'gun'), (.2, .04, 'cream')))
icbm('sineva', 14.8, [(.48, 1.9, 'green'), (.26, 1.9, 'green')], nose='bus', nm='gun', bands=((.46, .015, 'gun'), (.72, .012, 'gun'), (.2, .025, 'white'), (.62, .02, 'white')))
icbm('bulava', 12.1, [(.34, 2.0, 'jetd'), (.24, 2.0, 'jetd'), (.12, 2.0, 'jetd')], nose='ogive', nm='cream', bands=((.32, .015, 'gun'), (.56, .015, 'gun'), (.68, .012, 'gun')))
# ---------- China ----------
icbm('df-4', 28.05, [(.60, 2.25, 'cream'), (.22, 2.25, 'cream')], nose='needle', nm='gun', noz=4, fins=(.06, .9), bands=((.56, .04, 'gun'), (.44, .03, 'red'), (.12, .01, 'gun')))
icbm('df-5', 32.6, [(.62, 3.35, 'cream'), (.20, 3.35, 'cream')], nose='cone', nm='gun', noz=4, fins=(.05, .9), bands=((.60, .02, 'gun'), (.48, .03, 'red'), (.34, .006, 'gun'), (.10, .01, 'gun')))
icbm('df-31', 21.6, [(.42, 2.37, 'brick'), (.25, 2.37, 'brick'), (.10, 2.11, 'brick')], nose='ogive', nm='cream', bands=((.40, .02, 'gun'), (.65, .015, 'gun'), (.3, .02, 'red')))
icbm('df-41', 21, [(.42, 2.25, 'brick'), (.25, 2.25, 'brick'), (.11, 2.25, 'brick')], nose='ogive', nm='cream', bands=((.40, .015, 'gun'), (.65, .012, 'gun'), (.77, .008, 'gun'), (.30, .015, 'red')))
icbm('df-61', 21, [(.43, 2.25, 'olive'), (.25, 2.25, 'olive'), (.11, 2.25, 'olive')], nose='blunt', nm='gun', bands=((.41, .015, 'cream'), (.66, .012, 'cream'), (.30, .02, 'red')))
icbm('jl-1', 10.7, [(.50, 1.4, 'white'), (.26, 1.4, 'white')], nose='blunt', nm='white', noz=4, bands=((.48, .02, 'red'), (.75, .012, 'gun'), (.2, .05, 'black')))
icbm('jl-2', 13, [(.46, 2.0, 'white'), (.26, 2.0, 'white')], nose='blunt', nm='white', bands=((.44, .02, 'red'), (.71, .012, 'gun'), (.2, .05, 'black')))
icbm('jl-3', 13, [(.44, 2.0, 'white'), (.25, 2.0, 'white'), (.08, 2.0, 'white')], nose='blunt', nm='gun', bands=((.42, .02, 'red'), (.68, .012, 'gun')))
# ---------- North Korea ----------
icbm('hwasong-14', 19.8, [(.58, 1.85, 'green'), (.18, 1.4, 'green')], nose='ogive', nm='green', noz=5, bands=((.56, .02, 'gun'), (.70, .008, 'white')))
icbm('hwasong-15', 22.5, [(.56, 2.4, 'white'), (.24, 2.4, 'white')], nose='blunt', nm='white', noz=2, bands=((.54, .02, 'gun'), (.10, .03, 'black'), (.32, .03, 'black'), (.62, .03, 'black')))
icbm('hwasong-17', 26, [(.56, 2.7, 'white'), (.22, 2.42, 'white')], nose='ogive', nm='white', noz=4, bands=((.54, .015, 'gun'), (.10, .03, 'black'), (.32, .03, 'black'), (.62, .03, 'black')))
icbm('hwasong-18', 25, [(.42, 2.2, 'black'), (.24, 2.2, 'white'), (.12, 2.0, 'white')], nose='blunt', nm='white', bands=((.40, .015, 'cream'), (.64, .02, 'black'), (.2, .03, 'white')))
icbm('hwasong-19', 28, [(.42, 2.4, 'black'), (.24, 2.4, 'white'), (.13, 2.4, 'white')], nose='blunt', nm='white', bands=((.40, .015, 'cream'), (.64, .02, 'black'), (.78, .012, 'black')))
icbm('hwasong-20', 28.5, [(.42, 2.5, 'black'), (.24, 2.5, 'black'), (.12, 2.5, 'white')], nose='blunt', nm='white', bands=((.40, .015, 'cream'), (.64, .02, 'cream'), (.77, .012, 'black')))
icbm('pukguksong-1', 7.4, [(.44, 1.13, 'white'), (.26, 1.13, 'white')], nose='blunt', nm='white', bands=((.42, .02, 'black'), (.68, .02, 'black'), (.2, .06, 'black')), fins=(.05, .5), grid=True)
icbm('pukguksong-3', 9.15, [(.48, 1.4, 'white'), (.24, 1.4, 'white')], nose='blunt', nm='white', bands=((.46, .02, 'black'), (.70, .015, 'black')))
# ---------- India and France ----------
icbm('agni-v', 17.5, [(.42, 2.0, 'cream'), (.25, 2.0, 'cream'), (.11, 2.0, 'cream')], nose='ogive', nm='cream', bands=((.40, .015, 'gun'), (.65, .012, 'gun'), (.54, .02, 'orange'), (.57, .015, 'green')))
icbm('k-4', 12, [(.50, 1.3, 'cream'), (.25, 1.3, 'cream')], nose='blunt', nm='cream', bands=((.48, .02, 'gun'), (.3, .03, 'black')))
icbm('k-5', 12, [(.46, 2.4, 'cream'), (.24, 2.4, 'cream'), (.10, 2.4, 'cream')], nose='blunt', nm='gun', bands=((.44, .018, 'gun'), (.68, .015, 'gun'), (.22, .03, 'orange')))
icbm('k-15', 10.22, [(.30, .82, 'gun'), (.52, .74, 'cream')], nose='ogive', nm='cream', bands=((.55, .02, 'orange'),), fins=(.05, .3))
icbm('m45', 11.05, [(.44, 1.93, 'cream'), (.24, 1.93, 'cream'), (.08, 1.93, 'cream')], nose='blunt', nm='cream', noz=4, bands=((.42, .02, 'gun'), (.67, .015, 'gun'), (.2, .05, 'black')))
icbm('m4', 11.5, [(.44, 1.93, 'white'), (.24, 1.93, 'white'), (.09, 1.93, 'white')], nose='blunt', nm='gun', noz=4, bands=((.42, .02, 'gun'), (.67, .015, 'gun'), (.18, .04, 'red')))
icbm('m20', 10.4, [(.52, 1.5, 'white'), (.27, 1.5, 'white')], nose='blunt', nm='cream', noz=4, bands=((.50, .02, 'black'), (.16, .05, 'black'), (.77, .012, 'gun')))
icbm('m51', 12, [(.46, 2.3, 'black'), (.24, 2.3, 'black'), (.07, 2.3, 'cream')], nose='ogive', nm='cream', bands=((.44, .02, 'cream'), (.69, .015, 'cream')))
# ---------- South Korea ----------
icbm('hyunmoo-4-4', 8, [(.62, 1.0, 'navy')], nose='ogive', nm='navy', bands=((.60, .02, 'gun'), (.2, .03, 'white')), fins=(.09, .75))
# ---------- Short-range ballistic missiles ----------
icbm('atacms', 3.96, [(.66, .61, 'olive')], nose='ogive', nm='olive', bands=((.64, .012, 'gun'), (.36, .012, 'gun'), (.50, .025, 'yellow')), fins=(.11, .38))
icbm('prsm', 3.96, [(.74, .43, 'olive')], nose='ogive', nm='olive', bands=((.72, .012, 'gun'), (.42, .012, 'gun'), (.56, .02, 'yellow')), fins=(.09, .28))
icbm('lance', 6.4, [(.60, .56, 'olive')], nose='cone', nm='olive', bands=((.58, .012, 'gun'), (.34, .01, 'gun')), fins=(.12, .42))
icbm('corporal', 13.7, [(.72, .76, 'olive')], nose='cone', nm='olive', bands=((.70, .01, 'gun'), (.40, .01, 'gun'), (.55, .01, 'gun')), fins=(.09, .69))
icbm('sergeant', 10.4, [(.66, .79, 'olive')], nose='cone', nm='olive', bands=((.64, .012, 'gun'), (.44, .01, 'gun'), (.22, .01, 'gun')), fins=(.10, .62))
icbm('redstone', 21.1, [(.60, 1.78, 'olive'), (.12, 1.62, 'olive')], nose='cone', nm='olive', bands=((.58, .02, 'gun'), (.30, .008, 'white')), fins=(.10, 1.0))
icbm('pershing-1', 10.5, [(.36, 1.02, 'olive'), (.27, 1.02, 'olive')], nose='cone', nm='olive', bands=((.34, .02, 'gun'), (.61, .02, 'gun')), fins=(.07, .55))
icbm('df-11', 8.5, [(.62, .86, 'green')], nose='ogive', nm='green', bands=((.60, .02, 'gun'), (.30, .02, 'white')), fins=(.10, .42))
icbm('df-15', 9.1, [(.64, 1.0, 'army')], nose='needle', nm='army', bands=((.62, .025, 'gun'), (.32, .02, 'white')), fins=(.09, .48))
icbm('sky-spear', 8.0, [(.40, .57, 'white'), (.40, .41, 'white')], nose='cone', nm='gun', bands=((.38, .02, 'gun'), (.60, .015, 'navy')), fins=(.09, .42))
icbm('hyunmoo-2', 7.3, [(.64, .92, 'olive')], nose='cone', nm='gun', bands=((.62, .015, 'gun'), (.30, .012, 'cream')), fins=(.09, .34))
icbm('kn-23', 8.77, [(.66, 1.1, 'white')], nose='cone', nm='white', bands=((.64, .02, 'black'), (.12, .03, 'black'), (.36, .02, 'black')), fins=(.08, .38))
icbm('kn-24', 7.2, [(.68, 1.0, 'white')], nose='ogive', nm='black', bands=((.66, .02, 'black'), (.14, .03, 'black')), fins=(.11, .55))
icbm('kn-25', 8.2, [(.80, .60, 'white')], nose='cone', nm='gun', bands=((.78, .015, 'black'), (.50, .015, 'black'), (.10, .03, 'black')), fins=(.08, .38))
icbm('kn-02', 6.4, [(.62, .65, 'green')], nose='cone', nm='gun', bands=((.60, .012, 'gun'), (.32, .012, 'gun')), fins=(.12, .45))
icbm('hwasong-5', 10.94, [(.72, .88, 'olive')], nose='cone', nm='olive', bands=((.70, .012, 'gun'), (.48, .008, 'gun'), (.24, .008, 'gun')), fins=(.11, .52))
icbm('hwasong-6', 10.94, [(.77, .88, 'army')], nose='cone', nm='cream', bands=((.75, .012, 'gun'), (.52, .008, 'gun'), (.26, .008, 'gun')), fins=(.11, .52))
icbm('prithvi', 8.56, [(.68, 1.1, 'green')], nose='cone', nm='gun', bands=((.66, .015, 'cream'), (.34, .01, 'gun')), fins=(.09, .55))
icbm('prahaar', 7.32, [(.76, .42, 'cream')], nose='cone', nm='cream', bands=((.74, .012, 'gun'), (.44, .02, 'orange')), fins=(.08, .30))
icbm('pralay', 7.5, [(.40, .75, 'cream'), (.28, .75, 'cream')], nose='cone', nm='gun', bands=((.38, .015, 'gun'), (.66, .012, 'gun'), (.52, .02, 'orange')), fins=(.09, .36))
icbm('agni-i', 15.0, [(.68, 1.0, 'cream')], nose='cone', nm='gun', bands=((.66, .02, 'gun'), (.44, .02, 'orange'), (.47, .02, 'green')), fins=(.06, .50))
icbm('shaurya', 10.0, [(.30, .74, 'gun'), (.44, .74, 'cream')], nose='ogive', nm='cream', bands=((.29, .012, 'orange'), (.55, .015, 'gun')), fins=(.06, .34))
icbm('nasr', 6.0, [(.72, .40, 'green')], nose='cone', nm='green', bands=((.70, .012, 'gun'), (.40, .015, 'white')), fins=(.09, .30))
icbm('ghaznavi', 8.5, [(.64, .80, 'cream')], nose='cone', nm='green', bands=((.62, .015, 'gun'), (.32, .025, 'green')), fins=(.10, .42))
icbm('shaheen-i', 12.0, [(.66, 1.0, 'cream')], nose='cone', nm='green', bands=((.64, .02, 'gun'), (.34, .02, 'green')), fins=(.08, .50))
