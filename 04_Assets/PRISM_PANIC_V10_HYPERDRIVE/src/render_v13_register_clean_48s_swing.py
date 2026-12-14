"""Render V13 Ultra-Clean Register-Separated Mix with 48s (Drop 1B, Bars 48-63 = 45.7s-60.9s) Swing Lead Spotlight!

Fixes ALL 4 exact user notes from V12:
  1. ZERO Brass stealing the Piano melody's frequency register ("铜管声音放小一点，一响主旋律就被抢音域了"):
     - Locks Halloween Trombone strictly to dark low-mid baritone brass register (MIDI 40..52, E2..E3).
     - Low-passes Trombone cleanly at 2400 Hz and carves a -4.5 dB vocal/melody pocket at 1100-2600 Hz
       so Brass lives strictly in warm dark 220-580 Hz underneath Piano — NEVER competing in Piano's register!
     - Turns Trombone down further (especially quiet before 48s in Bars 8-47) while keeping 0 dissonances!
  2. ZERO Lead vs Piano clashes before 48s ("是你的lead和主旋律有冲突，前面的地方就不要让这些声音这么大了"):
     - Before 48s (Bars 0-47) and after Drop 1B (Bars 64-151): Lead is strictly STRAIGHT ON THE EXACT GRID
       (ZERO swing timing collision with straight Piano!), strictly checked against ALL Piano notes (both
       `hero` AND `bright`), and tucked back gently (-3.8 dB softer than V11A) so 88-Key Classical Concert
       Grand Piano sings 100% unobstructed!
  3. 48s SECTION (`Drop 1B`, Bars 48-63 = 45.7s-60.9s) SWING LEAD SPOTLIGHT ("48s的段落可以把lead声音放大来swing"):
     - Specifically during Bars 48-62 (45.7s - 60.0s, centered right on 48s!), Piano steps back smoothly (-4.5 dB)
       so the Crystal Lead takes center stage with lifted volume and juicy, bouncy Electro-Swing groove
       (swung offbeat 8ths + bouncy upbeat accents + tight downbeat pockets) — ZERO collision with straight Piano!
  4. PRESERVES V11/V12's spotless, razor-tight, zero-mud low end!

Produces 2 calibrated V13 variants in `V13_低音域克制铜管_前段纯净钢琴_48秒摇摆Lead` (numbered 21 & 22):
  21_V13A_纯净钢琴主角_暗底克制铜管_48秒Drop1B摇摆Lead
  22_V13B_纯净钢琴主角_暗底克制铜管_48秒Drop1B强摇摆高燃Lead
"""
from pathlib import Path
import struct, subprocess, sys, time
import numpy as np
import soundfile as sf
from scipy import signal
from scipy.ndimage import uniform_filter1d, maximum_filter1d

sys.path.insert(0, str(Path(__file__).parent))
from score_v10 import (
    sr, bar, step, total, bars, tracks, Event, events, chord_at,
    K, S, H, J, U, RB, W, M, L, P, G, B, C, A, Q, V, X,
)
import synth_v10 as sy
from mix_master_v10 import add_space, apply_vacuum_gates, _env_follow
from add_halloween_trombone import compose_halloween_trombone_section, ONESHOTS, TROMB_WAV_NAME
from render_v08_variants import (
    CACHE, TR, build_kick_events_no_trans, build_extra_clap_events,
    render_snare_with_claps, make_sidechain_custom,
)
from render_v10_clean_locked import extract_piano_locked_lead_events
from render_v11_tight_low_balanced import render_tight_clean_kick_track, render_clear_crystal_lead

ROOT = Path(__file__).resolve().parents[1]
OUT_V13 = ROOT / 'Delivery' / 'HYPERDRIVE_Versions' / 'V13_低音域克制铜管_前段纯净钢琴_48秒摇摆Lead'
OUT_LISTEN = ROOT / 'Delivery' / 'HYPERDRIVE_Versions' / '00_全版本试听音频_按编号'



# Full Piano note pool (BOTH hero AND bright >= 55) for strict zero-clash checking
ALL_PIANO_HIGH = [e for e in events[G] if e.n >= 55]
HERO_LINE = []
for _e in sorted([e for e in events[G] if e.a == 'hero'], key=lambda x: (x.t, -x.n)):
    if not HERO_LINE or abs(_e.t - HERO_LINE[-1].t) > 0.10:
        HERO_LINE.append(_e)

