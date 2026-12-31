# python3 sound.py <filmdir> <out.wav>   Synthesises a soundtrack from the sound events the game fired.
# The game ships with blank sound ids, so nothing here is sampled: it is all filtered noise and ringing modes.
import json, sys
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR, FPS = 48000, 30
log = json.load(open(sys.argv[1] + '/log.json'))
N = int(log['frames'] / FPS * SR)
rng = np.random.default_rng(4)
mix = np.zeros((N + SR * 4, 2))
meta = np.array(log['meta'], float)  # fire power, surf energy, player speed, distance inland
t = np.arange(N) / SR
per = lambda a: np.interp(t * FPS, np.arange(len(a)), a)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x, axis=0)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x, axis=0)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x, axis=0)
def noise(n): return rng.standard_normal(n)
def env(n, a, d): x = np.arange(n) / SR; return np.minimum(1, x / max(a, 1e-4)) * np.exp(-x / d)
def modes(n, fs, ds, gs):
    x = np.arange(n) / SR
    return sum(g * np.sin(2 * np.pi * f * x + rng.uniform(0, 6)) * np.exp(-x / d) for f, d, g in zip(fs, ds, gs))
def add(sig, at, gain, pan):
    i = int(at * SR)
    if i < 0 or i >= N: return
    l, r = np.cos((pan * .6 + 1) * np.pi / 4), np.sin((pan * .6 + 1) * np.pi / 4)
    n = min(len(sig), len(mix) - i)
    mix[i:i + n, 0] += sig[:n] * gain * l; mix[i:i + n, 1] += sig[:n] * gain * r
def rock(p):
    n = int(.22 * SR); f = 2300 * p * rng.uniform(.9, 1.1)
    s = modes(n, [f, f * 1.47, f * 2.09, f * 2.83, f * .52], [.018, .013, .009, .006, .02], [1, .8, .6, .5, .5])
    return s * .5 + hp(noise(n), 2500) * env(n, .0003, .005) * .9 + lp(noise(n), 500) * env(n, .001, .02) * .8
def crack():
    n = int(.8 * SR); s = np.zeros(n)
    for k in range(16):
        j = int(abs(rng.normal(0, .07)) * SR); q = rock(rng.uniform(.7, 1.7)) * rng.uniform(.2, .8) * (1.5 if k == 0 else 1)
        if k == 0: j = 0
        m = min(len(q), n - j); s[j:j + m] += q[:m]
    return s * .7 + bp(noise(n), 700, 5000) * env(n, .001, .07) * .6
def wood(p):
    n = int(.4 * SR); f = 210 * p * rng.uniform(.93, 1.07)
    s = modes(n, [f, f * 2.3, f * 3.9, f * 5.6], [.05, .03, .018, .01], [1.1, .8, .5, .35])
    return s * .7 + bp(noise(n), 900, 4500) * env(n, .0005, .014) * 1.1 + lp(noise(n), 160) * env(n, .002, .05) * 1.6
def sand(d, bright):
    n = int((d * 5 + .1) * SR); g = np.abs(lp(noise(n), 60)); g /= g.max() + 1e-9
    return bp(noise(n), 500, 3200 + 3500 * bright) * env(n, .02, d) * (.35 + g) * .6
def splash():
    n = int(.7 * SR); return bp(noise(n), 350, 5000) * env(n, .008, .12) * .7
def fall(length):
    n = int(length * SR); x = np.arange(n) / SR; k = x / length
    ph = np.cumsum(38 + 55 * k ** 2 + 9 * lp(noise(n), 4) * 40) / SR
    creak = bp(((ph % 1) < .06) * 1.0, 250, 2600) * (np.abs(lp(noise(n), 9)) * 60) * np.exp(-((k - .3) / .28) ** 2)
    snaps = np.zeros(n)
    for _ in range(26):
        j = int(rng.beta(1.2, 3) * .75 * n); q = wood(rng.uniform(1.2, 2.6)) * rng.uniform(.1, .6); m = min(len(q), n - j); snaps[j:j + m] += q[:m]
    rush = bp(noise(n), 300, 3800) * k ** 3 * 1.1
    return creak * .8 + snaps * .8 + rush * .55
