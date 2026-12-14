"""Render 4 Commercial-Grade V08 Audition Variants using the EXACT 04 High-Quality Python DSP,
4-Tier Sidechain, Surgical EQ, Convolution Space & Mastering Engine!

Variants produced (numbered 09..12 continuing cleanly from 01..08):
  09_V8A_保留方砖Kick_原版SilkyLead_万圣节长号
      -> 04's exact beloved Square-Brick Kicks & Lush Silky Lead + Real Orchestral Halloween Trombone!
  10_V8B_保留方砖Kick_升降调Clap_零冲突Lead_万圣节长号
      -> 04's Square-Brick Kicks + Rising/Falling Clap Transitions + Zero-Clash Lush Silky Lead + Halloween Trombone!
  11_V8C_纯净俱乐部Kick_升降调Clap_零冲突Lead_万圣节长号
      -> Clean Deep Modern Club Kicks (no brick buzz) + Clap Transitions + Zero-Clash Lush Silky Lead + Halloween Trombone!
  12_V8D_暗黑万圣节重炮版_重长号_纯净Kick_升降调Clap_零冲突Lead
      -> Heavy Gothic Halloween Brass (Trombone + Dark Octave-Down Bass Trombone/Tuba double) + Clean Club Kicks +
         Clap Transitions + Zero-Clash Lush Silky Lead!
"""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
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
import lead_v10 as ld
from mix_master_v10 import add_space, apply_vacuum_gates, _env_follow
from fix_clean_kick_and_lead import _clean_club_kick, build_zero_clash_lead_for_section
from add_halloween_trombone import compose_halloween_trombone_section, ONESHOTS, TROMB_WAV_NAME

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / 'work'
CACHE = WORK / 'v08_raw_cache'
OUT_V08 = ROOT / 'Delivery' / 'HYPERDRIVE_Versions' / 'V08_高质量混音引擎_多版本对比'
OUT_LISTEN = ROOT / 'Delivery' / 'HYPERDRIVE_Versions' / '00_全版本试听音频_按编号'




TR = 'Trombone'

