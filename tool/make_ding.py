"""Synthesize ZapSound's original bell-like 'ding' (s4 / default battery-full
sound). Stdlib only, 44.1 kHz 16-bit mono. Generated from scratch, so it has
no third-party license (it replaced a stock-library clip).

    python3 -I tool/make_ding.py /tmp/ding.wav
    ffmpeg -i /tmp/ding.wav -af volume=-4.5dB -map_metadata -1 -c:a libmp3lame \
        -b:a 128k -id3v2_version 0 -write_id3v1 0 assets/sounds/ding.mp3
    cp assets/sounds/ding.mp3 android/app/src/main/res/raw/ding.mp3
"""
import math, struct, sys, wave

SR = 44100
DUR = 1.8
F0 = 1318.5  # E6
# (frequency ratio, amplitude, decay time constant in s)
PARTIALS = [
    (1.000, 1.00, 0.70),
    (1.0012, 0.30, 0.70),  # slight detune -> gentle beating shimmer
    (2.000, 0.32, 0.38),
    (2.756, 0.16, 0.22),   # inharmonic bell partial
    (3.000, 0.08, 0.18),
    (5.404, 0.04, 0.09),   # brief metallic strike
]
ATTACK = 0.003
FADE = 0.25

out_path = sys.argv[1]
n = int(SR * DUR)
samples = []
for i in range(n):
    t = i / SR
    v = sum(a * math.exp(-t / tau) * math.sin(2 * math.pi * F0 * r * t) for r, a, tau in PARTIALS)
    env = min(1.0, t / ATTACK)
    if t > DUR - FADE:
        env *= (DUR - t) / FADE
    samples.append(v * env)

peak = max(abs(s) for s in samples)
gain = 10 ** (-1.0 / 20) / peak  # normalize to -1 dBFS peak
with wave.open(out_path, "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, s * gain)) * 32767)) for s in samples))
print("wrote", out_path)
