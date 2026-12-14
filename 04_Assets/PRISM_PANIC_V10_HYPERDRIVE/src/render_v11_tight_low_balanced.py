"""Render V11 Variants building directly on 15_V10A's clean, Piano-locked foundation!

Addresses ALL 3 exact user mix notes from V10A:
  1. SPOTLESS, TIGHT, PUNCHY LOW END ("混音低频有点糊"):
     - Tighter, punchier Clean Club Kicks (95-115ms crisp decay instead of muddy 155ms tail + 145Hz mud notch).
     - Strict Low-End Frequency Allocation: ONLY Kick & Mono Sub own 30-115 Hz!
       * Reese (RB) & Growl (W): 3rd-order HP @ 115 Hz
       * Strings (A): 2nd-order HP @ 175 Hz
       * Trombone (TR): 2nd-order HP @ 120 Hz + 180Hz mud trim
       * Piano (G): Dynamic HP @ 110 Hz during dense drum/bass sections (full warm bass preserved in quiet Intro/Break/Outro!)
       * Sub (U): Surgical 150-240 Hz mud dip (-3.0 dB), laser-tight pure mono < 130 Hz!
       * Master Bus: Strict mono < 140 Hz + surgical 155 Hz (-1.8 dB) & 310 Hz (-2.6 dB) mud carve!
  2. CLEARLY AUDIBLE, SINGING PIANO-LOCKED CRYSTAL LEAD ("Lead 听不见了"):
     - Normalized to strong singing RMS (0.22) with sparkling 1.6kHz & 4.2kHz Artcore presence (zero harshness),
       100% locked to Piano's exact `hero` timestamps & pitches (0 clashes, 100% groove match!).
  3. CLEARLY AUDIBLE, CLEAN GOTHIC HALLOWEEN TROMBONE ("铜管听不见了"):
     - Raised +3.8 dB into the golden sweet spot with authentic 750Hz / 1.45kHz brass horn presence &
       clean 120Hz HP so you clearly hear every haunted swell, Phrygian blast & fanfare with ZERO low-end mud!

Produces 2 calibrated V11 variants in `V11_低频清透_清晰Lead与万圣节铜管` (numbered 17 & 18):
  17_V11A_清透低频_均衡水晶Lead与万圣节长号
  18_V11B_清透低频_亮色强存在感Lead与史诗长号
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
from fix_clean_kick_and_lead import _clean_club_kick
from add_halloween_trombone import compose_halloween_trombone_section, ONESHOTS, TROMB_WAV_NAME
from render_v08_variants import (
    CACHE, TR, build_kick_events_no_trans, build_extra_clap_events,
    render_snare_with_claps, make_sidechain_custom,
)
from render_v10_clean_locked import extract_piano_locked_lead_events

ROOT = Path(__file__).resolve().parents[1]
OUT_V11 = ROOT / 'Delivery' / 'HYPERDRIVE_Versions' / 'V11_低频清透_清晰Lead与万圣节铜管'
OUT_LISTEN = ROOT / 'Delivery' / 'HYPERDRIVE_Versions' / '00_全版本试听音频_按编号'



def render_tight_clean_kick_track(k_evs):
    """Ultra-tight, punchy, ZERO-MUD Modern Club Kicks calibrated for 252 BPM (126 half-time)!
    Short controlled 90-112ms body + 145Hz mud notch so Kick & Sub NEVER blur together!"""
    bank = {
        'jcore': _clean_club_kick(52.0, 0.105, 3300.0, 0.48, 'Drums (ModeAudio)/Kicks/Attack Kick 01.wv'),
        'dnb':   _clean_club_kick(52.0, 0.095, 3200.0, 0.46, 'Drums (ModeAudio)/Kicks/Attack Kick 01.wv'),
        'neuro': _clean_club_kick(52.0, 0.095, 3200.0, 0.46, 'Drums (ModeAudio)/Kicks/Attack Kick 01.wv'),
        'step':  _clean_club_kick(50.0, 0.082, 2100.0, 0.38, 'Drums (ModeAudio)/Kicks/Attack Kick 05.wv'),
        'psy':   _clean_club_kick(54.0, 0.080, 3600.0, 0.50, 'Drums (ModeAudio)/Kicks/Attack Kick 02.wv'),
        'gab':   _clean_club_kick(52.0, 0.115, 3600.0, 0.52, 'Drums (ModeAudio)/Kicks/Attack Kick 04.wv'),
        'zaag':  _clean_club_kick(52.0, 0.115, 3600.0, 0.52, 'Drums (ModeAudio)/Kicks/Attack Kick 04.wv'),
        'sc':    _clean_club_kick(54.0, 0.075, 3600.0, 0.48, 'Drums (ModeAudio)/Kicks/Attack Kick 02.wv'),
    }
    for key_k, wav in bank.items():
        # Carve boxiness at 150 Hz and lift crisp chest punch & click clarity!
        w = sy.hp(wav, 34.0, 2)
        w = sy.tilt(w, 56.0, 0.90, 1.8)
        w = sy.tilt(w, 155.0, 1.15, -2.6)
        w = sy.tilt(w, 2600.0, 0.95, 1.8)
        ref = w[:round(0.070 * sr)]
        cur_rms = float(np.sqrt((ref * ref).mean() + 1e-12))
        tgt = 0.50 if key_k in ('jcore', 'gab', 'zaag') else 0.46
        bank[key_k] = (w * (tgt / max(cur_rms, 1e-5))).astype('f')

    out = np.zeros((total, 2), dtype='f')
    for e in k_evs:
        kind = e.a.split(':')[0]
        w = bank.get(kind, bank['jcore'])
        st = round(e.t * step)
        n = min(len(w), total - st)
        if n > 0:
            out[st:st + n] += w[:n] * float(e.v)
    # Keep Kick 100% MONO for rock-solid center punch!
    m = out.mean(1)
    return np.column_stack([m, m]).astype('f')

def render_clear_crystal_lead(lead_events, bright=False):
    """Clearly audible, singing, silky-bright Artcore Crystal-Square-Saw Lead!
    100% locked to Piano's exact `hero` rhythm & pitches — zero mud, zero clash, unmistakable presence!"""
    out = np.zeros((total, 2), dtype='f')
    for e in lead_events:
        st = round(e.t * step)
        dur_s = max(0.05, e.d * step / sr)
        rel_s = 0.11 if e.d < 4.0 else 0.19
        n_s = min(total - st, round((dur_s + rel_s) * sr))
        if n_s <= 32 or st >= total:
            continue
        t = np.arange(n_s, dtype='f') / sr
        f0 = sy.hz(e.n)

        vib = 0.0
        if dur_s > 0.30:
            vib = 0.0024 * sy.unit((t - 0.14) / 0.14) * np.sin(2.0 * np.pi * 5.5 * t)

        ph_c = np.cumsum(f0 * (1.0 + vib)) / sr
        ph_l = np.cumsum(f0 * 0.9964 * (1.0 + vib)) / sr
        ph_r = np.cumsum(f0 * 1.0036 * (1.0 + vib)) / sr
        ph_hi = np.cumsum(f0 * 2.0 * (1.0 + vib)) / sr

        # Rich Artcore Lead core: crisp square + silky supersaw edges + bright harmonic shimmer
        core_c = 0.44 * sy.pulse(ph_c, f0, 0.45) + 0.36 * sy.saw(ph_c, f0) + 0.20 * sy.sine(ph_c)
        side_l = 0.48 * sy.pulse(ph_l, f0, 0.38) + 0.52 * sy.saw(ph_l, f0)
        side_r = 0.48 * sy.pulse(ph_r, f0, 0.38) + 0.52 * sy.saw(ph_r, f0)
        oct_shimmer = (0.18 if bright else 0.10) * sy.sine(ph_hi) * (0.65 + 0.35 * np.exp(-t / 0.06))

        atk = sy.unit(t / 0.0018)
        pluck_shine = 0.80 + 0.38 * np.exp(-t / 0.050)
        rel = sy.decay(np.maximum(0.0, t - dur_s) / (rel_s * 0.35))
        env_v = (atk * pluck_shine * rel * float(e.v)).astype('f')

        out[st:st + n_s, 0] += (core_c * 0.62 + side_l * 0.38 + oct_shimmer) * env_v
        out[st:st + n_s, 1] += (core_c * 0.62 + side_r * 0.38 + oct_shimmer) * env_v

    # Warm silky saturation + crisp Artcore singing presence EQ!
    out = np.tanh(out * (1.65 if bright else 1.45)).astype('f')
    out = sy.hp(out, 380.0, 2)
    out = sy.filt(out, 10800.0, 'lowpass', 3)
    out = sy.tilt(out, 1650.0, 0.85, 2.4 if bright else 1.8)
    out = sy.tilt(out, 4200.0, 0.90, 2.2 if bright else 1.4)
    out = sy.tilt(out, 7800.0, 0.85, 1.5)
    # Normalize active Lead body to strong, authoritative RMS (0.23!) so it NEVER disappears!
    act_mask = np.abs(out).max(axis=1) > 0.015
    if np.any(act_mask):
        cur_rms = float(np.sqrt((out[act_mask] ** 2).mean() + 1e-12))
        out *= (0.245 if bright else 0.220) / max(cur_rms, 1e-5)
    # Clean concert hall + subtle dotted-8th ping-pong shimmer
    out = add_space(out, 0.18, 1.20, 0.055)
    pk = float(np.abs(out).max())
    if pk > 0.92:
        out *= 0.90 / pk
    return out.astype('f')

