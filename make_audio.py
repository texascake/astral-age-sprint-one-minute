"""Synthesize an original 64s 80s New Age synth-pad track (no borrowed audio).
Chords: Am9 -> Fmaj7 -> Cmaj7 -> G6, 16s each. Layered sines + soft
arpeggio + sub bass, slow attack, gentle tremolo, simple feedback reverb.
Output: audio.wav (44.1kHz stereo 16-bit)."""
import math, wave, struct
import numpy as np

SR = 44100
DUR = 64.0
N = int(SR * DUR)
t = np.arange(N) / SR

# Chord roots (Hz) and intervals (semitones) for each 16s chord
chords = [
    (110.00, [0, 3, 7, 14, 16]),   # A2: Am9  (A C E G B)
    (87.31,  [0, 4, 7, 11, 16]),   # F2: Fmaj7 (F A C E G)
    (130.81, [0, 4, 7, 11, 14]),   # C3: Cmaj7 (C E G B D)
    (98.00,  [0, 4, 7, 9, 14]),    # G2: G6   (G B D E A)
]
CHORD_LEN = 16.0

def semitone_ratio(s):
    return 2.0 ** (s / 12.0)

mix = np.zeros(N)
# Pad: sum of sines per chord, slow attack/release, detuned pairs
for ci, (root, semis) in enumerate(chords):
    start = int(ci * CHORD_LEN * SR)
    end = min(int((ci + 1) * CHORD_LEN * SR), N)
    seg = np.arange(end - start) / SR
    # crossfade envelope: 2s attack, 2s release
    env = np.ones_like(seg)
    a = int(2.0 * SR); r = int(2.0 * SR)
    env[:a] = np.linspace(0, 1, a)
    env[-r:] = np.linspace(1, 0, r)
    chord = np.zeros_like(seg)
    for s in semis:
        f = root * semitone_ratio(s)
        for det in (-0.15, 0.15):  # cents detune for warmth
            chord += np.sin(2 * np.pi * f * (1 + det / 1200.0) * seg) * 0.5
        # soft 2nd harmonic
        chord += np.sin(2 * np.pi * 2 * f * seg) * 0.12
    # gentle tremolo (0.1 Hz)
    chord *= (0.85 + 0.15 * np.sin(2 * np.pi * 0.1 * seg))
    mix[start:end] += chord * env * 0.10

# Sub bass: root note, one octave down, very soft
for ci, (root, _) in enumerate(chords):
    start = int(ci * CHORD_LEN * SR)
    end = min(int((ci + 1) * CHORD_LEN * SR), N)
    seg = np.arange(end - start) / SR
    env = np.ones_like(seg)
    a = int(3.0 * SR); r = int(3.0 * SR)
    env[:a] = np.linspace(0, 1, a)
    env[-r:] = np.linspace(1, 0, r)
    mix[start:end] += np.sin(2 * np.pi * (root / 2) * seg) * env * 0.08

# Sparse pentatonic arpeggio (high, bell-like): A C D E G over 64s
penta = [440.00, 523.25, 587.33, 659.25, 783.99, 880.00]
notes = []
for i in range(32):  # one note every 2s
    notes.append((i * 2.0, penta[(i * 2 + 1) % len(penta)]))
for start_s, f in notes:
    s0 = int(start_s * SR)
    ln = int(1.8 * SR)
    if s0 + ln > N: break
    seg = np.arange(ln) / SR
    env = np.exp(-seg * 2.2)  # bell decay
    mix[s0:s0+ln] += (np.sin(2*np.pi*f*seg) + 0.3*np.sin(2*np.pi*2*f*seg)) * env * 0.05

# Simple feedback reverb (two short delays)
wet = np.zeros(N)
for dly, g in ((int(0.23*SR), 0.28), (int(0.41*SR), 0.18)):
    wet[dly:] += mix[:-dly] * g
mix = mix + wet

# Stereo: slight L/R decorrelation via 6ms delay on right
stereo = np.zeros((N, 2))
stereo[:, 0] = mix
d = int(0.006 * SR)
stereo[d:, 1] = mix[:-d]
stereo[:d, 1] = mix[:d]

# Normalize to -3 dBFS and write 16-bit WAV
peak = np.max(np.abs(stereo))
stereo = stereo / peak * 0.707
pcm = (stereo * 32767).astype(np.int16)
with wave.open('audio.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print('audio.wav written,', DUR, 's, peak', round(float(peak), 3))
