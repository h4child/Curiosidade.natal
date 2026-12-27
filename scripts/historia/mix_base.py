#!/usr/bin/env python3
import json, numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import butter, lfilter
SR = 48000; rng = np.random.default_rng(5)
tl = json.load(open('timeline.json')); L = {int(l['id'][1:]): l['t0'] for l in tl['lines']}
vo, _ = sf.read('audio/vo.wav'); dur = tl['words'][-1]['t1'] + .45; N = int(dur * SR) + SR
out = np.zeros(N); mus = np.zeros(N)
def put(buf, x, t, g=1.0):
    i = int(t * SR)
    if i < 0 or i >= N: return
    x = x[:N - i]; buf[i:i + len(x)] += x * g
def env(n, a=.003, r=.3): t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / r)
def bp(x, lo, hi, o=2): b, a = butter(o, [lo / (SR / 2), hi / (SR / 2)], 'band'); return lfilter(b, a, x)
def lp(x, f, o=2): b, a = butter(o, f / (SR / 2), 'low'); return lfilter(b, a, x)
def echo(x, d=.2, g=.35, n=3):
    y = np.zeros(len(x) + int(d * SR * n) + 1); y[:len(x)] += x
    for k in range(1, n + 1): y[int(d * SR * k):int(d * SR * k) + len(x)] += lp(x, 2500 - 500 * k) * g ** k
    return y
def bell(f=1180, d=2.2):
    t = np.arange(int(d * SR) / 1).astype(int) / SR; return (np.sin(2 * np.pi * f * t) + .6 * np.sin(2 * np.pi * f * 2.76 * t) + .35 * np.sin(2 * np.pi * f * 5.4 * t)) * env(len(t), .001, .7) * .6
def thud(f=60, d=.6): t = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * (f + f * 1.4 * np.exp(-t * 18)) * t) * env(len(t), .001, d / 4) * 1.2
def whoosh(d=.5): n = int(d * SR); x = rng.standard_normal(n); t = np.linspace(0, 1, n); return bp(x, 400, 5000) * np.sin(np.pi * t) ** 2 * .5
def noise_bed(d, lo, hi, mod=0.0): n = int(d * SR); w = rng.standard_normal(n); t = np.arange(n) / SR; y = bp(w, lo, hi) * (1 + mod * np.sin(2 * np.pi * .3 * t)); return y * np.minimum(1, t / 1.0) * np.minimum(1, (d - t) / 1.0)
def scrape(d):
    n = int(d * SR); w = rng.standard_normal(n); t = np.arange(n) / SR
    y = bp(w, 300, 3000) * (.6 + .4 * np.sin(2 * np.pi * 7 * t)) + .5 * np.sin(2 * np.pi * (900 + 400 * np.sin(2 * np.pi * 1.3 * t)) * t) * .3 + lp(w, 120, 3) * 1.5
    return y * np.minimum(1, t / .08) * np.minimum(1, (d - t) / .6) * .9
def creak(d, f0):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * (1 + .25 * np.sin(2 * np.pi * 3.1 * t) + .5 * t / d); ph = np.cumsum(f) / SR
    y = (np.sign(np.sin(2 * np.pi * ph)) * .3 + np.sin(2 * np.pi * ph * 2) * .3) * (1 + rng.standard_normal(n) * .3)
    return lp(y, 1400) * np.minimum(1, t / .2) * np.minimum(1, (d - t) / .4) * .5
def crack(): n = int(2.0 * SR); w = rng.standard_normal(n); t = np.arange(n) / SR; return echo((bp(w, 800, 6000) * env(n, .0005, .05) + lp(w, 300) * env(n, .001, .6) * 1.3 + np.sin(2 * np.pi * (60 * np.exp(-t * 3) + 25) * t) * env(n, .002, 1.0) * 1.8) * .9, .25, .4, 3)
def beep(f=1000, d=.18, g=.5): t = np.arange(int(d * SR)) / SR; return np.sign(np.sin(2 * np.pi * f * t)) * .35 * np.minimum(1, t / .004) * np.minimum(1, (d - t) / .01) * g
def squelch(d=.35):
    n = int(d * SR); w = rng.standard_normal(n); t = np.arange(n) / SR; return bp(w, 1200, 3800) * .35 * np.minimum(1, t / .01) * np.minimum(1, (d - t) / .05) + np.sin(2 * np.pi * 1600 * t) * .05
