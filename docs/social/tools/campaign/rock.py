"""An original, synthesized rock track (no samples, nothing to license): palm-muted and open power chords through a tanh
"amp", bass, drums with a crash on the downbeats. E minor, 140 BPM, one chord per bar (Em, C, G, D).

  import rock; buf = rock.track(bars, plan)   # stereo float array at rock.SR
plan(bar) -> dict(guitar='mute'|'open'|None, drums=0..3, bass=bool, crash=bool) decides what plays in each bar.
"""
import numpy as np

SR = 44100
BPM = 140
BEAT = 60 / BPM
BAR = 4 * BEAT
rng = np.random.default_rng(11)
E2, C2, G2, D2 = 82.41, 65.41, 98.0, 73.42
CHORDS = [E2, C2, G2, D2]            # roots, one per bar (power chords on these)


def t_axis(d): return np.arange(int(d * SR)) / SR


def lp(x, fc):                         # one-pole low-pass
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x); s = 0.0
    for i in range(len(x)):
        s = (1 - a) * x[i] + a * s; y[i] = s
    return y


def lp_fast(x, fc, n=2):
    # vectorised approximation: repeated moving average (keeps this fast for multi-second buffers)
    k = max(1, int(SR / (2 * np.pi * fc)))
    for _ in range(n):
        x = np.convolve(x, np.ones(k) / k, mode='same')
    return x


def hp(x, fc): return x - lp_fast(x, fc, 1)


def saw(f, d, detune=0.0):
    t = t_axis(d); out = np.zeros_like(t)
    f2 = f * (1 + detune)
    for h in range(1, int(min(16, 9000 / f2)) + 1):
        out += np.sin(2 * np.pi * f2 * h * t + h) / h
    return out


def guitar_chord(root, d, muted, amp=.5, detune=0.0):
    t = t_axis(d)
    x = saw(root * 2, d, detune) + saw(root * 3, d, detune) * .8 + saw(root * 4, d, detune) * .7   # root, fifth, octave (one octave up)
    env = np.minimum(1, t / .004) * (np.exp(-t / .09) * .85 + .15 if muted else np.exp(-t / 1.2) * np.minimum(1, (d - t) / .05))
    x = np.tanh(9 * x * env / 2.5)                              # the "amp"
    x = lp_fast(x, 3800, 2)
    x = hp(x, 90)
    return amp * x * (np.minimum(1, t / .003) * (1 if not muted else np.exp(-t / .16)))


def bass_note(root, d, amp=.55):
    t = t_axis(d)
    x = np.sin(2 * np.pi * root * t) + .45 * np.sin(2 * np.pi * root * 2 * t) + .25 * saw(root, d)
    return amp * np.tanh(2.2 * x) * np.minimum(1, t / .004) * np.exp(-t / .35)


def kick(amp=.9):
    t = t_axis(.35)
    f = 48 + 90 * np.exp(-t / .035)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .13)
    return amp * (x + .25 * rng.standard_normal(len(t)) * np.exp(-t / .004))


def snare(amp=.7):
    t = t_axis(.3)
    n = hp(rng.standard_normal(len(t)), 1500) * np.exp(-t / .1)
    return amp * (n * .9 + np.sin(2 * np.pi * 190 * t) * np.exp(-t / .06) * .6)


def hat(open_=False, amp=.22):
    d = .28 if open_ else .06
    t = t_axis(d)
    return amp * hp(rng.standard_normal(len(t)), 7000) * np.exp(-t / (.12 if open_ else .022))


def crash(amp=.38):
    t = t_axis(2.4)
    return amp * hp(rng.standard_normal(len(t)), 3500) * np.exp(-t / .75)


def put(buf, x, at, pan=0.0):
    i = int(at * SR)
    if i >= len(buf) or i < 0: return
    n = min(len(x), len(buf) - i)
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    buf[i:i + n, 0] += x[:n] * l * 1.414; buf[i:i + n, 1] += x[:n] * r * 1.414


def track(bars, plan, tail=2.0):
    dur = bars * BAR + tail
    buf = np.zeros((int(dur * SR), 2))
    K, S, H, HO, C = kick(), snare(), hat(), hat(True), crash()
    cache = {}
    def gtr(root, d, muted, det):
        k = (root, round(d, 3), muted, det)
        if k not in cache: cache[k] = guitar_chord(root, d, muted, .45, det)
        return cache[k]
    for b in range(bars):
        p = plan(b) or {}
        t0 = b * BAR; root = CHORDS[b % 4]
        if p.get('crash'): put(buf, C, t0, 0.0)
        g = p.get('guitar')
        if g == 'mute':
            for k in range(8):                                  # driving palm-muted 8ths, doubled L/R
                put(buf, gtr(root, BEAT / 2, True, -.004), t0 + k * BEAT / 2, -.7); put(buf, gtr(root, BEAT / 2, True, .004), t0 + k * BEAT / 2, .7)
        elif g == 'open':
            put(buf, gtr(root, BAR * .98, False, -.004), t0, -.7); put(buf, gtr(root, BAR * .98, False, .004), t0, .7)
        if p.get('bass'):
            for k in range(8): put(buf, bass_note(root, BEAT / 2), t0 + k * BEAT / 2, 0.0)
        dr = p.get('drums', 0)
        if dr >= 1:
            for k in (0, 2): put(buf, K, t0 + k * BEAT)
            if dr >= 2:
                put(buf, K, t0 + 2.5 * BEAT)
                for k in (1, 3): put(buf, S, t0 + k * BEAT, .1)
                for k in range(8): put(buf, H if k % 2 == 0 else HO if (dr >= 3 and k == 7) else H, t0 + k * BEAT / 2, -.3)
        if p.get('roll'):                                         # snare roll into the next bar
            for k in range(16):
                put(buf, S * (.35 + .65 * k / 15), t0 + k * BEAT / 4, .0)
    buf = np.tanh(buf * 1.1)
    return buf
