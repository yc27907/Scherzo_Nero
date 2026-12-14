"""PRISM PANIC X — Sample-Layered Modern Hardcore / Artcore / Neurofunk / Psytrance DSP Engine.

Combines:
  - Downloaded Dirt-Samples WAV library (Vengeance distorted hardcore kicks, 165 BPM Jungle Break,
    classic 3-bar Amen Break, 909 Rides/Claps/Snares, Rave vocal hype & stabs)
  - FL Studio 2024 Factory Packs (88-key CHANGPIANOHARD multisampled Grand Piano, MIXO Orchestral
    Strings, Choir, Harpsichord, Orchestral/Brass Hits, ModeAudio Attack Drums, Pro Risers & SFX)
  - Custom 2x-oversampled DSP synthesis (split-band kicks, TB-303 diode-ladder acid, wide supersaw
    chord stacks, offbeat reverse-bass, phase-locked 16th Psy bass, sample-layered Neuro Growls)
"""
from pathlib import Path
from functools import lru_cache
import os, subprocess, warnings
import numpy as np
import soundfile as sf
from scipy import signal
import imageio_ffmpeg
from score_v10 import sr, bar, step, total, tracks, K, S, H, J, U, RB, W, M, L, P, G, B, C, A, Q, V, X, events
from lead_v10 import render_hyperdrive_lead

warnings.filterwarnings('ignore')

FL = Path(__file__).resolve().parents[1]/'FactoryPacks'
DIRT = Path(__file__).resolve().parents[1]/'samples'/'dirt'
FF = os.environ.get('FFMPEG') or imageio_ffmpeg.get_ffmpeg_exe()
tau = 2.0 * np.pi

def tvec(l):
    return np.arange(max(1, round(l * sr)), dtype='f') / sr

def sine(x):
    return np.sin(tau * x)

def decay(x):
    return np.exp(-x)

def unit(x):
    return np.clip(x, 0.0, 1.0)

def env(t, l, a=0.002, r=0.020):
    return unit(t / max(1e-5, a)) * decay(np.maximum(0.0, t - l) / max(1e-5, r))

def hz(n):
    return 440.0 * (2.0 ** ((n - 69.0) / 12.0))

def gain(d):
    return 10.0 ** (d / 20.0)

def rms(x):
    return float(np.sqrt((x * x).mean() + 1e-14))

def db(x):
    return 20.0 * np.log10(max(1e-12, rms(x)))

def pin(x):
    return x / max(1e-7, float(np.abs(x).max()))

def stereo(x):
    return np.column_stack([x, x]).astype('f') if x.ndim == 1 else x.astype('f')

def filt(x, f, mode='lowpass', o=2):
    return signal.sosfilt(signal.butter(o, f, btype=mode, output='sos', fs=sr), x, axis=0).astype('f')

def hp(x, f, o=2):
    return filt(x, f, 'highpass', o)

def bp(x, a, b, o=2):
    return filt(x, [a, b], 'bandpass', o)

def resonance(x, f, q):
    b_c, a_c = signal.iirpeak(min(sr * 0.45, max(30.0, f)), q, fs=sr)
    return signal.lfilter(b_c, a_c, x, axis=0).astype('f')

def tilt(x, f, q, db_g):
    a = 10.0 ** (db_g / 40.0)
    w = tau * f / sr
    h = np.sin(w) / (2.0 * q)
    c = -2.0 * np.cos(w)
    return signal.lfilter([1 + h * a, c, 1 - h * a], [1 + h / a, c, 1 - h / a], x, axis=0).astype('f')

def saw(p, f):
    a = 2.0 * (p - np.floor(p + 0.5))
    return (a - np.sign(a) * np.maximum(0.0, 1.0 - (1.0 - np.abs(a)) * sr / np.maximum(20.0, 2.0 * f)) ** 2).astype('f')

def pulse(p, f, w=0.5):
    return saw(p + w, f) - saw(p, f)

def hardclip(x, drive=2.2, asym=0.10):
    u = signal.resample_poly(x * drive, 2, 1, axis=0)
    u = u + asym * np.clip(u, -1.4, 1.4) ** 2
    y = u / np.power(1.0 + np.abs(u) ** 4.2, 1.0 / 4.2)
    return signal.resample_poly(y, 1, 2, axis=0)[:len(x)].astype('f')

def wobble(x, v=0.32, sec=0.007):
    a = hp(x, 280.0)
    q = round(sr * sec)
    return np.column_stack([x + v * np.roll(a, q), x - v * np.roll(a, q)]).astype('f')

def trim(x, r=0.005):
    x = stereo(x)
    n = len(x)
    fade = min(n, max(1, round(r * sr)))
    out = x.copy()
    out[-fade:] *= np.linspace(1.0, 0.0, fade, dtype='f')[:, None]
    return out

def level(x, g, l, peak=4.4):
    y = trim(x, min(0.006, max(0.002, l * 0.25)))
    ref = y[:max(1, round(l * sr))]
    denom = max(rms(ref), float(np.abs(y).max()) / peak, 1e-5)
    return (y * (g / denom)).astype('f')

