"""Ton: Stimme (mit Denkpause) + Fluss, Sturm, Effekte – ohne Musik."""
import subprocess, numpy as np, os, sys, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bruecke as h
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
fs = {k: load(f'{ROOT}/audio/fs/{k}.mp3') for k in ['pop', 'swoosh', 'click', 'whoosh', 'waves', 'gull', 'tada', 'thunder', 'rain', 'wind', 'steps', 'ding']}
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


sc = {n: t for n, t, _ in h.SC}
t_day = nw('sie', 0, after=nw('weggerissen')) - 0.2
bed('waves', 0, sc['storm'], -22)
bed('rain', sc['storm'], t_day, -16)
bed('wind', sc['storm'], t_day, -18)
bed('waves', t_day, sc['top'], -22)
bed('waves', sc['triangle'], h.END, -26)
tb = sc['storm'] + 0.6
put('thunder', tb + 1.3, -6, maxlen=5)
put('thunder', tb + 2.6, -10, maxlen=4)
put('gull', t_day + 0.5, -18)
put('gull', sc['outro'] + 0.5, -18)
for n, t, _ in h.SC[1:]:
    put('swoosh', t - 0.1, -13)
cards = [0.1, 3.52, 6.88, nw('krankenhaus') - 0.2, nw('mehrere') - 0.2, nw('notbrücke') - 0.3, nw('wie', 0, after=nw('notbrücke')) - 0.3,
         sc['problems'] + 0.05, nw('und', 0, after=nw('schwimmen')) - 0.1, nw('shelly', 0, after=nw('weggespült')) - 0.1,
         sc['sides'] + 0.2, nw('aber', 0, after=nw('strecke')) - 0.1, sc['argue'] + 0.05, nw('sophia', 1) - 0.1,
         nw('doch', 0, after=nw('bestellen')) - 0.1, nw('fünfundzwanzig') - 0.3, nw('ohne', 1) - 0.1, sc['question'] + 0.05,
         nw('schreibt') - 0.1, TW('dreieck') - 0.4, TW('stellt') - 0.2, TW('muschel', 0, after=nw('punkt')) - 0.3, TW('blick') - 0.2,
         TW('fünfundvierzig') - 0.3, TW('faltet') - 0.2, TW('schon') - 0.2, TW('peilt') - 0.3, TW('dreieck', 0, after=nw('rechtwinkeliges') - 1) - 0.4,
         TW('beiden', 0, after=nw('weil')) - 0.2, TW('fünfundzwanzig', 1) - 0.3, TW('wärst') - 0.05, TW('wohnst') - 0.6, TW('folge') - 0.05,
         TW('hütte') - 0.2]
for t in cards:
    put('pop', t, -10)
for t in (nw('palme') - 0.3, TW('peilt') - 0.3):
    put('ding', t, -12)
put('steps', nw('läuft') - 0.1, -16, maxlen=2.5)
put('steps', nw('kommt', 0, after=nw('minuten')) - 0.2, -16, maxlen=1.5)
put('steps', TW('läuft', 1) - 0.1, -16, maxlen=2.0)
put('whoosh', TW('faltet'), -10)
put('click', TW('misst', 1), -10)
put('tada', TW('brücke', 0, after=nw('fünfundzwanzig', 1)) - 0.3, -12)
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
