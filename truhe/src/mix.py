"""Ton: Stimme (mit Denkpause) + Effekte – ohne Musik."""
import subprocess, numpy as np, os, sys, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import truhe as h
SR = 48000
ROOT = h.ROOT
nw, TW = h.nw, h.TW


def load(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def db(x):
    return 10 ** (x / 20)


N = int(h.END * SR) + SR
out = np.zeros((N, 2), np.float32)
fs = {k: load(f'{ROOT}/audio/fs/{k}.mp3') for k in ['pop', 'swoosh', 'click', 'whoosh', 'waves', 'gull', 'ding', 'boom', 'bubbles', 'doors', 'steps']}
for k in fs:
    fs[k] *= 0.8 / max(1e-6, float(np.abs(fs[k]).max()))


def put(name, t, g=0.0, maxlen=None, rev=False):
    s = fs[name].copy()
    if rev:
        s = s[::-1].copy()
    if maxlen:
        s = s[:int(maxlen * SR)]
    f = min(int(0.01 * SR), len(s) // 4)
    s[:f] *= np.linspace(0, 1, f)[:, None]
    s[-f * 8:] *= np.linspace(1, 0, f * 8)[:, None]
    i = int(t * SR)
    n = min(len(s), N - i)
    if n > 0 and i >= 0:
        out[i:i + n] += s[:n] * db(g)


sc = {n: t for n, t, _ in h.SC}
for n, t, _ in h.SC[1:]:
    put('swoosh', t - 0.1, -13)
for nm in ('fischstäbchen', 'pizza', 'erbsen'):
    tt = nw(nm) - 0.15
    put('whoosh', tt, -10)
    put('boom', tt + 0.75, -12)
    put('pop', tt, -10)
put('boom', 0.05, -12)
put('pop', nw('alles') - 0.1, -10)
put('pop', nw('monatelang') - 0.2, -10)
put('pop', nw('shelly') - 0.2, -8)
put('boom', nw('doch') - 0.1, -10)
put('waves', sc['cruise'], -18, maxlen=2.5)
put('waves', sc['shelly'], -22, maxlen=2.0)
put('gull', sc['shelly'] + 0.3, -18)
put('steps', sc['return'], -16, maxlen=1.0)
put('doors', TW('öffnet') - 0.1, -14, maxlen=1.0)
t_take = nw('trägt') - 0.1
for i in range(3):
    put('whoosh', t_take + i * 0.5, -12)
    put('boom', t_take + i * 0.5 + 0.85, -20)
for t in [0.1, sc['cruise'] + 0.05, nw('gefrieren') - 0.4, nw('legt') - 0.1, nw('stellt') - 0.1, sc['shelly'] + 0.05, nw('schaut') - 0.1, t_take,
          sc['question'] + 0.05, nw('warum') - 0.1, nw('schreibt') - 0.1, TW('hier'), TW('nicht') - 0.2, TW('eis', 0, after=nw('ausgefallen')) - 0.2,
          TW('muschel', 0, after=nw('geschmolzen')) - 0.2, TW('später') - 0.1, TW('aufgetaut') - 0.4, TW('weil') - 0.1, TW('wärst') - 0.05,
          TW('wohnst') - 0.6, TW('folge') - 0.05, TW('hütte') - 0.2]:
    put('pop', t, -10)
put('ding', TW('unten') - 0.2, -8)
put('swoosh', TW('während'), -8, rev=True)
put('click', TW('strom') - 0.3, -4)
put('boom', TW('strom') - 0.3, -14)
put('bubbles', TW('muschel', 0, after=nw('geschmolzen')) - 0.2, -14, maxlen=1.4)
put('ding', TW('später') - 0.1, -10)
put('bubbles', TW('im', 0, after=nw('bleibt')), -14, maxlen=1.0)
for i in range(6):
    put('click', h.GAP_AT + 0.3 + i * 0.3, -16)
vo = load(f'{ROOT}/audio/vo.wav')
last = h.NEW[-1][2] + 0.15
m = int(last * SR)
vo[m:] = 0
f = int(0.05 * SR)
vo[m - f:m] *= np.linspace(1, 0, f)[:, None]
voice = np.zeros_like(out)
ga = int(h.GAP_AT * SR)
voice[:ga] = vo[:ga]
gi = int(h.gn(h.GAP_AT) * SR)
rest = vo[ga:]
voice[gi:gi + len(rest)] = rest[:N - gi]
mix = (voice * db(5) + out)[:int(h.END * SR)]
tmp = f'{ROOT}/audio/mix_raw.wav'
with wave.open(tmp, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', tmp, '-af',
                'acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=4,alimiter=limit=0.9:level=false,loudnorm=I=-9:TP=-0.8:LRA=6,afade=t=out:st=%.2f:d=0.6' % (h.END - 0.6),
                '-ar', str(SR), f'{ROOT}/audio/final_mix.wav'], check=True)
os.remove(tmp)
print('ok', h.END)
