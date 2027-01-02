#!/usr/bin/env python3
"""Fuller tracks for Reels: drums, bass and plucks made here from scratch, chords and tunes from real samples (FluidR3 GM), the chords breathe with the kick.
  python3 beats.py house 12 out.wav --seed 3 --form AABCAD
Styles: horloge (a watch that plays: music box on every tick, 75 bpm, 2 January 2027; letters N, A, D), surf (guitar on one string with a spring echo, toms, 2 January 2027; letters A, R roll, S stops, D), manouche (gypsy jazz, 2 January 2027; form letters M night, H half night, A cafe), house, lofi, trap, funk (slapped bass, clavinet, wah guitar, brass; 29 December), rai (derbouka, accordion, keyboard tune; 29 December), italo, oriental (maqsum drums, lute and dulcimer on a hijaz tune), afro (afro house with a wooden log bass; its twelve layers can come in one by one, see khatwa/snd2.py). One letter of the form for each bar:
  A everything   B break: only kick, deep bass and soft chords   C build-up: rolling claps, rising noise   D everything, with a fill that leads back to the first bar
The track fills SECONDS exactly and loops without a gap (every tail runs over into the beginning)."""
import sys, os, random, subprocess, tempfile, json, wave, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
import music as M
SR = 48000; rng = np.random.default_rng(5); TAU = 2 * np.pi
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def flt(x, kind, f, order=2): return sosfilt(butter(order, np.array(f) / (SR / 2), kind, output='sos'), x)
def tt(d): return np.arange(int(d * SR)) / SR
def noise(d): return rng.normal(0, 1, int(d * SR))
class Mix:
    def __init__(s, sec): s.n = int(round(sec * SR)); s.b = {}
    def bus(s, k): return s.b.setdefault(k, np.zeros((s.n, 2)))
    def add(s, k, x, t, g=1., pan=0.):
        b = s.bus(k); i = int(round(t * SR)); x = np.asarray(x); L = len(x)
        for q in range(0, L, s.n): # tails wrap around, so that the loop has no gap
            y = x[q:q + s.n]; idx = (np.arange(len(y)) + i + q) % s.n; b[idx, 0] += y * g * min(1, 1 - pan); b[idx, 1] += y * g * min(1, 1 + pan)
def kick(f0=165, f1=49, sweep=.045, dec=.26, click=.5, drive=1.6):
    t = tt(dec * 2.4); f = f1 + (f0 - f1) * np.exp(-t / sweep) + 900 * np.exp(-t / .004); x = np.sin(TAU * np.cumsum(f) / SR) * np.exp(-(t / dec) ** 1.6); c = flt(noise(.012), 'highpass', 1800) * np.exp(-tt(.012) / .003); x = np.tanh(x * drive) / np.tanh(drive); x[:len(c)] += c * click * .5; x[:40] *= np.linspace(0, 1, 40); return x
def clap(dec=.13, lo=850, hi=4200):
    x = np.zeros(int(.4 * SR)); 
    for i, o in enumerate((0, .011, .021, .030)): e = np.exp(-tt(.4 - o) / (.006 if i < 3 else dec)); y = noise(.4 - o)[:len(e)] * e; x[-len(y):] += y * (.6 if i < 3 else 1)
    return flt(x, 'bandpass', [lo, hi]) * 1.3
def snare(tone=188, dec=.16, bright=6500): t = tt(.4); return .75 * np.sin(TAU * np.cumsum(tone + 90 * np.exp(-t / .012)) / SR) * np.exp(-t / .075) + flt(noise(.4), 'bandpass', [900, bright]) * np.exp(-t / dec) * .85
def hat(dec=.035, f=8200):
    t = tt(max(.06, dec * 5)); m = sum(np.sign(np.sin(TAU * q * t + i)) for i, q in enumerate((3170, 4210, 5330, 6090, 7430, 8810))) / 6; return flt(m * .5 + noise(len(t) / SR + 1e-9)[:len(t)] * .5, 'highpass', f, 4) * np.exp(-t / dec)
def shaker(): t = tt(.09); return flt(noise(.09), 'bandpass', [5200, 11000]) * np.sin(np.pi * t / .09) ** 1.5
def rim(): t = tt(.06); return (np.sin(TAU * 1720 * t) * .6 + np.sin(TAU * 480 * t)) * np.exp(-t / .011)
def bass(m, d, bright=700, sub=.8):
    t = tt(d + .05); f = hz(m); ph = f * t; s = 2 * (ph % 1) - 1; q = np.sign(np.sin(TAU * ph * 1.003)); x = s * .55 + q * .35; env = np.exp(-t / .16)
    x = flt(x, 'lowpass', bright, 2) * (.55 + .45 * env) + .25 * flt(x, 'bandpass', [bright, bright * 3.2]) * env; x = np.tanh(x * 1.4) * .8 + sub * np.sin(TAU * f * t); g = np.minimum(1, t / .004) * np.clip((d + .04 - t) / .04, 0, 1); return x * g * .6
def warm(m, d): t = tt(d + .08); f = hz(m); x = np.sin(TAU * f * t) + .28 * np.sin(TAU * 2 * f * t + .4) * np.exp(-t / .3) + .10 * np.sin(TAU * 3 * f * t) * np.exp(-t / .12); return np.tanh(x * 1.2) * np.minimum(1, t / .006) * np.clip((d + .07 - t) / .07, 0, 1) * np.exp(-t / 1.6) * .75
def b808(m, d, glide=None):
    t = tt(d + .1); f = np.full(len(t), hz(m)); 
    if glide: k = np.clip((t - d * .55) / (d * .18), 0, 1); f = hz(m) * (hz(glide) / hz(m)) ** (k * k * (3 - 2 * k))
    f = f + 60 * np.exp(-t / .02); x = np.sin(TAU * np.cumsum(f) / SR); x = np.tanh(x * 2.3) * .8 + .15 * np.tanh(x * 7); return x * np.exp(-t / (d * .9)) * np.clip((d + .08 - t) / .08, 0, 1) * np.minimum(1, t / .003)
def pluck(m, d=.5, bright=3200, det=.006):
    t = tt(d); f = hz(m); x = sum(2 * ((f * (1 + det * k) * t + .13 * k) % 1) - 1 for k in (-2, -1, 0, 1, 2)) / 5; e = np.exp(-t / .11); lo = flt(x, 'lowpass', 900); hi = flt(x, 'lowpass', bright); return (lo * (1 - e) + hi * e) * np.exp(-t / (d * .36)) * np.minimum(1, t / .003)
def riser(d): 
    x = noise(d); n = len(x); out = np.zeros(n); K = 24
    for i in range(K): a, b = i * n // K, (i + 1) * n // K; f = 350 * (26 ** ((i + 1) / K)); y = flt(x[max(0, a - 2000):b], 'bandpass', [f * .7, min(f * 1.5, 20000)]); out[a:b] = y[-(b - a):]
    return flt(out, 'lowpass', 14000) * (np.arange(n) / n) ** 2.2
def verb(x, d=1.1, pre=.012, lo=300, hi=7000): # room made of dying noise, wrapped around the loop
    n = len(x); o = np.zeros_like(x); r = np.random.default_rng(9)
    for c in (0, 1): ir = r.normal(0, 1, int(d * SR)) * np.exp(-tt(d) / (d / 5.5)); ir = flt(ir, 'bandpass', [lo, hi]); ir /= np.sqrt((ir ** 2).sum()); y = fftconvolve(np.concatenate([x[:, c]] * 2), ir); o[:, c] = np.roll(y[n:2 * n], int(pre * SR))
    return o
def echo(x, t, fb=.42, n=5): 
    o = np.zeros_like(x); 
    for k in range(1, n + 1): y = np.roll(x, int(k * t * SR), 0) * fb ** k; o += y if k % 2 else y[:, ::-1]
    return o
def duck(sec, times, depth=.75, rel=.24):
    n = int(round(sec * SR)); g = np.ones(n); t = tt(rel * 1.6); e = 1 - depth * np.exp(-(t / rel) ** 2 * 2.2); e[:200] = np.linspace(1, e[200], 200)
    for q in times: idx = (np.arange(len(e)) + int(q * SR)) % n; g[idx] = np.minimum(g[idx], e)
    return g[:, None]