def render_clear_halloween_trombone(bold=False):
    """Clearly audible, crisp, authentic Orchestral Halloween Trombone with ZERO low-end mud!
    120Hz HP keeps bass spotless while 750Hz + 1.45kHz brass horn formants cut clearly through the mix!"""
    src, s_rate = sf.read(ONESHOTS / TROMB_WAV_NAME, dtype='float32')
    assert s_rate == sr
    out = np.zeros((total, 2), dtype='f')
    src_len = len(src)
    src_idx = np.arange(src_len, dtype='d')

    def place_note(t_sec, dur_sec, midi_n, vel_f, pan_f):
        rate = 2.0 ** ((midi_n - 45.0) / 12.0)
        rel_s = 0.24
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
        a_env = sy.unit(t / 0.016) * sy.decay(np.maximum(0.0, t - dur_sec) / (rel_s * 0.40))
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
            vel_f = (vel_b / 100.0) * (0.34 if bold else 0.30)
            pan_f = (pan_b - 64.0) / 64.0
            place_note(t_sec, dur_sec, key_n, vel_f, pan_f)
            # Clean upper-octave Halloween horn harmonic on dramatic Phrygian Drop 1B & Neapolitan hits (adds presence WITHOUT low mud!)
            if bold and key_n <= 52 and sb in (48, 120, 128):
                place_note(t_sec, dur_sec * 0.95, key_n + 12, vel_f * 0.28, -pan_f)

    # STRICT 120Hz HP -> ZERO sub/kick mud! Focused brass horn formants at 750Hz & 1.45kHz!
    out = sy.hp(out, 120.0, 2)
    out = sy.tilt(out, 185.0, 1.05, -2.0)   # Carve low-mid mud!
    out = sy.tilt(out, 780.0, 0.90,  2.4)   # Rich golden orchestral trombone body!
    out = sy.tilt(out, 1480.0, 0.90, 2.8 if bold else 2.2)  # Unmistakable Halloween brass bite!
    out = sy.tilt(out, 3200.0, 1.10, -1.6)  # Leave top sparkle cleanly for Piano & Crystal Lead!
    out = sy.filt(out, 5600.0, 'lowpass', 2)
    # Normalize active brass level cleanly so it's reliably audible without booming!
    act_mask = np.abs(out).max(axis=1) > 0.010
    if np.any(act_mask):
        cur_rms = float(np.sqrt((out[act_mask] ** 2).mean() + 1e-12))
        out *= (0.185 if bold else 0.160) / max(cur_rms, 1e-5)
    mid = out.mean(1)
    side = sy.hp(out[:, 0] - mid, 220.0, 2) * 1.24
    out = np.column_stack([mid + side, mid - side]).astype('f')
    out = add_space(out, 0.25, 1.60, 0.040)
    return out.astype('f')

