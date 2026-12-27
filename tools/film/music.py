#!/usr/bin/env python3
"""Original music for Reels and stories, played by real instrument samples (FluidR3 GM, MIT licence).
  python3 music.py STYLE SECONDS OUT.wav [--seed 3] [--once]
Styles: funk, oriental, rai, french, italian, house, hiphop, trap. The track fills SECONDS exactly in whole bars and loops without a gap.
--once fades out at the end instead of looping. Every seed gives another melody. Needs: apt-get install fluidsynth fluid-soundfont-gm, pip install mido numpy scipy, ffmpeg."""
import sys, subprocess, random, os, tempfile, json, re
import mido
SF = '/usr/share/sounds/sf2/FluidR3_GM.sf2'
class Song:
    def __init__(s, bpm, bar): s.bpm, s.bar, s.ev, s.prog, s.mix = bpm, bar, [], {}, {}
    def inst(s, ch, prog, vol=100, pan=64, bank=0, rev=40): s.prog[ch] = (prog, bank); s.mix[ch] = (vol, pan, rev)
    def n(s, ch, t, d, note, v, hum=.008):
        t = max(0, t + random.uniform(-hum, hum)); s.ev.append((t, d, ch, int(note), int(max(1, min(127, v + random.uniform(-6, 6))))))
    def chord(s, ch, t, d, notes, v, roll=0):
        for i, k in enumerate(notes): s.n(ch, t + i * roll, d, k, v)
KICK, RIM, SN, CLAP, HH, OH, TAMB, SHK, CRASH, LOWC, HICO, OPCO, BH, BL = 36, 37, 38, 39, 42, 46, 54, 70, 49, 64, 62, 63, 60, 61
D = 9
def funk(bars, r):
    s = Song(108, 4); s.inst(0, 36, 112, 64, rev=8); s.inst(1, 7, 96, 40, rev=20); s.inst(2, 28, 124, 92, rev=20); s.inst(3, 61, 92, 70, rev=45); s.inst(4, 16, 72, 30, rev=40); s.inst(D, 0, 112)
    roots = [40, 40, 45, 45] if r.random() < .5 else [40, 43, 45, 40]; ch = {40: [62, 67, 71, 74], 45: [61, 67, 71, 76], 43: [62, 65, 69, 74]}
    riff = r.choice([[(0, 0, .4), (.75, 12, .2), (1.5, 0, .3), (2, 10, .2), (2.5, 12, .3), (3.25, 7, .2), (3.5, 10, .4)], [(0, 0, .3), (.5, 0, .2), (1.25, 12, .2), (1.75, 10, .2), (2.5, 0, .3), (3, 7, .2), (3.5, 10, .2), (3.75, 11, .2)]])
    hook = r.choice([[(0, 74, .25), (.75, 76, .25), (1.5, 79, .5)], [(0, 79, .25), (.5, 76, .25), (1, 74, .25), (1.75, 76, .6)], [(.5, 71, .25), (1, 74, .25), (1.5, 76, .75)]])
    for b in range(bars):
        t = b * 4; R = roots[b % 4]; C = ch[R]
        for o, i, d in riff: s.n(0, t + o, d, R - 12 + i, 104)
        for k in range(16):
            if k % 4 in (2, 3) or k in (0, 9): s.chord(1, t + k / 4, .1, C[:3], 78 if k % 4 == 2 else 54)
            s.n(D, t + k / 4, .1, HH, 82 if k % 4 == 0 else 58 if k % 2 == 0 else 40)
        for o in (1.5, 3.5): s.chord(2, t + o, .14, [c + 12 for c in C[1:]], 108, .012)
        for o in (0, 1.75, 2.5): s.n(D, t + o, .2, KICK, 112)
        for o in (1, 3): s.n(D, t + o, .2, SN, 110); s.n(D, t + o, .2, CLAP, 62)
        for o in (1.75, 2.25, 3.75): s.n(D, t + o, .1, SN, 32)
        s.chord(4, t, 3.8, C, 52)
        if b % 2 == 1:
            for o, m, d in hook: s.chord(3, t + 1.5 + o * .75, d, [m, m - 5, m - 9], 100)
        if b % 4 == 3: s.n(D, t + 3.5, .3, OH, 90)
    return s
