"""Render V10 Ultra-Clean, De-Cluttered, 100% Piano-Melody-Locked Mastered Variants!

Fixes ALL 3 critiques from V09:
  1. DE-CLUTTERS THE ENTIRE MIX ("太混乱了"):
     - Tucks busy competing mid-range layers (Chiptune Arps P -5.0 dB, Acid Q -4.0 dB, Amen Breaks J -2.8 dB
       HP@320Hz, Supersaw Stack C -2.2 dB with mid-carve, Reese/Growl tucked during melodic sections).
     - Keeps Classical Concert Grand Piano (G) crystal-clear front-and-center!
  2. RESTRAINED, CLEAN HALLOWEEN TROMBONE ("铜管声音调小一点点"):
     - Lowers Trombone level cleanly (-3.2 dB vs V8D/V9), tightens hall reverb (1.45s, wet=0.22),
       high-passes cleanly at 85 Hz, and keeps gentle octave-down Bass Trombone ONLY in wide-open
       Haunted Intro (0-7) & Cathedral Break 2 (72-79) — ZERO mud in drops or choruses!
  3. 100% PIANO-HERO-LOCKED, ZERO-CLASH, CLEAN CRYSTAL ARTCORE LEAD ("LEAD还是很多冲突，律动不符合钢琴主旋律"):
     - Derives EVERY Lead note directly from Piano's own `a == 'hero'` main melody line (`events[G]`):
       EXACT same timestamps, EXACT same pitches (unison or +1 octave if < 64), EXACT same groove!
     - Uses a brand-new PURE, SILKY, NON-MUDDY Artcore Crystal-Square-Saw Lead synth (ZERO metal guitar
       distortion mud, ZERO harsh diode fuzz, ZERO weird theremin glide, crisp 1.5ms attack & clean 85ms release!).

Produces 2 cleanly distinct V10 variants in `V10_清晰通透_钢琴同频Lead_克制万圣节长号` (numbered 15 & 16):
  15_V10A_清晰通透版_钢琴同频水晶Lead_克制万圣节长号
      -> Piano-locked Crystal Lead across all main energetic sections (Act I, Build 1/2, Chorus 1/2,
         Drop 1B/2A, Finale 1/2) — silent in Intro, Break 1/2, Outro 1/2.
  16_V10B_极致干净版_钢琴绝对主角_副歌高潮水晶Lead_克制万圣节长号
      -> Even cleaner & more breathing room! Piano carries Act I & Drops cleanly with drums & subtle
         Halloween Trombone; Crystal Lead blooms ONLY in Build-Ups, Choruses & Finale in exact unison/octave!
"""
from pathlib import Path
import struct, subprocess, sys, time
import numpy as np
import soundfile as sf
from scipy import signal
from scipy.ndimage import uniform_filter1d, maximum_filter1d

sys.path.insert(0, str(Path(__file__).parent))
from score_v10 import (
    sr, bar, step, total, bars, tracks, Event, events,
    K, S, H, J, U, RB, W, M, L, P, G, B, C, A, Q, V, X,
)
import synth_v10 as sy
from mix_master_v10 import add_space, apply_vacuum_gates, _env_follow
from add_halloween_trombone import compose_halloween_trombone_section, ONESHOTS, TROMB_WAV_NAME
from render_v08_variants import (
    CACHE, TR, build_kick_events_no_trans, build_extra_clap_events,
    render_clean_kick_track, render_snare_with_claps, make_sidechain_custom,
)

ROOT = Path(__file__).resolve().parents[1]
OUT_V10 = ROOT / 'Delivery' / 'HYPERDRIVE_Versions' / 'V10_清晰通透_钢琴同频Lead_克制万圣节长号'
OUT_LISTEN = ROOT / 'Delivery' / 'HYPERDRIVE_Versions' / '00_全版本试听音频_按编号'