@lru_cache(None)
def read_audio(p_str):
    p = Path(p_str)
    try:
        x, s = sf.read(p, dtype='float32')
        if s != sr:
            g = np.gcd(sr, s)
            x = signal.resample_poly(x, sr // g, s // g, axis=0).astype('f')
        return stereo(x)
    except Exception:
        raw = p.read_bytes()
        if b'OggS' in raw:
            import struct as _st
            d_i = raw.find(b'data')
            if d_i >= 0 and d_i + 8 <= len(raw):
                d_sz = _st.unpack('<I', raw[d_i + 4:d_i + 8])[0]
                payload = raw[d_i + 8:d_i + 8 + d_sz]
                if b'OggS' in payload:
                    payload = payload[payload.index(b'OggS'):]
                else:
                    payload = raw[raw.index(b'OggS'):]
            else:
                payload = raw[raw.index(b'OggS'):]
            res = subprocess.run(
                [FF, '-v', 'error', '-f', 'ogg', '-i', 'pipe:', '-ar', str(sr), '-ac', '2', '-f', 'f32le', '-'],
                input=payload, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL
            )
            out = res.stdout
            if len(out) < 8:
                out = subprocess.check_output(
                    [FF, '-v', 'error', '-i', str(p), '-ar', str(sr), '-ac', '2', '-f', 'f32le', '-']
                )
        else:
            out = subprocess.check_output(
                [FF, '-v', 'error', '-i', str(p), '-ar', str(sr), '-ac', '2', '-f', 'f32le', '-']
            )
        return np.frombuffer(out, dtype='<f4').reshape(-1, 2).copy()

@lru_cache(None)
def fl_mono(rel):
    x = read_audio(str(FL / rel)).mean(1)
    idx = int(np.argmax(np.abs(x) > 0.015))
    return pin(x[max(0, idx - 6):]).astype('f')

@lru_cache(None)
def dirt_mono(rel):
    x = read_audio(str(DIRT / rel)).mean(1)
    idx = int(np.argmax(np.abs(x) > 0.015))
    return pin(x[max(0, idx - 6):]).astype('f')

def samp_at(arr, t, rate=1.0, offset=0.0):
    return np.interp((t * rate + offset) * sr, np.arange(len(arr)), arr, right=0.0).astype('f')

# =============================================================================
# 1. REAL SLICED 210 BPM BREAKBEAT ENGINE (RAWCLN Jungle + 3-Bar Classic Amen!)
# =============================================================================
@lru_cache(None)
def _prep_breaks():
    out = {}
    # 1-bar crisp Jungle break (breaks165/000_RAWCLN.WAV) resampled to exact 1 bar (50400 samples = 210 BPM!)
    raw = read_audio(str(DIRT / 'breaks165/000_RAWCLN.WAV'))
    idx_r = np.linspace(0, len(raw) - 1, bar, dtype='d')
    raw_210 = np.column_stack([np.interp(idx_r, np.arange(len(raw)), raw[:, c]) for c in range(2)]).astype('f')
    out['raw'] = raw_210

    # 3-bar classic Amen Break (breaks152/000_AMEN.WAV) -> 3 exact 1-bar loops resampled to 210 BPM!
    amen = read_audio(str(DIRT / 'breaks152/000_AMEN.WAV'))
    one_b = len(amen) / 3.0
    for bi in range(3):
        seg = amen[round(bi * one_b):round((bi + 1) * one_b)]
        idx_a = np.linspace(0, len(seg) - 1, bar, dtype='d')
        out[f'amen{bi}'] = np.column_stack([np.interp(idx_a, np.arange(len(seg)), seg[:, c]) for c in range(2)]).astype('f')
    return out

@lru_cache(128)
def render_break_slice(a, l):
    # format: "raw:sl:filt_mode" or "amen0:sl:filt_mode"
    src_name, sl_s, fmode = a.split(':')
    sl = int(sl_s)
    loop = _prep_breaks()[src_name]
    st = sl * step
    # Grab 1.15 steps for natural slice overlap, fade cleanly
    n_s = min(len(loop) - st, round(l * sr * 1.10) + 120)
    y = loop[st:st + n_s].copy()
    if fmode == 'clean':
        y = tilt(hp(y, 145.0, 2), 6800.0, 0.85, 2.2)
    elif fmode == 'jcore_top':
        # Surgical top-end breakbeat rush: sits cleanly ABOVE 4-on-the-floor Hardcore kick!
        y = tilt(bp(y, 265.0, 14800.0, 2), 5400.0, 0.80, 2.8)
    else:  # hp_build
        y = bp(y, 680.0, 9800.0, 2) * 0.85
    # Punchy transient micro-clip for crispness
    y = hardclip(y, 1.55, 0.06)
    # 1.5ms attack + 5ms release de-click
    ak = min(len(y), 66)
    y[:ak] *= np.linspace(0.0, 1.0, ak, dtype='f')[:, None]
    return level(y, 0.145 if fmode != 'hp_build' else 0.105, min(l, 0.065), 5.5)

# =============================================================================
# 2. REAL SAMPLE-LAYERED ATOMIC DRUMS (Kicks K, Snares S, Hats/Rides/Crashes H)
# =============================================================================
def brickclip(x, drive=10.0, ceil=0.95):
    """4x-oversampled rectangular BRICKWALL square-clipper (方砖削波) — flat-topped solid brick with zero aliasing!"""
    u = signal.resample_poly(x * drive, 4, 1, axis=0)
    # Near-rectangular flat-top brickwall shaper (p=10 -> literal square brick waveform!)
    y = ceil * u / np.power(1.0 + np.abs(u / ceil) ** 10.0, 1.0 / 10.0)
    return signal.resample_poly(y, 1, 4, axis=0)[:len(x)].astype('f')

@lru_cache(256)
def render_kick(a, l):
    kind, r_str = a.split(':')
    root_n = int(r_str)
    f_root = hz(root_n)
    while f_root < 42.0:
        f_root *= 2.0
    while f_root > 64.0:
        f_root *= 0.5

    t = tvec(max(l, 0.18))

    # 1. RAZOR-LASER SQUARE-PUNCH PSY KICK
    if kind == 'psy':
        f_inst = 52.0 + 6800.0 * np.exp(-t / 0.0017) + 460.0 * np.exp(-t / 0.0095)
        p = np.cumsum(f_inst) / sr
        sub = sine(p) * decay(t * 15.5) * unit((l - t) / min(0.008, l * 0.20))
        vec39 = samp_at(dirt_mono('hardkick/VEC1 BD Distortion 39.wav'), t, 1.25)
        click = bp(sine(4600 * t) * decay(t * 440) + 1.25 * vec39, 1400, 15200) * decay(t * 88)
        x = brickclip(sub * 1.15 + click * 0.90, drive=3.6, ceil=0.96)
        x = tilt(tilt(hp(x, 34.0), 58.0, 0.85, 2.4), 4800.0, 0.80, 2.8) * unit(t / 0.00005)
        return level(x, 0.49, min(0.055, l * 0.86))

    # 2A. DEEP SHORT LOW-END STEP KICK (低频短Kick — ZERO harsh highs, tight 68ms sub-punch for Step Drop!)
    if kind == 'step':
        f_inst = 48.0 + 420.0 * np.exp(-t / 0.0045) + 145.0 * np.exp(-t / 0.014)
        p = np.cumsum(f_inst) / sr
        # Short, super tight 68ms chest-thumping body!
        gate_e = decay(t * 16.5) * unit((0.088 - t) / 0.016) * unit((l - t) / min(0.008, l * 0.22))
        core = (sine(p) + 0.24 * sine(2.0 * p) + 0.10 * sine(3.0 * p)) * gate_e
        # Subtle warm dark transient knock (<1.6kHz only — ZERO shrill click/buzz!)
        ma_k = samp_at(fl_mono('Drums (ModeAudio)/Kicks/Attack Kick 05.wv'), t, 0.92)
        knock = filt(hp(ma_k, 120.0), 1650.0, 'lowpass', 2) * 0.72 * decay(t * 58.0)
        x = hardclip(core * 1.45 + knock, 1.85, 0.06) * gate_e
        # Strictly low-passed at 1950 Hz (3rd-order!) -> pure deep short low-end Step thump!
        x = filt(tilt(tilt(hp(x, 30.0, 2), 54.0, 0.85, 3.2), 115.0, 1.0, 1.8), 1950.0, 'lowpass', 3)
        x *= unit(t / 0.00012)
        return level(x, 0.50, min(0.056, l * 0.86))

    # 2B. TIGHT PUNCHY DnB / NEURO KICK (heavy club chest-slam!)
    if kind in ('dnb', 'neuro'):
        f_sub = 52.0
        f_inst = f_sub + 2800.0 * np.exp(-t / 0.0022) + 340.0 * np.exp(-t / 0.013)
        p = np.cumsum(f_inst) / sr
        gate_e = unit((0.092 - t) / 0.018) * unit((l - t) / min(0.010, l * 0.20))
        core = (sine(p) + 0.28 * sine(2.0 * p)) * gate_e
        s1 = samp_at(fl_mono('Drums (ModeAudio)/Kicks/Attack Kick 01.wv'), t, 1.08)
        vec39 = samp_at(dirt_mono('hardkick/VEC1 BD Distortion 39.wav'), t, 1.05)
        tok = bp(s1 * 1.2 + vec39 * 0.65, 180, 6200) * decay(t * 34.0)
        x = brickclip(core * 1.25 + tok * 0.85, drive=5.2, ceil=0.96) * gate_e
        x = filt(tilt(hp(x, 30.0), 58.0, 0.85, 2.8), 6800.0, 'lowpass', 2) * unit(t / 0.00007)
        return level(x, 0.54, min(0.072, l * 0.88))

    # 3. TRUE SQUARE-BRICK J-CORE / HARDCORE KICK (方砖 Kick — MASSIVE Chest-Crushing Slam, Clean Punch up to 8kHz!)
    if kind == 'jcore':
        f_inst = 52.0 + 4400.0 * np.exp(-t / 0.0018) + 560.0 * np.exp(-t / 0.012)
        p = np.cumsum(f_inst) / sr
        brick_dur = min(l * 0.88, 0.185)
        brick_env = unit((brick_dur - t) / 0.015) * (0.98 + 0.12 * decay(t * 18.0))

        # Stage 1: Raw 909/Hardcore sine + strong resonant crunch pushed into HARD RECTANGULAR SQUARE CLIP!
        pre_body = sine(p) + 0.30 * sine(3.0 * p + 0.12) + 0.16 * sine(5.0 * p)
        pre_body = tilt(pre_body, 740.0, 1.20, 6.8) * brick_env
        brick1 = brickclip(pre_body, drive=13.5, ceil=0.96)

        vec39 = samp_at(dirt_mono('hardkick/VEC1 BD Distortion 39.wav'), t, 1.04)
        gab1 = samp_at(dirt_mono('gabbalouder/001_1.wav'), t, 1.00)
        tok_p = np.cumsum(380.0 + 2600.0 * np.exp(-t / 0.0038)) / sr
        tok = hardclip(sine(tok_p) * decay(t * 62.0) + 1.35 * bp(vec39, 260, 7200) * decay(t * 28.0), 3.6, 0.14)
        tok = tilt(hp(tok, 240.0), 1250.0, 1.20, 4.8)

        tail_crunch = tilt(bp(gab1, 165.0, 7400.0, 2), 1600.0, 1.10, 3.6) * brick_env
        combined = brick1 * 1.24 + tail_crunch * 0.78 + tok * 0.96
        x = brickclip(combined, drive=4.8, ceil=0.96) * brick_env
        # Clean punchy brick presence up to 8.0kHz (huge impact without 12kHz hiss!)
        x = filt(tilt(tilt(hp(x, 29.0), 58.0, 0.85, 3.0), 1800.0, 1.0, 1.6), 8000.0, 'lowpass', 2)
        x *= unit(t / 0.00006)
        return level(x, 0.58, min(0.088, l * 0.90))

    # 4. NUCLEAR TUNED 方砖 GABBER / ZAAG / SPEEDCORE (Monstrous Wall-Shaking Weight, Clean <8.6kHz!)
    fast_sc = (kind == 'sc') or (l < 0.095)
    zaag = (kind == 'zaag')
    rate = np.clip(f_root / 53.8, 0.78, 1.28)
    gab0 = samp_at(dirt_mono('gabbalouder/000_0.wav'), t, rate * 1.04)
    gab1 = samp_at(dirt_mono('gabbalouder/001_1.wav'), t, rate * 0.98)
    vec39 = samp_at(dirt_mono('hardkick/VEC1 BD Distortion 39.wav'), t, 1.08)

    f_inst = f_root + 4800.0 * np.exp(-t / 0.0016) + 560.0 * np.exp(-t / 0.010)
    p = np.cumsum(f_inst) / sr
    brick_dur = min(l * 0.88, 0.078 if fast_sc else 0.195)
    brick_env = unit((brick_dur - t) / (0.008 if fast_sc else 0.015))

    pre_core = tilt(sine(p) + 0.36 * sine(3.0 * p) + (0.58 * saw(2.0 * p, 2 * f_root) if zaag else 0.0),
                    1080.0 if zaag else 840.0, 1.20, 7.2) * brick_env
    brick_core = brickclip(pre_core, drive=15.0, ceil=0.96)
    raw_gab = filt((gab0 if fast_sc else gab1), 7800.0, 'lowpass', 2) * brick_env
    tok = bp(vec39 * 1.50, 280, 7600) * decay(t * (52.0 if fast_sc else 34.0))
    x = brickclip(brick_core * 1.18 + raw_gab * 0.98 + tok * 0.90, drive=5.0, ceil=0.96) * brick_env
    x = filt(tilt(tilt(hp(x, 28.0), 56.0, 0.85, 3.0), 1900.0, 1.0, 1.8), 8600.0, 'lowpass', 2) * unit(t / 0.00006)
    return level(x, 0.58 if not fast_sc else 0.54, min(0.044 if fast_sc else 0.090, l * 0.90))

@lru_cache(64)
def render_snare(a, l, seed):
    if a == 'ghost':
        t = tvec(0.14)
        s = samp_at(fl_mono('Drums (ModeAudio)/Snares/Attack Snare 15.wv'), t, 1.18)
        return level(wobble(bp(s, 220, 7800) * decay(t * 24.0), 0.22, 0.004), 0.16, 0.035)
    if a == 'roll':
        t = tvec(0.16)
        s1 = samp_at(dirt_mono('sn/ST0T0S3.wav'), t, 1.14)
        s2 = samp_at(fl_mono('Drums (ModeAudio)/Snares/Attack Snare 02.wv'), t, 1.16)
        x = hardclip(hp(s1 * 1.05 + s2 * 1.15, 175.0), 2.35, 0.10) * decay(t * 22.0)
        return level(wobble(x, 0.28, 0.0045), 0.27, 0.042)
    t = tvec(0.42 if a == 'big' else 0.28)
    rng = np.random.default_rng(7701 + seed)
    nz = rng.standard_normal(len(t)).astype('f')
    f0 = 196.0 if a == 'big' else (222.0 if a == 'shot' else 210.0)
    f_inst = f0 + 620.0 * np.exp(-t / 0.0075)
    p = np.cumsum(f_inst) / sr
    body = sine(p) * decay(t * (15.0 if a == 'big' else 22.0))
    sn1 = samp_at(fl_mono('Drums (ModeAudio)/Snares/Attack Snare 01.wv'), t, 1.06 if a == 'shot' else 0.94)
    sn2 = samp_at(fl_mono('Drums (ModeAudio)/Snares/Attack Snare 09.wv'), t, 1.04)
    sn909 = samp_at(dirt_mono('sn/ST0T0S7.wav'), t, 1.06)
    cp = samp_at(dirt_mono('cp/HANDCLP0.wav'), t, 1.08)
    cp_ma = samp_at(fl_mono('Drums (ModeAudio)/Claps/Attack Clap 01.wv'), t, 1.04)
    crack = bp(nz, 2200, 15200) * (1.15 if a == 'big' else 0.80) * decay(t * (11.0 if a == 'big' else 20.0))
    whip = bp(nz, 4200, 14000) * 1.40 * decay(t * 68.0)
    if a == 'clap':
        raw = 1.60 * cp + 1.45 * cp_ma + 1.05 * sn1 + 0.80 * body + crack * 0.85 + whip
    else:
        raw = 1.95 * body + 1.55 * sn1 + 1.15 * sn2 + 0.95 * sn909 + np.roll(cp, 175) * 0.85 + crack + whip
    x = hardclip(hp(raw, 125.0), 2.95 if a == 'big' else 2.55, 0.12)
    x = tilt(tilt(tilt(x, 210.0, 1.1, 2.8), 5400.0, 0.85, 3.4), 9500.0, 0.85, 2.4)
    x *= unit(t / 0.00008) * decay(np.maximum(0.0, t - (0.145 if a == 'big' else 0.075)) * (13.0 if a == 'big' else 23.0))
    return level(wobble(x, 0.42 if a == 'big' else 0.32, 0.0055), {'clap': 0.30, 'shot': 0.35, 'big': 0.42}[a], 0.062)

@lru_cache(32)
def render_hat(a, l):
    if a == 'open':
        t = tvec(0.24)
        h1 = samp_at(fl_mono('Drums/Hats/909 OH.wav'), t, 1.04)
        h2 = samp_at(dirt_mono('hardcore/006_hcopenhh.wav'), t, 1.08)
        y = tilt(hp(h1 * 1.0 + h2 * 0.65, 3800.0, 2), 9500.0, 0.8, 2.5) * unit((0.20 - t) / 0.04)
        return level(wobble(hardclip(y, 1.5, 0.05), 0.45, 0.0045), 0.110, 0.065, 6.0)
    if a == 'hat':
        t = tvec(0.085)
        h1 = samp_at(fl_mono('Drums (ModeAudio)/Hi Hats/Attack Hat 03.wv'), t, 1.12)
        h2 = samp_at(fl_mono('Drums/Hats/909 CH 2.wav'), t, 1.06)
        y = hp(h1 * 1.1 + h2 * 0.6, 5000.0, 2) * decay(t * 28.0)
        return level(wobble(y, 0.38, 0.004), 0.072, 0.032, 6.0)
    if a == 'ride':
        t = tvec(0.45)
        r1 = samp_at(dirt_mono('cr/RIDED0.wav'), t, 1.06)
        y = tilt(hp(r1, 4200.0, 2), 9200.0, 0.85, 2.2) * decay(t * 7.5)
        return level(wobble(y, 0.48, 0.005), 0.095, 0.075, 6.0)
    if a == 'shaker':
        t = tvec(0.09)
        sh = samp_at(fl_mono('Drums (ModeAudio)/Shakers/Attack Shaker 02.wv'), t, 1.18)
        y = hp(sh, 4800.0, 2) * decay(t * 22.0)
        return level(wobble(y, 0.42, 0.004), 0.068, 0.035, 6.0)
    # crash / splash
    t = tvec(2.4)
    c1 = samp_at(fl_mono('Drums (ModeAudio)/Cymbals/HouseGen Crash 01.wv'), t, 1.0)
    c2 = samp_at(fl_mono('Drums/Cymbals/909 Crash.wav'), t, 1.02)
    y = tilt(hp(c1 * 1.0 + c2 * 0.65, 1900.0, 2), 9400.0, 0.80, 2.6) * decay(t * 1.2)
    return level(wobble(y, 0.52, 0.006), 0.135, 0.22, 6.0)

# =============================================================================
# 3. REAL FL STUDIO 88-KEY GRAND PIANO, ORCHESTRAL STRINGS, CHOIR, HARPSICHORD & HITS
# =============================================================================
_NOTE_NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']

@lru_cache(None)
def _piano_bank():
    """Authentic 88-Key Classical Concert Grand Piano (`Stage Grand 1..88.wav`, MIDI 21..108)!"""
    pdir = FL / 'Instruments/Keyboard/Stage Grand'
    items = []
    for k_idx in range(1, 89):
        if k_idx in (20, 58):
            continue
        fp = pdir / f'Stage Grand {k_idx}.wav'
        if fp.exists():
            items.append((20 + k_idx, str(fp)))
    return items

@lru_cache(256)
def render_piano(n, l, a='bright'):
    """Pure, noble, woody Classical Concert Grand Piano (ZERO distortion/hardclipping — authentic acoustic resonance!)."""
    bank_p = _piano_bank()
    base_n, p_str = min(bank_p, key=lambda kv: abs(kv[0] - n))
    src = read_audio(p_str)
    # Trim leading micro-silence cleanly while preserving natural acoustic hammer wood attack!
    m_env = np.abs(src).max(axis=1)
    st_i = max(0, int(np.argmax(m_env > 0.008)) - 8)
    src = src[st_i:]
    rate = 2.0 ** ((n - base_n) / 12.0)
    soft = (a == 'soft')
    hero = (a == 'hero')
    rel = 0.65 if soft else (0.34 if hero else 0.24)
    t = tvec(min(6.5, l + rel))
    idx = t * sr * rate
    y = np.column_stack([np.interp(idx, np.arange(len(src)), src[:, c], right=0.0) for c in range(2)]).astype('f')
    # Preserve authentic Classical Grand Piano warm wood body & natural overtone bloom (ZERO hardclip!)
    y = hp(y, 48.0 if n < 56 else 95.0, 2)
    if soft:
        y = tilt(tilt(y, 260.0, 0.80, 1.8), 6200.0, 0.85, -1.2)
    elif hero:
        # Expressive Classical Concert Grand: rich warm acoustic body + clear singing top-end articulation!
        y = tilt(tilt(y, 290.0, 0.85, 1.6), 2700.0, 0.90, 1.8)
    else:
        y = tilt(tilt(y, 320.0, 0.85, 1.0), 3200.0, 0.90, 1.4)
    y *= env(t, l, 0.0012, rel * 0.58)[:, None]
    return level(y, 0.145 if hero else (0.115 if soft else 0.110), min(l, 0.22), 5.6)

_STR_BANK = [
    (24, 'Legacy/Instruments/Orchestral/Strings/MIXO_C1(L)ogg.wav'),
    (32, 'Legacy/Instruments/Orchestral/Strings/MIXO_G_1(L)ogg.wav'),
    (36, 'Legacy/Instruments/Orchestral/Strings/MIXO_C2(L)ogg.wav'),
    (40, 'Legacy/Instruments/Orchestral/Strings/MIXO_E2(L)ogg.wav'),
    (44, 'Legacy/Instruments/Orchestral/Strings/MIXO_G_2(L)ogg.wav'),
    (48, 'Legacy/Instruments/Orchestral/Strings/MIXO_C3(L)ogg.wav'),
    (53, 'Legacy/Instruments/Orchestral/Strings/MIXO_F3(L)ogg.wav'),
    (58, 'Legacy/Instruments/Orchestral/Strings/MIXO_A_3(L)ogg.wav'),
    (63, 'Legacy/Instruments/Orchestral/Strings/MIXO_D_4(L)ogg.wav'),
    (67, 'Legacy/Instruments/Orchestral/Strings/MIXO_G4(L)ogg.wav'),
    (72, 'Legacy/Instruments/Orchestral/Strings/MIXO_C5(L)ogg.wav'),
]

@lru_cache(256)
def render_strings(n, l, a='strings'):
    base_n, rel = min(_STR_BANK, key=lambda kv: abs(kv[0] - n))
    src = read_audio(str(FL / rel))
    rate = 2.0 ** ((n - base_n) / 12.0)
    is_lead = (a == 'lead_str')
    rel_t = 0.14 if is_lead else 0.24
    atk_t = 0.035 if is_lead else 0.11
    t = tvec(l + rel_t)
    pos = t * sr * rate
    lo_s = min(len(src) // 4, round(sr * 0.40))
    hi_s = max(lo_s + 2000, len(src) - round(sr * 0.25))
    span = hi_s - lo_s
    idx = np.where(pos < hi_s, pos, lo_s + span - np.abs(((pos - lo_s) % (2 * span)) - span))
    idx = np.clip(idx, 0, len(src) - 1)
    y = np.column_stack([np.interp(idx, np.arange(len(src)), src[:, c]) for c in range(2)]).astype('f')
    if a == 'choir':
        # Blend real ethereal FL Studio Choir (`CHR_Aah_A3.wav`, root A3=57)!
        ch_src = read_audio(str(FL / 'Legacy/Instruments/Choirs/CHR_Aah_A3.wav'))
        c_rate = 2.0 ** ((n - 57.0) / 12.0)
        c_pos = t * sr * c_rate
        c_lo = min(len(ch_src) // 4, round(sr * 0.25))
        c_hi = max(c_lo + 1000, len(ch_src) - round(sr * 0.15))
        c_sp = c_hi - c_lo
        c_idx = np.clip(np.where(c_pos < c_hi, c_pos, c_lo + c_sp - np.abs(((c_pos - c_lo) % (2 * c_sp)) - c_sp)), 0, len(ch_src) - 1)
        ch_y = np.column_stack([np.interp(c_idx, np.arange(len(ch_src)), ch_src[:, c]) for c in range(2)]).astype('f')
        y = y * 0.72 + ch_y * 0.55
    y = filt(hp(y, 185.0 if is_lead else 155.0, 2), 9600.0, 'lowpass', 2)
    y = tilt(y, 2800.0, 1.0, -1.6)
    y *= env(t, l, atk_t, rel_t * 0.60)[:, None]
    return level(y, 0.052 if is_lead else 0.044, min(l, 0.35), 5.0)

@lru_cache(256)
def render_pulse(n, l, a='chip'):
    if a == 'harpsy':
        src = read_audio(str(FL / 'Legacy/Instruments/Strings/STR_Harpsy_C4.wav'))
        rate = 2.0 ** ((n - 60.0) / 12.0)
        t = tvec(l + 0.08)
        idx = t * sr * rate
        y = np.column_stack([np.interp(idx, np.arange(len(src)), src[:, c], right=0.0) for c in range(2)]).astype('f')
        y = tilt(hp(y, 320.0, 2), 6800.0, 0.85, 2.4) * env(t, l, 0.001, 0.035)[:, None]
        return level(y, 0.095, min(l, 0.12), 5.5)
    # Crisp sparkling J-Core / 8-bit Chiptune Square Arpeggio!
    f = hz(n)
    t = tvec(l + 0.045)
    p = t * f
    x = pulse(p, f, 0.25 + 0.08 * sine(5.2 * t)) + 0.42 * pulse(2.0 * p, 2.0 * f, 0.25) * decay(t * 14.0) + 0.32 * saw(1.003 * p, f)
    x = tilt(bp(hardclip(x, 1.5, 0.05), 320.0, 13800.0), 7400.0, 0.85, 2.2) * env(t, l, 0.0006, 0.010)
    return level(wobble(x, 0.38, 0.005), 0.115, min(l, 0.10))

@lru_cache(256)
def render_crystal(n, l):
    f = hz(n)
    t = tvec(l + 0.22)
    p = t * f
    x = (sine(p + 0.22 * decay(t * 22.0) * sine(2.004 * p)) * decay(3.8 * t)
         + 0.34 * sine(2.002 * p) * decay(6.5 * t)
         + 0.22 * sine(3.006 * p) * decay(11.0 * t)
         + 0.12 * sine(5.42 * p) * decay(22.0 * t))
    x = hp(x, 380.0, 2) * env(t, l, 0.001, 0.095)
    return level(wobble(x, 0.34, 0.006), 0.085, min(l, 0.12))

@lru_cache(256)
def render_stack(n, l, a, seed):
    """Massive, wide, shimmering sidechained J-Core Supersaw Chord Wall!"""
    f = hz(n)
    t = tvec(l + 0.08)
    p = t * f
    parts = []
    for s in (-1, 1):
        z = np.zeros_like(t)
        for j, c in enumerate([0.0, 0.0036, -0.0039, 0.0082, -0.0087, 0.0135, -0.0140]):
            ph = (0.173 * j * s + 0.113 * seed * j) % 1.0
            z += saw(p * (1.0 + c * s) + ph, f) * (1.0 if j == 0 else 0.74)
            if j < 3:
                z += 0.36 * saw(p * 2.0 * (1.0 - c * s) + ph + 0.15, 2.0 * f)
        z = hardclip(0.30 * z + 0.35 * sine(p), 1.55, 0.05)
        z = tilt(bp(z, 230.0, 14800.0, 2), 9200.0, 0.80, 2.6)
        parts.append(z)
    e = env(t, l, 0.001, 0.018) * (0.72 + 0.42 * decay(t * (18.0 if a == 'stab' else 5.0)))
    return level(np.column_stack(parts) * e[:, None], 0.068 if a == 'stab' else 0.062, min(l, 0.16))

# =============================================================================
# 4. BASS ARSENAL: Sub (U), Offbeat/Psy/Neuro Reese (RB), Sample-Layered Neuro Growl (W),
#    Orchestral/Rave Hits & Laser (M), Resonant TB-303 Acid (Q)
# =============================================================================
@lru_cache(256)
def render_sub(n, l):
    """PRISM / PEARL Enriched Low-End: Rock-solid mono sub (<110Hz) + Prismatic Modal Harmonic Body (140Hz-1.4kHz)!"""
    f = hz(n)
    t = tvec(l + 0.055)
    p = t * f
    e = env(t, l, 0.0032, 0.014)
    # 1. Pure rock-solid club mono sub foundation + warm analog 2nd/3rd harmonics
    sub_mono = filt(np.tanh((sine(p) + 0.22 * sine(2.0 * p + 0.05) + 0.10 * sine(3.0 * p)) * 1.35), 145.0, 'lowpass', 2)
    # 2. PRISM / PEARL Modal Resonator Shimmer (tuned octave + 5th + glassy pearlescent stereo movement!)
    # Gives liquid, rich, 3D pearlescent weight around the sub without fighting the Piano!
    m_atk = 0.42 + 0.58 * decay(t * 16.0)
    pr_l = (0.34 * sine(2.0 * p * 1.002 + 0.12 * decay(t * 22.0) * sine(4.0 * p))
            + 0.24 * sine(3.0 * p * 0.998 + 0.08 * sine(6.0 * p))
            + 0.16 * sine(4.0 * p * 1.004) * decay(t * 7.5)
            + 0.10 * sine(6.0 * p * 0.997) * decay(t * 12.0)) * m_atk
    pr_r = (0.34 * sine(2.0 * p * 0.998 + 0.12 * decay(t * 22.0) * sine(4.0 * p + 0.15))
            + 0.24 * sine(3.0 * p * 1.002 + 0.08 * sine(6.0 * p + 0.22))
            + 0.16 * sine(4.0 * p * 0.996) * decay(t * 7.5)
            + 0.10 * sine(6.0 * p * 1.003) * decay(t * 12.0)) * m_atk
    prism_st = bp(np.column_stack([pr_l, pr_r]).astype('f'), 130.0, 1450.0, 2) * 0.62
    out = np.column_stack([sub_mono, sub_mono]).astype('f') + prism_st
    return level(out * e[:, None], 0.215, min(l, 0.15))

@lru_cache(256)
def render_reese(n, l, a):
    f = hz(n)
    t = tvec(l + 0.055)
    m = unit(t / max(1e-4, l))

    if a == 'psy_bass':
        # Razor-tight, snappy 16th/triplet rolling Psytrance bass!
        p = t * f
        raw = saw(p, f) + 0.65 * saw(2.0 * p + 0.08, 2.0 * f) + 0.42 * pulse(p, f, 0.34)
        lo = filt(raw, 280.0, 'lowpass', 2)
        mid = bp(raw, 280.0, 1750.0, 2) * (0.55 + 1.95 * decay(t * 40.0))
        hi = bp(raw, 1700.0, 7200.0, 2) * (2.80 * decay(t * 62.0))
        z = hardclip(lo * 1.38 + mid + hi, 2.20, 0.12)
        z = bp(z, 92.0, 8600.0, 2) * env(t, l, 0.0004, 0.007)
        return level(stereo(z), 0.225, min(l, 0.055))

    if a == 'offbeat':
        # Pumping UK Hardcore / J-Core Reverse-Bass / Offbeat Pluck Bass!
        p = t * f
        out = []
        for s in (-1, 1):
            raw = (saw(p * (1.0 + s * 0.009), f)
                   + 0.85 * saw(2.0 * p * (1.0 - s * 0.014) + 0.12, 2.0 * f)
                   + 0.65 * pulse(p + 0.15, f, 0.32))
            z = hardclip(raw, 2.35, 0.12)
            # Punchy filter envelope opens hard on offbeat attack!
            z = filt(z, 420.0, 'lowpass', 2) * 1.25 + bp(z, 420.0, 5200.0, 2) * (0.48 + 1.65 * decay(t * 24.0))
            out.append(bp(z, 105.0, 7200.0, 2))
        e = env(t, l, 0.0008, 0.012) * (0.76 + 0.38 * decay(t * 20.0))
        return level(np.column_stack(out) * e[:, None], 0.195, min(l, 0.12))

    # 'neuro': Wide, snarling, filter-swept Neurofunk Reese!
    p = t * f
    out = []
    for s in (-1, 1):
        raw = (saw(p * (1.0 + s * 0.016), f)
               + 0.92 * saw(p * (1.0 - s * 0.024) + 0.11, f)
               + 0.78 * saw(2.0 * p * (1.0 + s * 0.011), 2.0 * f)
               + 0.55 * pulse(p, f, 0.42 + 0.18 * sine(3.4 * t + s * 0.2)))
        raw = hardclip(raw, 2.85, 0.14)
        # Moving neuro notch/peak sweep!
        sw = 0.5 + 0.5 * sine(1.1 * m + 0.15 * s)
        z = filt(raw, 480.0, 'lowpass', 2) + bp(raw, 480.0, 2600.0, 2) * (0.65 + 1.35 * sw) + bp(raw, 2600.0, 8800.0, 2) * (0.55 + 0.90 * (1.0 - sw))
        out.append(tilt(bp(z, 105.0, 9200.0, 2), 1400.0, 1.0, 2.6))
    return level(np.column_stack(out) * env(t, l, 0.002, 0.016)[:, None], 0.210, min(l, 0.18))

@lru_cache(128)
def render_growl(n, l, a):
    """Sample-layered modern Neuro / Drumstep Growl (FL SFX Mech Growl + Crunchy Bass + FM Formant!)."""
    f = hz(n)
    t = tvec(l + 0.05)
    m = unit(t / max(1e-4, l))
    e = env(t, l, 0.001, 0.014)

    # Layer real FL Studio aggressive bass samples pitched to chord root!
    rate = np.clip(f / 55.0, 0.65, 1.80)
    src_name = 'SFX/FX Mech Growl.wav' if a in ('neuro_wub', 'yell') else 'SFX/SFX Crunchy Bass.wav'
    samp = samp_at(fl_mono(src_name), t, rate)

    # Paired phase-locked FM formant roar for harmonic tuning & vowel talk!
    spd = {'neuro_wub': 1.45, 'yell': 0.95, 'chew': 2.20, 'chop_growl': 1.80}.get(a, 1.5)
    jaw = unit(0.5 + 0.52 * sine(m * spd + 0.25))
    p = np.cumsum(f * (1.0 + 0.35 * decay(t * 95.0) - 0.10 * m ** 3)) / sr
    mod = sine(2.0 * p + (0.45 + 0.65 * jaw) * sine(4.0 * p))
    fm = hardclip(sine(p + (0.65 + 1.45 * jaw) * mod) + 0.55 * saw(2.0 * p, 2.0 * f), 3.6, 0.15)
    v1 = resonance(fm, 420.0, 3.8) * 1.1 + resonance(fm, 1080.0, 5.2)
    v2 = resonance(fm, 820.0, 4.0) * 1.1 + resonance(fm, 1950.0, 5.8)
    vowel = v2 * jaw + v1 * (1.0 - jaw)

    mix_g = hardclip(bp(samp, 120, 9800) * 1.20 + vowel * 2.45 + bp(fm, 120, 4200) * 0.50, 2.75, 0.14)
    mix_g = tilt(tilt(bp(mix_g, 115.0, 11800.0, 2), 310.0, 1.0, -2.6), 1450.0, 0.90, 3.0) * e * (0.58 + 0.56 * jaw)
    return level(wobble(mix_g, 0.46, 0.0048), 0.265, min(l, 0.20))

@lru_cache(128)
def render_metal(n, l, a):
    """Orchestral Hits, Brass Hits, Rave Stabs & Laser Zaps!"""
    t = tvec(max(l, 0.35))
    if a == 'orch_hit':
        src = read_audio(str(FL / 'Legacy/Instruments/Hits/HIT_Orch.wav'))
        rate = 2.0 ** ((n - 60.0) / 12.0)
        idx = t * sr * rate
        y = np.column_stack([np.interp(idx, np.arange(len(src)), src[:, c], right=0.0) for c in range(2)]).astype('f')
        y = tilt(hp(hardclip(y, 1.5, 0.05), 140.0, 2), 5600.0, 0.85, 2.6) * env(t, l, 0.001, 0.09)[:, None]
        return level(y, 0.24, min(l, 0.16), 5.5)
    if a == 'brass_hit':
        src = read_audio(str(FL / 'Legacy/Instruments/Hits/HIT_BrassTab.wav'))
        rate = 2.0 ** ((n - 60.0) / 12.0)
        idx = t * sr * rate
        y = np.column_stack([np.interp(idx, np.arange(len(src)), src[:, c], right=0.0) for c in range(2)]).astype('f')
        y = tilt(hp(hardclip(y, 1.7, 0.06), 150.0, 2), 4200.0, 0.90, 2.8) * env(t, l, 0.001, 0.08)[:, None]
        return level(y, 0.24, min(l, 0.15), 5.5)
    if a == 'rave_stab':
        src = read_audio(str(DIRT / 'stab/000_stab1.wav'))
        rate = 2.0 ** ((n - 60.0) / 12.0)
        idx = t * sr * rate
        y = np.column_stack([np.interp(idx, np.arange(len(src)), src[:, c], right=0.0) for c in range(2)]).astype('f')
        y = tilt(hp(hardclip(y, 1.8, 0.07), 180.0, 2), 6200.0, 0.85, 2.5) * env(t, l, 0.001, 0.07)[:, None]
        return level(y, 0.22, min(l, 0.14), 5.5)
    # REAL DJ VINYL SCRATCH ENGINE (擦碟 — Baby / Chirp / Drag / FL Real Turntable!)
    if a == 'scratch_baby':
        # Classic "wiki-wiki" forward-backward DJ jog-wheel scratch on real vocal + FL FX_Scratch!
        src_v = read_audio(str(DIRT / 'rave/AREUREADY.wav'))[round(sr * 0.06):round(sr * 0.65)]
        fl_sc = read_audio(str(FL / 'Legacy/FX/FX_Scratch.wav'))
        t_s = tvec(l)
        u = t_s / max(1e-4, l)
        # Authentic 2-cycle wiki-wiki turntable trajectory (forward-back-forward-back!)
        traj = 0.5 * (1.0 - np.cos(2.0 * np.pi * 2.0 * u)) * 0.65 + 0.18 * u
        idx = np.clip(traj * (len(src_v) - 1), 0, len(src_v) - 1)
        y1 = np.column_stack([np.interp(idx, np.arange(len(src_v)), src_v[:, c]) for c in range(2)]).astype('f')
        idx2 = np.linspace(0, len(fl_sc) - 1, len(t_s))
        y2 = np.column_stack([np.interp(idx2, np.arange(len(fl_sc)), fl_sc[:, c]) for c in range(2)]).astype('f')
        # DJ crossfader gate on scratch turnarounds for crisp rhythmic cut!
        fader = unit(np.abs(np.sin(2.0 * np.pi * 2.0 * u)) * 2.2)
        y = tilt(bp(hardclip(y1 * 0.95 + y2 * 0.85, 2.0, 0.08), 320.0, 9200.0, 2), 2600.0, 0.90, 3.0)
        y *= (fader * env(t_s, l * 0.94, 0.002, 0.015))[:, None]
        return level(y, 0.28, min(l, 0.14), 5.5)
    if a == 'scratch_chirp':
        # Razor-fast DJ Chirp / Transformer cut ("ch-ka-ch-ka"!)
        src_s = read_audio(str(DIRT / 'stab/000_stab1.wav'))[:round(sr * 0.40)]
        fl_sc = read_audio(str(FL / 'Legacy/FX/FLS_Scratch hit 120bpm.wav'))[:round(sr * 0.55)]
        t_s = tvec(l)
        u = t_s / max(1e-4, l)
        traj = np.abs(np.sin(np.pi * 3.0 * u)) * 0.85
        idx = np.clip(traj * (len(src_s) - 1), 0, len(src_s) - 1)
        y1 = np.column_stack([np.interp(idx, np.arange(len(src_s)), src_s[:, c]) for c in range(2)]).astype('f')
        idx2 = np.linspace(0, len(fl_sc) - 1, len(t_s))
        y2 = np.column_stack([np.interp(idx2, np.arange(len(fl_sc)), fl_sc[:, c]) for c in range(2)]).astype('f')
        # Fast transformer fader chops (6 cuts!)
        chop = (np.sin(2.0 * np.pi * 6.0 * u) > -0.15).astype('f')
        y = tilt(bp(hardclip(y1 * 0.80 + y2 * 1.05, 2.2, 0.08), 360.0, 9800.0, 2), 3100.0, 0.90, 2.8)
        y *= (chop * env(t_s, l * 0.94, 0.0015, 0.012))[:, None]
        return level(y, 0.28, min(l, 0.12), 5.5)
    if a == 'scratch_drag':
        # Heavy vinyl pull-back drag into Beat 1 / Beat 3!
        fl_sc = read_audio(str(FL / 'Legacy/FX/FLS_Scratch hit 80bpm.wav'))[:round(sr * 0.95)]
        t_s = tvec(l)
        u = t_s / max(1e-4, l)
        # Accelerating reverse vinyl rewind curve!
        idx = np.clip((1.0 - (u ** 1.65)) * (len(fl_sc) - 1), 0, len(fl_sc) - 1)
        y = np.column_stack([np.interp(idx, np.arange(len(fl_sc)), fl_sc[:, c]) for c in range(2)]).astype('f')
        y = tilt(bp(hardclip(y, 2.1, 0.08), 280.0, 8800.0, 2), 2200.0, 0.90, 3.0)
        y *= (unit(u * 3.0) * env(t_s, l * 0.95, 0.002, 0.015))[:, None]
        return level(y, 0.29, min(l, 0.18), 5.5)
    # 'laser': Razor Camellia FM pitch-dive laser zap!
    f_sw = 110.0 + 4800.0 * decay(t * (13.0 / max(0.08, l)))
    p = np.cumsum(f_sw) / sr
    sig = hardclip(sine(p + 1.9 * decay(t * 16.0) * sine(2.01 * p)) + 0.55 * saw(p, np.maximum(f_sw, 110.0)), 2.6, 0.12)
    sig = bp(sig, 180.0, 14800.0, 2) * env(t, l, 0.0003, 0.012)
    return level(wobble(sig, 0.52, 0.0045), 0.215, min(l, 0.09))

@lru_cache(128)
def render_acid(n, l, seed):
    """Authentic squelchy TB-303 Acid line!"""
    f = hz(n)
    t = tvec(l + 0.04)
    p = np.cumsum(f * (1.0 + (0.28 if seed % 2 else -0.22) * decay(t * 82.0))) / sr
    x = saw(p, f) + 0.28 * pulse(p, f, 0.42)
    bands = [resonance(x, fc, 5.4) for fc in (520.0, 1060.0, 1950.0, 3520.0, 5600.0)]
    sw = decay(t * 22.0) * (0.78 + 0.22 * (seed % 4))
    y = sum(bi * unit(1.0 - np.abs(sw * 3.4 - j)) for j, bi in enumerate(bands))
    y = hardclip(y * 2.8 + 0.42 * filt(x, 1500.0), 2.4, 0.14) * env(t, l, 0.0012, 0.014)
    return level(wobble(hp(y, 160.0, 2), 0.30, 0.0045), 0.115, min(l, 0.09))

# =============================================================================
# 5. REAL RAVE VOCAL HYPE (V) & FL STUDIO PRO TRANSITIONS / IMPACTS (X)
# =============================================================================
@lru_cache(16)
def render_vox(a, l):
    if a == 'are_you_ready':
        src = read_audio(str(DIRT / 'rave/AREUREADY.wav'))
        # Cleanly slice ONLY the razor-sharp "ARE YOU READY?!" shout (0.00s .. 0.83s), zero crowd roar!
        seg = src[:round(sr * 0.83)].copy()
        y = tilt(tilt(hp(seg, 280.0, 2), 520.0, 1.0, -2.5), 4800.0, 0.85, 3.6)
        y = hardclip(y, 1.70, 0.05)
        fade = round(sr * 0.045)
        y[-fade:] *= np.linspace(1.0, 0.0, fade, dtype='f')[:, None]
        # Add explosive ping-pong slap echo!
        out = np.zeros((len(y) + round(sr * 0.45), 2), dtype='f')
        out[:len(y)] += y
        q = round(2 * step)
        if len(y) + q < len(out):
            out[q:q + len(y)] += y[:, ::-1] * 0.34
        if len(y) + 2 * q < len(out):
            out[2 * q:2 * q + len(y)] += y * 0.14
        return level(out, 0.25, 0.40, 5.0)
    # 'give_it'
    src = read_audio(str(DIRT / 'rave/giveit.wav'))
    seg = src[:round(sr * 0.85)].copy()
    y = tilt(hp(hardclip(seg, 1.6, 0.05), 280.0, 2), 4600.0, 0.85, 3.0)
    fade = round(sr * 0.05)
    y[-fade:] *= np.linspace(1.0, 0.0, fade, dtype='f')[:, None]
    return level(y, 0.22, 0.35, 5.0)

@lru_cache(32)
def render_transit(a, l):
    riser_map = {
        'riser_overdrive': 'Risers/Riser Overdrive.wv',
        'riser_jetbike':   'Risers/Riser Jetbike.wv',
        'riser_takeoff':   'Risers/Riser Noise Takeoff.wv',
        'riser_storm':     'Risers/Riser Storm.wv',
        'riser_cymbal':    'Risers/Riser Cymbal.wv',
    }
    if a in riser_map:
        src = read_audio(str(FL / riser_map[a]))
        t = tvec(l)
        idx = np.linspace(0, len(src) - 1, len(t))
        y = np.column_stack([np.interp(idx, np.arange(len(src)), src[:, c]) for c in range(2)]).astype('f')
        m = t / max(1e-5, l)
        y = hp(y, 200.0, 2) * (m ** 1.35)[:, None] * unit((l - t) / 0.015)[:, None]
        return level(y, 0.115, l, 6.0)
    if a == 'spindown':
        src = read_audio(str(FL / 'SFX/FX Spin Down.wav'))
        t = tvec(l)
        idx = np.linspace(0, min(len(src) - 1, round(sr * 2.2)), len(t))
        y = np.column_stack([np.interp(idx, np.arange(len(src)), src[:, c]) for c in range(2)]).astype('f')
        y = bp(y, 90.0, 13000.0, 2) * env(t, l * 0.92, 0.004, 0.08)[:, None]
        return level(y, 0.145, min(l, 0.40), 6.0)
    if a == 'impact_explode':
        s1 = read_audio(str(FL / 'SFX/SFX Crush Explode.wav'))
        s2 = read_audio(str(FL / 'SFX/SFX Mega Sub.wav'))
        t = tvec(l)
        n_s = len(t)
        y1 = np.zeros((n_s, 2), dtype='f')
        y2 = np.zeros((n_s, 2), dtype='f')
        y1[:min(n_s, len(s1))] = s1[:min(n_s, len(s1))]
        y2[:min(n_s, len(s2))] = s2[:min(n_s, len(s2))]
        y = (0.80 * hp(y1, 145.0, 2) + 0.72 * filt(y2, 200.0, 'lowpass', 2)) * decay(t * 2.1)[:, None] * unit(t / 0.002)[:, None]
        return level(y, 0.20, 0.28, 6.0)
    # impact_sub
    s = read_audio(str(FL / 'SFX/SFX SubBass Drop.wav'))
    t = tvec(l)
    y = np.zeros((len(t), 2), dtype='f')
    y[:min(len(t), len(s))] = s[:min(len(t), len(s))]
    y = filt(y, 260.0, 'lowpass', 2) * unit(t / 0.002)[:, None] * unit((l - t) / 0.02)[:, None]
    return level(y, 0.18, min(l, 0.22), 5.5)

# =============================================================================
# 6. TRACK RENDERER
# =============================================================================
def render_track(k):
    if k == L:
        return render_hyperdrive_lead(events[L], violin_fn=lambda n, l: render_strings(n, l, 'lead_str'))

    x = np.zeros((total, 2), dtype='f')
    for j, e in enumerate(events[k]):
        st = round(e.t * step)
        l_sec = e.d * step / sr
        seed = j % 5
        if k == K:
            y = render_kick(e.a, l_sec)
        elif k == S:
            y = render_snare(e.a, l_sec, seed)
        elif k == H:
            y = render_hat(e.a, l_sec)
        elif k == J:
            y = render_break_slice(e.a, l_sec)
        elif k == U:
            y = render_sub(e.n, l_sec)
        elif k == RB:
            y = render_reese(e.n, l_sec, e.a)
        elif k == W:
            y = render_growl(e.n, l_sec, e.a)
        elif k == M:
            y = render_metal(e.n, l_sec, e.a)
        elif k == P:
            y = render_pulse(e.n, l_sec, e.a)
        elif k == G:
            y = render_piano(e.n, l_sec, e.a)
        elif k == B:
            y = render_crystal(e.n, l_sec)
        elif k == C:
            y = render_stack(e.n, l_sec, e.a, seed)
        elif k == A:
            y = render_strings(e.n, l_sec, e.a)
        elif k == Q:
            y = render_acid(e.n, l_sec, seed)
        elif k == V:
            y = render_vox(e.a, l_sec)
        elif k == X:
            y = render_transit(e.a, l_sec)
        else:
            continue
        en = min(total, st + len(y))
        if en > st:
            pan_g = np.sqrt([max(0.0, 1.0 - e.pan), max(0.0, 1.0 + e.pan)]).astype('f')
            x[st:en] += y[:en - st] * pan_g * e.v
    assert np.all(np.isfinite(x)), f'NaN/Inf in {k}'
    return x