# Rising/Falling transition bars where Kick -> Clap when clap_trans=True
def _is_clap_transition_bar(b_float):
    b = int(b_float // 16)
    return (24 <= b <= 31) or (b == 63) or (80 <= b <= 87) or (b in (118, 119)) or (b == 136)

def build_kick_events_no_trans():
    return [e for e in events[K] if not _is_clap_transition_bar(e.t)]

def build_extra_clap_events():
    """Exact musical accelerating Claps on rising/falling transitions (matching apply_final_upgrades.py)."""
    extra = []
    # Intro surge (bars 4..7)
    for b in (4, 5, 6):
        for s in (4, 12):
            extra.append(Event(b * 16 + s, 60, 1.5, (74 + (b - 4) * 8) / 110.0, 0.0, 'clap'))
    for s in (0, 4, 8, 12):
        extra.append(Event(7 * 16 + s, 60, 1.5, (94 + s) / 110.0, 0.0, 'clap'))

    # Build-Up 1 (24..31) & Build-Up 2 (80..87)
    for sb in (24, 80):
        for lb in range(4):
            for s in (0, 4, 8, 12):
                v = (78 + lb * 6 + (4 if s == 0 else 0)) / 110.0
                extra.append(Event((sb + lb) * 16 + s, 60, 1.5, v, 0.0, 'clap'))
        for lb in (4, 5):
            for s in range(0, 16, 2):
                v = (88 + (lb - 4) * 6 + s * 0.7) / 110.0
                extra.append(Event((sb + lb) * 16 + s, 60, 1.2, v, -0.18 if s % 4 else 0.18, 'clap'))
        for s in range(16):
            v = min(122, 86 + s * 2.2) / 110.0
            extra.append(Event((sb + 6) * 16 + s, 60, 0.9, v, -0.22 if s % 2 else 0.22, 'clap'))
        extra.append(Event((sb + 7) * 16, 60, 2.0, 1.08, 0.0, 'clap'))

    # Spin-Down Bar 63 & Outro 1 Landing Bar 136
    extra.append(Event(63 * 16, 60, 2.0, 1.05, 0.0, 'clap'))
    extra.append(Event(136 * 16, 60, 2.0, 1.05, 0.0, 'clap'))

    # Key-Lift Bars 118..119 (F7b9 -> Bb minor)
    for s in (0, 4, 8, 12):
        extra.append(Event(118 * 16 + s, 60, 1.5, (102 + (s // 4) * 3) / 110.0, 0.0, 'clap'))
    for s in range(0, 16, 2):
        extra.append(Event(119 * 16 + s, 60, 1.2, (102 + s) / 110.0, -0.18 if s % 4 else 0.18, 'clap'))
    return extra

def build_zero_clash_lead_events():
    """Convert dissonance-verified zero-clash chord-tone Lead notes into Event objects for lead_v10!"""
    evs = []
    for sb in range(0, bars, 8):
        pnotes = build_zero_clash_lead_for_section(sb)
        for nb in pnotes:
            pos_t, _, _, length_t, key_n = struct.unpack_from('<IHHIH', nb, 0)
            vel = struct.unpack_from('<B', nb, 21)[0]
            t_step = sb * 16.0 + pos_t / 24.0
            dur_step = max(1.0, length_t / 24.0)
            is_climax = sb in (32, 40, 104, 112, 120, 128)
            mode = 'anthem' if is_climax else ('psy' if sb in (88, 96) else ('neuro' if sb in (48, 56) else 'verse'))
            evs.append(Event(t_step, int(key_n), dur_step, float(vel) / 96.0, 0.0, mode))
    evs.sort(key=lambda e: e.t)
    return evs

def render_clean_kick_track(k_evs):
    """Render clean, deep, round, chest-slamming Modern Club Kicks (ZERO square-brick buzz!)."""
    bank = {
        'jcore': _clean_club_kick(50.0, 0.140, 3100.0, 0.44, 'Drums (ModeAudio)/Kicks/Attack Kick 01.wv'),
        'dnb':   _clean_club_kick(50.0, 0.125, 3000.0, 0.42, 'Drums (ModeAudio)/Kicks/Attack Kick 01.wv'),
        'neuro': _clean_club_kick(50.0, 0.125, 3000.0, 0.42, 'Drums (ModeAudio)/Kicks/Attack Kick 01.wv'),
        'step':  _clean_club_kick(48.0, 0.095, 1850.0, 0.34, 'Drums (ModeAudio)/Kicks/Attack Kick 05.wv'),
        'psy':   _clean_club_kick(52.0, 0.092, 3400.0, 0.46, 'Drums (ModeAudio)/Kicks/Attack Kick 02.wv'),
        'gab':   _clean_club_kick(52.0, 0.155, 3400.0, 0.50, 'Drums (ModeAudio)/Kicks/Attack Kick 04.wv'),
        'zaag':  _clean_club_kick(52.0, 0.155, 3400.0, 0.50, 'Drums (ModeAudio)/Kicks/Attack Kick 04.wv'),
        'sc':    _clean_club_kick(54.0, 0.088, 3400.0, 0.46, 'Drums (ModeAudio)/Kicks/Attack Kick 02.wv'),
    }
    # Normalize each kick to strong club punch RMS matching 04's low-end authority!
    for key_k, wav in bank.items():
        ref = wav[:round(0.085 * sr)]
        cur_rms = float(np.sqrt((ref * ref).mean() + 1e-12))
        tgt = 0.50 if key_k in ('jcore', 'gab', 'zaag') else 0.46
        bank[key_k] = (wav * (tgt / max(cur_rms, 1e-5))).astype('f')

    out = np.zeros((total, 2), dtype='f')
    for e in k_evs:
        kind = e.a.split(':')[0]
        w = bank.get(kind, bank['jcore'])
        st = round(e.t * step)
        n = min(len(w), total - st)
        if n > 0:
            out[st:st + n] += w[:n] * float(e.v)
    return out

def render_brick_kick_custom(k_evs):
    """Render 04's exact Square-Brick Kicks on a filtered event list (for V8B where transitions become Claps)."""
    out = np.zeros((total, 2), dtype='f')
    for e in k_evs:
        l_s = e.d * step / sr
        w = sy.render_kick(e.a, round(l_s, 3))
        st = round(e.t * step)
        n = min(len(w), total - st)
        if n > 0:
            out[st:st + n] += w[:n] * float(e.v)
    return out

def render_snare_with_claps(extra_claps):
    """Render 04's exact Snares + accelerating rising/falling Claps!"""
    out = sy.render_track(S).copy()
    for idx, e in enumerate(extra_claps):
        w = sy.render_snare('clap', 0.24, idx % 8)
        st = round(e.t * step)
        n = min(len(w), total - st)
        if n > 0:
            pl = float(np.clip(1.0 - max(0.0, e.pan), 0.25, 1.0))
            pr = float(np.clip(1.0 + min(0.0, e.pan), 0.25, 1.0))
            out[st:st + n, 0] += w[:n, 0] * float(e.v) * pl
            out[st:st + n, 1] += w[:n, 1] * float(e.v) * pr
    return out

def render_halloween_trombone_stem(heavy=False):
    """Render genuine recorded Orchestral Halloween Trombone (`28_halloween_trombone_a2.wav`, root A2 = MIDI 45)
    with optional sub-octave dark Bass Trombone / Tuba gothic doubling when heavy=True!"""
    src, s_rate = sf.read(ONESHOTS / TROMB_WAV_NAME, dtype='float32')
    assert s_rate == sr
    out = np.zeros((total, 2), dtype='f')
    src_len = len(src)
    src_idx = np.arange(src_len, dtype='d')

    def place_note(t_sec, dur_sec, midi_n, vel_f, pan_f, gain_scale=1.0):
        rate = 2.0 ** ((midi_n - 45.0) / 12.0)
        rel_s = 0.24 if not heavy else 0.30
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
        # Natural 18ms warm brass breath attack + smooth hall release
        a_env = sy.unit(t / 0.018) * sy.decay(np.maximum(0.0, t - dur_sec) / (rel_s * 0.42))
        y *= (a_env * vel_f * gain_scale)[:, None]
        st = round(t_sec * sr)
        pl = float(np.clip(1.0 - max(0.0, pan_f), 0.45, 1.0))
        pr = float(np.clip(1.0 + min(0.0, pan_f), 0.45, 1.0))
        out[st:st + n_samp, 0] += y[:, 0] * pl
        out[st:st + n_samp, 1] += y[:, 1] * pr

    for sb in range(0, bars, 8):
        pnotes = compose_halloween_trombone_section(sb, 38)
        for nb in pnotes:
            pos_t, _, _, length_t, key_n = struct.unpack_from('<IHHIH', nb, 0)
            pan_b, vel_b = struct.unpack_from('<BB', nb, 20)
            t_sec = (sb * 16.0 + pos_t / 24.0) * step / sr
            dur_sec = max(0.08, (length_t / 24.0) * step / sr)
            vel_f = (vel_b / 100.0) * 0.28
            pan_f = (pan_b - 64.0) / 64.0
            place_note(t_sec, dur_sec, key_n, vel_f, pan_f, gain_scale=1.18 if heavy else 1.0)
            # In heavy gothic mode, double low root notes an octave down (Bass Trombone / Tuba) on spooky showcase sections!
            if heavy and key_n <= 52 and sb in (0, 24, 40, 48, 56, 72, 80, 120, 128, 136):
                place_note(t_sec, dur_sec * 1.05, key_n - 12, vel_f * 0.56, 0.0, gain_scale=1.0)

    # Dark Gothic Brass EQ + Wide Haunted Cathedral Reverb!
    out = sy.hp(out, 55.0 if heavy else 72.0, 2)
    out = sy.tilt(out, 210.0, 0.85, 2.8 if heavy else 1.8)
    out = sy.tilt(out, 1150.0, 0.90, 2.2 if heavy else 1.6)
    out = sy.tilt(out, 2600.0, 1.10, -1.6)   # Keep out of Piano/Lead clarity zone!
    out = sy.filt(out, 5400.0, 'lowpass', 2)
    mid = out.mean(1)
    side = sy.hp(out[:, 0] - mid, 180.0, 2) * (1.32 if heavy else 1.24)
    out = np.column_stack([mid + side, mid - side]).astype('f')
    out = add_space(out, 0.36 if heavy else 0.28, 2.25 if heavy else 1.90, 0.055)
    return out.astype('f')

def _render_base_stem(k):
    p = CACHE / f'raw_{k}.wav'
    if p.exists():
        return k
    x = sy.render_track(k)
    # Apply track-intrinsic EQ, stereo width & space (everything BEFORE Kick/Snare sidechain!)
    if k == H:
        x = sy.tilt(x, 9800.0, 0.82, 1.5).astype('f')
    elif k == J:
        x = sy.tilt(sy.tilt(x, 1850.0, 1.10, -2.4), 9800.0, 0.82, 1.6).astype('f')
    elif k == K:
        x = sy.tilt(sy.tilt(x, 60.0, 0.85, 1.4), 2200.0, 0.90, 1.2).astype('f')
    elif k == G:
        x = sy.tilt(sy.tilt(x, 260.0, 0.85, 1.2), 2900.0, 0.90, 1.4).astype('f')
    elif k == P:
        x = sy.tilt(sy.tilt(x, 2400.0, 0.95, -1.6), 8600.0, 0.85, 1.8).astype('f')
    elif k == C:
        x = sy.tilt(sy.tilt(sy.hp(x, 225.0, 2), 1850.0, 1.05, -2.8), 9600.0, 0.85, 2.0).astype('f')
    elif k == A:
        x = sy.tilt(x, 1950.0, 1.10, -2.2).astype('f')
    elif k == U:
        lo_m = sy.filt(x.mean(1), 130.0, 'lowpass', 2)
        hi_st = sy.bp(x, 130.0, 1500.0, 2)
        x = (np.column_stack([lo_m, lo_m]) + hi_st * 1.15).astype('f')

    if k in (P, A, C, G, RB, V, J):
        mid = x.mean(1)
        side = sy.hp(x[:, 0] - mid, 220.0, 2)
        w_map = {P: 1.38, A: 1.24, C: 1.48, G: 1.22, RB: 0.92, V: 1.22, J: 1.18}
        side *= w_map[k]
        x = np.column_stack([mid + side, mid - side]).astype('f')

    fx_map = {
        S: (0.11, 0.48, 0.0), H: (0.09, 0.48, 0.0), J: (0.08, 0.30, 0.0),
        M: (0.14, 0.65, 0.055), W: (0.09, 0.42, 0.035), P: (0.12, 0.68, 0.085),
        V: (0.16, 1.05, 0.08), B: (0.20, 1.25, 0.075), Q: (0.12, 0.72, 0.11),
        G: (0.26, 1.65, 0.060), C: (0.13, 0.98, 0.045), A: (0.20, 1.45, 0.0),
        X: (0.16, 1.35, 0.09),
    }
    if k in fx_map:
        x = add_space(x, *fx_map[k])

    sf.write(p, x, sr, format='WAV', subtype='FLOAT')
    print(f'  Cached base stem: {k}', flush=True)
    return k

def make_sidechain_custom(k, k_evs, s_evs):
    k_ctrl = {
        U:  (0.99, 0.044, 0.048), RB: (0.94, 0.034, 0.062), W:  (0.80, 0.026, 0.050),
        M:  (0.50, 0.018, 0.040), A:  (0.62, 0.022, 0.072), C:  (0.94, 0.040, 0.095),
        J:  (0.58, 0.018, 0.045), G:  (0.36, 0.014, 0.042), L:  (0.38, 0.014, 0.038),
        P:  (0.60, 0.022, 0.052), Q:  (0.72, 0.028, 0.054), V:  (0.20, 0.014, 0.045),
        B:  (0.38, 0.018, 0.054), X:  (0.45, 0.024, 0.060), TR: (0.48, 0.020, 0.058),
    }
    d = np.ones(total, dtype='f')
    if k in k_ctrl:
        depth, h, r = k_ctrl[k]
        for e in k_evs:
            st = round(e.t * step)
            kind = e.a.split(':')[0]
            if kind in ('psy', 'sc'):
                hold = 0.036 if k == U else 0.018
                rel = 0.034 if k in (U, RB) else 0.044
            elif kind == 'step':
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
            g = 1.0 - depth * sy.unit(1.0 + t / 0.0028) * (1.0 - sy.unit((t - hold) / max(0.005, rel))) ** 1.45
            d[a:a + len(t)] = np.minimum(d[a:a + len(t)], g)

    s_ctrl = {
        C: (0.56, 0.018, 0.055), J: (0.62, 0.016, 0.042), RB: (0.48, 0.016, 0.048),
        W: (0.48, 0.016, 0.046), P: (0.52, 0.016, 0.048), A:  (0.38, 0.018, 0.058),
        Q: (0.44, 0.016, 0.046), G: (0.22, 0.012, 0.036), TR: (0.28, 0.014, 0.045),
    }
    if k in s_ctrl:
        s_dep, s_h, s_r = s_ctrl[k]
        for e in s_evs:
            if e.a in ('ghost', 'roll'):
                continue
            st = round(e.t * step)
            ramp = min(st, round(0.0022 * sr))
            n_s = round((s_h + s_r) * sr)
            a = st - ramp
            if a + ramp + n_s > total:
                n_s = max(1, total - a - ramp)
            t = np.arange(-ramp, n_s, dtype='f') / sr
            g = 1.0 - s_dep * sy.unit(1.0 + t / 0.0022) * (1.0 - sy.unit((t - s_h) / max(0.005, s_r))) ** 1.4
            d[a:a + len(t)] = np.minimum(d[a:a + len(t)], g)
    return d

def finalize_and_master(tag, raw_stems, k_evs, s_evs, tr_db=2.2, lead_db=3.2, kick_db=6.2):
    t0 = time.time()
    print(f'\n=== Mastering Variant: {tag} ===', flush=True)
    points = {
        K: [(0, -2.0), (8, 1.2), (24, 0.6), (31, 1.4), (32, 3.0), (48, 3.2), (64, -4.0), (80, 0.8), (88, 2.8), (104, 3.0), (120, 3.6), (136, 2.4), (137, -10.0)],
        J: [(0, -2.0), (8, 1.0), (16, 1.4), (24, -0.4), (32, 1.6), (48, 1.8), (56, 2.2), (64, -4.0), (72, -1.0), (88, 1.0), (104, 1.8), (120, 2.2), (136, -6.0)],
        U: [(0, -2.0), (8, 1.0), (32, 2.2), (48, 2.6), (64, -3.0), (72, 0.0), (88, 2.4), (104, 2.4), (120, 2.8), (138, -6.0)],
        G: [(0, 1.2), (8, 0.6), (16, 0.8), (24, 1.0), (32, 1.4), (40, 1.4), (48, 0.8), (56, 1.0), (64, 2.0), (79, 2.0), (80, 1.0), (88, 1.2), (104, 1.6), (120, 1.8), (136, 2.0), (146, 2.4), (151, 2.4)],
        L: [(0, -2.0), (8, 1.2), (16, 1.6), (24, 1.2), (32, 2.2), (40, 2.4), (48, 2.4), (56, 2.2), (64, -2.0), (80, 1.4), (88, 2.0), (104, 2.4), (120, 2.8), (128, 3.0)],
        C: [(0, -1.0), (8, 0.4), (16, 1.0), (24, 0.8), (32, 1.8), (48, 1.4), (64, -2.0), (88, 1.2), (104, 2.0), (120, 2.4), (136, -4.0)],
        A: [(0, 0.8), (8, 0.2), (16, 0.8), (32, 1.2), (40, 1.4), (64, 1.4), (79, 1.6), (88, 0.8), (104, 1.4), (120, 1.8), (136, 1.4), (146, 1.2)],
        TR: [(0, 2.2), (8, 0.6), (24, 1.2), (32, 1.4), (48, 2.8), (64, -6.0), (72, 2.0), (80, 1.4), (88, 1.2), (104, 1.6), (120, 2.4), (136, 0.8), (140, -18.0)],
    }
    leveldb = {
        K: kick_db, S: 3.6, H: 2.2, J: 2.4, U: 2.6, RB: 3.0, W: 3.2, M: 2.6,
        L: lead_db, P: 0.6, G: 3.4, B: 0.2, C: 1.4, A: 1.2, Q: 1.6, V: 2.8, X: 1.4,
        TR: tr_db,
    }
    all_k = list(tracks) + [TR]
    stems_mem = {}
    bar_axis = np.arange(total, dtype='f') / bar

    for k in all_k:
        x = raw_stems[k].copy()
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

    # Tier 3 & 4 Cross-Track Sidechain & Dynamic Spectral Ducking (exact 04 engine!)
    e_piano = _env_follow(stems_mem[G], 24.0)
    e_lead  = _env_follow(stems_mem[L], 20.0)
    e_scrat = _env_follow(stems_mem[M], 18.0)
    p_act = sy.unit((e_piano - 0.025) / 0.16)
    l_act = sy.unit((e_lead  - 0.020) / 0.14)
    m_act = sy.unit((e_scrat - 0.025) / 0.16)
    hero_act = np.maximum(p_act * 0.85, l_act)

    stems_mem[C]  *= (1.0 - 0.24 * hero_act)[:, None]
    stems_mem[A]  *= (1.0 - 0.18 * hero_act)[:, None]
    stems_mem[P]  *= (1.0 - 0.22 * hero_act)[:, None]
    stems_mem[Q]  *= (1.0 - 0.18 * hero_act)[:, None]
    stems_mem[TR] *= (1.0 - 0.15 * hero_act)[:, None]

    for dk, depth_s in [(J, 0.22), (RB, 0.20), (W, 0.16)]:
        mid_b = sy.bp(stems_mem[dk], 1400.0, 4400.0, 2)
        stems_mem[dk] = (stems_mem[dk] - mid_b * (depth_s * hero_act)[:, None]).astype('f')
    stems_mem[J] *= (1.0 - 0.26 * m_act)[:, None]

    z = np.zeros((total, 2), dtype='f')
    for k in all_k:
        z += stems_mem[k]
    pk_sum = float(abs(z).max())
    if pk_sum > 0.94:
        z *= (0.92 / pk_sum)

    # EXACT 04 Commercial Mastering Chain!
    x = sy.hp(z, 26.0, 3)
    for fc, q, dbg in [
        (52.0,   0.80,  1.45),
        (130.0,  0.90,  0.90),
        (330.0,  0.95, -2.00),
        (950.0,  1.05, -0.40),
        (2850.0, 1.10, -1.00),
        (8200.0, 0.78,  1.45),
        (13500., 0.90,  1.75),
    ]:
        x = sy.tilt(x, fc, q, dbg)

    mid = x.mean(1)
    side = sy.hp(x[:, 0] - mid, 135.0, 2) * 1.14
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
    comp = np.maximum(1.0, pwr / 0.115) ** -0.26
    x *= comp[:, None] * 3.65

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
    wav24 = OUT_V08 / f'{tag}.wav'
    mp3_v08 = OUT_V08 / f'{tag}.mp3'
    mp3_all = OUT_LISTEN / f'{tag}.mp3'

    subprocess.run([sy.FF, '-hide_banner', '-loglevel', 'error', '-y', '-i', str(tmp_f32),
                    '-af', 'aresample=osf=s32:dither_method=triangular_hp:output_sample_bits=24',
                    '-c:a', 'pcm_s24le', str(wav24)], check=True)
    subprocess.run([sy.FF, '-hide_banner', '-loglevel', 'error', '-y', '-i', str(tmp_f32),
                    '-b:a', '320k', str(mp3_v08)], check=True)
    subprocess.run([sy.FF, '-hide_banner', '-loglevel', 'error', '-y', '-i', str(tmp_f32),
                    '-b:a', '320k', str(mp3_all)], check=True)
    tmp_f32.unlink(missing_ok=True)

    clip_pct = float((np.abs(y) >= 0.999).mean() * 100.0)
    print(f'  DONE {tag} ({time.time()-t0:.1f}s): TruePeak={20*np.log10(min(isp, 0.935)):.2f} dBFS | RMS={sy.db(y):.2f} dB | Clip={clip_pct:.4f}%', flush=True)
    for nm, b0, b1 in [('Intro', 0, 8), ('Build1', 24, 32), ('Chorus1A', 32, 40), ('Drop1B-Phryg', 48, 56), ('Break2', 72, 80), ('Finale', 120, 128), ('Outro2', 144, 152)]:
        print(f'    {nm:13s}: {sy.db(y[b0*bar:b1*bar]):6.2f} dB', flush=True)

def main():
    t_all = time.time()
    print('Step 1: Rendering & caching 17 base high-quality stems in parallel...', flush=True)
    with ProcessPoolExecutor(6) as ex:
        list(ex.map(_render_base_stem, tracks))

    print('Step 2: Loading base stems & synthesizing V08 variant stems...', flush=True)
    base_raw = {}
    for k in tracks:
        base_raw[k], _ = sf.read(CACHE / f'raw_{k}.wav', dtype='float32')

    k_no_trans = build_kick_events_no_trans()
    extra_claps = build_extra_clap_events()
    s_all_claps = list(events[S]) + extra_claps
    lead_zc_evs = build_zero_clash_lead_events()

    k_brick_clap = sy.tilt(sy.tilt(render_brick_kick_custom(k_no_trans), 60.0, 0.85, 1.4), 2200.0, 0.90, 1.2).astype('f')
    k_clean_clap = sy.tilt(sy.tilt(render_clean_kick_track(k_no_trans), 58.0, 0.85, 1.6), 2400.0, 0.90, 0.8).astype('f')
    s_with_claps = add_space(render_snare_with_claps(extra_claps), 0.11, 0.48, 0.0).astype('f')
    l_zero_clash = ld.render_hyperdrive_lead(lead_zc_evs)
    tr_std   = render_halloween_trombone_stem(heavy=False)
    tr_heavy = render_halloween_trombone_stem(heavy=True)
    print(f'  Variant stems ready in {time.time()-t_all:.1f}s! Zero-clash Lead events: {len(lead_zc_evs)}, Extra Claps: {len(extra_claps)}', flush=True)

    # Variant 09 (V8A): 04 Exact Sound (Square-Brick Kick + Original Silky Lead) + Halloween Trombone!
    st_a = dict(base_raw)
    st_a[TR] = tr_std
    finalize_and_master('09_V8A_保留方砖Kick_原版SilkyLead_万圣节长号', st_a, events[K], events[S], tr_db=2.8, lead_db=3.2, kick_db=6.2)

    # Variant 10 (V8B): Square-Brick Kick + Rising/Falling Clap + Zero-Clash Silky Lead + Halloween Trombone!
    st_b = dict(base_raw)
    st_b[K] = k_brick_clap
    st_b[S] = s_with_claps
    st_b[L] = l_zero_clash
    st_b[TR] = tr_std
    finalize_and_master('10_V8B_保留方砖Kick_升降调Clap_零冲突Lead_万圣节长号', st_b, k_no_trans, s_all_claps, tr_db=2.8, lead_db=2.8, kick_db=6.2)

    # Variant 11 (V8C): Clean Modern Club Kick + Rising/Falling Clap + Zero-Clash Silky Lead + Halloween Trombone!
    st_c = dict(base_raw)
    st_c[K] = k_clean_clap
    st_c[S] = s_with_claps
    st_c[L] = l_zero_clash
    st_c[TR] = tr_std
    finalize_and_master('11_V8C_纯净俱乐部Kick_升降调Clap_零冲突Lead_万圣节长号', st_c, k_no_trans, s_all_claps, tr_db=3.0, lead_db=2.8, kick_db=6.0)

    # Variant 12 (V8D): Heavy Gothic Halloween Brass (Trombone + Bass Trombone/Tuba) + Clean Kick + Clap + Zero-Clash Lead!
    st_d = dict(base_raw)
    st_d[K] = k_clean_clap
    st_d[S] = s_with_claps
    st_d[L] = l_zero_clash
    st_d[TR] = tr_heavy
    finalize_and_master('12_V8D_暗黑万圣节重炮版_重长号_纯净Kick_升降调Clap_零冲突Lead', st_d, k_no_trans, s_all_claps, tr_db=5.0, lead_db=2.6, kick_db=6.0)

    print(f'\nALL 4 V08 VARIANTS COMPLETED in {time.time()-t_all:.1f}s!')

if __name__ == '__main__':
    main()
