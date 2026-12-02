"""Ton: Stimme (mit Denkpause) + Effekte – ohne Musik."""
import subprocess, numpy as np, os, sys, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lebkuchen as h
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
fs = {k: load(f'{ROOT}/audio/fs/{k}.mp3') for k in ['pop', 'swoosh', 'click', 'whoosh', 'ding', 'boom', 'tada', 'doors', 'steps']}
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
for n, t, _ in h.SC[1:]:
    put('swoosh', t - 0.1, -13)
put('boom', 0.05, -10)
for t in (0.1, 0.25, nw('töchter') - 0.2, nw('töchter') - 0.05):
    put('pop', t, -12)
t_l = nw('lebkuchen') - 0.25
put('boom', t_l, -8)
for i in range(3):
    put('pop', t_l + i * 0.12, -12)
put('ding', nw('trotzdem') - 0.1, -8)
put('ding', nw('genau') - 0.1, -9)
put('doors', sc['guests'] + 0.05, -10, maxlen=1.5)
put('ding', sc['guests'] + 0.1, -14)
for t in [sc['intro'] + 0.05, nw('bäckerei') - 0.2, nw('backt') - 0.1, sc['guests'] + 0.05, nw('jede', 0, after=nw('herein')) - 0.1,
          sc['rules'] + 0.15, nw('halbiert') - 0.3, nw('neues') - 0.5, sc['home'] + 0.05, nw('glücklich') - 0.1,
          sc['bert'] + 0.05, nw('plus') - 0.1, nw('vier') - 0.15, sc['question'] + 0.05, nw('schreib') - 0.1,
          TW('hier'), TW('personen') - 0.2, TW('oma') - 0.1, TW('laura') - 0.1, TW('mia') - 0.1,
          sc['tree'] + 0.05, TW('gleichzeitig') - 0.2, TW('mütter', 0, after=nw('gleichzeitig')) - 0.2,
          TW('töchter', 0, after=nw('gleichzeitig')) - 0.2, TW('geht', 0, after=nw('mia', 1)) - 0.1,
          TW('wärst') - 0.05, TW('wohnst') - 0.6, TW('folge') - 0.05, TW('hütte') - 0.2]:
    put('pop', t, -10)
put('whoosh', sc['rules'] + 0.0, -12)
put('boom', sc['rules'] + 0.6, -12)
put('steps', sc['home'] + 0.1, -16, maxlen=3.0)
put('boom', nw('fehlt') - 0.2, -10)
put('tada', sc['solved'] + 0.1, -8)
for i in range(3):
    put('whoosh', sc['solved'] + 0.1 + i * 0.15, -14)
for i in range(6):
    put('click', h.GAP_AT + 0.3 + i * 0.3, -16)
put('click', TW('namen') + 0.4, -6)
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
# Musik: "Winterherz" aus Muscheltal, unter der Stimme leicht abgesenkt
mus = load(f'{ROOT}/audio/winterherz.mp3')[:N]
mus = np.pad(mus, ((0, max(0, N - len(mus))), (0, 0)))
mus *= db(-16) / max(1e-6, float(np.sqrt((mus ** 2).mean())))
env = np.abs(voice).max(axis=1)
w = int(0.25 * SR)
env = np.convolve(env, np.ones(w) / w, mode='same')
on = (env > 0.01).astype(np.float32)
sm = int(0.3 * SR)
on = np.convolve(on, np.ones(sm) / sm, mode='same')
mgain = db(-1) * (1 - on) + db(-7) * on
mus *= mgain[:, None]
fi = int(0.4 * SR)
mus[:fi] *= np.linspace(0, 1, fi)[:, None]
mix = (voice * db(6) + out + mus)[:int(h.END * SR)]
tmp = f'{ROOT}/audio/mix_raw.wav'
with wave.open(tmp, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', tmp, '-af',
                'acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=4,alimiter=limit=0.9:level=false,loudnorm=I=-9:TP=-0.8:LRA=6,afade=t=out:st=%.2f:d=0.6' % (h.END - 0.6),
                '-ar', str(SR), f'{ROOT}/audio/final_mix.wav'], check=True)
os.remove(tmp)
print('ok', h.END)