def gm(song, bpm, total, sec): # chords and tunes from the samples: three rounds, the middle one is kept
    d = tempfile.mkdtemp(); M.midi(song, 3, bpm, total, d + '/a.mid'); subprocess.run(['fluidsynth', '-ni', '-q', '-r', str(SR), '-g', '.6', '-R', '1', '-C', '1', '-F', d + '/a.wav', M.SF, d + '/a.mid'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    w = wave.open(d + '/a.wav'); a = np.frombuffer(w.readframes(-1), np.int16).reshape(-1, 2) / 32768; n = int(round(sec * SR)); return a[n:2 * n]
def eq(x, kind, f, o=2): return np.stack([flt(np.concatenate([x[:, c]] * 2), kind, f, o)[len(x):] for c in (0, 1)], 1)

def house(bars, form, bpm, r, sec):
    s = M.Song(bpm, 4); s.inst(0, 1, 104, 60, rev=30); s.inst(1, 17, 78, 74, rev=25); s.inst(2, 50, 70, 40, rev=70); s.inst(3, 48, 78, 90, rev=70); m = Mix(sec); q = 60 / bpm; ks = []
    P = r.choice([[(41, [60, 63, 67, 72]), (37, [60, 65, 68, 72]), (44, [58, 63, 67, 72]), (39, [58, 62, 67, 70])], [(45, [59, 64, 67, 72]), (41, [57, 60, 64, 72]), (48, [59, 64, 67, 71]), (43, [57, 62, 67, 71])], [(38, [60, 65, 69, 72]), (43, [58, 62, 65, 70]), (36, [58, 62, 67, 70]), (41, [57, 60, 65, 69])]])
    top = r.choice([[(0, 3), (.75, 2), (1.5, 3), (2.25, 1), (3, 2), (3.5, 3)], [(.5, 2), (1, 3), (1.75, 1), (2.5, 3), (3.25, 2)], [(0, 3), (.5, 2), (1.25, 3), (2, 1), (2.75, 2), (3.5, 1)]])
    st = r.choice([(0, .75, 1.5, 2.5, 3.25), (0, .75, 1.75, 2.5, 3.5), (.5, 1.25, 2, 2.75, 3.5)])
    K, C, H, O, SH = kick(), clap(), hat(.028), hat(.15, 7200), shaker(); s2 = snare(210, .10)
    for b in range(bars):
        F = form[b]; t0 = b * 4
        for h in (0, 1):
            R, N = P[(b * 2 + h) % 4]; t = t0 + h * 2
            if F in 'AD':
                for o in st:
                    if o // 2 == h: s.chord(0, t0 + o, .22, N + [N[0] + 12], 104); s.chord(1, t0 + o, .16, N, 88)
                s.chord(2, t, 1.95, [n + 12 for n in N[1:]], 62)
            else: s.chord(2, t, 1.95, N, 66); s.chord(3, t, 1.95, [N[0], N[2]], 56)
            if F == 'C' : [s.chord(0, t + o, .2, [n + 12 for n in N], 70 + 14 * h + 8 * o) for o in (0, .75, 1.5)]
            for o, i, d in ([(.5, 0, .3), (.75, 12, .18), (1.5, 0, .3), (1.75, 7, .18)] if F in 'AD' else [(.02, 0, .85), (1.02, 0, .85)] if F == 'B' else [(0, 0, 1.7)]): m.add('bass', bass(R - 12 + i, d * q, 900 if F in 'AD' else 320, .8 if F in 'AD' else 1.3), (t + o) * q, .62 if F != 'B' else .8)
        for k in range(4):
            if not (F == 'D' and k == 3) and not (F == 'C' and k >= 3): m.add('kick', K, (t0 + k) * q, 1.); ks.append((t0 + k) * q)
            if F in 'AD': m.add('top', O, (t0 + k + .5) * q, .30, .15)
            if F in 'AD' and k % 2: m.add('clap', C, (t0 + k) * q, .62)
        for k in range(16):
            if F in 'AD': m.add('top', H, (t0 + k / 4) * q + (.012 if k % 2 else 0), (.26 if k % 4 == 2 else .15) * r.uniform(.8, 1.1), -.25); m.add('top', SH, (t0 + k / 4) * q, .20 if k % 2 else .10, .35)
            if F == 'B' and k % 4 == 2: m.add('top', H, (t0 + k / 4) * q, .10)
        if F in 'AD': [m.add('pl', pluck(P[(b * 2 + int(o // 2)) % 4][1][i] + 12, .5), (t0 + o) * q, .30, .3 * (-1) ** i) for o, i in top]
        if F == 'B': [m.add('pl', pluck(P[(b * 2 + int(o // 2)) % 4][1][i] + 12, .5, 1500), (t0 + o) * q, .13) for o, i in top[::2]]
        if F == 'C':
            for k in range(16):
                if k < 8 and k % 2 == 0 or 8 <= k: m.add('clap', s2, (t0 + k / 4) * q, .10 + .024 * k)
            m.add('fx', riser(4 * q), t0 * q, .34)
        if F == 'D':
            m.add('fx', riser(2 * q), (t0 + 2) * q, .30); [m.add('clap', s2, (t0 + 3 + k / 4) * q, .22 + .07 * k) for k in range(4)]; m.add('clap', s2, (t0 + 3.875) * q, .42)
        if b == 0 or (form[b - 1] == 'C'): cr = flt(noise(1.6), 'highpass', 4200) * np.exp(-tt(1.6) / .42); m.add('fx', cr, t0 * q, .20)
    ch = gm(s, bpm, bars * 4, sec); ch = eq(ch, 'highpass', 170); g = duck(sec, ks, .72, .22); W = m.bus
    wet = verb(W('clap') * .5 + W('pl') * .5 + ch * .25, 1.0)
    ba = W('bass') * duck(sec, ks, .85, .20); ba = ba * .42 + eq(np.tanh(ba * 3), 'bandpass', [160, 1400]) * .30 # the overtones carry the bass on a phone
    return W('kick') * .60 + ba + ch * 4.6 * g + (W('pl') + echo(W('pl'), q * .75) * .8) * 1.5 * g + W('clap') * .95 + W('top') * 1.15 + W('fx') * 1.1 + wet * .55 * g

def lofi(bars, form, bpm, r, sec):
    s = M.Song(bpm, 4); s.inst(0, 4, 112, 58, rev=35); s.inst(1, 11, 112, 88, rev=60); s.inst(2, 26, 100, 36, rev=45); s.inst(3, 48, 54, 64, rev=70); m = Mix(sec); q = 60 / bpm; ks = []; sw = .085
    P = r.choice([[(38, [60, 64, 65, 69]), (43, [59, 64, 65, 69]), (36, [59, 62, 64, 67]), (45, [61, 64, 67, 70])], [(41, [57, 60, 64, 67]), (40, [55, 59, 62, 67]), (38, [57, 60, 65, 69]), (43, [57, 60, 64, 65])]])
    pent = [69, 72, 74, 76, 79, 81]; mot = []; p = 3; t = r.choice([.5, 1.])
    while t < 7.2: d = r.choice([.5, .5, .75, 1, 1.5]); mot.append((t, pent[p], min(d, 1.2))); p = max(0, min(5, p + r.choice([-2, -1, -1, 1, 1, 2]))); t += d
    K, S, H, O, RM = kick(120, 52, .035, .20, .35, 2.2), snare(182, .13, 5200), hat(.03, 7600), hat(.12, 6800), rim(); sn = S + np.pad(clap(.09)[:len(S)], (0, max(0, len(S) - int(.4 * SR)))) [:len(S)] * .35
    for b in range(bars):
        F = form[b]; t0 = b * 4; R, N = P[b % 4]
        s.chord(0, t0, 1.55, N, 86, .025); s.chord(0, t0 + 1.75 + sw, .35, N, 62, .015); s.chord(0, t0 + 2.5, 1.35, [n + (12 if i == 0 else 0) for i, n in enumerate(N)], 78, .025); s.chord(3, t0, 3.9, [n + 12 for n in N[:3]], 46)
        kp = [(0, 1.), (.75 + sw, .7), (2.5, .95)] if b % 2 == 0 else [(0, 1.), (1.75 + sw, .75), (2.5, .95), (2.75 + sw, .6)]
        if F != 'B':
            for o, v in kp: m.add('kick', K, (t0 + o) * q, v); ks.append((t0 + o) * q)
            for o in (1, 3): m.add('sn', sn, (t0 + o) * q + .012, .62)
            for o in (1.75, 3.25): m.add('sn', S, (t0 + o + sw) * q, .07)
        for k in range(8): m.add('top', H, (t0 + k / 2 + (sw if k % 2 else 0)) * q, (.30 if k % 2 == 0 else .20) * r.uniform(.75, 1.1), .2)
        for k in (3, 6, 11, 14): m.add('top', shaker(), (t0 + k / 4 + (sw if k % 2 else 0)) * q, .16, -.35)
        if b % 2: m.add('top', O, (t0 + 3.5 + sw) * q, .22, .2)
        lo = R - (12 if R > 40 else 0)
        for o, i, d in ((0, 0, 1.3), (1.75 + sw, 0, .45), (2.5, 7, .8), (3.5, 10 if R != 36 else 12, .4)): m.add('bass', warm(lo + i, d * q), (t0 + o) * q, .8)
        for o, n, d in mot:
            if o // 4 == b % 2: n = 73 if n == 72 and N[0] == 61 else n; s.n(1, t0 + o % 4 + (sw if (o * 2) % 2 else 0), d, n, 96); s.n(2, t0 + o % 4 + (sw if (o * 2) % 2 else 0) + .01, d, n - 12, 58)
        if b % 2: s.chord(2, t0 + 1.5, .2, N[1:], 84, .015)
        if F == 'D': [m.add('sn', S, (t0 + 3 + o) * q, v) for o, v in ((.5, .3), (.75 + sw, .42))]
    ch = gm(s, bpm, bars * 4, sec); ch = eq(eq(ch, 'highpass', 150), 'lowpass', 9500); n = m.n; t = np.arange(n) / SR; ch = np.stack([np.interp((t + .0011 * np.sin(TAU * t * round(sec * .55) / sec)) % sec, t, ch[:, c], period=sec) for c in (0, 1)], 1); g = duck(sec, ks, .42, .20)
    cr = np.zeros(n); i = rng.integers(0, n, int(sec * 16)); cr[i] = rng.normal(0, 1, len(i)) ; cr = flt(cr, 'bandpass', [1500, 7000]) * 1.1 + flt(rng.normal(0, 1, n), 'bandpass', [900, 6000]) * .0045; W = m.bus
    wet = verb(W('sn') * .5 + ch * .3, .8)
    return np.tanh((W('kick') * .66 + W('bass') * .34 * duck(sec, ks, .5, .12) + eq(np.tanh(W('bass') * 2.5), 'bandpass', [150, 1100]) * .20 + ch * 3.6 * g + W('sn') * 1.4 + W('top') * 1.5 + wet * .4) * 1.15) / 1.05 + cr[:, None] * .5

def trap(bars, form, bpm, r, sec):
    s = M.Song(bpm, 4); s.inst(0, 11, 120, 74, rev=60); s.inst(1, 48, 92, 50, rev=70); s.inst(2, 46, 104, 84, rev=60); s.inst(3, 52, 70, 64, rev=80); m = Mix(sec); q = 60 / bpm; ks = []
    P = r.choice([[(38, [62, 65, 69, 74]), (34, [62, 65, 70, 74]), (31, [62, 67, 70, 74]), (33, [61, 64, 69, 73])], [(36, [60, 63, 67, 72]), (32, [60, 63, 68, 72]), (41, [60, 65, 68, 72]), (31, [59, 62, 67, 71])]]); mo = [r.randrange(4) for _ in range(8)]; rh = r.choice([(0, .75, 1.5, 2.25, 3, 3.5), (0, .5, 1.5, 2, 3, 3.5), (0, .75, 1.5, 2, 2.75, 3.5)])
    K, S, C, H, O = kick(190, 47, .03, .2, .7, 2.4), snare(205, .13, 7500), clap(.16), hat(.022), hat(.17, 7000)
    for b in range(bars):
        F = form[b]; t0 = b * 4; R, N = P[b % 4]
        hits = [(0, 1.45, None), (1.5, 1.2, None), (2.75, 1.2, R + 12)] if b % 2 == 0 else [(0, .7, None), (.75, 1.7, None), (2.5, 1.45, R - 5)]
        for o, d, gl in hits: m.add('bass', b808(R, d * q, gl), (t0 + o) * q, .85); m.add('kick', K, (t0 + o) * q, .9); ks.append((t0 + o) * q)
        m.add('sn', S * .7 + np.pad(C, (0, max(0, len(S) - len(C))))[:len(S)] * .7, (t0 + 2) * q, .85)
        k = 0.
        while k < 4:
            roll = (b % 2 == 0 and 3 <= k < 3.5) or (b % 2 and 1 <= k < 1.5) or (F == 'D' and k >= 3); st = (1 / 6 if roll and b % 2 else 1 / 8) if roll else .5; m.add('top', H, (t0 + k) * q, (.34 if k % 1 == 0 else .24) * (.55 + .45 * (k % .5) / .5 if roll else 1), .25 * np.sin(k * 2)); k = round(k + st, 5)
        m.add('top', O, (t0 + 3.5) * q, .22, -.2)
        for i, o in enumerate(rh): s.n(0, t0 + o, .6, N[mo[i]] + 12, 106); s.n(2, t0 + o + .01, .5, N[mo[i]] + 24, 74)
        s.chord(1, t0, 3.9, N[:3], 62); s.chord(3, t0, 3.9, [n + 12 for n in N[1:3]], 50)
        if F == 'D': m.add('fx', riser(2 * q), (t0 + 2) * q, .30)
        if b == 0: cr = flt(noise(1.8), 'highpass', 3800) * np.exp(-tt(1.8) / .5); m.add('fx', cr, 0, .20)
    ch = gm(s, bpm, bars * 4, sec); ch = eq(ch, 'highpass', 190); g = duck(sec, ks, .40, .20); W = m.bus; wet = verb(W('sn') * .5 + ch * .35, 1.5)
    return W('kick') * .55 + W('bass') * .40 + eq(np.tanh(W('bass') * 3), 'bandpass', [140, 1300]) * .30 + (ch * 3.6 + echo(ch, q * .75, .35) * .9) * g + W('sn') * 1.0 + W('top') * 1.05 + W('fx') + wet * .5

def italo(bars, form, bpm, r, sec):
    """Italian summer: four on the floor, strummed guitar, octave bass, accordion, a mandolin tune with a little tremolo and hand claps."""
    s = M.Song(bpm, 4); s.inst(0, 25, 100, 44, rev=30); s.inst(1, 21, 74, 88, rev=45); s.inst(2, 105, 104, 70, rev=45); s.inst(3, 48, 66, 60, rev=70); s.inst(4, 1, 92, 30, rev=35); m = Mix(sec); q = 60 / bpm; ks = []
    K0 = r.choice([0, 2, -3]); up = lambda l: [n + K0 for n in l]
    P = [(R + K0, up(N)) for R, N in r.choice([[(36, [60, 64, 67, 72]), (45, [60, 64, 69, 72]), (41, [60, 65, 69, 72]), (43, [59, 62, 67, 71])], [(36, [60, 64, 67, 72]), (45, [60, 64, 69, 72]), (38, [57, 62, 65, 69]), (43, [59, 62, 65, 71])]])]
    tune = [(0, 76, .5), (.5, 79, .5), (1, 79, .75), (1.75, 77, .25), (2, 76, .5), (2.5, 74, .5), (3, 72, 1), (4, 77, .5), (4.5, 76, .5), (5, 77, .75), (5.75, 79, .25), (6, 74, 1), (7, 71, .5), (7.5, 74, .5)]
    tune2 = [(0, 84, .5), (.5, 83, .5), (1, 84, .75), (1.75, 79, .25), (2, 81, 1), (3, 76, .5), (3.5, 79, .5), (4, 81, .5), (4.5, 79, .5), (5, 77, .5), (5.5, 76, .5), (6, 74, .5), (6.5, 76, .5), (7, 79, 1)]
    K, C, H, O, SH, S = kick(160, 50, .04, .22), clap(.10), hat(.026), hat(.13, 7200), shaker(), snare(196, .10)
    for b in range(bars):
        F = form[b]; t0 = b * 4
        for h in (0, 1):
            R, N = P[(b * 2 + h) % 4]; t = t0 + h * 2; lo = R if R > 38 else R + 12
            for o, v, dn in ((0, 96, 1), (.5, 66, 1), (.75, 80, 0), (1.25, 72, 0), (1.5, 88, 1), (1.75, 62, 0)): s.chord(0, t + o, .42, (N + [N[0] + 12])[:: 1 if dn else -1], v, .016)
            if F != 'B':
                for o in (.5, 1.5): s.chord(1, t + o, .30, N, 78)
                s.chord(4, t, .5, [N[0] - 12, N[0]], 70); s.chord(4, t + 1, .4, N[1:], 62)
                for k in range(4): m.add('bass', bass(lo - 12 + (12 if k % 2 else 0), .40 * q, 820, .9), (t + k / 2) * q, .60)
            else: s.chord(1, t, 1.9, N, 60); m.add('bass', warm(lo - 12, 1.8 * q), t * q, .75)
            s.chord(3, t, 1.95, [n + 12 for n in N[1:]], 58)
        for k in range(4):
            if F != 'B' and not (F == 'D' and k == 3): m.add('kick', K, (t0 + k) * q, 1.); ks.append((t0 + k) * q)
            if F != 'B': m.add('top', O, (t0 + k + .5) * q, .26, .15)
            if k % 2 or F == 'B': m.add('clap', C, (t0 + k) * q, .60 if F != 'B' else .42)
        for k in range(16): m.add('top', SH, (t0 + k / 4) * q + (.010 if k % 2 else 0), .22 if k % 2 else .12, .35); (k % 4 == 2 and m.add('top', H, (t0 + k / 4) * q, .22, -.25))
        T = tune2 if (b // 2) % 2 else tune
        if F != 'B':
            for o, n, d in T:
                if o // 4 == b % 2:
                    n += K0; o2 = t0 + o % 4
                    if d >= .75: [s.n(2, o2 + i / 6, .16, n, 104 - 5 * (i % 2)) for i in range(int(d * 6))]
                    else: s.n(2, o2, d * .95, n, 110)
                    m.add('pl', pluck(n, .4, 2600), o2 * q, .10, -.2)
        if F in 'BD': m.add('fx', riser(1.5 * q), (t0 + 2.5) * q, .26); [m.add('clap', S, (t0 + 3 + k / 4) * q, .16 + .08 * k) for k in range(4)]
        if b == 0 or b % 2 == 0: m.add('fx', flt(noise(1.5), 'highpass', 4200) * np.exp(-tt(1.5) / .38), t0 * q, .17 if b == 0 else .09)
    ch = gm(s, bpm, bars * 4, sec); ch = eq(ch, 'highpass', 150); g = duck(sec, ks, .50, .18); W = m.bus; wet = verb(W('clap') * .5 + W('pl') * .5 + ch * .3, 1.1)
    ba = W('bass') * duck(sec, ks, .7, .16); ba = ba * .42 + eq(np.tanh(ba * 3), 'bandpass', [160, 1400]) * .28
    return W('kick') * .56 + ba + ch * 4.9 * g + W('pl') * 1.2 * g + W('clap') * .95 + W('top') * 1.15 + W('fx') * 1.1 + wet * .5 * g

def doum(): t = tt(.42); f = 82 + 95 * np.exp(-t / .018); x = np.sin(TAU * np.cumsum(f) / SR) * np.exp(-t / .13) + .18 * flt(noise(.42), 'bandpass', [180, 900]) * np.exp(-t / .02); return np.tanh(x * 1.5)
def tek(b=1.): t = tt(.16); return (flt(noise(.16), 'bandpass', [2300 * b, 7200 * b]) * np.exp(-t / .016) * 1.5 + .55 * np.sin(TAU * 1130 * b * t) * np.exp(-t / .020) + .35 * np.sin(TAU * 2480 * b * t) * np.exp(-t / .012))
def riq(d=.09): t = tt(d * 3); return flt(sum(np.sin(TAU * f * t + i) for i, f in enumerate((6350, 7420, 8180, 9650, 11200))) / 5 + .5 * noise(len(t) / SR + 1e-9)[:len(t)], 'highpass', 5800) * np.exp(-t / d) * (1 + .5 * np.sin(TAU * 38 * t))
def oriental(bars, form, bpm, r, sec):
    """Wedding evening: maqsum on the darbuka, frame-drum jingles, hand claps, lute and dulcimer in unison on a hijaz tune, strings that answer."""
    s = M.Song(bpm, 4); s.inst(0, 24, 112, 52, rev=35); s.inst(1, 15, 98, 78, rev=45); s.inst(2, 48, 92, 64, rev=65); s.inst(3, 25, 84, 34, rev=30); s.inst(4, 73, 84, 84, rev=75); m = Mix(sec); q = 60 / bpm; ks = []
    K0 = r.choice([0, 0, -2, 2]); P = [(38, [62, 66, 69, 74]), (38, [62, 66, 69, 74]), (39, [63, 67, 70, 75]), (38, [62, 66, 69, 74]), (38, [62, 66, 69, 74]), (36, [60, 63, 67, 72]), (39, [63, 67, 70, 75]), (38, [62, 66, 69, 74])]
    A = [(0, 74, .5), (.5, 75, .5), (1, 78, .75), (1.75, 79, .25), (2, 81, 1), (3, 79, .5), (3.5, 78, .5), (4, 79, .5), (4.5, 78, .25), (4.75, 79, .25), (5, 78, .5), (5.5, 75, .5), (6, 74, 1.25), (7.5, 72, .5)]
    B = [(0, 81, .5), (.5, 82, .5), (1, 81, .5), (1.5, 79, .5), (2, 78, .75), (2.75, 79, .25), (3, 81, 1), (4, 82, .5), (4.5, 81, .5), (5, 79, .25), (5.25, 78, .25), (5.5, 75, .5), (6, 74, 1), (7, 69, .5), (7.5, 72, .5)]
    C1 = [(0, 86, .5), (.5, 84, .5), (1, 82, .5), (1.5, 81, .5), (2, 82, .5), (2.5, 81, .25), (2.75, 79, .25), (3, 78, 1), (4, 81, .5), (4.5, 79, .5), (5, 78, .5), (5.5, 75, .5), (6, 78, .5), (6.5, 75, .5), (7, 74, 1)]
    seq = r.choice([[A, B, C1], [A, C1, B], [B, A, C1]]); D0, T0, T1, C, S, K = doum(), tek(), tek(1.28), clap(.085, 950, 4800), shaker(), kick(130, 50, .035, .20)
    for b in range(bars):
        F = form[b]; t0 = b * 4; full = F in 'AD'
        for h in (0, 1):
            R, N = P[(b * 2 + h) % 8]; R += K0; N = [n + K0 for n in N]; t = t0 + h * 2
            for o, v in ((.5, 84), (1.5, 92)) + (((.75, 58), (1.75, 62)) if full else ()): s.chord(3, t + o, .2, N[:3], v, .010)
            s.chord(2, t, 1.95, [N[0], N[2]], 58)
            for o, i, d in ((0, 0, .45), (.75, 0, .2), (1, 7, .4), (1.5, 12, .4)) if full else ((0, 0, 1.6),): m.add('bass', bass(R + i, d * q, 760, .95) if full else warm(R, d * q), (t + o) * q, .62)
        for o, v in ((0, 1.), (2, .92)): m.add('dr', D0, (t0 + o) * q, v)
        for o, v in ((.5, .85), (1.5, .95), (3, 1.)): m.add('dr', T0, (t0 + o) * q, v * .62, .12)
        for o in (.75, 1.0, 1.25, 1.75, 2.5, 2.75, 3.25, 3.5, 3.75) if full else (.75, 1.25, 2.75, 3.75): m.add('dr', T1, (t0 + o) * q + r.uniform(0, .006), r.uniform(.14, .26) + (.12 if o in (2.75, 3.75) else 0), -.25)
        for k in range(4):
            if full or k % 2 == 0: m.add('kick', K, (t0 + k) * q, .85); ks.append((t0 + k) * q)
            if k % 2: m.add('clap', C, (t0 + k) * q + .004, .55); m.add('clap', C[::1] * .5, (t0 + k) * q + .021, .5, .4)
        for k in range(8): m.add('top', riq(.05 if k % 2 else .035), (t0 + k / 2) * q, .34 if k % 2 else .18, .3)
        for k in range(16): m.add('top', S, (t0 + k / 4) * q, .16 if k % 2 else .08, -.35)
        for o, n, d in seq[(b // 2) % 3]:
            if int(o // 4) != b % 2: continue
            n += K0; o2 = t0 + o % 4
            s.n(0, o2, d * .95, n, 112); s.n(0, o2 + .015, d * .95, n - 12, 84)
            if full and d >= .75: [s.n(1, o2 + i / 6, .16, n, 96 - 6 * (i % 2)) for i in range(int(d * 6))]
            elif full: s.n(1, o2, d, n, 100)
            m.add('pl', pluck(n, .35, 3000), o2 * q, .10, .2)
            if (b // 2) % 3 != 0 and full: s.n(2, o2, d, n, 74); s.n(2, o2, d, n + 12, 58)
        if b % 2: s.n(4, t0 + 2.02, 1.8, 81 + K0 if b % 4 == 1 else 86 + K0, 60)
        if F in 'BD': [m.add('dr', T0, (t0 + 3 + k / 6) * q, .26 + .07 * k, .1) for k in range(6)]; m.add('fx', riser(1.5 * q), (t0 + 2.5) * q, .20)
        if b == 0: m.add('fx', flt(noise(1.5), 'highpass', 4200) * np.exp(-tt(1.5) / .36), t0 * q, .16)
    ch = gm(s, bpm, bars * 4, sec); ch = eq(ch, 'highpass', 150); g = duck(sec, ks, .38, .15); W = m.bus; wet = verb(W('clap') * .5 + W('pl') * .5 + W('dr') * .35 + ch * .3, 1.2)
    ba = W('bass') * duck(sec, ks, .6, .14); ba = ba * .40 + eq(np.tanh(ba * 3), 'bandpass', [160, 1400]) * .26
    return W('kick') * .40 + W('dr') * .95 + ba + ch * 5.0 * g + W('pl') * 1.2 * g + W('clap') * .85 + W('top') * 1.05 + W('fx') + wet * .55 * g

def conga(f=210, dec=.16, slap=0.):
    t = tt(.45); x = np.sin(TAU * np.cumsum(f * (1 + .22 * np.exp(-t / .012))) / SR) * np.exp(-t / dec) + .35 * np.sin(TAU * f * 1.58 * t) * np.exp(-t / (dec * .4)); x[:int(.02 * SR)] += flt(noise(.02), 'bandpass', [900, 4200]) * np.exp(-tt(.02) / .004) * (.35 + slap); return x * .8
def logdrum(m, d, bend=None): # the round wooden bass of amapiano: a knock, a note that falls into place, warm overtones
    t = tt(d + .12); f0 = hz(m); f = f0 * (1 + .9 * np.exp(-t / .013)); 
    if bend is not None: k = np.clip((t - d * .45) / (d * .25), 0, 1); f = f * (hz(bend) / f0) ** (k * k * (3 - 2 * k))
    ph = TAU * np.cumsum(f) / SR; x = np.sin(ph + 1.5 * np.exp(-t / .07) * np.sin(ph * 2)) + .30 * np.sin(2 * ph) * np.exp(-t / .16) + .16 * np.sin(3 * ph) * np.exp(-t / .07); return np.tanh(x * 1.5) * np.exp(-t / (d * .95)) * np.clip((d + .1 - t) / .1, 0, 1) * np.minimum(1, t / .002) * .75
LAYERS = ('kick', 'log', 'shaker', 'pad', 'conga', 'rim', 'keys', 'clap', 'marimba', 'hat', 'kalimba', 'strings')
def afro(bars, form, bpm, r, sec, enter=None, stop=None):
    """Afro house with the wooden log bass: twelve layers. enter: {layer: beat at which it comes in}, stop: beat at which everything stops (the tails go on)."""
    q = 60 / bpm; m = Mix(sec); ks = []; total = bars * 4; stop = total if stop is None else stop; enter = enter or {}
    on = lambda l, b: b >= enter.get(l, 0) - 1e-6 and b < stop - 1e-6
    K0 = r.choice([0, 2, -2]); P = [(R + K0, [n + K0 for n in N]) for R, N in r.choice([[(33, [60, 64, 67, 71]), (29, [60, 64, 67, 69]), (36, [59, 62, 64, 67]), (31, [59, 62, 65, 69])], [(38, [60, 64, 65, 69]), (31, [59, 62, 65, 69]), (36, [59, 62, 64, 67]), (33, [60, 64, 67, 72])]])]
    songs = {l: M.Song(bpm, 4) for l in ('pad', 'keys', 'marimba', 'kalimba', 'strings')}
    songs['pad'].inst(0, 89, 84, 64, rev=80); songs['keys'].inst(0, 4, 116, 54, rev=40); songs['marimba'].inst(0, 12, 124, 46, rev=45); songs['kalimba'].inst(0, 108, 124, 86, rev=60); songs['strings'].inst(0, 48, 92, 64, rev=70); songs['strings'].inst(1, 73, 76, 72, rev=70)
    K, C, H, SH, RM = kick(150, 46, .04, .27, .3, 1.8), clap(.11, 900, 5200), hat(.12, 7000), shaker(), rim(); hi, lo_, sl = conga(262, .13), conga(176, .20), conga(330, .05, .8)
    pent = [n + K0 for n in (69, 72, 74, 76, 79, 81, 84)]; tune = [(0, 4), (.75, 5), (1.5, 4), (2.25, 3), (3, 1), (3.5, 2), (4, 3), (4.75, 2), (5.5, 1), (6.25, 0), (7, 1), (7.5, 2)]; ans = [(.5, 6), (1.25, 5), (2.5, 4), (3.25, 6), (4.5, 5), (5.25, 4), (6.5, 3), (7.25, 5)]
    for b in range(bars):
        t0 = b * 4; F = form[b]
        for h in (0, 1):
            R, N = P[(b * 2 + h) % 4]; t = t0 + h * 2; lb = R if R > 30 else R + 12
            for o, i, d, bn in (((0, 0, .5, None), (.75, 12, .35, None), (1.5, 0, .6, lb + 7)) if h == 0 else ((.25, 12, .35, None), (.75, 0, .4, None), (1.5, 10, .3, None), (1.75, 12, .3, None))):
                if on('log', t + o): m.add('log', logdrum(lb + i, d * q * 1.2, bn), (t + o) * q, .9 if i == 0 else .7)
            for l, a in (('pad', 58), ('strings', 74)):
                g0 = max(t, enter.get(l, 0)); g1 = min(t + 2, stop)
                if g1 - g0 > .2: songs[l].chord(0, g0, g1 - g0 - .05, N if l == 'pad' else [N[0] + 12, N[2] + 12], a)
            for o, v in ((.5, 92), (1.25, 84), (1.75, 70)):
                if on('keys', t + o): songs['keys'].chord(0, t + o, .22, N, v, .012)
        for k in range(4):
            if on('kick', t0 + k): m.add('kick', K, (t0 + k) * q, 1.); ks.append((t0 + k) * q)
            if k % 2 and on('clap', t0 + k): m.add('clap', C, (t0 + k) * q, .62)
            if on('hat', t0 + k + .5): m.add('hat', H, (t0 + k + .5) * q, .30, .15)
        for k in range(16):
            if on('shaker', t0 + k / 4): m.add('shaker', SH, (t0 + k / 4) * q + (.012 if k % 2 else 0), (.36, .16, .30, .24)[k % 4], .30)
        for o in (0, .75, 1.5, 2.5, 3.): 
            if on('rim', t0 + o): m.add('rim', RM, (t0 + o) * q, .40, -.30)
        for o, x, g in ((.5, hi, .5), (1., sl, .5), (1.75, hi, .42), (2., lo_, .62), (2.5, lo_, .5), (3., sl, .5), (3.25, hi, .4), (3.75, hi, .5)):
            if on('conga', t0 + o): m.add('conga', x, (t0 + o) * q, g, -.2 if x is lo_ else .25)
        for l, T, oc, v in (('marimba', tune, 0, 112), ('kalimba', ans, 0, 104)):
            for o, i in T:
                if o // 4 == b % 2 and on(l, t0 + o % 4): songs[l].n(0, t0 + o % 4, .5, pent[i] + oc, v); l == 'marimba' and songs[l].n(0, t0 + o % 4, .5, pent[i] - 12, v - 24)
        if on('strings', t0 + 3): songs['strings'].n(1, t0 + 3, .9, pent[6], 92)
    ch = {l: eq(gm(s, bpm, total, sec), 'highpass', 150) for l, s in songs.items()}; g = duck(sec, ks, .5, .2) if ks else 1.; W = m.bus
    tone = ch['pad'] * 3.2 + ch['strings'] * 2.6 + ch['keys'] * 4.4 + ch['marimba'] * 5.4 + ch['kalimba'] * 5.2; bs = W('log') * (duck(sec, ks, .55, .10) if ks else 1.)
    wet = verb(W('clap') * .5 + W('conga') * .35 + W('rim') * .5 + ch['marimba'] * 1.4 + ch['kalimba'] * 2., 1.3); m.parts = dict(kick=W('kick') * .60, bass=bs * .44 + eq(np.tanh(bs * 2.6), 'bandpass', [170, 1500]) * .30, top=W('shaker') * 1.1 + W('hat') + W('rim') * .9 + W('clap') * .95 + W('conga') * .60, tone=tone * g, wet=wet * .5)
    return sum(m.parts.values())

BPM = dict(oriental=120, house=122, lofi=82, trap=140, italo=120, afro=112.5); FN = dict(oriental=oriental, house=house, lofi=lofi, trap=trap, italo=italo, afro=afro)
def slap(m, d, pop=False): # a thumb on a bass string: a knock, a bright start, a round note
    t = tt(d + .06); f = hz(m); x = sum(np.sin(TAU * f * k * t * (1 + .0004 * k * k)) * np.exp(-t * (2.2 + 1.9 * k)) / k ** (.75 if pop else 1.05) for k in range(1, 14)); c = flt(noise(len(t) / SR + 1e-9)[:len(t)], 'bandpass', [1400, 5200]) * np.exp(-t / .006); x = np.tanh(x * (1.5 if pop else 1.25)) + c * (.55 if pop else .30) + .45 * np.sin(TAU * f * t) * np.exp(-t / .5); return x * np.minimum(1, t / .0015) * np.clip((d + .05 - t) / .05, 0, 1) * .62
def wah(m, d, k=0.): # a guitar chord note through a pedal that opens and closes
    t = tt(d); f = hz(m); x = sum(2 * ((f * (1 + .003 * j) * t + .21 * j) % 1) - 1 for j in (-1, 0, 1)) / 3; o = np.zeros(len(t)); n = max(1, len(t) // 5)
    for i in range(5): a, b = i * n, len(t) if i == 4 else (i + 1) * n; c = 480 + 1700 * np.sin(np.pi * min(1, (i + .6 + k) / 5)); o[a:b] = flt(x[max(0, a - 900):b], 'bandpass', [c * .72, c * 1.45])[-(b - a):]
    return o * np.exp(-t / (d * .45)) * np.minimum(1, t / .002) * 1.6
def funk(bars, form, bpm, r, sec):
    """Funk: slapped bass with octaves, clavinet in sixteenths, a wah guitar, brass that answers, snare with ghost notes."""
    s = M.Song(bpm, 4); s.inst(0, 7, 104, 40, rev=18); s.inst(1, 61, 104, 78, rev=45); s.inst(2, 4, 96, 58, rev=40); s.inst(3, 66, 92, 84, rev=45); m = Mix(sec); q = 60 / bpm; ks = []; K0 = r.choice([0, 2, 3, -2]); sw = .016
    P = r.choice([[(40, [62, 66, 71, 74]), (40, [62, 66, 71, 76]), (45, [61, 67, 71, 76]), (47, [63, 69, 71, 78])], [(40, [62, 67, 71, 76]), (43, [62, 65, 71, 74]), (45, [61, 67, 71, 76]), (40, [62, 67, 71, 74])], [(38, [60, 65, 69, 72]), (43, [59, 65, 69, 74]), (38, [60, 65, 69, 76]), (36, [58, 64, 67, 74])]])
    riff = r.choice([[(0, 0, .45, 0), (.75, 12, .15, 1), (1.25, 0, .2, 0), (1.5, 10, .2, 0), (1.75, 12, .2, 1), (2.5, 0, .3, 0), (3, 7, .2, 0), (3.25, 10, .2, 0), (3.5, 12, .2, 1), (3.75, 11, .15, 0)], [(0, 0, .3, 0), (.5, 0, .15, 0), (.75, 12, .2, 1), (1.5, 0, .2, 0), (1.75, 3, .15, 0), (2, 5, .3, 0), (2.5, 12, .2, 1), (2.75, 10, .2, 0), (3.25, 7, .2, 0), (3.5, 10, .3, 1)], [(0, 0, .3, 0), (.75, 0, .15, 0), (1, 12, .2, 1), (1.75, 10, .2, 0), (2, 0, .3, 0), (2.75, 7, .2, 0), (3, 12, .2, 1), (3.5, 10, .15, 0), (3.75, 0, .15, 0)]])
    horn = r.choice([[(0, 3, .22), (.75, 3, .16), (1.5, 2, .5)], [(.5, 2, .2), (.75, 3, .2), (1.75, 3, .7)], [(0, 2, .16), (.25, 3, .16), (1, 3, .3), (1.75, 1, .5)]])
    lick = r.choice([[(0, 76, .25), (.25, 79, .25), (.5, 81, .5), (1.25, 79, .25), (1.5, 76, .75)], [(0, 83, .4), (.5, 81, .2), (.75, 79, .2), (1, 76, .4), (1.75, 74, .25), (2, 76, .7)]])
    K, SN, H, O, C = kick(150, 52, .035, .20, .7), snare(204, .12, 7200), hat(.024, 7800), hat(.14, 6900), clap(.09); SH = shaker(); cow = lambda: (lambda t: (np.sign(np.sin(TAU * 562 * t)) + np.sign(np.sin(TAU * 845 * t))) * np.exp(-t / .045) * .3)(tt(.16))
    for b in range(bars):
        F = form[b]; t0 = b * 4; R, N = P[b % 4]; R += K0; N = [n + K0 for n in N]
        for o, i, d, p in riff:
            if F == 'B' and o not in (0, 2, 2.5): continue
            m.add('bass', slap(R - 12 + i + (12 if R < 38 else 0), d * q, bool(p)), (t0 + o) * q + (sw * q if o % .5 else 0), .78 if not p else .66)
        for k in range(16):
            if F in 'AD' and (k % 4 in (2, 3) or k in (0, 9)): s.chord(0, t0 + k / 4 + (sw if k % 2 else 0), .11, N[:3], 92 if k % 4 == 2 else 62)
            if F != 'C' or k % 2 == 0: m.add('top', H, (t0 + k / 4) * q + (sw * q if k % 2 else 0), (.30 if k % 4 == 0 else .20 if k % 2 == 0 else .13) * r.uniform(.85, 1.1), -.2)
            if F in 'AD' and k % 2: m.add('top', SH, (t0 + k / 4) * q, .15, .35)
        for o, g in (((0, 1.), (1.75, .7), (2.5, .95)) if F != 'B' else ((0, 1.), (2.5, .8))): m.add('kick', K, (t0 + o) * q, g); ks.append((t0 + o) * q)
        if F == 'C':
            for k in range(16): m.add('sn', SN, (t0 + k / 4) * q, .10 + .035 * k)
            m.add('fx', riser(4 * q), t0 * q, .30)
        else:
            for o in (1, 3): m.add('sn', SN, (t0 + o) * q, .80); (F in 'AD') and m.add('sn', C, (t0 + o) * q, .30)
            for o in (1.75, 2.25, 3.75): m.add('sn', SN, (t0 + o) * q + sw * q, .13 * r.uniform(.7, 1.2))
        if F in 'AD':
            for k, v in ((1, .5), (1.75, .35), (3, .5), (3.25, .3)): [m.add('wah', wah(n + 12, .26, k % 2), (t0 + k) * q + .008 * i, .26 * v * 2, .35) for i, n in enumerate(N[1:])]
            m.add('top', O, (t0 + 3.5) * q, .30, .2); [m.add('top', cow(), (t0 + o) * q, .11, -.35) for o in (0, 1.5, 2, 3)]
        s.chord(2, t0, 1.8, N, 74); s.chord(2, t0 + 2.5, 1.2, N, 60)
        if F in 'AD':
            for o, i, d in horn: s.chord(1, t0 + (2 if b % 2 == 0 else 0) + o, d, [N[i] + 12, N[i], N[max(0, i - 1)], N[max(0, i - 2)]], 112)
            if b % 2: [s.n(3, t0 + 2 + o * .9, d, n + K0, 100) for o, n, d in lick]
        if F == 'D': [m.add('sn', SN, (t0 + 3 + k / 4) * q, .35 + .13 * k) for k in range(4)]; m.add('fx', riser(1.5 * q), (t0 + 2.5) * q, .22)
        if b == 0 or form[b - 1] == 'C': m.add('fx', flt(noise(1.5), 'highpass', 4200) * np.exp(-tt(1.5) / .38), t0 * q, .22)
    ch = gm(s, bpm, bars * 4, sec); ch = eq(ch, 'highpass', 180); g = duck(sec, ks, .30, .12); W = m.bus; wet = verb(W('sn') * .45 + W('wah') * .5 + ch * .25, .8)
    ba = W('bass'); ba = ba * .50 + eq(np.tanh(ba * 2.6), 'bandpass', [180, 2200]) * .26
    return W('kick') * .60 + ba + ch * 5.2 * g + W('wah') * .85 + W('sn') * .78 + W('top') * 1.1 + W('fx') * 1.0 + wet * .42 * g
BPM['funk'] = 114; FN['funk'] = funk

def rai(bars, form, bpm, r, sec):
    """Rai of the nineties, played new: derbouka and bendir under a round kick, rolling bass, accordion on the off beats, a singing keyboard tune with grace notes, answered by strings."""
    s = M.Song(bpm, 4); s.inst(0, 21, 96, 48, rev=30); s.inst(1, 81, 74, 72, rev=50); s.inst(2, 48, 88, 64, rev=65); s.inst(3, 25, 88, 34, rev=30); s.inst(4, 62, 70, 84, rev=45); m = Mix(sec); q = 60 / bpm; ks = []; K0 = r.choice([0, 2, -2, 3]); sw = .014
    P = r.choice([[(45, [60, 64, 69]), (41, [60, 65, 69]), (43, [59, 62, 67]), (40, [59, 64, 68])], [(45, [60, 64, 69]), (38, [57, 62, 65]), (40, [56, 59, 64]), (45, [60, 64, 69])], [(45, [60, 64, 69]), (43, [59, 62, 67]), (41, [57, 60, 65]), (40, [56, 59, 64])]])
    tune = r.choice([[(0, 76, .75), (.75, 77, .25), (1, 76, .5), (1.5, 74, .5), (2, 72, .75), (2.75, 74, .25), (3, 76, 1), (4, 77, .75), (4.75, 76, .25), (5, 74, .5), (5.5, 72, .5), (6, 71, .75), (6.75, 72, .25), (7, 74, .9)], [(0, 81, .5), (.5, 80, .25), (.75, 81, .5), (1.5, 77, .5), (2, 76, 1), (3, 74, .5), (3.5, 76, .5), (4, 77, .5), (4.5, 76, .25), (4.75, 74, .5), (5.5, 72, .5), (6, 71, .5), (6.5, 68, .5), (7, 69, .9)]])
    K, C, SH, S2 = kick(150, 50, .04, .22, .4), clap(.09), shaker(), snare(196, .09)
    for b in range(bars):
        F = form[b]; t0 = b * 4; R, N = P[b % 4]; R += K0; N = [n + K0 for n in N]; full = F in 'AD'
        for o, g in ((0, 1.), (1.5, .55), (2.5, .85)) if F != 'B' else ((0, .9),): m.add('kick', K, (t0 + o) * q, g); ks.append((t0 + o) * q)
        for o, g in ((0, .9), (1.5, .7), (2, .5), (2.5, .8)): m.add('dr', doum(), (t0 + o) * q, .62 * g)
        for o, g in ((.75, .5), (1, 1.), (1.75, .45), (2.25, .4), (3, 1.), (3.5, .7), (3.75, .55)): m.add('dr', tek(1. if o in (1, 3) else 1.15), (t0 + o) * q + (sw * q if o % .5 else 0), .60 * g, .2)
        for k in range(16): m.add('top', SH, (t0 + k / 4) * q + (sw * q if k % 2 else 0), .24 if k % 4 == 2 else .13, -.3); (k % 4 == 2 and full and m.add('top', riq(.05), (t0 + k / 4) * q, .16, .3))
        if full: [m.add('clap', C, (t0 + o) * q, .55) for o in (1, 3)]
        for o, i, d in ((0, 0, .45), (.75, 0, .2), (1, 7, .3), (1.5, 12, .3), (2, 0, .4), (2.5, 7, .3), (3, 12, .3), (3.5, 10, .3)) if F != 'B' else ((0, 0, 1.8), (2, 7, 1.6)): m.add('bass', bass(R - 12 + i, d * q, 760, .95) if F != 'B' else warm(R - 12 + i, d * q), (t0 + o) * q, .60)
        for o in ((.5, 1.5, 2.5, 3.5) if F != 'B' else (0,)): s.chord(0, t0 + o, .28 if F != 'B' else 3.6, N, 84 if F != 'B' else 56)
        if full: [s.chord(3, t0 + o, .2, N[:: 1 if i % 2 else -1], 70, .012) for i, o in enumerate((0, .75, 1.5, 2, 2.75, 3.5))]
        s.chord(2, t0, 3.9, [n + 12 for n in N[1:]], 54)
        if F != 'B':
            for o, n, d in tune:
                if int(o // 4) == b % 2: n += K0; o2 = t0 + o % 4; d > .4 and s.n(1, o2 - .06, .07, n + 1, 74); s.n(1, o2, d * .95, n, 104); s.n(4, o2, d * .9, n, 66); m.add('pl', pluck(n, .45, 2600), o2 * q, .09, -.25)
        if F == 'C': m.add('fx', riser(4 * q), t0 * q, .28); [m.add('clap', S2, (t0 + k / 4) * q, .08 + .03 * k) for k in range(16)]
        if F == 'D': [m.add('dr', tek(1.1), (t0 + 3 + k / 6) * q, .4 + .09 * k, .1) for k in range(6)]; m.add('fx', riser(1.5 * q), (t0 + 2.5) * q, .2)
        if b == 0 or form[b - 1] in 'BC': m.add('fx', flt(noise(1.4), 'highpass', 4600) * np.exp(-tt(1.4) / .34), t0 * q, .18)
    ch = gm(s, bpm, bars * 4, sec); ch = eq(ch, 'highpass', 170); g = duck(sec, ks, .34, .15); W = m.bus; wet = verb(W('clap') * .5 + W('pl') * .5 + W('dr') * .3 + ch * .3, 1.1)
    ba = W('bass'); ba = ba * .46 + eq(np.tanh(ba * 3), 'bandpass', [160, 1400]) * .28
    return W('kick') * .56 + ba + ch * 5.0 * g + W('pl') * 1.2 * g + W('dr') * .95 + W('clap') * .85 + W('top') * 1.1 + W('fx') + wet * .48 * g
BPM['rai'] = 116; FN['rai'] = rai

def manouche(bars, form, bpm, r, sec):
    """Gypsy jazz from a small cafe (2 January 2027): two guitars play the pump, short on two and four, upright bass, brushes, accordion and clarinet share a swinging tune.
    M is the night before: vibraphone, a low string, a clock, a slow heart. H is half night, half cafe: everybody starts on beat three."""
    s = M.Song(bpm, 4); s.inst(0, 25, 108, 30, rev=22); s.inst(1, 26, 92, 98, rev=26); s.inst(2, 32, 118, 64, rev=12); s.inst(3, 21, 92, 78, rev=40); s.inst(4, 71, 84, 50, rev=46); s.inst(5, 11, 96, 58, rev=95); s.inst(6, 44, 70, 64, rev=80); m = Mix(sec); q = 60 / bpm; K0 = r.choice([0, 0, 2, -2]); ks = []
    CH = {'Am': (45, [60, 64, 66, 69]), 'Dm': (38, [57, 59, 65, 69]), 'E': (40, [56, 62, 64, 71]), 'F': (41, [57, 60, 63, 69]), 'B': (47, [57, 63, 66, 69])}
    prog = r.choice([['Am', 'Am', 'Dm', 'Am', 'B', 'E', 'Am'], ['Am', 'Am', 'Dm', 'Am', 'F', 'E', 'Am'], ['Am', 'Dm', 'E', 'Am', 'B', 'E', 'Am']])
    L = .667; tune = [(0, 76, L), (L, 81, .33), (1, 84, L), (1 + L, 83, .33), (2, 81, L), (2 + L, 80, .33), (3, 81, L), (3 + L, 76, .33), (4, 77, L), (4 + L, 81, .33), (5, 86, L), (5 + L, 84, .33), (6, 83, L), (6 + L, 81, .33), (7, 76, .9), (8, 78, L), (8 + L, 81, .33), (9, 84, L), (9 + L, 83, .33), (10, 80, L), (10 + L, 83, .33), (11, 86, L), (11 + L, 80, .33), (12, 81, L), (12 + L, 84, .33), (13, 88, .8)]
    start = next((b * 4 + (2 if F == 'H' else 0) for b, F in enumerate(form) if F != 'M'), 0); brush = lambda d, g: flt(noise(d), 'bandpass', [1900, 7600]) * np.sin(np.pi * np.clip(tt(d) / d, 0, 1)) ** .7 * g; T, H = rim(), hat(.05, 7600); knock = lambda: flt(noise(.05), 'bandpass', [900, 3600]) * np.exp(-tt(.05) / .007)
    night = [(0, 69), (1.5, 76), (3, 77), (4, 75), (5.5, 76), (7, 72), (8, 69), (9, 76), (9.667, 81), (10, 80), (11, 77), (11.667, 76), (12, 75), (12.5, 76), (13, 77)]
    for t, n in night:
        if t < start - .6: s.n(5, t, 2.2, n + K0, 62 + int(t * 2.4)); (t % 2 == 0 and s.n(5, t, 2, n + K0 - 12, 50))
    for b in range(0, int(start), 2): s.n(6, b, 1.95, 45 + K0, 46 + 3 * b); s.n(6, b, 1.95, (52 if b % 4 else 53) + K0, 36 + 3 * b)
    for k in range(int((start - .6) * 2)): m.add('top', T, k * .5 * q, .10 if k % 2 else .17, .4 if k % 2 else -.4)
    for k in range(int(start - .6)): g = .30 + .03 * k; m.add('kick', kick(74, 40, .05, .20, .0), k * q, g); m.add('kick', kick(68, 38, .05, .16, .0), (k + .26) * q, g * .6)
    for i in range(int(bars * 4 - start)):
        R, N = CH[prog[(i // 2) % 7]]; t = start + i; N = [n + K0 for n in N]; R += K0; last = i >= bars * 4 - start - 1
        s.n(2, t, .82, R if i % 2 == 0 else R + 7 if R < 42 else R - 5, 112)
        if i % 2 == 0: s.chord(0, t, .26, N[:2], 62, .010); s.chord(1, t, .22, N[:2], 50, .010)
        else: s.chord(0, t, .15, N, 112, .014); s.chord(1, t + .008, .13, [n + (12 if k == 0 else 0) for k, n in enumerate(N)], 98, .012); m.add('clap', knock(), t * q, .34, -.3)
        s.chord(0, t + .70, .10, N[::-1][:3], 52, .008); m.add('top', brush(.30, 1), t * q, .15, .2); m.add('top', brush(.13, 1), (t + .64) * q, .11, -.2); m.add('kick', kick(110, 46, .03, .13, .15), t * q, .34 if i % 2 == 0 else .16); i % 2 and m.add('top', H, t * q, .16, .3)
    for o, n, d in tune:
        t = start + o
        if t >= bars * 4: continue
        n += K0; s.n(3, t, d * .92, n, 104 if o % 1 == 0 else 92); s.n(4, t + .01, d * .9, n - 12 if o < 4 or o >= 8 else n, 88)
        if d > .75: s.n(3, t, d, n - 5, 78)
        if o in (0, 4, 8): s.n(3, t, .2, n - 1, 60)
    ch = gm(s, bpm, bars * 4, sec); low = eq(ch, 'lowpass', 190); ch = eq(ch, 'highpass', 120); W = m.bus; g = np.ones((m.n, 1)); a, b = int((start - .55) * q * SR), int(start * q * SR)
    if start: g[a:b] = np.linspace(1, 0, b - a)[:, None] ** 2
    dry = ch * 5.2 + low * 2.2 + W('kick') * .55 + W('clap') * .7 + W('top') * .9; return (dry + verb(ch * .9 + W('clap') * .3, .9, lo=260, hi=6500) * .42) * g
BPM['manouche'] = 120; FN['manouche'] = manouche

def twang(m, d, bright=2600, bend=0.):
    """One string of an electric guitar: hard plectrum near the bridge, two pickups, a little drive."""
    f = hz(m); n = int((d + .5) * SR); P = SR / f; L = int(P); buf = rng.uniform(-1, 1, L); k = np.arange(L); buf = buf - np.roll(buf, max(1, int(L * .13))); out = np.zeros(n); y = buf.copy(); i = 0; damp = .5 - min(.10, 14. / f * .12)
    while i < n:
        q = y[:min(L, n - i)]; out[i:i + len(q)] = q; y = (y * (1 - damp) + np.roll(y, 1) * damp) * (.9965 if m > 52 else .9978); i += L
    t = np.arange(n) / SR; fr = P / L; x = np.interp(np.arange(n) / fr * (1 + bend * np.exp(-t / .05)), np.arange(n), out, right=0); x = x - .55 * np.roll(x, int(P * .23)); x = flt(flt(x, 'highpass', 130), 'lowpass', bright); return np.tanh(x * 1.5) * np.clip((d + .10 - t) / .10, 0, 1) * np.minimum(1, t / .0012)
def spring(x, d=1.5): # the spring tank of an old amplifier: echoes that chirp
    n = len(x); o = np.zeros_like(x); r = np.random.default_rng(4)
    for c in (0, 1):
        t = tt(d); ir = np.zeros(len(t))
        for k in range(1, 22): a = .034 * k + .004 * c; u = tt(.05); ch = np.sin(TAU * (2300 * u - 15000 * u * u)) * np.exp(-u / .014) * (.80 ** k) * (-1) ** k; i = int(a * SR); ir[i:i + len(ch)] += ch[:max(0, len(ir) - i)]
        ir += r.normal(0, 1, len(t)) * np.exp(-t / .30) * .035; ir = flt(ir, 'bandpass', [240, 2500]); ir /= np.sqrt((ir ** 2).sum()); y = fftconvolve(np.concatenate([x[:, c]] * 2), ir)[n:2 * n]; o[:, c] = y
    return o
def surf(bars, form, bpm, r, sec):
    """Surf guitar: a low tune on one string, picked fast, spring echo, tom drums. Letters: A tune, R the drums roll and the hand slides down, S stops and hits, D end."""
    s = M.Song(bpm, 4); s.inst(0, 18, 84, 84, rev=35); s.inst(1, 33, 112, 60, rev=12); s.inst(2, 27, 84, 40, rev=50); m = Mix(sec); q = 60 / bpm; K0 = r.choice([0, 2, -2]); ks = []
    P = r.choice([[(40, [52, 59, 64, 67]), (43, [55, 59, 62, 67]), (45, [57, 61, 64, 69]), (47, [54, 59, 63, 69])], [(40, [52, 59, 64, 67]), (45, [57, 60, 64, 69]), (43, [55, 59, 62, 67]), (47, [54, 59, 63, 69])]])
    T1 = r.choice([[(0, 52, .5), (.5, 52, .25), (.75, 55, .25), (1, 57, .5), (1.5, 58, .25), (1.75, 59, .75), (2.5, 57, .25), (2.75, 55, .25), (3, 52, .5), (3.5, 50, .5)], [(0, 64, .25), (.25, 62, .25), (.5, 59, .5), (1, 57, .25), (1.25, 55, .25), (1.5, 52, 1), (2.5, 55, .25), (2.75, 57, .25), (3, 59, .5), (3.5, 62, .5)]])
    T2 = [(0, 55, .5), (.5, 57, .25), (.75, 59, .75), (1.5, 62, .25), (1.75, 64, .75), (2.5, 62, .25), (2.75, 59, .25), (3, 57, .25), (3.25, 58, .25), (3.5, 59, .5)]
    K, SN, H, RD = kick(140, 54, .03, .17, .6), snare(196, .15, 8200), hat(.03, 7600), hat(.20, 6400); tom = lambda f: (lambda t: np.sin(TAU * np.cumsum(f * (1 + .7 * np.exp(-t / .03))) / SR) * np.exp(-t / .13) + flt(noise(.45), 'bandpass', [300, 2200]) * np.exp(-t / .012) * .5)(tt(.45))
    def pick(n, t, d, v, pan=0.): # long notes are played as a trembling hand
        if d > .6:
            for k in range(int(round(d / .125))): m.add('gtr', twang(n, .125 * q, 2500), (t + k * .125) * q, v * (.72 + .28 * (k % 2 == 0)) * (1 - .25 * k * .125 / d), pan)
        else: m.add('gtr', twang(n, d * q * .96, 2700, .006), t * q, v, pan)
    for b in range(bars):
        F = form[b]; t0 = b * 4; R, N = P[b % 4]; R += K0; N = [n + K0 for n in N]
        if F in 'ADR':
            for k in range(8):
                if F == 'R' and k >= 4: continue
                s.n(1, t0 + k / 2, .42, R + (0, 0, 7, 7, 12, 12, 7, 5)[k], 108 if k % 2 == 0 else 92)
            for o, n, d in (T1 if b % 2 == 0 else T2):
                if F == 'R' and o >= 2: continue
                pick(n + K0, t0 + o, d, .78)
            for o in (.5, 1.5, 2.5, 3.5):
                if not (F == 'R' and o > 2): s.chord(2, t0 + o, .16, [n + 12 for n in N[1:]], 84, .010); s.chord(0, t0 + o, .12, N[1:], 62)
            for o in (0, 2): m.add('kick', K, (t0 + o) * q, .95); ks.append((t0 + o) * q)
            for o in (1, 1.5, 3): (F == 'R' and o > 2) or m.add('sn', SN, (t0 + o) * q, .74 if o != 1.5 else .50)
            for k in range(8): m.add('top', RD if k % 2 == 0 else H, (t0 + k / 2) * q, .17 if k % 2 == 0 else .13, .25)
        if F == 'R': # down the neck, and the toms
            for k in range(16): m.add('gtr', twang(64 + K0 - k * .9, .12 * q, 2800), (t0 + 2 + k * .125) * q, .50 + .010 * k, -.1)
            for k in range(8): m.add('sn', tom((210, 210, 165, 165, 128, 128, 96, 96)[k]), (t0 + 2 + k / 4) * q, .62 + .03 * k, (-.3 + .09 * k)); m.add('sn', SN, (t0 + 2 + k / 4) * q, .16 + .04 * k)
        if F == 'S':
            for o, v in ((0, 1.), (1.5, .8), (2, .9)): s.chord(2, t0 + o, .30, [N[0]] + [n + 12 for n in N[1:]], 112, .012); s.n(1, t0 + o, .35, R, 116); m.add('kick', K, (t0 + o) * q, v); m.add('sn', SN, (t0 + o) * q, .6 * v); [m.add('gtr', twang(n + K0, .32 * q), (t0 + o) * q + .004 * i, .46) for i, n in enumerate((40, 47, 52))]
            for k in range(8): m.add('top', H, (t0 + k / 2) * q, .10, .25)
            for o, n, d in ((2.5, 59, .25), (2.75, 58, .25), (3, 57, .25), (3.25, 55, .25), (3.5, 54, .25), (3.75, 51, .25)): pick(n + K0, t0 + o, d, .72)
            for k in range(4): m.add('sn', tom((190, 150, 120, 96)[k]), (t0 + 3 + k / 4) * q, .55, -.2 + .15 * k)
        if F == 'D': [m.add('sn', tom((210, 165, 128, 96)[k]), (t0 + 3 + k / 4) * q, .6, -.2 + .15 * k) for k in range(4)]
        if b == 0: m.add('fx', flt(noise(1.6), 'highpass', 3800) * np.exp(-tt(1.6) / .42), 0, .20)
    ch = gm(s, bpm, bars * 4, sec); low = eq(ch, 'lowpass', 220); ch = eq(ch, 'highpass', 200); W = m.bus; G = W('gtr'); n = m.n; t = np.arange(n) / SR; tr = (1 + .16 * np.sin(TAU * (round(6.4 * sec) / sec) * t))[:, None]
    G = (G + echo(G, .105, .30, 2)) * tr; G = G + .55 * eq(G, 'lowpass', 700); return G * .60 + spring(G) * .20 + low * 2.4 + ch * 2.0 + W('kick') * .72 + W('sn') * .50 + W('top') * .85 + W('fx') * .8 + verb(W('sn') * .4, .7) * .5
BPM['surf'] = 120; FN['surf'] = surf

def horloge(bars, form, bpm, r, sec):
    """A watch that plays (2 January 2027): every sixteenth is one tick of an escapement and one note of a music box, under it slow drums, an electric piano and a round bass.
    75 bpm, because then a watch with five ticks a second keeps the beat by itself. Letters: N inside (box and strings only), A everything, D the end."""
    s = M.Song(bpm, 4); s.inst(0, 4, 104, 60, rev=40); s.inst(1, 10, 104, 84, rev=60); s.inst(2, 11, 96, 44, rev=60); s.inst(3, 48, 70, 64, rev=75); s.inst(4, 8, 92, 30, rev=70); m = Mix(sec); q = 60 / bpm; ks = []
    P = r.choice([[(38, [62, 65, 69, 72, 76]), (34, [62, 65, 70, 74, 77]), (41, [60, 65, 69, 72, 76]), (36, [60, 64, 67, 74, 76])], [(45, [60, 64, 69, 71, 76]), (41, [60, 65, 69, 72, 76]), (36, [60, 64, 67, 72, 79]), (43, [59, 62, 67, 71, 74])]])
    pat = r.choice([[0, 2, 4, 1, 3, 2, 4, 3], [0, 3, 2, 4, 1, 3, 4, 2]]); mot = r.choice([[(0, 4, 1.4), (1.5, 3, .5), (2, 4, .9), (3, 2, .9)], [(0, 3, .9), (1, 4, 1.4), (2.5, 3, .5), (3, 2, .9)]])
    K, S, H, RM = kick(118, 50, .035, .22, .3, 2.1), snare(176, .15, 4800), hat(.025, 8200), rim()
    for b in range(bars):
        F = form[b]; t0 = b * 4; R, N = P[b % 4]; full = F != 'N'
        for k in range(16): n = N[pat[k % 8]] + (12 if k % 8 in (2, 6) else 0); s.n(1, t0 + k / 4, .24, n + 12, (88 if k % 4 == 0 else 64) + r.randint(-5, 5)); (k % 8 == 0) and s.n(4, t0 + k / 4, .6, n + 12, 70)
        s.chord(3, t0, 3.95, [N[0], N[2], N[4]], 64 if not full else 46)
        if full:
            s.chord(0, t0, 1.6, N[:4], 84, .03); s.chord(0, t0 + 1.75, .4, N[1:4], 60, .02); s.chord(0, t0 + 2.5, 1.3, N[:4], 76, .03)
            for o, i, d in mot: s.n(2, t0 + o, d, N[i] + 12, 92)
            for o, v in ((0, 1.), (1.75, .6), (2.5, .9)) if b % 2 == 0 else ((0, 1.), (.75, .6), (2.5, .9), (3.25, .5)): m.add('kick', K, (t0 + o) * q, v); ks.append((t0 + o) * q)
            for o in (1, 3): m.add('sn', S, (t0 + o) * q + .010, .55); m.add('sn', clap(.10), (t0 + o) * q + .012, .22)
            for k in range(8): m.add('top', H, (t0 + k / 2 + .25) * q, .16, .25)
            for k in (3, 7, 10, 15): m.add('top', RM, (t0 + k / 4) * q, .20, -.3)
            lo = R + (12 if R < 36 else 0) - 12
            for o, i, d in ((0, 0, 1.5), (1.75, 0, .5), (2.5, 7, .7), (3.25, 12, .6)): m.add('bass', warm(lo + 12 + i if lo < 26 else lo + i, d * q), (t0 + o) * q, .85)
            if F == 'D': [m.add('sn', S, (t0 + 3 + o) * q, v) for o, v in ((.25, .16), (.5, .26), (.75, .40))]
        else: m.add('bass', warm(R + (12 if R < 30 else 0) - 12 + 12 * (R < 38), 3.6 * q), t0 * q, .45)
    ch = eq(gm(s, bpm, bars * 4, sec), 'highpass', 130); g = duck(sec, ks, .38, .22) if ks else 1.; W = m.bus; wet = verb(W('sn') * .5 + ch * .35, 1.2)
    return np.tanh((W('kick') * .70 + W('bass') * .36 * (duck(sec, ks, .5, .13) if ks else 1.) + eq(np.tanh(W('bass') * 2.4), 'bandpass', [150, 1000]) * .20 + ch * 3.8 * g + W('sn') * 1.25 + W('top') * 1.4 + wet * .5) * 1.1) / 1.05
BPM['horloge'] = 75; FN['horloge'] = horloge

def master(x, out):
    d = tempfile.mkdtemp(); x = x / np.abs(x).max() * .8; w = wave.open(d + '/r.wav', 'w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); y = np.concatenate([x, x, x]); w.writeframes((y * 32767).astype(np.int16).tobytes()); w.close(); sec = len(x) / SR
    pre = 'highpass=f=30,equalizer=f=60:t=q:w=1:g=1.2,equalizer=f=350:t=q:w=1.1:g=-1.8,equalizer=f=3400:t=q:w=1.2:g=1.4,treble=g=2:f=9500,acompressor=threshold=-18dB:ratio=2.2:attack=18:release=120:makeup=1.5'
    lufs = lambda f: (lambda j: (float(j['input_i']), float(j['input_tp'])))(json.loads((lambda e: e[e.rindex('{'):e.rindex('}') + 1])(subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr)))
    g = 0.
    for _ in range(4): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', d + '/r.wav', '-af', f'{pre},volume={g}dB,aresample=192000,alimiter=limit=0.80:attack=2:release=60:level=false,aresample=48000,atrim={sec}:{2 * sec},asetpts=PTS-STARTPTS', '-ar', '48000', out], check=True); i, tp = lufs(out); g += -14 - i
    return i, tp
def make(style, sec, out, seed=1, form=None):
    global rng
    rng = np.random.default_rng(seed); random.seed(seed); r = random.Random(seed); bars = len(form) if form else max(2, round(sec * BPM[style] / 240)); form = form or 'A' * (bars - 1) + 'D'; bpm = bars * 240 / sec; x = FN[style](bars, form, bpm, r, sec); i, tp = master(x, out); print(f'{style}: {bars} bars at {bpm:.1f} bpm, form {form}, {i:.1f} LUFS, peak {tp:.1f} dB, {out}')
if __name__ == '__main__':
    a = sys.argv[1:]; k = lambda n, d: a[a.index(n) + 1] if n in a else d; make(a[0], float(a[1]), a[2], int(k('--seed', 1)), k('--form', None))
