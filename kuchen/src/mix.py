"""Ton: Stimme (mit Denkpause) + Effekte – ohne Musik."""
import subprocess, numpy as np, os, sys, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kuchen as h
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
fs = {k: load(f'{ROOT}/audio/fs/{k}.mp3') for k in ['pop', 'swoosh', 'click', 'whoosh', 'gull', 'ding', 'boom', 'tada']}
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
put('boom', 0.05, -10)
for i in range(8):
    put('pop', 0.2 + i * 0.08, -16)
td = nw('dreimal') - 0.2
for i in range(3):
    put('click', td + i * 0.15, -6)
put('gull', sc['map'] + 0.3, -18)
for w in ('brezeln', 'croissants', 'donuts'):
    put('pop', nw(w) - 0.1, -9)
put('ding', sc['shop'] + 0.1, -12)
for i in range(8):
    put('pop', sc['guests'] + i * 0.18, -15)
for t in [nw('alle') - 0.1, nw('stumpf') - 0.3, nw('drei', 0, after=nw('schafft')) - 0.2, sc['bert'] + 0.05, sc['question'] + 0.05, nw('schreib') - 0.1,
          TW('hier'), TW('vier') - 0.2, TW('waagerecht') - 0.3, TW('tortenboden') - 0.3, TW('vier', 1) - 0.2, TW('wer', 0, after=nw('stücke', 3)) - 0.05,
          TW('wohnst') - 0.6, TW('folge') - 0.05, TW('hütte') - 0.2]:
    put('pop', t, -10)
for w in ('quer', 'längs', 'schräg'):
    put('whoosh', nw(w) - 0.3, -10)
put('boom', nw('ungleiche') - 0.1, -12)
for t in (TW('erste') + 0.2, TW('zweite') + 0.2):
    put('whoosh', t, -10)
put('whoosh', TW('mitten') - 0.2, -8)
put('tada', TW('vier', 1) + 0.6, -12)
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
