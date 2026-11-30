"""Ton: Stimme + Live-Effekte – ohne Musik."""
import subprocess, numpy as np, os, sys, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import live as h
SR = 48000
ROOT = h.ROOT
tw = h.tw


def load(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def db(x):
    return 10 ** (x / 20)


N = int(h.END * SR) + SR
out = np.zeros((N, 2), np.float32)
fs = {k: load(f'{ROOT}/audio/fs/{k}.mp3') for k in ['pop', 'swoosh', 'click', 'whoosh', 'waves', 'gull', 'tada', 'ding', 'boom', 'bubbles']}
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


sc = {n: t for n, t, _ in h.SC}
# Losrad: Ticken bis zum Stopp
t_b = tw('bürgermeister') - 0.5
t_s1, t_s2 = tw('jeden') - 0.3, tw('jeden') + 0.25
t = t_b
while t < t_s2:
    gap = 0.07 + 0.18 * max(0, (t - (t_s1 - 1.0))) / 1.5
    put('click', t, -16)
    t += gap
put('ding', t_s1, -6)
put('ding', t_s2, -6)
put('tada', tw('jeder') - 0.1, -10)
put('pop', 0.05, -8)
for n, t, _ in h.SC[1:]:
    put('swoosh', t - 0.1, -12)
for x in ('perlentaucher', 'kokosturm', 'muschelmemorie', 'krebssprint'):
    put('pop', tw(x) - 0.15, -8)
put('bubbles', tw('perlentaucher') - 0.1, -14, maxlen=0.9)
put('waves', sc['sand'], -18, maxlen=5.0)
put('whoosh', tw('flut') - 0.1, -8)
put('gull', sc['fish'] + 0.2, -16)
for i in range(5):
    put('boom', tw('feuerwerk') - 0.15 + 0.45 + [0, 0.25, 0.5, 0.8, 1.0][i], -16)
for i in range(6):
    put('pop', tw('schreibt') - 0.4 + i * 0.28, -12)
put('tada', tw('sagt') + 0.9, -12)
for t in [tw('bei') + 0.2, tw('folge') - 0.05, tw('hütte') - 0.2, tw('wohnst') - 0.4]:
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
