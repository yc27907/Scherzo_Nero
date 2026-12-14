"""PRISM PANIC X / HYPERDRIVE — Parallel 17-Stem Render, Surgical Mix, Sidechain & Mastering."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import time, sys, subprocess
import numpy as np
import soundfile as sf
from scipy import signal
from scipy.ndimage import uniform_filter1d, maximum_filter1d
from score_v10 import sr, bar, step, total, bars, tracks, K, S, H, J, U, RB, W, M, L, P, G, B, C, A, Q, V, X, events
from synth_v10 import render_track, tilt, hp, bp, filt, gain, db, unit, decay, tvec, FF

ROOT = Path(__file__).resolve().parents[1]
STEMS = ROOT / 'work' / 'Stems'
WORK = ROOT / 'work'
DELIV = ROOT / 'Delivery'




def stem_path(k):
    return STEMS / ('%02d_%s.wav' % (tracks.index(k) + 1, k))

def add_space(x, wet, dec, echo, tempo=0.5):
    rng = np.random.default_rng(10939)
    y = bp(x, 420.0, 9600.0, 2).astype('f')
    t = tvec(dec)
    for j in range(2):
        ir = bp(rng.standard_normal(len(t)), 400.0, 9400.0, 2)
        ir *= unit(t / 0.036) * decay(t * 6.0 / dec)
        ir[:720] = 0.0
        ir /= (np.linalg.norm(ir) + 1e-9)
        x[:, j] += wet * signal.oaconvolve(y[:, j], ir.astype('f'))[:len(y)]
    if echo > 0:
        for i, w in enumerate((1.0, 0.50, 0.24, 0.10)):
            q = round((i + 1) * tempo * step * 4)
            if q < len(x):
                x[q:] += y[:-q, ::-1 if i % 2 == 0 else 1] * (w * echo)
    return x

def make_sidechain(k):
    """Tier 1 (Kick) + Tier 2 (Snare) Sidechain Pumping Matrix — ZERO instrument crowding!"""
    # Kick sidechain controls: (depth, hold_s, release_s)
    k_ctrl = {
        U:  (0.99, 0.044, 0.048),
        RB: (0.94, 0.034, 0.062),
        W:  (0.80, 0.026, 0.050),
        M:  (0.50, 0.018, 0.040),
        A:  (0.62, 0.022, 0.072),
        C:  (0.94, 0.040, 0.095),
        J:  (0.58, 0.018, 0.045),
        G:  (0.36, 0.014, 0.042),
        L:  (0.38, 0.014, 0.038),
        P:  (0.60, 0.022, 0.052),
        Q:  (0.72, 0.028, 0.054),
        V:  (0.20, 0.014, 0.045),
        B:  (0.38, 0.018, 0.054),
        X:  (0.45, 0.024, 0.060),
    }
    d = np.ones(total, dtype='f')
    if k in k_ctrl:
        depth, h, r = k_ctrl[k]
        for e in events[K]:
            st = round(e.t * step)
            kind = e.a.split(':')[0]
            if kind in ('psy', 'sc'):
                hold = 0.036 if k == U else 0.018
                rel = 0.034 if k in (U, RB) else 0.044
            elif kind == 'step':
                # Ultra-tight short pocket matching our Short Low Step Kick!
                hold = 0.042 if k == U else 0.024
                rel = 0.038 if k in (U, RB, W) else 0.045
            elif kind in ('gab', 'zaag', 'jcore'):
                hold = 0.056 if k == U else (0.042 if k == RB else h)
                rel = r
            else:
                hold, rel = h, r
            ramp = min(st, round(0.0028 * sr))
            n_s = round((hold + rel) * sr)
            a = st - ramp
            if a + ramp + n_s > total:
                n_s = max(1, total - a - ramp)
            t = np.arange(-ramp, n_s, dtype='f') / sr
            g = 1.0 - depth * unit(1.0 + t / 0.0028) * (1.0 - unit((t - hold) / max(0.005, rel))) ** 1.45
            d[a:a + len(t)] = np.minimum(d[a:a + len(t)], g)

    # Tier 2: SNARE SIDECHAIN — Gunshot Snares cleanly duck backing tracks for razor drum clarity!
    s_ctrl = {
        C:  (0.56, 0.018, 0.055),
        J:  (0.62, 0.016, 0.042),
        RB: (0.48, 0.016, 0.048),
        W:  (0.48, 0.016, 0.046),
        P:  (0.52, 0.016, 0.048),
        A:  (0.38, 0.018, 0.058),
        Q:  (0.44, 0.016, 0.046),
        G:  (0.22, 0.012, 0.036),
    }
    if k in s_ctrl:
        s_dep, s_h, s_r = s_ctrl[k]
        for e in events[S]:
            if e.a in ('ghost', 'roll'):
                continue
            st = round(e.t * step)
            ramp = min(st, round(0.0022 * sr))
            n_s = round((s_h + s_r) * sr)
            a = st - ramp
            if a + ramp + n_s > total:
                n_s = max(1, total - a - ramp)
            t = np.arange(-ramp, n_s, dtype='f') / sr
            g = 1.0 - s_dep * unit(1.0 + t / 0.0022) * (1.0 - unit((t - s_h) / max(0.005, s_r))) ** 1.4
            d[a:a + len(t)] = np.minimum(d[a:a + len(t)], g)
    return d

def apply_vacuum_gates(x, k):
    """Surgical Pre-Drop Silence Pockets so 'ARE YOU READY?!' & Drum Fills EXPLODE!"""
    if k in (X, V, S, K):
        return
    pockets = [
        (31, 2.5, 13.3),  # Bar 31: Clean silence behind "ARE YOU READY?!" + snare fill into Drop 1A!
        (47, 13.5, 2.3),  # Bar 47 beat 4.5: Quick dramatic gravity-drop breath before Drop 1B Neuro!
        (63, 4.0, 11.8),  # Bar 63: Clean breath for FX Spin-Down into Emotional Piano Breakdown!
        (87, 2.5, 13.3),  # Bar 87: Clean silence behind "ARE YOU READY?!" + snare fill into Drop 2A!
    ]
    g = np.ones(total, dtype='f')
    for b, i, dur in pockets:
        l = round((16 * b + i) * step)
        n = round(dur * step)
        fi = min(n // 2, 420)
        fo = min(n // 2, 220)
        env_g = np.full(n, 0.01, dtype='f')
        env_g[:fi] = 0.01 + 0.99 * np.linspace(1.0, 0.0, fi)
        env_g[-fo:] = 0.01 + 0.99 * np.linspace(0.0, 1.0, fo)
        g[l:l + n] = np.minimum(g[l:l + n], env_g)
    x *= g[:, None]

def process_stem(k):
    t0 = time.time()
    x = render_track(k)

    # 1. Frequency slotting per instrument (carve 1.8kHz pocket in Stack & Breaks so Lead cuts like a diamond!)
    if k == H:
        x = tilt(x, 9800.0, 0.82, 1.5).astype('f')
    elif k == J:
        x = tilt(tilt(x, 1850.0, 1.10, -2.4), 9800.0, 0.82, 1.6).astype('f')
    elif k == K:
        x = tilt(tilt(x, 60.0, 0.85, 1.4), 2200.0, 0.90, 1.2).astype('f')
    elif k == G:
        # Pure Classical Concert Grand Piano (`Stage Grand`): natural woody warmth + concert hall clarity!
        x = tilt(tilt(x, 260.0, 0.85, 1.2), 2900.0, 0.90, 1.4).astype('f')
    elif k == P:
        x = tilt(tilt(x, 2400.0, 0.95, -1.6), 8600.0, 0.85, 1.8).astype('f')
    elif k == C:
        x = tilt(tilt(hp(x, 225.0, 2), 1850.0, 1.05, -2.8), 9600.0, 0.85, 2.0).astype('f')
    elif k == A:
        x = tilt(x, 1950.0, 1.10, -2.2).astype('f')
    elif k == U:
        # Keep sub foundation (<130Hz) rock-solid MONO while preserving PRISM/PEARL stereo shimmer (130Hz-1.45kHz)!
        lo_m = filt(x.mean(1), 130.0, 'lowpass', 2)
        hi_st = bp(x, 130.0, 1500.0, 2)
        x = (np.column_stack([lo_m, lo_m]) + hi_st * 1.15).astype('f')

    # 2. Stereo width shaping (sub stays pure mono; chords/piano/arps/strings shimmer wide!)
    if k in (P, A, C, G, RB, V, J):
        mid = x.mean(1)
        side = hp(x[:, 0] - mid, 220.0, 2)
        w_map = {P: 1.38, A: 1.24, C: 1.48, G: 1.22, RB: 0.92, V: 1.22, J: 1.18}
        side *= w_map[k]
        x = np.column_stack([mid + side, mid - side]).astype('f')

    # 3. Musical room/plate/delay space
    fx_map = {
        S: (0.11, 0.48, 0.0),
        H: (0.09, 0.48, 0.0),
        J: (0.08, 0.30, 0.0),
        M: (0.14, 0.65, 0.055),
        W: (0.09, 0.42, 0.035),
        P: (0.12, 0.68, 0.085),
        V: (0.16, 1.05, 0.08),
        B: (0.20, 1.25, 0.075),
        Q: (0.12, 0.72, 0.11),
        G: (0.26, 1.65, 0.060),
        C: (0.13, 0.98, 0.045),
        A: (0.20, 1.45, 0.0),
        X: (0.16, 1.35, 0.09),
    }
    if k in fx_map:
        x = add_space(x, *fx_map[k])

    # 4. Tier 1 (Kick) + Tier 2 (Snare) Sidechain Pumping (now includes Breaks J too!)
    if k not in (K, S, H):
        x *= make_sidechain(k)[:, None]

    # 5. Pre-drop vacuum gates
    apply_vacuum_gates(x, k)

    # 6. Section dynamic automation (Intro/Breakdown breathe; Drops EXPLODE; 16-bar Outro resolves gracefully!)
    points = {
        K: [(0, -2.0), (8, 1.2), (24, 0.6), (31, 1.4), (32, 3.0), (48, 3.2), (64, -4.0), (80, 0.8), (88, 2.8), (104, 3.0), (120, 3.6), (136, 2.4), (137, -10.0)],
        J: [(0, -2.0), (8, 1.0), (16, 1.4), (24, -0.4), (32, 1.6), (48, 1.8), (56, 2.2), (64, -4.0), (72, -1.0), (88, 1.0), (104, 1.8), (120, 2.2), (136, -6.0)],
        U: [(0, -2.0), (8, 1.0), (32, 2.2), (48, 2.6), (64, -3.0), (72, 0.0), (88, 2.4), (104, 2.4), (120, 2.8), (138, -6.0)],
        G: [(0, 1.2), (8, 0.6), (16, 0.8), (24, 1.0), (32, 1.4), (40, 1.4), (48, 0.8), (56, 1.0), (64, 2.0), (79, 2.0), (80, 1.0), (88, 1.2), (104, 1.6), (120, 1.8), (136, 2.0), (146, 2.4), (151, 2.4)],
        L: [(0, -2.0), (8, 1.2), (16, 1.6), (24, 1.2), (32, 2.2), (40, 2.4), (48, 2.4), (56, 2.2), (64, -2.0), (80, 1.4), (88, 2.0), (104, 2.4), (120, 2.8), (128, 3.0)],
        C: [(0, -1.0), (8, 0.4), (16, 1.0), (24, 0.8), (32, 1.8), (48, 1.4), (64, -2.0), (88, 1.2), (104, 2.0), (120, 2.4), (136, -4.0)],
        A: [(0, 0.8), (8, 0.2), (16, 0.8), (32, 1.2), (40, 1.4), (64, 1.4), (79, 1.6), (88, 0.8), (104, 1.4), (120, 1.8), (136, 1.4), (146, 1.2)],
    }
    if k in points:
        xx, yy = zip(*points[k])
        x *= gain(np.interp(np.arange(total) / bar, xx, yy))[:, None]

    # 7. FULL-BODIED PUNCHY STEM BALANCE: Massive 方砖 Kick SLAMS, Full Backing Roars, Classical Grand + Long Silky Lead Soar!
    leveldb = {
        K:  6.2,   # 01 Massive Square-Brick & Drumstep Kick (LOUD, HARD, CHEST-SLAMMING!)
        S:  3.6,   # 02 Snare (Gunshot Whip!)
        H:  2.2,   # 03 Hats / 909 Open Hats & Rides
        J:  2.4,   # 04 Breaks (REAL 252 BPM Chopped Amen & Jungle Breaks — clearly audible!)
        U:  2.6,   # 05 Pearl/Prism Sub (Heavy Club Low-End!)
        RB: 3.0,   # 06 Reese / Offbeat Reverse-Bass / Rolling Psy Bass
        W:  3.2,   # 07 Neuro / Drumstep Growl
        M:  2.6,   # 08 Orch & Brass Hits / Rave Stabs / DJ Vinyl Scratch Fills
        L:  3.2,   # 09 Lush Long Full-Bodied Silky Lead!
        P:  0.6,   # 10 Chiptune / Harpsichord Counter-Arps (audible sparkle!)
        G:  3.4,   # 11 88-Key Classical Concert Grand Piano (`Stage Grand`)
        B:  0.2,   # 12 Crystal Bell Sparkles
        C:  1.4,   # 13 Massive Supersaw Chord Wall (FULL & EUPHORIC — no longer buried!)
        A:  1.2,   # 14 MIXO Orchestral Strings + Choir (FULL & CINEMATIC!)
        Q:  1.6,   # 15 Squelchy TB-303 Acid
        V:  2.8,   # 16 Rave Vocal Hype ("ARE YOU READY?!")
        X:  1.4,   # 17 Pro Risers / Impacts / Spin-Down
    }
    x *= gain(leveldb[k]) * 0.22
    pk = float(abs(x).max())
    if pk >= 0.96:
        x *= 0.94 / pk

    out_p = stem_path(k)
    sf.write(out_p, x, sr, format='WAV', subtype='PCM_24')
    dt = time.time() - t0
    print(f'  [{tracks.index(k)+1:02d}] {k:8s} peak={abs(x).max():.3f} rms={db(x):6.2f} dB  ({dt:.1f}s)', flush=True)
    return k

def _env_follow(x, win_ms=28.0):
    w = max(16, round(sr * win_ms / 1000.0))
    return np.sqrt(np.maximum(1e-10, uniform_filter1d((x * x).mean(1), w))).astype('f')

def master_mix(drive=3.65):
    print('\nApplying Tier 3 & 4 Cross-Track Sidechain & Dynamic Spectral Ducking...', flush=True)
    stems_mem = {}
    for k in tracks:
        stems_mem[k], _ = sf.read(stem_path(k), dtype='float32')

    # Real-time sidechain detector envelopes for Hero Piano (G), Silky Lead (L), and DJ Scratches (M)!
    e_piano = _env_follow(stems_mem[G], 24.0)
    e_lead  = _env_follow(stems_mem[L], 20.0)
    e_scrat = _env_follow(stems_mem[M], 18.0)

    # Normalize detectors to 0..1 activity curves
    p_act = unit((e_piano - 0.025) / 0.16)
    l_act = unit((e_lead  - 0.020) / 0.14)
    m_act = unit((e_scrat - 0.025) / 0.16)

    # Tier 3: Gentle musical dynamic pocket (-2 dB max) so backing stays FULL & HUGE while Piano & Lead shine!
    hero_act = np.maximum(p_act * 0.85, l_act)
    stems_mem[C] *= (1.0 - 0.24 * hero_act)[:, None]
    stems_mem[A] *= (1.0 - 0.18 * hero_act)[:, None]
    stems_mem[P] *= (1.0 - 0.22 * hero_act)[:, None]
    stems_mem[Q] *= (1.0 - 0.18 * hero_act)[:, None]

    # Gentle upper-mid clarity pocket on Breaks & Reese so melody cuts cleanly without hollowing the mix!
    for dk, depth_s in [(J, 0.22), (RB, 0.20), (W, 0.16)]:
        mid_b = bp(stems_mem[dk], 1400.0, 4400.0, 2)
        stems_mem[dk] = (stems_mem[dk] - mid_b * (depth_s * hero_act)[:, None]).astype('f')

    # Tier 4: Vinyl Scratches & Hits gently duck Breaks during fills
    stems_mem[J]  *= (1.0 - 0.26 * m_act)[:, None]

    # Sum all sidechain-sculpted stems
    z = np.zeros((total, 2), dtype='f')
    for k in tracks:
        z += stems_mem[k]

    pk_sum = float(abs(z).max())
    print(f'Sidechained 17-stem sum: peak={pk_sum:.4f} ({20*np.log10(max(1e-6,pk_sum)):.2f} dBFS), rms={db(z):.2f} dB', flush=True)
    trim_g = (0.92 / pk_sum) if pk_sum > 0.94 else 1.0
    for k in tracks:
        sf.write(stem_path(k), stems_mem[k] * trim_g, sr, format='WAV', subtype='PCM_24')
    z *= trim_g

    sf.write(WORK / 'pre_master_sum.wav', z, sr, format='WAV', subtype='PCM_24')

    # MASTERING CHAIN: Clean punchy modern J-Core / Camellia / Hardcore boss-track polish!
    x = hp(z, 26.0, 3)
    for fc, q, dbg in [
        (52.0,   0.80,  1.45),   # Deep club sub punch
        (130.0,  0.90,  0.90),   # Kick/Snare chest slam
        (330.0,  0.95, -2.00),   # Surgical low-mid mud carve for razor clarity!
        (950.0,  1.05, -0.40),   # Open uncrowded mids
        (2850.0, 1.10, -1.00),   # Smooth anti-fatigue upper-mids
        (8200.0, 0.78,  1.45),   # Blazing crystal J-Core sheen
        (13500., 0.90,  1.75),   # Sparkling air
    ]:
        x = tilt(x, fc, q, dbg)

    # Wide crisp stereo excitement >135Hz (sub stays rock-solid mono!)
    mid = x.mean(1)
    side = hp(x[:, 0] - mid, 135.0, 2) * 1.14
    x = np.column_stack([mid + side, mid - side]).astype('f')

    # Dynamic section contour (Intro & Breakdown genuinely breathe -> Drops SLAM -> 16-bar Outro decays naturally!)
    b_pts = [
        0, 7.6, 8, 15.8, 16, 23.8, 24, 30.8, 31.2, 31.9,
        32, 39.8, 40, 47.8, 48, 55.8, 56, 63.2,
        64, 71.8, 72, 79.8, 80, 86.8, 87.2, 87.9,
        88, 95.8, 96, 103.8, 104, 117.8, 118, 119.8,
        120, 127.8, 128, 135.8, 136, 137.5, 144, 148, 151.9, 152,
    ]
    v_pts = [
        -2.6, -1.8, -0.2, 0.2, 0.4, 0.6, 0.0, 0.8, -0.2, 0.2,
         1.4,  1.4,  1.6, 1.5, 1.7, 1.6, 1.8, 1.4,
        -3.4, -2.8, -1.8, -0.8, 0.0, 0.8, -0.2, 0.2,
         1.6,  1.6,  1.8, 1.7, 1.6, 1.7, 1.2, 1.7,
         1.8,  1.8,  2.0, 2.0, 0.8, -2.2, -3.2, -4.4, -6.8, -12.0,
    ]
    x *= gain(np.interp(np.arange(total) / bar, b_pts, v_pts))[:, None]

    # Bus Glue Compressor (preserves explosive transient crest!)
    pwr = np.sqrt(np.maximum(1e-9, uniform_filter1d((x * x).mean(1), 4200)))
    comp = np.maximum(1.0, pwr / 0.115) ** -0.26
    x *= comp[:, None] * drive

    # Smooth micro fade-in & LONG 4-bar natural acoustic tail fade-out (ZERO abrupt cutoff!)
    x[:60] *= np.linspace(0.0, 1.0, 60, dtype='f')[:, None]
    tail_n = bar * 4
    x[-tail_n:] *= (np.maximum(0.0, np.cos(np.linspace(0.0, np.pi / 2.0, tail_n, dtype='f'))) ** 1.6)[:, None]

    # 2x Oversampled Clean Bus Clipper + Transparent Lookahead True-Peak Limiter!
    y = signal.resample_poly(x, 2, 1, axis=0)
    y /= np.power(1.0 + (np.abs(y) / 1.04) ** 4.8, 1.0 / 4.8)
    pk_env = maximum_filter1d(np.max(np.abs(y), axis=1), size=1100, origin=200)
    g = np.minimum(1.0, 0.945 / np.maximum(0.01, pk_env))
    g = uniform_filter1d(uniform_filter1d(g, 240), 200)
    y = signal.resample_poly(y * g[:, None], 1, 2, axis=0)[:total].astype('f')

    # 4x Inter-Sample Peak guard (ceiling <= -0.5 dBFS!)
    p2 = maximum_filter1d(np.max(np.abs(y), axis=1), size=140, origin=35)
    g2 = uniform_filter1d(np.minimum(1.0, 0.920 / np.maximum(0.01, p2)), 42)
    y = np.clip(y * g2[:, None], -0.935, 0.935)
    isp = max(float(np.abs(signal.resample_poly(y[i:i + 441000], 4, 1, axis=0, padtype='line')).max())
              for i in range(0, len(y), 441000))
    if isp > 0.935:
        y *= (0.935 / isp)

    print(f'\nMaster True Peak: {20*np.log10(min(isp, 0.935)):.2f} dBFS | Overall RMS: {db(y):.2f} dB | Limiting pct: {np.round(np.percentile(20*np.log10(g), [0, 5, 50, 90]), 2)}')

    master_f32 = WORK / 'master_v10.wav'
    sf.write(master_f32, y, sr, format='WAV', subtype='FLOAT')

    wav24 = DELIV / 'PRISM_PANIC_X_HYPERDRIVE_24.wav'
    mp3 = DELIV / 'PRISM_PANIC_X_HYPERDRIVE.mp3'
    meta = [
        '-metadata', 'title=PRISM PANIC X / HYPERDRIVE',
        '-metadata', 'genre=J-Core / Artcore / Neurofunk / Hi-Tech / Speedcore',
        '-metadata', 'comment=252 BPM (126 BPM Half-Time). Classical Stage Grand Piano, Lush Silky Lead, Massive Square-Brick Kicks & Native Sidechain.',
    ]
    subprocess.run([FF, '-hide_banner', '-loglevel', 'error', '-y', '-i', str(master_f32),
                    *meta, '-af', 'aresample=osf=s32:dither_method=triangular_hp:output_sample_bits=24',
                    '-c:a', 'pcm_s24le', str(wav24)], check=True)
    subprocess.run([FF, '-hide_banner', '-loglevel', 'error', '-y', '-i', str(master_f32),
                    *meta, '-b:a', '320k', str(mp3)], check=True)

    # Section-by-section intensity & crest audit
    audit_secs = [
        ('Intro(0-7)',         0,   8),
        ('DnB-Rush-1(8-15)',   8,  16),
        ('DnB-Rush-2(16-23)', 16,  24),
        ('Build1(24-31)',     24,  32),
        ('Drop1A-JC(32-47)',  32,  48),
        ('Drop1B-HT(48-55)',  48,  56),
        ('Drop1B-NF(56-63)',  56,  64),
        ('Break1(64-71)',     64,  72),
        ('Break2(72-79)',     72,  80),
        ('Build2(80-87)',     80,  88),
        ('Drop2A-Psy(88-95)', 88,  96),
        ('Drop2A-Trp(96-103)',96, 104),
        ('Drop2B-OD(104-119)',104,120),
        ('Boss-Gm(120-127)',  120,128),
        ('Speedcore(128-135)',128,136),
        ('Outro1(136-143)',    136,144),
        ('Outro2(144-151)',    144,152),
    ]
    print('\n--- Section RMS (dB) & Peak (dBFS) Audit ---')
    for name, b0, b1 in audit_secs:
        seg = y[b0 * bar:b1 * bar]
        rv = db(seg)
        pv = 20.0 * np.log10(max(1e-6, float(np.abs(seg).max())))
        print(f'  {name:20s} RMS={rv:6.2f} dB  Peak={pv:5.2f} dBFS  Crest={pv - rv:5.2f} dB')
    print(f'\nWrote: {wav24.name} & {mp3.name}')

def main():
    t0 = time.time()
    only = [a for a in sys.argv[1:] if a != 'master_only']
    if 'master_only' not in sys.argv:
        targets = only if only else tracks
        print(f'Rendering {len(targets)} stems at 252 BPM ({bars} bars, {total/sr:.1f}s)...', flush=True)
        with ProcessPoolExecutor(6) as ex:
            list(ex.map(process_stem, targets))
    master_mix()
    print(f'Total elapsed: {time.time() - t0:.1f}s')

if __name__ == '__main__':
    main()