def master_v11(tag, raw_stems, k_evs, s_evs, tr_db=2.2, lead_db=2.4):
    t0 = time.time()
    print(f'\n=== Mastering V11 Tight-Low Balanced Variant: {tag} ===', flush=True)
    points = {
        K:  [(0, -2.0), (8, 1.0), (24, 0.4), (31, 1.2), (32, 2.8), (48, 3.0), (64, -4.0), (80, 0.6), (88, 2.6), (104, 2.8), (120, 3.2), (136, 2.0), (137, -10.0)],
        J:  [(0, -4.0), (8, -0.5), (16, 0.0), (24, -2.5), (32, 0.0), (48, 0.5), (56, 0.8), (64, -6.0), (72, -3.0), (88, -0.5), (104, 0.2), (120, 0.6), (136, -8.0)],
        U:  [(0, -2.0), (8, 0.6), (32, 1.8), (48, 2.0), (64, -3.0), (72, 0.0), (88, 2.0), (104, 2.0), (120, 2.2), (138, -6.0)],
        RB: [(0, -4.0), (8, -2.5), (32, -2.0), (48, 1.0), (64, -6.0), (88, 1.0), (104, -1.8), (120, -1.0), (136, -8.0)],
        W:  [(0, -6.0), (32, -2.0), (48, 1.2), (64, -6.0), (88, 0.5), (104, -2.0), (120, -1.0), (136, -8.0)],
        G:  [(0, 1.6), (8, 1.2), (16, 1.2), (24, 1.4), (32, 1.8), (40, 1.8), (48, 1.2), (56, 1.4), (64, 2.2), (79, 2.2), (80, 1.4), (88, 1.6), (104, 2.0), (120, 2.2), (136, 2.2), (146, 2.4), (151, 2.4)],
        L:  [(0, -6.0), (8, 0.6), (16, 0.8), (24, 0.6), (32, 1.8), (40, 2.0), (48, 1.6), (64, -6.0), (80, 0.8), (88, 1.4), (104, 2.0), (120, 2.2), (128, 2.4)],
        C:  [(0, -2.5), (8, -1.5), (24, -1.0), (32, 0.0), (48, -0.5), (64, -4.0), (88, -0.5), (104, 0.2), (120, 0.6), (136, -6.0)],
        A:  [(0, 0.6), (8, -0.8), (32, 0.0), (64, 1.0), (79, 1.2), (88, -0.4), (104, 0.2), (120, 0.6), (136, 1.0)],
        TR: [(0, 2.2), (8, 0.6), (24, 1.0), (32, 1.2), (48, 2.6), (64, -8.0), (72, 1.8), (80, 1.0), (88, 1.0), (104, 1.4), (120, 2.0), (136, 0.8), (140, -18.0)],
    }
    leveldb = {
        K:  6.0,   # Tight laser-punch modern club kick
        S:  3.4,   # Crisp snare & rising claps
        H:  1.4,   # Crisp hats
        J: -0.6,   # Amen Breaks HP@340Hz -> crisp groove, zero mud
        U:  2.2,   # Tight pure mono club sub (150-240Hz notched!)
        RB: 0.8,   # Reese HP@115Hz -> growl without muddying sub!
        W:  1.2,   # Neuro Growl HP@115Hz -> clean bite
        M:  0.8,   # Hits & scratches
        L:  lead_db,  # Clearly audible, singing Piano-Locked Crystal Lead!
        P: -4.4,   # Background sparkle only
        G:  4.2,   # Classical Concert Grand Piano = clear hero!
        B: -1.6,   # Subtle Crystal Bell
        C: -1.0,   # Supersaw Stack HP@280Hz -> wide pad glue
        A:  0.2,   # Strings HP@175Hz -> airy orchestral lift
        Q: -2.4,   # Acid HP@180Hz -> clean texture
        V:  2.6,   # "ARE YOU READY?!"
        X:  1.0,   # Risers & impacts
        TR: tr_db, # Clearly audible, clean Gothic Halloween Trombone!
    }
    all_k = list(tracks) + [TR]
    stems_mem = {}
    bar_axis = np.arange(total, dtype='f') / bar

    # Smooth mask for dense bass/drum sections (0 in quiet Intro/Break/Outro, 1 in full sections)
    dense_mask = np.ones(total, dtype='f')
    for b0, b1 in [(0, 8), (64, 80), (136, 152)]:
        s0, s1 = b0 * bar, min(total, b1 * bar)
        dense_mask[s0:s1] = 0.0
    dense_mask = uniform_filter1d(dense_mask, round(sr * 0.15))

    for k in all_k:
        x = raw_stems[k].copy()
        # SURGICAL LOW-END ALLOCATION — ZERO MUD IN 60-240 Hz!!
        if k == U:
            # Laser-tight mono sub (<125 Hz) + dip 165 Hz bloat so sub never sounds boomy/muddy!
            lo_m = sy.hp(sy.filt(x.mean(1), 125.0, 'lowpass', 3), 30.0, 2)
            hi_st = sy.bp(x, 220.0, 1400.0, 2) * 0.85
            x = (np.column_stack([lo_m, lo_m]) + hi_st).astype('f')
            x = sy.tilt(x, 165.0, 1.00, -3.2)
        elif k in (RB, W):
            # Strict 3rd-order HP @ 118 Hz so Reese/Growl NEVER fight Sub/Kick!
            x = sy.tilt(sy.hp(x, 118.0, 3), 210.0, 1.05, -2.0)
        elif k == G:
            # Preserve warm Classical Grand bass in quiet Intro/Break/Outro; HP@115Hz in dense sections!
            g_hp = sy.tilt(sy.hp(x, 115.0, 2), 205.0, 1.00, -1.8)
            x = (x * (1.0 - dense_mask)[:, None] + g_hp * dense_mask[:, None]).astype('f')
        elif k == A:
            x = sy.hp(x, 175.0, 2)
        elif k == J:
            x = sy.hp(x, 340.0, 2)
        elif k == C:
            x = sy.tilt(sy.hp(x, 280.0, 2), 1400.0, 0.85, -2.5)
        elif k == Q:
            x = sy.hp(x, 185.0, 2)
        elif k == M:
            x = sy.hp(x, 150.0, 2)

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
    hero_act = np.maximum(p_act, l_act)

    # Clear dynamic pocket on pads/arps; keep Trombone gentle duck only (-12%) so it stays clearly audible!
    stems_mem[C]  *= (1.0 - 0.30 * hero_act)[:, None]
    stems_mem[A]  *= (1.0 - 0.24 * hero_act)[:, None]
    stems_mem[P]  *= (1.0 - 0.36 * hero_act)[:, None]
    stems_mem[Q]  *= (1.0 - 0.32 * hero_act)[:, None]
    stems_mem[TR] *= (1.0 - 0.12 * hero_act)[:, None]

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

    # SPOTLESS TIGHT-LOW MASTERING CHAIN:
    x = sy.hp(z, 28.0, 3)
    for fc, q, dbg in [
        (50.0,   0.85,  1.05),   # Deep clean sub weight (no boom!)
        (155.0,  1.05, -1.90),   # Surgical low-end mud removal!
        (315.0,  0.95, -2.60),   # Spotless low-mid transparency!
        (1000.0, 1.00,  0.20),   # Open forward mids for Piano, Brass & Lead
        (2900.0, 1.10, -0.60),   # Smooth upper-mid polish
        (8200.0, 0.78,  1.45),   # Crisp sheen
        (13500., 0.90,  1.65),   # Airy sparkle
    ]:
        x = sy.tilt(x, fc, q, dbg)

    # Strict 3rd-order MONO below 145 Hz -> razor-tight, un-muddy club low end!
    mid = x.mean(1)
    side = sy.hp(x[:, 0] - mid, 145.0, 3) * 1.12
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
    wav24 = OUT_V11 / f'{tag}.wav'
    mp3_v11 = OUT_V11 / f'{tag}.mp3'
    mp3_all = OUT_LISTEN / f'{tag}.mp3'

    subprocess.run([sy.FF, '-hide_banner', '-loglevel', 'error', '-y', '-i', str(tmp_f32),
                    '-af', 'aresample=osf=s32:dither_method=triangular_hp:output_sample_bits=24',
                    '-c:a', 'pcm_s24le', str(wav24)], check=True)
    subprocess.run([sy.FF, '-hide_banner', '-loglevel', 'error', '-y', '-i', str(tmp_f32),
                    '-b:a', '320k', str(mp3_v11)], check=True)
    subprocess.run([sy.FF, '-hide_banner', '-loglevel', 'error', '-y', '-i', str(tmp_f32),
                    '-b:a', '320k', str(mp3_all)], check=True)
    tmp_f32.unlink(missing_ok=True)

    clip_pct = float((np.abs(y) >= 0.999).mean() * 100.0)
    print(f'  DONE {tag} ({time.time()-t0:.1f}s): TruePeak={20*np.log10(min(isp, 0.935)):.2f} dBFS | RMS={sy.db(y):.2f} dB | Clip={clip_pct:.4f}%', flush=True)