def thud():
    n = int(1.6 * SR); x = np.arange(n) / SR
    return np.sin(2 * np.pi * (46 * x + 2.2 * (1 - np.exp(-x * 14)))) * np.exp(-x / .22) * 2.4 + lp(noise(n), 260) * env(n, .003, .14) * 3 + bp(noise(n), 700, 6000) * env(n, .01, .35) * .9
# beds
def swell(phase): c = .5 + .5 * np.sin(2 * np.pi * t / 6.5 + phase + .5 * np.sin(t * .31)); return .25 + c ** 2.2
near = np.clip(1.15 - per(meta[:, 3]) / 60, .22, 1)
for ch in range(2):
    p = ch * .7
    a = bp(noise(N), 140, 900) * swell(p) + .5 * bp(noise(N), 900, 5200) * swell(p + .9) ** 1.5
    mix[:N, ch] += a * near * .16
    gust = .4 + np.clip(lp(noise(N), .35) * 260, -.3, .8)
    mix[:N, ch] += bp(noise(N), 90, 420) * gust * .05 + bp(noise(N), 2400, 7000) * gust ** 2 * np.clip(per(meta[:, 3]) / 90, .1, 1) * .035
last = {}
for name, f, v, p, pan, dist in log['events']:
    at = (f + rng.uniform(0, .6)) / FPS
    if at - last.get(name, -9) < (.05 if name != 'StepSand' else .12): continue
    last[name] = at
    g = v / (1 + (dist / 14) ** 1.3)
    if name == 'RockHit': add(rock(p), at, min(1, .35 + g) * .55, pan)
    elif name == 'RockBreak': add(crack(), at, .75, pan)
    elif name == 'Chop': add(wood(p), at, min(1.1, .35 + g) * .6, pan)
    elif name == 'TreeFall': add(fall(next((e[1] - f for e in log['events'] if e[0] == 'TreeLand'), 78) / FPS + .1), at, .8, 0)
    elif name == 'TreeLand': add(thud(), at, .85, pan)
    elif name == 'StepSand': add(sand(.05, .3), at, .55, pan * .3)
    elif name == 'Dig': add(sand(.11, .6 * p - .3), at, .35 + .6 * g, pan)
    elif name == 'Splash': add(splash(), at, min(.4, g * .4), pan)
    elif name == 'Set': add(wood(1.5), at, .22, pan); add(sand(.05, .4), at, .3, pan)
# fire: a low breathing roar plus crackle whose rate follows how much is burning
pw = per(meta[:, 0])
if pw.max() > 0:
    for ch in range(2):
        roar = lp(noise(N), 170) * 2.2 + bp(noise(N), 250, 1200) * .5
        mix[:N, ch] += roar * (.6 + .4 * np.clip(lp(noise(N), 5) * 45, -1, 1)) * np.clip(pw / 7, 0, 1) ** .7 * .17
    i = 0
    while i < N:
        r = 2 + 26 * min(1, pw[i] / 6) if pw[i] > .05 else 0
        if r == 0: i += SR // 10; continue
        i += int(rng.exponential(1 / r) * SR) + 1
        if i >= N: break
        n = int(.05 * SR); big = rng.random() < .06
        q = bp(noise(n), rng.uniform(700, 2500), rng.uniform(3500, 11000)) * env(n, .0002, rng.uniform(.001, .006) * (3 if big else 1))
        add(q, i / SR, rng.exponential(.28) * min(1, .35 + pw[i] / 6) * (2.2 if big else 1), rng.uniform(-.7, .7))
# a touch of open air
ir = np.stack([noise(int(.35 * SR)) * np.exp(-np.arange(int(.35 * SR)) / SR / .07) for _ in range(2)], 1); ir /= np.sqrt((ir ** 2).sum(0))
wetp = np.stack([fftconvolve(mix[:, c], ir[:, c])[:len(mix)] for c in range(2)], 1)
out = (mix + .10 * wetp)[:N]
out[:int(.15 * SR)] *= np.linspace(0, 1, int(.15 * SR))[:, None]
k = int(1.1 * SR); out[-k:] *= np.linspace(1, 0, k)[:, None] ** 1.5
out = np.tanh(out / np.percentile(np.abs(out), 99.9) * .85) * .89
wavfile.write(sys.argv[2], SR, (out * 32767).astype(np.int16))
print('sound', N / SR, 's', len(log['events']), 'events', sorted(set(e[0] for e in log['events'])))