def _maqsum(s, t, hard=1):
    for o, k, v in ((0, LOWC, 118), (.5, BH, 92), (1.5, BH, 96), (2, LOWC, 112), (3, BH, 98)): s.n(D, t + o, .2, k, v * hard)
    for o in (.75, 1.25, 2.5, 2.75, 3.5, 3.75): s.n(D, t + o, .1, HICO, 48 + 18 * (o == 3.75))
    for k in range(8): s.n(D, t + k / 2, .1, TAMB, 62 if k % 2 else 40)
def oriental(bars, r):
    s = Song(104, 4); s.inst(0, 24, 106, 56, rev=45); s.inst(1, 48, 106, 74, rev=70); s.inst(2, 32, 108, 64, rev=12); s.inst(3, 73, 104, 84, rev=80); s.inst(4, 45, 104, 40, rev=50); s.inst(D, 0, 116)
    H = [62, 63, 66, 67, 69, 70, 72, 74, 75, 78, 79]; ph = []
    pos = 4
    for q in range(2):
        line = []; t = 0
        while t < 7.4:
            d = r.choice([.5, .5, .25, .25, .75, 1]); d = min(d, 7.5 - t); line.append((t, H[pos], d)); pos = max(0, min(len(H) - 1, pos + r.choice([-2, -1, -1, 1, 1, 2]))); t += d
        pos = 0; line.append((7.5, H[0 if q else 4], .5)); ph.append(line)
    for b in range(bars):
        t = b * 4; _maqsum(s, t); s.n(D, t, .2, KICK, 92); s.n(D, t + 2, .2, KICK, 84)
        for o, i in ((0, 0), (1.5, 0), (2, 7), (3, 0), (3.5, 1)): s.n(2, t + o, .45, 38 + i, 96)
        s.chord(4, t + 1, .2, [62, 69], 62); s.chord(4, t + 3, .2, [62, 69], 62)
        if b % 2 == 0:
            L = ph[(b // 2) % 2]
            for o, m, d in L:
                s.n(0, t + o, d, m, 104); s.n(0, t + o + .02, d, m - 12, 70)
                if d >= .75: [s.n(0, t + o + k * .125, .12, m, 70) for k in range(1, int(d * 8))]
                if (b // 2) % 2: s.n(1, t + o, d, m, 78); s.n(1, t + o, d, m + 12, 66)
        if b % 4 == 3: s.n(3, t + 2, 1.9, 81, 70); s.n(3, t + 1.5, .5, 79, 64)
    return s
def rai(bars, r):
    s = Song(100, 4); s.inst(0, 21, 120, 70, rev=40); s.inst(1, 38, 88, 64, rev=5); s.inst(2, 4, 74, 40, rev=35); s.inst(3, 62, 92, 88, rev=45); s.inst(4, 27, 104, 96, rev=30); s.inst(D, 0, 114)
    prog = [(45, [60, 64, 69]), (43, [59, 62, 67]), (41, [60, 65, 69]), (40, [59, 64, 68])]; S = [69, 71, 72, 74, 76, 77, 80, 81]
    mot = []; p = 4; t = 0
    while t < 3.5: d = r.choice([.25, .5, .5, .75]); mot.append((t, p, d)); p = max(0, min(7, p + r.choice([-2, -1, -1, 1, 2]))); t += d
    for b in range(bars):
        t = b * 4; R, C = prog[b % 4]
        for o, k, v in ((0, KICK, 116), (1.5, KICK, 92), (2, KICK, 110), (1, SN, 96), (3, SN, 100), (3.75, SN, 50)): s.n(D, t + o, .2, k, v)
        for o, k, v in ((.5, BH, 84), (.75, HICO, 60), (1.5, BL, 88), (2.5, BH, 86), (2.75, HICO, 64), (3.5, BH, 80)): s.n(D, t + o, .2, k, v)
        for k in range(8): s.n(D, t + k / 2, .1, HH, 72 if k % 2 else 48)
        for o, i in ((0, 0), (.75, 0), (1.5, 12), (2, 0), (2.75, 7), (3.5, 12)): s.n(1, t + o, .3, R - 12 + i, 104)
        for o in (.5, 1.5, 2.5, 3.5): s.chord(2, t + o, .25, C, 78); s.chord(4, t + o, .12, [c + 12 for c in C], 58, .01)
        for o, q, d in mot:
            m = S[max(0, min(7, q - (b % 4)))] if b % 4 < 3 else {77: 76, 80: 80}.get(S[q], S[q]); s.n(0, t + o, d * .95, m, 100); s.n(0, t + o, d * .95, m - 12, 62)
        if b % 4 == 3: s.chord(3, t + 3, .4, [76, 80, 83], 88); s.chord(3, t + 3.5, .4, [76, 80, 83], 92)
    return s
def french(bars, r):
    s = Song(176, 3); s.inst(0, 21, 108, 70, rev=45); s.inst(1, 24, 98, 40, rev=25); s.inst(2, 32, 106, 64, rev=10); s.inst(3, 11, 116, 92, rev=50); s.inst(D, 40, 120)
    prog = [(45, [57, 60, 64]), (45, [57, 60, 64]), (38, [57, 62, 65]), (38, [57, 62, 65]), (40, [56, 59, 62]), (40, [56, 59, 62]), (45, [57, 60, 64]), (45, [57, 60, 64])]
    shape = r.choice([[0, 1, 2, 1, 2, 3], [2, 1, 0, 1, 2, 4], [4, 3, 2, 3, 1, 2]])
    for b in range(bars):
        t = b * 3; R, C = prog[b % 8]; s.n(2, t, .9, R if b % 2 == 0 else R + 7 - (12 if R > 42 else 0), 104)
        for o in (1, 2): s.chord(1, t + o, .3, C, 82, .015); s.n(D, t + o, .2, SN, 84); 
        s.n(D, t, .2, KICK, 92); s.n(D, t + 2.5, .1, HH, 72)
        T = [c + 12 for c in C] + [c + 24 for c in C]
        if b % 4 == 3: s.n(0, t, 2.6, T[2] if b % 8 == 3 else T[3], 100); s.n(3, t + 1, .8, T[4], 100); s.n(3, t + 2, .8, T[5], 100)
        else:
            for k in range(6):
                m = T[shape[(k + b) % 6]]; g = k % 2 == 1 and r.random() < .3
                s.n(0, t + k / 2, .46, m - (1 if g else 0), 98 if k % 2 == 0 else 84)
    return s
def italian(bars, r):
    """Tarantella for dancing: two strong beats in each bar, mandolins in thirds, accordion, clean guitar, plucked bass, a break and a build-up before the loop."""
    s = Song(168, 3); s.inst(0, 25, 116, 82, bank=16, rev=38); s.inst(5, 25, 100, 40, bank=16, rev=42); s.inst(1, 24, 96, 34, rev=22); s.inst(2, 33, 118, 64, rev=6); s.inst(3, 21, 108, 92, rev=40); s.inst(4, 48, 66, 64, rev=70); s.inst(6, 11, 84, 70, rev=60); s.inst(D, 0, 120)
    Am, E7, Dm, F, C, G = (45, [57, 60, 64]), (40, [56, 59, 62]), (38, [57, 62, 65]), (41, [57, 60, 65]), (48, [55, 60, 64]), (43, [55, 59, 62])
    form = {14: [Am, Am, E7, Am, Dm, Am, E7, Am, F, C, Dm, Am, E7, E7]}.get(bars) or [[Am, Am, E7, Am, Dm, Am, E7, E7], [F, C, Dm, Am, Dm, Am, E7, E7]][0] * (bars // 8 + 1)
    A, B = r.sample([[0, 2, 4, 3, 2, 1], [4, 2, 3, 1, 2, 0], [2, 3, 4, 5, 4, 2], [5, 4, 2, 4, 1, 2], [0, 1, 2, 4, 5, 4]], 2); half = max(2, round(bars * 4.5 / 14)) if bars >= 8 else bars; build = bars - 2 if bars >= 8 else 99
    S = [69, 71, 72, 74, 76, 77, 80, 81, 83, 84]
    def fit(m, C): return m if (m % 12) in {c % 12 for c in C} else min((c + 12 * k for c in C for k in range(0, 4)), key=lambda x: abs(x - m))
    for b in range(bars):
        t = b * 3; R, C = form[b % len(form)]; low = R if R < 44 else R - 12; second = half <= b < build; up = b >= build
        # drums: kick on both strong beats, clap on the second, tambourine in triplets
        if not (up and b == bars - 1):
            for o in (0, 1.5): s.n(D, t + o, .2, KICK, 124, .001)
            s.n(D, t + 1.5, .2, CLAP, 116, .002); s.n(D, t + 1.5, .2, SN, 88, .002)
        for k in range(6): s.n(D, t + k / 2, .1, TAMB, 104 if k % 3 == 0 else 60 if k % 3 == 2 else 44); s.n(D, t + k / 2, .1, HH, 70 if k % 3 == 2 else 40)
        if b % 2: s.n(D, t + 2.5, .2, KICK, 84); s.n(D, t + 1, .2, OPCO, 74)
        if b in (0, half): s.n(D, t, 1, CRASH, 100)
        if up:
            for k in range(12 if b == bars - 1 else 6): q = 12 if b == bars - 1 else 6; s.n(D, t + k * 3 / q, .1, SN, 46 + (k + (6 if b == bars - 1 else 0)) * 4.2, .002)
        # bass jumps between root and fifth
        for o, i, v in ((0, 0, 116), (1, 12, 74), (1.5, 7, 108), (2.5, 12, 82)): s.n(2, t + o, .42, low + i, v)
        for o in (.5, 1, 2, 2.5): s.chord(1, t + o, .16, C + [C[0] + 12], 92, .010)
        if second or up: s.chord(4, t, 2.9, [c + 12 for c in C], 62)
        line = (A if b % 2 == 0 else B) if not second else (B if b % 2 == 0 else A)
        if up:
            for k in range(6): m = fit(S[min(9, k // 2 + (b - build) * 3 + 2)], C); s.n(0, t + k / 2, .4, m, 96 + k * 3); s.n(5, t + k / 2, .4, fit(m - 4, C), 82); s.n(3, t + k / 2, .4, m, 84)
        elif b % 4 == 3:
            m = fit(S[5 if b % 8 == 3 else 7], C); [s.n(0, t + k * .125, .11, m, 82 + 8 * (k % 2 == 0) + k, .002) for k in range(18)]; [s.n(5, t + k * .125 + .06, .11, fit(m - 4, C), 66 + k, .002) for k in range(18)]
        else:
            for k in range(6):
                m = S[line[k] + (1 if b % 4 == 2 else 0)]; m = fit(m, C) if k % 3 == 0 else m; v = 116 if k % 3 == 0 else 92; lead = 3 if second else 0
                s.n(lead, t + k / 2, .44, m, v); s.n(0 if second else 5, t + k / 2, .40, fit(m - 3, C), v - 24)
                if second: s.n(6, t + k / 2, .3, m + 12, v - 34)
        if not second and not up: s.chord(3, t + .5, .3, C, 74); s.chord(3, t + 2, .3, C, 78)
    return s
def house(bars, r):
    s = Song(122, 4); s.inst(0, 1, 96, 64, rev=45); s.inst(1, 38, 86, 64, rev=4); s.inst(2, 81, 62, 88, rev=60); s.inst(3, 50, 64, 40, rev=70); s.inst(D, 24, 118)
    prog = r.choice([[(41, [60, 63, 68]), (37, [61, 65, 68]), (44, [60, 63, 68]), (39, [58, 63, 67])], [(45, [60, 64, 69]), (41, [60, 65, 69]), (48, [60, 64, 67]), (43, [59, 62, 67])]])
    top = r.choice([[(0, 2, .5), (.75, 1, .25), (1.5, 2, .5), (2.5, 0, .25), (3, 1, .5)], [(.5, 1, .25), (1, 2, .25), (1.75, 2, .5), (2.5, 1, .25), (3.25, 0, .5)]])
    for b in range(bars):
        t = b * 4; R, C = prog[b % 4]
        for k in range(4): s.n(D, t + k, .2, KICK, 122, .002); s.n(D, t + k + .5, .2, OH, 84); s.n(1, t + k + .5, .35, R - 12, 108); s.n(1, t + k + .75, .15, R, 84)
        for o in (1, 3): s.n(D, t + o, .2, CLAP, 104); s.n(D, t + o, .2, SN, 60)
        for k in range(16): s.n(D, t + k / 4, .1, HH, 34 + 16 * (k % 2 == 0)); 
        for o in (0, .75, 1.5, 2.5, 3.25): s.chord(0, t + o, .3, C + [C[0] + 12], 98)
        s.chord(3, t, 3.9, [c + 12 for c in C], 60)
        for o, i, d in top: s.n(2, t + o, d, C[i] + 24, 84)
    return s
def hiphop(bars, r):
    s = Song(90, 4); s.inst(0, 4, 92, 56, rev=40); s.inst(1, 32, 112, 64, rev=6); s.inst(2, 11, 122, 86, rev=55); s.inst(3, 26, 116, 36, rev=40); s.inst(D, 8, 118)
    prog = [(38, [60, 65, 69, 72]), (43, [59, 65, 69, 74]), (36, [59, 64, 67, 74]), (45, [61, 67, 70, 76])]; mot = [(r.choice([.5, 1, 1.5]), r.randrange(4), .5), (2, r.randrange(4), .4), (2.75, r.randrange(4), .4), (3.25, r.randrange(4), .7)]
    for b in range(bars):
        t = b * 4; R, C = prog[b % 4]; sw = .09
        for o, v in ((0, 120), (.75 + sw, 88), (2.5, 112)): s.n(D, t + o, .2, KICK, v)
        for o in (1, 3): s.n(D, t + o, .2, SN, 116)
        for k in range(8): s.n(D, t + k / 2 + (sw if k % 2 else 0), .1, HH, 80 if k % 2 == 0 else 54)
        s.chord(0, t, 1.7, C, 84, .02); s.chord(0, t + 2.5, 1.2, C, 70, .02)
        for o, i, d in ((0, 0, 1.2), (1.75, 0, .4), (2.5, 7, .6), (3.5, 10, .4)): s.n(1, t + o, d, R - (12 if R > 40 else 0) + i, 108)
        for o, i, d in mot: s.n(2, t + o, d, C[i] + 12, 108)
        if b % 2: s.chord(3, t + 1.5, .2, C[1:], 96, .015)
    return s
def trap(bars, r):
    s = Song(140, 4); s.inst(0, 11, 124, 70, rev=60); s.inst(1, 39, 72, 64, rev=2); s.inst(2, 48, 104, 50, rev=70); s.inst(3, 45, 116, 84, rev=50); s.inst(D, 25, 104)
    prog = [(38, [62, 65, 69]), (38, [62, 65, 69]), (34, [62, 65, 70]), (33, [61, 64, 69])]; m0 = [r.randrange(3) for _ in range(6)]
    for b in range(bars):
        t = b * 4; R, C = prog[b % 4]
        for o, v in ((0, 124), (1.5, 100), (2.75, 108)): s.n(D, t + o, .2, KICK, v); s.n(1, t + o, 1.1, R, 116)
        s.n(D, t + 2, .2, SN, 118); s.n(D, t + 2, .2, CLAP, 104)
        for k in range(8): s.n(D, t + k / 2, .1, HH, 88 if k % 2 == 0 else 66)
        o = r.choice([1.5, 3, 3.5]); [s.n(D, t + o + k / 8, .05, HH, 50 + k * 9, .001) for k in range(4)]
        for k, o in enumerate((0, .75, 1.5, 2.25, 3, 3.5)): s.n(0, t + o, .6, C[m0[k]] + 12, 112); s.n(3, t + o, .2, C[m0[k]] + 24, 88)
        s.chord(2, t, 3.9, C, 58)
    return s
STYLES = dict(funk=funk, oriental=oriental, rai=rai, french=french, italian=italian, house=house, hiphop=hiphop, trap=trap)
def midi(s, reps, bpm, total, path):
    m = mido.MidiFile(ticks_per_beat=480); tr = mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(bpm)))
    for ch, (p, bank) in s.prog.items():
        v, pan, rev = s.mix[ch]
        if ch != D or bank: tr.append(mido.Message('control_change', channel=ch, control=0, value=bank))
        tr.append(mido.Message('program_change', channel=ch, program=p))
        for c, x in ((7, v), (10, pan), (91, rev), (93, 10)): tr.append(mido.Message('control_change', channel=ch, control=c, value=x))
    ev = []
    for k in range(reps):
        for t, d, ch, n, v in s.ev:
            if t < total: ev += [((t + k * total) * 480, 1, ch, n, v), ((min(t + d, total) + k * total) * 480 - 2, 0, ch, n, 0)]
    if reps == 1: ev += [(total * 480 + 1900, 0, 0, 0, 0)]
    last = 0
    for t, on, ch, n, v in sorted(ev, key=lambda e: (e[0], e[1])):
        t = max(last, int(t)); tr.append(mido.Message('note_on' if on else 'note_off', channel=ch, note=n, velocity=v, time=t - last)); last = t
    m.save(path)
def make(style, seconds, out, seed=1, once=False):
    random.seed(seed); r = random.Random(seed); probe = STYLES[style](1, random.Random(seed)); bar = probe.bar; n = max(2, round(seconds * probe.bpm / 60 / bar))
    bars = min((b for b in (n - 1, n, n + 1) if b > 1), key=lambda b: abs(b * bar * 60 / seconds / probe.bpm - 1) + .06 * (b % 2))
    bpm = bars * bar * 60 / seconds; s = STYLES[style](bars, r); total = bars * bar; tmp = tempfile.mkdtemp(); mid, raw = tmp + '/a.mid', tmp + '/a.wav'
    midi(s, 1 if once else 3, bpm, total, mid); subprocess.run(['fluidsynth', '-ni', '-q', '-r', '48000', '-g', '.6', '-R', '1', '-C', '1', '-F', raw, SF, mid], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    cut = f'atrim=0:{seconds},afade=t=out:st={seconds - .9:.2f}:d=0.9' if once else f'atrim={seconds}:{2 * seconds}'
    pre = f'{cut},asetpts=PTS-STARTPTS,highpass=f=32,equalizer=f=110:t=q:w=1:g=1.5,equalizer=f=3200:t=q:w=1.2:g=1.5,treble=g=2:f=9000,acompressor=threshold=-20dB:ratio=2.5:attack=12:release=140:makeup=2'
    mid2 = tmp + '/b.wav'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', pre, '-ar', '48000', mid2], check=True)
    def lufs(f): j = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; d = json.loads(j[j.rindex('{'):j.rindex('}') + 1]); return float(d['input_i']), float(d['input_tp'])
    g = -14 - lufs(mid2)[0]
    for _ in range(3): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mid2, '-af', f'volume={g}dB,alimiter=limit=0.84:attack=2:release=50:level=false', '-ar', '48000', out], check=True); i, tp = lufs(out); g += -14 - i
    print(f'{style}: {bars} bars at {bpm:.1f} bpm, {i:.1f} LUFS, peak {tp:.1f} dB, {out}')
if __name__ == '__main__':
    a = sys.argv[1:]; seed = int(a[a.index('--seed') + 1]) if '--seed' in a else 1; make(a[0], float(a[1]), a[2], seed, '--once' in a)
