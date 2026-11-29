"""Ton: Stimme + Countdown-Ticks + Effekte – ohne Musik."""
import subprocess, numpy as np, os, sys, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mt as h
SR = 48000
ROOT = h.ROOT
nw = h.nw


def load(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def db(x):
    return 10 ** (x / 20)


N = int(h.END * SR) + SR
out = np.zeros((N, 2), np.float32)
fs = {k: load(f'{ROOT}/audio/fs/{k}.mp3') for k in ['pop', 'swoosh', 'click', 'whoosh', 'waves', 'gull', 'tada', 'ding', 'boom']}
for k in fs:
    fs[k] *= 0.8 / max(1e-6, float(np.abs(fs[k]).max()))


def put(name, t, g=0.0, maxlen=None):
    s = fs[name].copy()
    if maxlen:
        s = s[:int(maxlen * SR)]
    f = min(int(0.01 * SR), len(s) // 4)
    s[:f] *= np.linspace(0, 1, f)[:, None]
    s[-f * 8:] *= np.linspace(1, 0, f * 8)[:, None]
    i = int(t * SR)
    n = min(len(s), N - i)
    if n > 0 and i >= 0:
        out[i:i + n] += s[:n] * db(g)


def bed(name, a, b, g, fade=0.8):
    s = fs[name]
    L = int((b - a) * SR)
    lp = np.concatenate([s] * (L // len(s) + 2))[:L].copy()
    f = int(fade * SR)
    r = np.linspace(0, 1, f)[:, None]
    lp[:f] *= r
    lp[-f:] *= r[::-1]
    out[int(a * SR):int(a * SR) + L] += lp * db(g)


bed('waves', h.T_WELC, h.END, -26)
put('gull', h.T_WELC + 1.5, -18)
put('gull', h.SC[-1][1] + 1.0, -18)
for t in h.CD:
    put('click', t - 0.05, -6)
put('boom', h.T_WELC - 0.05, -10)
put('tada', h.T_WELC + 0.1, -10)
for n, t, _ in h.SC[1:]:
    put('swoosh', t - 0.1, -12)
for n, t, _ in h.SC[4:8]:
    put('ding', t + 0.45, -12)
sc = {n: t for n, t, _ in h.SC}
for n in ('golden', 'sunken'):
    put('ding', sc[n] + 0.3, -14)
tf = sc['follow']
for i in range(12):
    t = tf + 1.2 + i * 0.4
    if t < sc['outro']:
        put('click', t, -14)
put('pop', tf + 0.5, -10)
put('pop', tf + 1.2, -10)
for t in [h.T_WELC, nw('jeder') - 0.1, nw('kommentaren') - 0.2, nw('800') - 0.2, nw('zwei', 1) - 0.2, nw('und', 0, after=nw('inseln')) - 0.1,
          nw('jeder', 1) - 0.2, nw('wohnst') - 0.6, nw('folge') - 0.05, nw('hütte', 1) - 0.2]:
    put('pop', t, -10)
vo = load(f'{ROOT}/audio/vo.wav')
last = h.NEW[-1][2] + 0.15
m = int(last * SR)
vo[m:] = 0
f = int(0.05 * SR)
vo[m - f:m] *= np.linspace(1, 0, f)[:, None]
voice = np.zeros_like(out)
voice[:min(len(vo), N)] = vo[:N]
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
