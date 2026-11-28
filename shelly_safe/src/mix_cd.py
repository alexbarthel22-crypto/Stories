"""Countdown-Version: Intro-Ton (3, 2, 1, Falsch!, Zurück auf Anfang) + bestehender Mix."""
import subprocess, numpy as np, os, sys, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import safe as h
SR = 48000
ROOT = h.ROOT


def load(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def db(x):
    return 10 ** (x / 20)


main = load(f'{ROOT}/audio/final_mix.wav')
cd = load(f'{ROOT}/audio/countdown.wav')
n = int(h.D * SR)
intro = np.zeros((n, 2), np.float32)


def put(a, t, g):
    a = a * (0.8 / max(1e-6, float(np.abs(a).max())))
    i = int(t * SR)
    m = min(len(a), n - i)
    intro[i:i + m] += a[:m] * db(g)


put(cd, 0.0, 0)
for k in ('3', '2', '1'):
    put(load(f'{ROOT}/audio/fs/click.mp3'), h.CD[k], -8)
put(load(f'{ROOT}/audio/fs/boom.mp3'), h.CD['falsch'], -6)
put(load(f'{ROOT}/audio/fs/swoosh.mp3')[::-1].copy(), h.CD['zurueck'], -8)
f = int(0.05 * SR)
intro[-f:] *= np.linspace(1, 0, f)[:, None]
# Lautheit des Intros an den Hauptmix angleichen
rm = np.sqrt((main[:int(20 * SR)] ** 2).mean())
ri = np.sqrt((intro ** 2).mean())
intro *= rm / max(ri, 1e-6)
mix = np.concatenate([intro, main])[:int(h.END * SR)]
tmp = f'{ROOT}/audio/cd_raw.wav'
with wave.open(tmp, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', tmp, '-af', 'alimiter=limit=0.95:level=false', '-ar', str(SR),
                f'{ROOT}/audio/final_mix_cd.wav'], check=True)
os.remove(tmp)
print('ok', h.END, len(mix) / SR)