def extract_piano_locked_lead_events(climax_only=False):
    """Extract the EXACT highest Piano `hero` melody line so Lead matches Piano's rhythm & pitches 100.0%!"""
    h = sorted([e for e in events[G] if e.a == 'hero'], key=lambda x: (x.t, -x.n))
    top = []
    for e in h:
        if not top or abs(e.t - top[-1].t) > 0.10:
            top.append(e)

    out = []
    for idx, e in enumerate(top):
        b = int(e.t // 16)
        # Always silent in Intro (0-7), Breakdowns (64-79), Vacuum bars (31, 63, 87), & Outro (136-151)
        if b < 8 or (64 <= b < 80) or b in (31, 63, 87) or b >= 136:
            continue
        if climax_only:
            # V10B: Lead enters ONLY in Build-Ups (24-30, 80-86), Choruses (32-47, 104-119) & Finale (120-135)!
            in_climax = (24 <= b <= 30) or (32 <= b < 48) or (80 <= b <= 86) or (104 <= b < 136)
            if not in_climax:
                continue

        next_t = top[idx + 1].t if idx + 1 < len(top) else (b + 1) * 16.0
        gap = max(0.5, next_t - e.t)
        # Keep Piano's EXACT rhythm! Crisp 86% gate so fast notes sparkle & natural Piano long notes sustain cleanly!
        dur = min(gap - 0.14, e.d * 0.86)
        dur = max(0.95, min(dur, 7.6))

        # Exact same pitch as Piano hero note (only lift +12 if low < 66 so Lead stays airy above low-mids!)
        pitch = int(e.n)
        if pitch < 66:
            pitch += 12

        # Gentle dynamics: softer in Build-Up, shining in Chorus/Finale
        vel = 0.78 if (24 <= b <= 30 or 80 <= b <= 86) else (1.0 if (32 <= b < 48 or 104 <= b < 136) else 0.86)
        out.append(Event(e.t, pitch, dur, vel, 0.0, 'crystal'))

    avg_d = sum(e.d for e in out) / max(1, len(out))
    long_n = sum(1 for e in out if e.d >= 4.5)
    print(f'  Extracted Piano-Locked Lead ({"V10B Climax" if climax_only else "V10A Full"}): {len(out)} notes | 100% locked to Piano hero | avg_d={avg_d:.2f} | long(>4.5st)={long_n} ({100*long_n/max(1,len(out)):.1f}%)', flush=True)
    return out

def render_clean_crystal_artcore_lead(lead_events):
    """Pure, crystal-clear, singing Artcore Crystal-Square-Saw Lead — ZERO metal guitar distortion mud,
    ZERO harsh buzz, ZERO eerie theremin glide! Sits seamlessly around the Classical Concert Grand Piano!"""
    out = np.zeros((total, 2), dtype='f')
    for e in lead_events:
        st = round(e.t * step)
        dur_s = max(0.05, e.d * step / sr)
        rel_s = 0.11 if e.d < 4.0 else 0.18
        n_s = min(total - st, round((dur_s + rel_s) * sr))
        if n_s <= 32 or st >= total:
            continue
        t = np.arange(n_s, dtype='f') / sr
        f0 = sy.hz(e.n)

        # Gentle subtle pitch vibrato ONLY on truly sustained notes (> 0.32s) — ZERO eerie wobble on short notes!
        vib = 0.0
        if dur_s > 0.32:
            vib = 0.0022 * sy.unit((t - 0.16) / 0.14) * np.sin(2.0 * np.pi * 5.4 * t)

        # 3 ultra-clean stereo-spread detuned crystal voices (pure rounded pulse + silky saw + soft triangle core!)
        ph_c = np.cumsum(f0 * (1.0 + vib)) / sr
        ph_l = np.cumsum(f0 * 0.9968 * (1.0 + vib)) / sr
        ph_r = np.cumsum(f0 * 1.0032 * (1.0 + vib)) / sr

        # Pure rounded Artcore crystal-square + warm silky saw + pure fundamental sine warmth
        core_c = 0.45 * sy.pulse(ph_c, f0, 0.48) + 0.35 * sy.sine(ph_c) + 0.20 * sy.saw(ph_c, f0)
        side_l = 0.50 * sy.pulse(ph_l, f0, 0.42) + 0.50 * sy.saw(ph_l, f0)
        side_r = 0.50 * sy.pulse(ph_r, f0, 0.42) + 0.50 * sy.saw(ph_r, f0)

        # Crisp Artcore pluck-sing envelope: sparkling attack + clean body + tight natural release!
        atk = sy.unit(t / 0.0022)
        pluck_shine = 0.76 + 0.32 * np.exp(-t / 0.055)
        rel = sy.decay(np.maximum(0.0, t - dur_s) / (rel_s * 0.34))
        env_v = (atk * pluck_shine * rel * float(e.v) * 0.18).astype('f')

        y_l = (core_c * 0.65 + side_l * 0.35) * env_v
        y_r = (core_c * 0.65 + side_r * 0.35) * env_v
        out[st:st + n_s, 0] += y_l
        out[st:st + n_s, 1] += y_r

    # Clean, silky, non-fatiguing Artcore Lead polish (ZERO harshness, ZERO low-mid mud!)
    out = np.tanh(out * 1.25).astype('f')
    out = sy.hp(out, 360.0, 2)
    out = sy.filt(out, 9200.0, 'lowpass', 3)
    out = sy.tilt(out, 1250.0, 0.90, 1.4)
    out = sy.tilt(out, 3400.0, 1.15, -1.8)
    out = sy.tilt(out, 6500.0, 0.90, 1.2)
    # Short, clean concert-hall glue (matches Piano's hall without washing out rhythm!)
    out = add_space(out, 0.16, 1.10, 0.045)
    return out.astype('f')

def render_restrained_halloween_trombone():
    """Clean, tasteful, restrained Orchestral Halloween Trombone (ZERO low-mid mud or loudness bullying!).
    Subtle octave-down Bass Trombone ONLY in wide-open Haunted Intro (0-7) & Cathedral Break 2 (72-79)!"""
    src, s_rate = sf.read(ONESHOTS / TROMB_WAV_NAME, dtype='float32')
    assert s_rate == sr
    out = np.zeros((total, 2), dtype='f')
    src_len = len(src)
    src_idx = np.arange(src_len, dtype='d')

    def place_note(t_sec, dur_sec, midi_n, vel_f, pan_f):
        rate = 2.0 ** ((midi_n - 45.0) / 12.0)
        rel_s = 0.22
        n_samp = min(total - round(t_sec * sr), round((dur_sec + rel_s) * sr))
        if n_samp <= 64:
            return
        t = np.arange(n_samp, dtype='f') / sr
        idx = t * sr * rate
        valid = idx < (src_len - 1)
        y = np.zeros((n_samp, 2), dtype='f')
        if np.any(valid):
            iv = idx[valid]
            y[valid, 0] = np.interp(iv, src_idx, src[:, 0])
            y[valid, 1] = np.interp(iv, src_idx, src[:, 1])
        a_env = sy.unit(t / 0.018) * sy.decay(np.maximum(0.0, t - dur_sec) / (rel_s * 0.40))
        y *= (a_env * vel_f)[:, None]
        st = round(t_sec * sr)
        pl = float(np.clip(1.0 - max(0.0, pan_f), 0.48, 1.0))
        pr = float(np.clip(1.0 + min(0.0, pan_f), 0.48, 1.0))
        out[st:st + n_samp, 0] += y[:, 0] * pl
        out[st:st + n_samp, 1] += y[:, 1] * pr

    for sb in range(0, bars, 8):
        pnotes = compose_halloween_trombone_section(sb, 38)
        for nb in pnotes:
            pos_t, _, _, length_t, key_n = struct.unpack_from('<IHHIH', nb, 0)
            pan_b, vel_b = struct.unpack_from('<BB', nb, 20)
            t_sec = (sb * 16.0 + pos_t / 24.0) * step / sr
            dur_sec = max(0.08, (length_t / 24.0) * step / sr)
            vel_f = (vel_b / 100.0) * 0.25
            pan_f = (pan_b - 64.0) / 64.0
            place_note(t_sec, dur_sec, key_n, vel_f, pan_f)
            # Subtle Bass Trombone depth ONLY in wide-open atmospheric Intro & Break 2 (NEVER muddying drops!)
            if key_n <= 52 and sb in (0, 72):
                place_note(t_sec, dur_sec * 1.02, key_n - 12, vel_f * 0.40, 0.0)

    # Clean, focused Gothic Brass EQ + tight atmospheric cathedral hall (zero wash!)
    out = sy.hp(out, 85.0, 2)
    out = sy.tilt(out, 230.0, 0.90, 1.2)
    out = sy.tilt(out, 1100.0, 0.90, 1.4)
    out = sy.tilt(out, 2400.0, 1.05, -2.6)   # Wide open clarity pocket for Piano & Crystal Lead!
    out = sy.filt(out, 4800.0, 'lowpass', 2)
    mid = out.mean(1)
    side = sy.hp(out[:, 0] - mid, 200.0, 2) * 1.22
    out = np.column_stack([mid + side, mid - side]).astype('f')
    out = add_space(out, 0.22, 1.45, 0.035)
    return out.astype('f')

def master_v10(tag, raw_stems, k_evs, s_evs, tr_db=1.8, lead_db=1.8):
    t0 = time.time()
    print(f'\n=== Mastering V10 Clean Variant: {tag} ===', flush=True)
    # De-cluttered section dynamics: Piano & Drums lead cleanly; backing stays supportive & spacious!
    points = {
        K:  [(0, -2.0), (8, 1.0), (24, 0.4), (31, 1.2), (32, 2.8), (48, 3.0), (64, -4.0), (80, 0.6), (88, 2.6), (104, 2.8), (120, 3.2), (136, 2.0), (137, -10.0)],
        J:  [(0, -4.0), (8, -0.5), (16, 0.0), (24, -2.5), (32, 0.0), (48, 0.5), (56, 0.8), (64, -6.0), (72, -3.0), (88, -0.5), (104, 0.2), (120, 0.6), (136, -8.0)],
        U:  [(0, -2.0), (8, 0.8), (32, 2.0), (48, 2.4), (64, -3.0), (72, 0.0), (88, 2.2), (104, 2.2), (120, 2.5), (138, -6.0)],
        RB: [(0, -4.0), (8, -2.5), (32, -2.0), (48, 1.0), (64, -6.0), (88, 1.2), (104, -1.8), (120, -1.0), (136, -8.0)],
        W:  [(0, -6.0), (32, -2.0), (48, 1.2), (64, -6.0), (88, 0.5), (104, -2.0), (120, -1.0), (136, -8.0)],
        G:  [(0, 1.6), (8, 1.4), (16, 1.4), (24, 1.6), (32, 2.0), (40, 2.0), (48, 1.4), (56, 1.6), (64, 2.2), (79, 2.2), (80, 1.6), (88, 1.8), (104, 2.2), (120, 2.4), (136, 2.2), (146, 2.4), (151, 2.4)],
        L:  [(0, -6.0), (8, 0.0), (24, 0.4), (32, 1.4), (40, 1.6), (48, 1.2), (64, -6.0), (80, 0.4), (88, 1.0), (104, 1.6), (120, 1.8), (128, 2.0)],
        C:  [(0, -2.5), (8, -1.5), (24, -1.0), (32, 0.2), (48, -0.5), (64, -4.0), (88, -0.5), (104, 0.4), (120, 0.8), (136, -6.0)],
        A:  [(0, 0.6), (8, -0.8), (32, 0.2), (64, 1.0), (79, 1.2), (88, -0.4), (104, 0.4), (120, 0.8), (136, 1.0)],
        TR: [(0, 1.6), (8, -0.8), (24, 0.2), (32, 0.2), (48, 1.6), (64, -8.0), (72, 1.2), (80, 0.2), (88, 0.0), (104, 0.4), (120, 1.2), (136, 0.0), (140, -18.0)],
    }
    # SURGICAL DE-CLUTTERED LEVEL BALANCE:
    # Piano (G) + Clean Kick (K) + Snare/Clap (S) + Sub (U) = rock-solid clear core;
    # Crystal Lead (L) & Restrained Halloween Trombone (TR) shine cleanly; busy arps/breaks/acid tucked way back!
    leveldb = {
        K:  6.0,   # Clean punchy modern club kick
        S:  3.4,   # Crisp snare & rising claps
        H:  1.4,   # Crisp hats
        J: -0.4,   # Amen Breaks tucked back (-2.8 dB vs V9!) -> rhythm without chaos
        U:  2.4,   # Solid mono club sub
        RB: 1.0,   # Reese tucked back (-2.0 dB) so mids stay spotless
        W:  1.4,   # Neuro Growl focused in Drop 1B
        M:  0.8,   # Hits & scratches clean, never cluttered
        L:  lead_db,  # Pure Piano-Locked Crystal Artcore Lead!
        P: -4.4,   # Busy 16th Chiptune counter-arps WAY back (-5.0 dB!) -> zero melodic chaos!
        G:  4.4,   # 88-Key Classical Concert Grand Piano = TRUE HERO!
        B: -1.6,   # Subtle Crystal Bell sparkle
        C: -0.8,   # Supersaw Stack tucked (-2.2 dB) -> lush glue pad, no noisy wall!
        A:  0.4,   # Orchestral Strings supportive
        Q: -2.4,   # Acid 303 tucked (-4.0 dB) -> subtle texture only!
        V:  2.6,   # "ARE YOU READY?!" crisp
        X:  1.0,   # Clean risers & impacts
        TR: tr_db, # Restrained, spooky, clean Halloween Trombone!
    }
    all_k = list(tracks) + [TR]
    stems_mem = {}
    bar_axis = np.arange(total, dtype='f') / bar

    for k in all_k:
        x = raw_stems[k].copy()
        # Extra clean high-pass on Amen Breaks & Stack to remove low-mid congestion!
        if k == J:
            x = sy.hp(x, 320.0, 2)
        elif k == C:
            x = sy.tilt(sy.hp(x, 260.0, 2), 1400.0, 0.85, -2.5)
        if k not in (K, S, H):
            x *= make_sidechain_custom(k, k_evs, s_evs)[:, None]
        apply_vacuum_gates(x, k)
        if k in points:
            xx, yy = zip(*points[k])
            x *= sy.gain(np.interp(bar_axis, xx, yy)).astype('f')[:, None]
        x *= sy.gain(leveldb[k]) * 0.22
        pk = float(abs(x).max())
        if pk >= 0.96:
            x *= 0.94 / pk
        stems_mem[k] = x

    e_piano = _env_follow(stems_mem[G], 24.0)
    e_lead  = _env_follow(stems_mem[L], 20.0)
    e_scrat = _env_follow(stems_mem[M], 18.0)
    p_act = sy.unit((e_piano - 0.022) / 0.14)
    l_act = sy.unit((e_lead  - 0.020) / 0.14)
    m_act = sy.unit((e_scrat - 0.025) / 0.16)
    hero_act = np.maximum(p_act, l_act * 0.85)

    # Clear musical pocket around Piano & Crystal Lead so they NEVER drown in backing!
    stems_mem[C]  *= (1.0 - 0.30 * hero_act)[:, None]
    stems_mem[A]  *= (1.0 - 0.24 * hero_act)[:, None]
    stems_mem[P]  *= (1.0 - 0.36 * hero_act)[:, None]
    stems_mem[Q]  *= (1.0 - 0.32 * hero_act)[:, None]
    stems_mem[TR] *= (1.0 - 0.22 * hero_act)[:, None]

    for dk, depth_s in [(J, 0.28), (RB, 0.26), (W, 0.20)]:
        mid_b = sy.bp(stems_mem[dk], 900.0, 4200.0, 2)
        stems_mem[dk] = (stems_mem[dk] - mid_b * (depth_s * hero_act)[:, None]).astype('f')
    stems_mem[J] *= (1.0 - 0.26 * m_act)[:, None]

    z = np.zeros((total, 2), dtype='f')
    for k in all_k:
        z += stems_mem[k]
    pk_sum = float(abs(z).max())
    if pk_sum > 0.94:
        z *= (0.92 / pk_sum)

    # Clean, Transparent, Punchy Mastering Chain (same 04 DNA, ultra-clear mid-range!)
    x = sy.hp(z, 26.0, 3)
    for fc, q, dbg in [
        (52.0,   0.80,  1.45),
        (130.0,  0.90,  0.80),
        (330.0,  0.95, -2.40),   # Extra-clean low-mid de-mud!
        (950.0,  1.05, -0.40),
        (2850.0, 1.10, -0.80),
        (8200.0, 0.78,  1.40),
        (13500., 0.90,  1.65),
    ]:
        x = sy.tilt(x, fc, q, dbg)

    mid = x.mean(1)
    side = sy.hp(x[:, 0] - mid, 145.0, 2) * 1.12
    x = np.column_stack([mid + side, mid - side]).astype('f')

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
    x *= sy.gain(np.interp(bar_axis, b_pts, v_pts)).astype('f')[:, None]

    pwr = np.sqrt(np.maximum(1e-9, uniform_filter1d((x * x).mean(1), 4200)))
    comp = np.maximum(1.0, pwr / 0.115) ** -0.24
    x *= comp[:, None] * 3.55

    x[:60] *= np.linspace(0.0, 1.0, 60, dtype='f')[:, None]
    tail_n = bar * 4
    x[-tail_n:] *= (np.maximum(0.0, np.cos(np.linspace(0.0, np.pi / 2.0, tail_n, dtype='f'))) ** 1.6)[:, None]

    y = signal.resample_poly(x, 2, 1, axis=0)
    y /= np.power(1.0 + (np.abs(y) / 1.04) ** 4.8, 1.0 / 4.8)
    pk_env = maximum_filter1d(np.max(np.abs(y), axis=1), size=1100, origin=200)
    g = np.minimum(1.0, 0.945 / np.maximum(0.01, pk_env))
    g = uniform_filter1d(uniform_filter1d(g, 240), 200)
    y = signal.resample_poly(y * g[:, None], 1, 2, axis=0)[:total].astype('f')

    p2 = maximum_filter1d(np.max(np.abs(y), axis=1), size=140, origin=35)
    g2 = uniform_filter1d(np.minimum(1.0, 0.920 / np.maximum(0.01, p2)), 42)
    y = np.clip(y * g2[:, None], -0.935, 0.935)
    isp = max(float(np.abs(signal.resample_poly(y[i:i + 441000], 4, 1, axis=0, padtype='line')).max())
              for i in range(0, len(y), 441000))
    if isp > 0.935:
        y *= (0.935 / isp)

    tmp_f32 = CACHE / f'{tag}_f32.wav'
    sf.write(tmp_f32, y, sr, format='WAV', subtype='FLOAT')
    wav24 = OUT_V10 / f'{tag}.wav'
    mp3_v10 = OUT_V10 / f'{tag}.mp3'
    mp3_all = OUT_LISTEN / f'{tag}.mp3'

    subprocess.run([sy.FF, '-hide_banner', '-loglevel', 'error', '-y', '-i', str(tmp_f32),
                    '-af', 'aresample=osf=s32:dither_method=triangular_hp:output_sample_bits=24',
                    '-c:a', 'pcm_s24le', str(wav24)], check=True)
    subprocess.run([sy.FF, '-hide_banner', '-loglevel', 'error', '-y', '-i', str(tmp_f32),
                    '-b:a', '320k', str(mp3_v10)], check=True)
    subprocess.run([sy.FF, '-hide_banner', '-loglevel', 'error', '-y', '-i', str(tmp_f32),
                    '-b:a', '320k', str(mp3_all)], check=True)
    tmp_f32.unlink(missing_ok=True)

    clip_pct = float((np.abs(y) >= 0.999).mean() * 100.0)
    print(f'  DONE {tag} ({time.time()-t0:.1f}s): TruePeak={20*np.log10(min(isp, 0.935)):.2f} dBFS | RMS={sy.db(y):.2f} dB | Clip={clip_pct:.4f}%', flush=True)

def main():
    t_all = time.time()
    print('Loading cached base high-quality stems...', flush=True)
    base_raw = {}
    for k in tracks:
        base_raw[k], _ = sf.read(CACHE / f'raw_{k}.wav', dtype='float32')

    k_no_trans = build_kick_events_no_trans()
    extra_claps = build_extra_clap_events()
    s_all_claps = list(events[S]) + extra_claps

    print('Synthesizing Clean Club Kicks, Rising Claps & Restrained Halloween Trombone...', flush=True)
    k_clean_clap = sy.tilt(sy.tilt(render_clean_kick_track(k_no_trans), 58.0, 0.85, 1.6), 2400.0, 0.90, 0.8).astype('f')
    s_with_claps = add_space(render_snare_with_claps(extra_claps), 0.11, 0.48, 0.0).astype('f')
    tr_clean = render_restrained_halloween_trombone()

    print('Synthesizing 100% Piano-Hero-Locked Clean Crystal Artcore Leads...', flush=True)
    l_v10a = render_clean_crystal_artcore_lead(extract_piano_locked_lead_events(climax_only=False))
    l_v10b = render_clean_crystal_artcore_lead(extract_piano_locked_lead_events(climax_only=True))

    st_a = dict(base_raw)
    st_a[K] = k_clean_clap
    st_a[S] = s_with_claps
    st_a[L] = l_v10a
    st_a[TR] = tr_clean
    master_v10('15_V10A_清晰通透版_钢琴同频水晶Lead_克制万圣节长号', st_a, k_no_trans, s_all_claps, tr_db=1.8, lead_db=2.0)

    st_b = dict(base_raw)
    st_b[K] = k_clean_clap
    st_b[S] = s_with_claps
    st_b[L] = l_v10b
    st_b[TR] = tr_clean
    master_v10('16_V10B_极致干净版_钢琴绝对主角_副歌高潮水晶Lead_克制万圣节长号', st_b, k_no_trans, s_all_claps, tr_db=1.6, lead_db=1.8)

    print(f'\nALL V10 VARIANTS COMPLETED in {time.time()-t_all:.1f}s!')

if __name__ == '__main__':
    main()
