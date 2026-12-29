#!/usr/bin/env python3
"""A night waltz for Reels: accordion, guitar on two and three, double bass, brushes, a soft modern kick. Three beats in a bar.
  python3 valse.py 15.6 out.wav --seed 1 --form MMMMMMCAAAAAD --tune 0
One letter for each bar: M music box in the dark, C build-up, A everything, B guitar and vibraphone only, D everything with a fill that leads back."""
import sys, random, numpy as np
import beats as B, music as M
from beats import *
Am, F, Dm, E7, C, G = (45, [57, 60, 64]), (41, [57, 60, 65]), (38, [57, 62, 65]), (40, [56, 59, 62, 64]), (48, [55, 60, 64]), (43, [55, 59, 62])
TUNES = [ # chord, then notes: beat, pitch, length
 [(Am, [(0,76,1),(1,81,.5),(1.5,84,.5),(2,83,.5),(2.5,81,.5)]), (F, [(0,84,1.5),(1.5,81,.5),(2,77,1)]), (Dm, [(0,74,1),(1,77,.5),(1.5,81,.5),(2,82,.5),(2.5,81,.5)]), (E7, [(0,80,1.5),(1.5,83,.5),(2,88,1)]), (Am, [(0,88,.5),(.5,86,.5),(1,84,.5),(1.5,83,.5),(2,84,.5),(2.5,81,.5)]), (E7, [(0,83,1),(1,80,.5),(1.5,76,.5),(2,80,.5),(2.5,83,.5)])],
 [(C, [(0,79,.5),(.5,76,.5),(1,79,.5),(1.5,84,1),(2.5,83,.5)]), (Am, [(0,84,1),(1,81,1),(2,76,1)]), (Dm, [(0,77,.5),(.5,81,.5),(1,86,1),(2,84,.5),(2.5,81,.5)]), (G, [(0,83,1.5),(1.5,79,.5),(2,74,1)]), (C, [(0,76,.5),(.5,79,.5),(1,84,.5),(1.5,88,1),(2.5,86,.5)]), (G, [(0,86,.5),(.5,83,.5),(1,79,.5),(1.5,83,.5),(2,86,.5),(2.5,83,.5)])]]
def valse(form, sec, seed=1, tune=0, key=0):
    B.rng = np.random.default_rng(seed); random.seed(seed); r = random.Random(seed); bars = len(form); q = sec/(bars*3); s = M.Song(60/q, 3); m = Mix(sec); ks = []
    s.inst(0, 21, 110, 70, rev=40); s.inst(1, 24, 104, 40, rev=22); s.inst(2, 32, 118, 64, rev=10); s.inst(3, 11, 100, 92, rev=55); s.inst(4, 48, 72, 60, rev=70); s.inst(5, 10, 122, 58, rev=80); s.inst(6, 71, 80, 86, rev=50); s.inst(7, 25, 88, 88, rev=25)
    T = TUNES[tune]; K, S, H, CL, BR = kick(128, 50, .035, .20), shaker(), hat(.03), clap(.09, 900, 4600), None
    first = next((i for i, f in enumerate(form) if f in 'ABD'), 0)
    for b in range(bars):
        f = form[b]; k = (b-first) % len(T); (R, N), notes = T[k]; R += key; N = [n+key for n in N]; t = b*3
        if f == 'M': # the tune, half as fast, on a music box
            (R, N), notes = T[(b//2) % len(T)]; R += key; N = [n+key for n in N]
            for o, n, d in notes:
                if int(o*2//3) == b % 2: s.n(5, t+(o*2) % 3, 2, n+key, 96)
            if b % 2 == 0: s.chord(4, t, 5.8, [N[0]-12, N[2]-12], 54)
            continue
        if f == 'C':
            for i in range(6): s.n(5, t+i/2, .5, [76, 80, 83, 86, 88, 92][i]+key, 78+6*i)
            for i in range(9): m.add('clap', CL, (t+i/3)*q, .06+.045*i, (-1)**i*.3)
            m.add('fx', riser(2.9*q), t*q, .55); continue
        full = f in 'AD'
        s.n(2, t, 1.1, (R if R < 46 else R-12)+(7 if b % 2 and R < 43 else 0), 116); m.add('bass', warm(R-12 if R > 40 else R, 1.3*q), t*q, .50 if full else .3)
        for o in (1, 2): s.chord(1, t+o, .34, N, 100, .014); s.chord(7, t+o+.02, .22, [n+12 for n in N[:3]], 72, .012)
        if full:
            m.add('kick', K, t*q, 1.); ks.append(t*q)
            for o in (1, 2): m.add('clap', CL, (t+o)*q, .30 if o == 1 else .42, .1)
            for i in range(6): m.add('top', S, (t+i/2)*q+(.012 if i % 2 else 0), .30 if i % 2 else .16, .3)
            m.add('top', H, (t+2.5)*q, .28, -.3)
            for o, n, d in notes:
                n += key; s.n(0, t+o, d*.96, n, 112); s.n(0, t+o, d*.96, n-12, 82)
                if d >= 1: s.n(0, t+o-.12, .12, n+1, 74)
                s.n(3, t+o, d, n, 92); 
                if k >= 3: s.n(6, t+o, d*.95, n-(4 if n % 12 in (11, 4) else 3), 74)
            s.chord(4, t, 2.9, [n+12 for n in N[:3]], 60)
        else:
            for o, n, d in notes: s.n(3, t+o, d, n+key, 104)
        if b == first: m.add('fx', flt(noise(1.8), 'highpass', 4200)*np.exp(-tt(1.8)/.42), t*q, .24)
        if f == 'D':
            for i in range(6): m.add('clap', CL, (t+1.5+i/4)*q, .12+.05*i, (-1)**i*.35)
    ch = gm(s, 60/q, bars*3, sec); ch = eq(ch, 'highpass', 110); g = duck(sec, ks, .38, .15) if ks else 1.; W = m.bus; wet = verb(W('clap')*.5+ch*.35, 1.25); ba = W('bass')*(duck(sec, ks, .5, .12) if ks else 1.)
    return W('kick')*.50+ba*.55+ch*5.6*g+W('clap')*.75+W('top')*1.0+W('fx')*1.0+wet*.55*g
if __name__ == '__main__':
    a = sys.argv[1:]; k = lambda n, d: a[a.index(n)+1] if n in a else d; x = valse(k('--form', 'AAAAAD'), float(a[0]), int(k('--seed', 1)), int(k('--tune', 0)), int(k('--key', 0))); print(master(x, a[1]))