def rumble(d, g=1.0): n = int(d * SR); w = rng.standard_normal(n); t = np.arange(n) / SR; return lp(w, 220, 3) * (.7 + .3 * np.sin(2 * np.pi * 7 * t)) * g
def dust(d): n = int(d * SR); w = rng.standard_normal(n); t = np.arange(n) / SR; return bp(w, 100, 1400) * np.exp(-t / (d / 3)) * .9
def pad(f, d, g=1.0, det=.01):
    t = np.arange(int(d * SR)) / SR; x = sum(np.sin(2 * np.pi * f * (1 + k * det) * t + k) for k in (-2, -1, 0, 1, 2)) + .3 * sum(np.sin(2 * np.pi * f * 2 * (1 + k * det) * t) for k in (-1, 1))
    return lp(x, 2600) * np.minimum(1, t / (d * .5)) * np.minimum(1, (d - t) / .8) * g * .18
def drone(d, f=41.2): t = np.arange(int(d * SR)) / SR; return lp(sum(np.sin(2 * np.pi * f * k * t) / k for k in (1, 2, 3)), 700) * (.8 + .2 * np.sin(2 * np.pi * .25 * t))
def riser(d, f0=200, f1=2400):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * (f1 / f0) ** (t / d); ph = np.cumsum(f) / SR
    return (np.sin(2 * np.pi * ph) * .5 + lp(rng.standard_normal(n), 3000) * .4 * (t / d)) * (t / d) ** 2.2 * np.minimum(1, (d - t) / .05)
def stinger(): t = np.arange(int(1.6 * SR)) / SR; return (thud(38, 1.6) * 1.2 + lp(rng.standard_normal(len(t)), 900) * np.exp(-t / .5) * .7)
def siren(d):
    n = int(d * SR); t = np.arange(n) / SR; f = 700 + 350 * np.sin(2 * np.pi * 1.1 * t); ph = np.cumsum(f) / SR
    return np.sign(np.sin(2 * np.pi * ph)) * .28 * np.minimum(1, t / .05) * np.minimum(1, (d - t) / .3)
def sweep(): n = int(1.6 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * (900 - 500 * t / 1.6) * t) * .12 * np.sin(np.pi * t / 1.6)
t2, t3, t4, t5, t6, t7, t8, t9 = [L[k] for k in range(2, 10)]
def tick(d, rate):
    n = int(d * SR); y = np.zeros(n); t = 0.0
    while t < d - .05:
        i = int(t * SR); k = int(.012 * SR); y[i:i + k] += rng.standard_normal(k) * np.exp(-np.arange(k) / (SR * .002)) * .8; t += 1 / rate * (.7 + .6 * rng.random())
    return bp(y, 800, 6000)
def murmur(d): n = int(d * SR); w = rng.standard_normal(n); t = np.arange(n) / SR; return bp(w, 200, 1800) * (.6 + .4 * np.sin(2 * np.pi * 1.7 * t)) * np.minimum(1, t / 1.0) * np.minimum(1, (d - t) / 1.0)
def phone(): t = np.arange(int(1.2 * SR)) / SR; return np.sign(np.sin(2 * np.pi * 20 * t)) * np.sin(2 * np.pi * 1400 * t) * .3 * (np.sin(2 * np.pi * 2.5 * t) > 0)
def whistle(d=.8): t = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * (2800 + 250 * np.sin(2 * np.pi * 14 * t)) * t) * .35 * np.minimum(1, t / .02) * np.minimum(1, (d - t) / .1)
def shout(): n = int(.5 * SR); t = np.arange(n) / SR; f = 260 + 140 * np.sin(np.pi * t / .5); ph = np.cumsum(f) / SR; return bp(np.sign(np.sin(2 * np.pi * ph)) * .5 + rng.standard_normal(n) * .2, 300, 2500) * np.sin(np.pi * t / .5) * .6