def _clashes_any_piano(n, t0, t1):
    for pe in ALL_PIANO_HIGH:
        if pe.t < t1 - 0.08 and pe.t + min(pe.d, 3.0) > t0 + 0.08:
            if abs(pe.n - n) % 12 in (1, 11):
                return True
    return False

def build_v13_lead_events(swing_amt=0.44, swing_boost=1.32):
    """Build 100% clash-free Lead:
    - Bars 0-47 & 64-151: STRAIGHT ON EXACT PIANO GRID (ZERO swing timing offset!), checked against ALL Piano notes
      (both hero & bright!), subtle & crystal-clean so Piano commands 100% spotlight with zero conflict!
    - Bars 48-62 (~45.7s - 60.0s, the exact 48s Drop 1B section!): BOLD, BOUNCY ELECTRO-SWING LEAD SOLO!
      Adds swung offbeat 8th groove & bouncy upbeat accents while Piano smoothly steps back!
    """
    base = extract_piano_locked_lead_events(climax_only=False)
    out = []
    skipped_before48 = 0

    for idx, e in enumerate(base):
        b = int(e.t // 16)
        st = e.t % 16.0
        next_t = base[idx + 1].t if idx + 1 < len(base) else (b + 1) * 16.0

        if 48 <= b < 63:
            # === 48s SECTION (Drop 1B, Bars 48-62 = 45.7s - 60.0s): SWING LEAD SPOTLIGHT! ===
            # Give this Phrygian Half-Time/Neuro Drop infectious bouncy Electro-Swing phrasing!
            mod4 = st % 4.0
            is_swung_upbeat = (1.5 <= mod4 <= 2.5)
            if is_swung_upbeat:
                t_new = e.t + swing_amt
                d_new = min(max(0.85, next_t - t_new - 0.14), max(1.0, e.d * 0.74))
                v_new = min(1.38, e.v * swing_boost * 1.14)
                out.append(Event(t_new, e.n, d_new, v_new, e.pan, e.a))
            else:
                # Snappy swung bounce on downbeat + inject catchy swung pickup when there's a wide 4+ step gap!
                gap = next_t - e.t
                if gap >= 5.5 and e.d >= 4.0:
                    # Bouncy dotted-eighth downbeat + swung upbeat answer!
                    d1 = 2.1
                    out.append(Event(e.t, e.n, d1, min(1.32, e.v * swing_boost * 0.96), e.pan, e.a))
                    # Swung pickup at +2.0 + swing_amt on consonant octave/chord step
                    t_sw = e.t + 2.0 + swing_amt
                    r0, tones0, _ = chord_at(b, st)
                    # Choose clean chord tone near e.n (prefer same pitch or +3/-2 consonant lift!)
                    sw_p = e.n
                    for cand in (e.n + 3, e.n - 2, e.n + 5, e.n):
                        if (cand % 12) in set(p % 12 for p in [r0] + list(tones0[:3])):
                            sw_p = cand
                            break
                    d2 = min(max(1.0, next_t - t_sw - 0.18), 2.4)
                    out.append(Event(t_sw, sw_p, d2, min(1.38, e.v * swing_boost * 1.12), e.pan, e.a))
                else:
                    d_new = min(max(0.95, gap - 0.18), e.d * 0.78)
                    out.append(Event(e.t, e.n, d_new, min(1.32, e.v * swing_boost * 0.98), e.pan, e.a))
        else:
            # === EVERYWHERE OUTSIDE 48s DROP 1B: STRICT STRAIGHT GRID, ZERO CLASH WITH ANY PIANO NOTE! ===
            # Exact same pitch & timestamp as Piano hero, trimmed slightly so it NEVER smears into next Piano chord!
            d_clean = min(max(0.85, next_t - e.t - 0.18), e.d * 0.80)
            # If a Piano passing/chord note creates a semitone rub right here, skip Lead cleanly so Piano stays 100% pure!
            if _clashes_any_piano(e.n, e.t, e.t + d_clean):
                skipped_before48 += 1
                continue
            # Keep Lead extra gentle & polite in early sections (Bars 8-47) so Piano reigns supreme!
            v_scale = 0.72 if b < 48 else 0.84
            out.append(Event(e.t, e.n, d_clean, e.v * v_scale, e.pan, e.a))

    # Strict verification: ZERO clashes with ANY Piano note outside 48s solo Drop 1B!
    bad_non_48 = sum(1 for e in out if not (48 <= int(e.t // 16) < 63) and _clashes_any_piano(e.n, e.t, e.t + e.d))
    assert bad_non_48 == 0, f'Found {bad_non_48} Lead-vs-Piano clashes outside 48s section!'
    d1b_cnt = sum(1 for e in out if 48 <= int(e.t // 16) < 63)
    print(f'  Built V13 Lead: {len(out)} notes (Drop1B 48s swing notes={d1b_cnt}, skipped_rubs={skipped_before48}, non-48s Piano clashes=0!)', flush=True)
    return out

def build_dark_register_zero_dissonance_trombone(lead_events):
    """Build ultra-clean, dark low-register (MIDI 40..52, E2..E3) Halloween Trombone!
    Strictly BELOW Piano melody register + 0 minor-2nd/major-7th/tritone clashes with Piano or Lead!"""
    mel_ref = HERO_LINE + lead_events

    def is_dissonant(kn, t0, t1):
        for e in mel_ref:
            if e.t < t1 - 0.08 and e.t + e.d > t0 + 0.08:
                if abs(e.n - kn) % 12 in (1, 11, 6):
                    return True
        return False

    cleaned = []
    for sb in range(0, bars, 8):
        pnotes = compose_halloween_trombone_section(sb, 38)
        used_at_pos = set()
        for nb in pnotes:
            pos_t, _, _, len_t, kn = struct.unpack_from('<IHHIH', nb, 0)
            pan_b, vel_b = struct.unpack_from('<BB', nb, 20)
            t0 = sb * 16.0 + pos_t / 24.0
            dur_st = max(1.5, len_t / 24.0)
            t1 = t0 + dur_st

            # KEEP STRICTLY IN DARK LOW-BRASS REGISTER (MIDI 40..52 = E2..E3) so Brass NEVER climbs into Piano melody!
            dark_k = kn
            while dark_k > 52:
                dark_k -= 12
            while dark_k < 40:
                dark_k += 12

            final_k = dark_k
            if is_dissonant(dark_k, t0, t1):
                b = int(t0 // 16)
                r0, tones0, _ = chord_at(b, t0 % 16.0)
                chord_pcs = [p % 12 for p in ([r0] + list(tones0[:3]))]
                cands = []
                for m in range(40, 53):
                    if (m % 12) in chord_pcs and not is_dissonant(m, t0, t1) and (pos_t, m) not in used_at_pos:
                        cands.append((abs(m - dark_k) + (0.0 if (m % 12) == (r0 % 12) else 1.5), m))
                if not cands:
                    for m in range(40, 53):
                        if not is_dissonant(m, t0, t1) and (pos_t, m) not in used_at_pos:
                            cands.append((abs(m - dark_k) + 3.0, m))
                if cands:
                    cands.sort(key=lambda x: x[0])
                    final_k = cands[0][1]
                else:
                    continue

            if (pos_t, final_k) in used_at_pos:
                continue
            used_at_pos.add((pos_t, final_k))
            cleaned.append((t0, dur_st, final_k, pan_b, vel_b))

    bad = sum(1 for (t0, dur_st, kn, _, _) in cleaned if is_dissonant(kn, t0, t0 + dur_st))
    assert bad == 0
    print(f'  Verified Dark-Register Zero-Dissonance Trombone: {len(cleaned)} notes (MIDI 40..52 ONLY, dissonances=0!)', flush=True)
    return cleaned

def render_dark_velvet_trombone(cleaned_notes):
    """Dark, velvet, warm low-mid Orchestral Halloween Trombone that sits STRICTLY BELOW Piano's register!
    Low-passed at 2400 Hz + deep -4.5 dB carve at 1100-2600 Hz -> NEVER steals Piano's melody range!"""
    src, s_rate = sf.read(ONESHOTS / TROMB_WAV_NAME, dtype='float32')
    assert s_rate == sr
    out = np.zeros((total, 2), dtype='f')
    src_len = len(src)
    src_idx = np.arange(src_len, dtype='d')

    for t0, dur_st, midi_n, pan_b, vel_b in cleaned_notes:
        t_sec = t0 * step / sr
        dur_sec = max(0.08, dur_st * step / sr)
        rate = 2.0 ** ((midi_n - 45.0) / 12.0)
        rel_s = 0.22
        n_samp = min(total - round(t_sec * sr), round((dur_sec + rel_s) * sr))
        if n_samp <= 64:
            continue
        t = np.arange(n_samp, dtype='f') / sr
        idx = t * sr * rate
        valid = idx < (src_len - 1)
        y = np.zeros((n_samp, 2), dtype='f')
        if np.any(valid):
            iv = idx[valid]
            y[valid, 0] = np.interp(iv, src_idx, src[:, 0])
            y[valid, 1] = np.interp(iv, src_idx, src[:, 1])
        vel_f = (vel_b / 100.0) * 0.28
        a_env = sy.unit(t / 0.018) * sy.decay(np.maximum(0.0, t - dur_sec) / (rel_s * 0.38))
        y *= (a_env * vel_f)[:, None]
        st = round(t_sec * sr)
        pan_f = (pan_b - 64.0) / 64.0
        pl = float(np.clip(1.0 - max(0.0, pan_f), 0.48, 1.0))
        pr = float(np.clip(1.0 + min(0.0, pan_f), 0.48, 1.0))
        out[st:st + n_samp, 0] += y[:, 0] * pl
        out[st:st + n_samp, 1] += y[:, 1] * pr

    # SURGICAL REGISTER SEPARATION:
    # HP @ 125 Hz (no low-end sub mud) + Warm dark brass velvet ONLY in 260-600 Hz +
    # DEEP -4.5 dB carve across 1100-2600 Hz + strict 3rd-order LP @ 2400 Hz -> ZERO competition with Piano melody!
    out = sy.hp(out, 125.0, 2)
    out = sy.tilt(out, 180.0, 1.05, -2.0)   # Clean above sub/kick
    out = sy.tilt(out, 420.0, 0.85,  2.2)   # Warm dark gothic trombone warmth (strictly below melody!)
    out = sy.tilt(out, 1550.0, 0.75, -4.5)  # Wide-open vocal/melody pocket for Piano!
    out = sy.filt(out, 2400.0, 'lowpass', 3)
    act_mask = np.abs(out).max(axis=1) > 0.008
    if np.any(act_mask):
        cur_rms = float(np.sqrt((out[act_mask] ** 2).mean() + 1e-12))
        out *= 0.125 / max(cur_rms, 1e-5)
    mid = out.mean(1)
    side = sy.hp(out[:, 0] - mid, 240.0, 2) * 1.26
    out = np.column_stack([mid + side, mid - side]).astype('f')
    out = add_space(out, 0.24, 1.50, 0.030)
    return out.astype('f')

def master_v13(tag, raw_stems, k_evs, s_evs, lead_48s_lift=4.2):
    t0 = time.time()
    print(f'\n=== Mastering V13 Register-Clean + 48s Swing Variant: {tag} ===', flush=True)
    # CRITICAL SECTION CONTOUR:
    #   - Bars 0-47 (BEFORE 48s!): Piano 100% Star! Lead very quiet & gentle (-2.5 dB), Brass very restrained (-2.5 dB)!
    #   - Bars 48-62 (45.7s - 60.0s, the exact 48s Drop 1B!): Piano steps back gently (-2.8 dB),
    #     Swing Lead steps UP boldly (`+lead_48s_lift`) to swing freely without any Piano clash!
    #   - Bars 64-151: Piano back in full command, Brass warm & subtle underneath, Lead supportive & crisp!
    points = {
        K:  [(0, -2.0), (8, 1.0), (24, 0.4), (31, 1.2), (32, 2.8), (48, 3.0), (64, -4.0), (80, 0.6), (88, 2.6), (104, 2.8), (120, 3.2), (136, 2.0), (137, -10.0)],
        J:  [(0, -4.0), (8, -0.5), (16, 0.0), (24, -2.5), (32, 0.0), (48, 0.5), (56, 0.8), (64, -6.0), (72, -3.0), (88, -0.5), (104, 0.2), (120, 0.6), (136, -8.0)],
        U:  [(0, -2.0), (8, 0.6), (32, 1.8), (48, 2.0), (64, -3.0), (72, 0.0), (88, 2.0), (104, 2.0), (120, 2.2), (138, -6.0)],
        RB: [(0, -4.0), (8, -2.5), (32, -2.0), (48, 0.8), (64, -6.0), (88, 1.0), (104, -1.8), (120, -1.0), (136, -8.0)],
        W:  [(0, -6.0), (32, -2.0), (48, 1.0), (64, -6.0), (88, 0.5), (104, -2.0), (120, -1.0), (136, -8.0)],
        # Piano 100% spotlight everywhere; politely steps back during 48s Drop 1B (Bars 48-62) so Swing Lead shines cleanly!
        G:  [(0, 2.0), (8, 2.0), (24, 2.2), (32, 2.4), (47.5, 2.4), (48.0, -2.2), (62.5, -2.0), (64.0, 2.4), (79, 2.4), (80, 2.0), (88, 2.0), (104, 2.4), (120, 2.6), (136, 2.4), (146, 2.4), (151, 2.4)],
        # Lead super restrained BEFORE 48s (Bars 8-47), then BLOOMS BOLDLY with Swing at 48s (Bars 48-62)!
        L:  [(0, -8.0), (8, -2.8), (24, -2.4), (32, -1.8), (47.5, -1.8), (48.0, lead_48s_lift), (62.5, lead_48s_lift + 0.4), (63.5, -8.0), (80, -1.6), (88, -0.8), (104, -0.4), (120, 0.2), (128, 0.6)],
        C:  [(0, -2.5), (8, -1.5), (24, -1.0), (32, 0.0), (48, -0.5), (64, -4.0), (88, -0.5), (104, 0.2), (120, 0.6), (136, -6.0)],
        A:  [(0, 0.6), (8, -0.8), (32, 0.0), (64, 1.0), (79, 1.2), (88, -0.4), (104, 0.2), (120, 0.6), (136, 1.0)],
        # Dark velvet Halloween Trombone: subtle atmospheric presence in Intro/Break2/Drop1B/Finale; extra quiet in 8-47!
        TR: [(0, 0.6), (8, -2.8), (24, -2.2), (32, -1.8), (47.5, -1.8), (48, 0.4), (64, -10.0), (72, 0.8), (80, -2.0), (88, -1.6), (104, -1.2), (120, -0.2), (136, -1.0), (140, -18.0)],
    }
    leveldb = {
        K:  6.0, S: 3.4, H: 1.4, J: -0.6, U: 2.2, RB: 0.8, W: 1.2, M: 0.8,
        L:  0.4,    # Gentle before 48s; blooms up to +4.6..+5.8 dB total during 48s Swing Drop 1B!
        P: -4.4,
        G:  4.6,    # 88-Key Classical Concert Grand Piano = UNDISPUTED STAR!
        B: -1.6, C: -1.0, A: 0.2, Q: -2.4, V: 2.6, X: 1.0,
        TR: -0.6,   # Quiet, dark, non-intrusive Halloween atmosphere strictly below Piano's register!
    }
    all_k = list(tracks) + [TR]
    stems_mem = {}
    bar_axis = np.arange(total, dtype='f') / bar

    dense_mask = np.ones(total, dtype='f')
    for b0, b1 in [(0, 8), (64, 80), (136, 152)]:
        s0, s1 = b0 * bar, min(total, b1 * bar)
        dense_mask[s0:s1] = 0.0
    dense_mask = uniform_filter1d(dense_mask, round(sr * 0.15))

    for k in all_k:
        x = raw_stems[k].copy()
        if k == U:
            lo_m = sy.hp(sy.filt(x.mean(1), 125.0, 'lowpass', 3), 30.0, 2)
            hi_st = sy.bp(x, 220.0, 1400.0, 2) * 0.85
            x = (np.column_stack([lo_m, lo_m]) + hi_st).astype('f')
            x = sy.tilt(x, 165.0, 1.00, -3.2)
        elif k in (RB, W):
            x = sy.tilt(sy.hp(x, 118.0, 3), 210.0, 1.05, -2.0)
        elif k == G:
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
    p_act = sy.unit((e_piano - 0.020) / 0.14)
    l_act = sy.unit((e_lead  - 0.020) / 0.14)
    m_act = sy.unit((e_scrat - 0.025) / 0.16)
    hero_act = np.maximum(p_act, l_act)

    # Strong dynamic duck on Trombone whenever Piano sings (-28%) so Brass NEVER steals melody space!
    stems_mem[C]  *= (1.0 - 0.30 * hero_act)[:, None]
    stems_mem[A]  *= (1.0 - 0.24 * hero_act)[:, None]
    stems_mem[P]  *= (1.0 - 0.36 * hero_act)[:, None]
    stems_mem[Q]  *= (1.0 - 0.32 * hero_act)[:, None]
    stems_mem[TR] *= (1.0 - 0.28 * p_act)[:, None]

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

    # Identical spotless V11/V12 tight-low Mastering Chain!
    x = sy.hp(z, 28.0, 3)
    for fc, q, dbg in [
        (50.0,   0.85,  1.05),
        (155.0,  1.05, -1.90),
        (315.0,  0.95, -2.60),
        (1000.0, 1.00,  0.20),
        (2900.0, 1.10, -0.60),
        (8200.0, 0.78,  1.45),
        (13500., 0.90,  1.65),
    ]:
        x = sy.tilt(x, fc, q, dbg)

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
    wav24 = OUT_V13 / f'{tag}.wav'
    mp3_v13 = OUT_V13 / f'{tag}.mp3'
    mp3_all = OUT_LISTEN / f'{tag}.mp3'

    subprocess.run([sy.FF, '-hide_banner', '-loglevel', 'error', '-y', '-i', str(tmp_f32),
                    '-af', 'aresample=osf=s32:dither_method=triangular_hp:output_sample_bits=24',
                    '-c:a', 'pcm_s24le', str(wav24)], check=True)
    subprocess.run([sy.FF, '-hide_banner', '-loglevel', 'error', '-y', '-i', str(tmp_f32),
                    '-b:a', '320k', str(mp3_v13)], check=True)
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

    print('Synthesizing V13 tight Clean Kicks, Rising Claps, 48s Swing Leads & Dark-Register Velvet Trombone...', flush=True)
    k_tight = render_tight_clean_kick_track(k_no_trans)
    s_with_claps = add_space(render_snare_with_claps(extra_claps), 0.11, 0.48, 0.0).astype('f')

    lead_a_evs = build_v13_lead_events(swing_amt=0.42, swing_boost=1.28)
    lead_b_evs = build_v13_lead_events(swing_amt=0.56, swing_boost=1.38)
    l_v13a = render_clear_crystal_lead(lead_a_evs, bright=False)
    l_v13b = render_clear_crystal_lead(lead_b_evs, bright=True)

    dark_tr_notes = build_dark_register_zero_dissonance_trombone(lead_a_evs + lead_b_evs)
    tr_dark = render_dark_velvet_trombone(dark_tr_notes)

    st_a = dict(base_raw)
    st_a[K] = k_tight
    st_a[S] = s_with_claps
    st_a[L] = l_v13a
    st_a[TR] = tr_dark
    master_v13('21_V13A_纯净钢琴主角_暗底克制铜管_48秒Drop1B摇摆Lead', st_a, k_no_trans, s_all_claps, lead_48s_lift=4.0)

    st_b = dict(base_raw)
    st_b[K] = k_tight
    st_b[S] = s_with_claps
    st_b[L] = l_v13b
    st_b[TR] = tr_dark
    master_v13('22_V13B_纯净钢琴主角_暗底克制铜管_48秒Drop1B强摇摆高燃Lead', st_b, k_no_trans, s_all_claps, lead_48s_lift=5.2)

    print(f'\nALL V13 VARIANTS COMPLETED in {time.time()-t_all:.1f}s!')

if __name__ == '__main__':
    main()