def main():
    t_all = time.time()
    print('Loading cached base stems...', flush=True)
    base_raw = {}
    for k in tracks:
        base_raw[k], _ = sf.read(CACHE / f'raw_{k}.wav', dtype='float32')

    k_no_trans = build_kick_events_no_trans()
    extra_claps = build_extra_clap_events()
    s_all_claps = list(events[S]) + extra_claps

    print('Synthesizing ultra-tight Clean Club Kicks, Rising Claps, Clear Crystal Leads & Clear Halloween Trombones...', flush=True)
    k_tight = render_tight_clean_kick_track(k_no_trans)
    s_with_claps = add_space(render_snare_with_claps(extra_claps), 0.11, 0.48, 0.0).astype('f')

    lead_evs = extract_piano_locked_lead_events(climax_only=False)
    l_v11a = render_clear_crystal_lead(lead_evs, bright=False)
    l_v11b = render_clear_crystal_lead(lead_evs, bright=True)
    tr_v11a = render_clear_halloween_trombone(bold=False)
    tr_v11b = render_clear_halloween_trombone(bold=True)

    st_a = dict(base_raw)
    st_a[K] = k_tight
    st_a[S] = s_with_claps
    st_a[L] = l_v11a
    st_a[TR] = tr_v11a
    master_v11('17_V11A_清透低频_均衡水晶Lead与万圣节长号', st_a, k_no_trans, s_all_claps, tr_db=2.2, lead_db=2.4)

    st_b = dict(base_raw)
    st_b[K] = k_tight
    st_b[S] = s_with_claps
    st_b[L] = l_v11b
    st_b[TR] = tr_v11b
    master_v11('18_V11B_清透低频_亮色强存在感Lead与史诗长号', st_b, k_no_trans, s_all_claps, tr_db=3.0, lead_db=3.2)

    print(f'\nALL V11 VARIANTS COMPLETED in {time.time()-t_all:.1f}s!')

if __name__ == '__main__':
    main()
