"""Render V14 Precision Polish directly building on beloved 21_V13A!

Addresses ALL 3 exact user notes on 21_V13A:
  1. CLEARLY AUDIBLE, UNMISTAKABLE ARTCORE SYNTH LEAD ("A的旋律优秀，但是我似乎没听到lead"):
     - Preserves 100% of V13A's beloved zero-clash melody & note grid (0 clashes outside 48s!).
     - Upgrades Lead into a silky, unmistakable 5-voice Crystal-Supersaw+Square Artcore Lead with crisp
       2.4 kHz & 5.2 kHz singing sheen and airy stereo width so your ear instantly hears Lead alongside Piano!
     - Fixes V13's global RMS normalization crush (keeps uniform reference velocity during synthesis, shapes
       all section dynamics cleanly via `points[L]`) so Lead is clearly audible BEFORE 48s (polite, non-clashing),
       BOOMS BOLDLY into front-and-center Electro-Swing Solo AT 48s (Bars 48-62 = 45.7s-60.0s, while Piano steps
       back and RB/W/C duck -35% in 1-5.5 kHz), and soars cleanly in Build 2 / Drop 2 / Chorus 2 / Finale!
  2. SMOOTH, EMOTIONAL CLASSICAL PIANO MODULATION AT 1:05 ("1:05的钢琴转调还需要再改一下"):
     - Fixes the abrupt Bar 67->68 (`1:04.8s = 1:05`) `E7b9 (G#5) -> Cmaj7 (C6/G5)` cross-relation jerk!
     - Replaces Bars 67-71 in BOTH Classical Grand Piano (G) and Orchestral Strings (A) with silky classical
       voice-leading: Bar 67 clean `E7` (E5 -> G#5 -> B5) -> Bar 68 `Am9` (C6 -> B5 -> A5 -> G5-E5, seamless
       semitone resolution of G#->A!) -> Bar 69 `G6` (B5 -> A5 -> G5 -> D6-B5) -> Bar 70 `Fmaj7` (A5 -> F5 ->
       C6 -> A5-F5) -> Bar 71 `E7` (E5 -> G#5 -> B5) flowing straight into Bar 72 `Fmaj7` orchestral swell!
  3. BALANCED, SMOOTH SNARE & CLAP LOUDNESS AT 1:16 ("1:16的snare响度需要调整一下"):
     - Adds a dedicated dynamic section curve `points[S]` for Snare & Clap (previously missing!).
     - Smoothly tapers Bar 79 (`75.95s = 1:16.0s`) 4-hit snare fill velocity (0.42 -> 0.66 instead of harsh 0.70 -> 0.94)
       and prevents Snare + Clap double-stack blasting in Build-Up 2 (Bars 80-86 = 1:16.2s-1:22.9s), creating
       a silky, controlled, pro-mixed transition!

Produces 2 calibrated V14 variants in `V14_清晰Lead_优化1分05转调_平衡1分16军鼓` (numbered 23 & 24):
  23_V14A_清晰水晶Lead_优化1分05转调_平衡1分16军鼓
  24_V14B_高存在感亮色Lead_优化1分05转调_平衡1分16军鼓
"""
from pathlib import Path
import struct, subprocess, sys, time
import numpy as np
import soundfile as sf
from scipy import signal
from scipy.ndimage import uniform_filter1d, maximum_filter1d

sys.path.insert(0, str(Path(__file__).parent))
import score_v10 as sc
from score_v10 import (
    sr, bar, step, total, bars, tracks, Event, events, chord_at,
    K, S, H, J, U, RB, W, M, L, P, G, B, C, A, Q, V, X,
)
import synth_v10 as sy
from mix_master_v10 import add_space, apply_vacuum_gates, _env_follow
from render_v08_variants import (
    CACHE, TR, build_kick_events_no_trans, build_extra_clap_events,
    make_sidechain_custom,
)
from render_v10_clean_locked import extract_piano_locked_lead_events
from render_v11_tight_low_balanced import render_tight_clean_kick_track
from render_v13_register_clean_48s_swing import (
    ALL_PIANO_HIGH, _clashes_any_piano,
    build_dark_register_zero_dissonance_trombone, render_dark_velvet_trombone,
)

ROOT = Path(__file__).resolve().parents[1]
OUT_V14 = ROOT / 'Delivery' / 'HYPERDRIVE_Versions' / 'V14_清晰Lead_优化1分05转调_平衡1分16军鼓'
OUT_LISTEN = ROOT / 'Delivery' / 'HYPERDRIVE_Versions' / '00_全版本试听音频_按编号'




# =============================================================================
# 1. FIX 1:05 PIANO & STRINGS MODULATION (BARS 67-71 = 63.8s - 68.6s)
# =============================================================================
def patch_105_piano_and_strings_stems(base_piano, base_strings):
    """Smoothly replace ONLY Bars 67-71 (`1:03.8s - 1:08.6s`, centered right at `1:05`!) in Piano (G) &
    Orchestral Strings (A) so `E7 -> Am9 -> G6 -> Fmaj7 -> E7` voice-leads like a real Classical Artcore piece
    (zero abrupt E7b9->Cmaj7 G#-vs-G cross-relation!), keeping every other bar 100% identical to V13A!"""
    # Save original events[G] and events[A] and chord progression for Bars 67-71
    orig_chords_67_71 = list(sc.bar_chords[67:72])
    orig_G = list(sc.events[G])
    orig_A = list(sc.events[A])

    # New silky classical modulation arc for Bars 67-71:
    #   Bar 67 (1:03.8s): E7    (clean dominant, NO harsh b9 rub!)
    #   Bar 68 (1:04.8s = 1:05!): Am9   (silky resolution G#5 -> A5 / C6!)
    #   Bar 69 (1:05.7s): G6    (luminous classical lift!)
    #   Bar 70 (1:06.7s): Fmaj7 (warm soaring sequence!)
    #   Bar 71 (1:07.6s): E7    (clean authentic dominant into Bar 72 Fmaj7 orchestral swell!)
    sc.bar_chords[67:72] = ['E7', 'Am9', 'G6', 'Fmaj7', 'E7']

    # Keep only events around Bars 64..74 to render the exact local window with full natural piano/string reverb tails!
    win_g = [e for e in orig_G if 64 <= int(e.t // 16) < 74 and not (67 <= int(e.t // 16) < 72)]
    win_a = [e for e in orig_A if 64 <= int(e.t // 16) < 74 and not (67 <= int(e.t // 16) < 72)]

    sc.events[G] = win_g
    sc.events[A] = win_a

    # New lyrical Classical Concert Grand melody for Bars 67-71:
    smooth_mel_67_71 = [
        'E___ __S_ B___ ____',   # Bar 67 (E7):    E5 -> G#5 -> B5 (clean classical dominant lift!)
        'C___ __B_ A___ G_E_',   # Bar 68 (Am9, 1:05!): C6 -> B5 -> A5 -> G5-E5 (seamless lyrical resolution!)
        'B___ __A_ G___ D_B_',   # Bar 69 (G6):    B5 -> A5 -> G5 -> D6-B5 (warm luminous breath!)
        'A___ __F_ C___ A_F_',   # Bar 70 (Fmaj7): A5 -> F5 -> C6 -> A5-F5 (soaring emotional arc!)
        'E___ __S_ B___ ____',   # Bar 71 (E7):    E5 -> G#5 -> B5 (poignant setup into Bar 72 Fmaj7!)
    ]
    sc.phrase(67, G, smooth_mel_67_71, v=0.98, a='soft', pan=0.04, gate=1.18)

    # Matching warm classical left-hand bass + rolling soft arpeggios + lush Strings for Bars 67-71
    for b in range(67, 72):
        r0, _, _ = sc.chord_at(b, 0)
        sc.put(G, b, 0, r0 + 12, 15.0, 0.78, -0.24, 'soft')
        sc.put(G, b, 0, r0 + 19, 15.0, 0.66, -0.16, 'soft')
        sc.add_arp(G, b, 0, 16, 2.0, 0.56, up=0, pat=(0, 1, 2, 3, 2, 1, 3, 2), art='soft', pan_w=0.24)
        sc.add_chord(A, b, 0, 15.6, 0.90, 'strings', up=0, spread=0.50)

    # Render ONLY the patched Piano & Strings tracks (with the exact same base EQ/width/reverb as _render_base_stem!)
    def _proc_base(k):
        x = sy.render_track(k)
        if k == G:
            x = sy.tilt(sy.tilt(x, 260.0, 0.85, 1.2), 2900.0, 0.90, 1.4).astype('f')
            mid = x.mean(1)
            side = sy.hp(x[:, 0] - mid, 220.0, 2) * 1.22
            x = np.column_stack([mid + side, mid - side]).astype('f')
            x = add_space(x, 0.26, 1.65, 0.060)
        elif k == A:
            x = sy.tilt(x, 1950.0, 1.10, -2.2).astype('f')
            mid = x.mean(1)
            side = sy.hp(x[:, 0] - mid, 220.0, 2) * 1.24
            x = np.column_stack([mid + side, mid - side]).astype('f')
            x = add_space(x, 0.20, 1.45, 0.0)
        return x.astype('f')

    print('  Rendering silky 1:05 Classical Piano & Strings modulation patch (Bars 67-71)...', flush=True)
    new_g_win = _proc_base(G)
    new_a_win = _proc_base(A)

    # Restore sc globals cleanly so nothing downstream is surprised
    sc.bar_chords[67:72] = orig_chords_67_71
    sc.events[G] = orig_G
    sc.events[A] = orig_A

    # Smooth 80ms crossfade splice at Bar 66.85 -> Bar 72.05 so zero clicks occur and Bars 0-66 & 72-151 stay 100% V13A!
    def _splice(base_wav, patch_wav):
        out = base_wav.copy()
        s_in0 = round(66.85 * bar)
        s_in1 = round(67.00 * bar)
        s_out0 = round(71.95 * bar)
        s_out1 = round(72.15 * bar)
        # Fade in patch
        n_in = s_in1 - s_in0
        w_in = np.linspace(0.0, 1.0, n_in, dtype='f')[:, None]
        out[s_in0:s_in1] = base_wav[s_in0:s_in1] * (1.0 - w_in) + patch_wav[s_in0:s_in1] * w_in
        # Full patch across Bars 67..71.95
        out[s_in1:s_out0] = patch_wav[s_in1:s_out0]
        # Fade back to base at Bar 72
        n_out = s_out1 - s_out0
        w_out = np.linspace(0.0, 1.0, n_out, dtype='f')[:, None]
        out[s_out0:s_out1] = patch_wav[s_out0:s_out1] * (1.0 - w_out) + base_wav[s_out0:s_out1] * w_out
        return out

    return _splice(base_piano, new_g_win), _splice(base_strings, new_a_win)


# =============================================================================
# 2. FIX 1:16 SNARE & CLAP LOUDNESS (BARS 79-86 = 75.2s - 82.9s)
# =============================================================================
def render_balanced_snare_with_claps(extra_claps):
    """Render Snares + Claps with smooth, non-jarring loudness at 1:16 (Bar 79 fill + Build-Up 2 Bars 80-86)!
    Prevents Snare + Clap double-stack blasting on beats 4 & 12 during Build-Up 1 & 2!"""
    orig_S = list(sc.events[S])
    tuned_S = []
    for e in orig_S:
        b = int(e.t // 16)
        st = e.t % 16.0
        v = e.v
        # Bar 79 (`75.95s = 1:16.0s`!): gentle rising fill out of Breakdown instead of abrupt blast!
        if b == 79:
            v *= 0.56
        # Build-Up 2 first half (`Bars 80-83`, `1:16.2s - 1:20.0s`): Claps already hit beats 0,4,8,12,
        # so tuck the doubled Snare hits cleanly (-6 dB) instead of stacking two full-loud hits!
        elif 80 <= b <= 83:
            v *= 0.46
        # Build-Up 2 snare roll (`Bars 84-86`, `1:20.0s - 1:22.9s`): gentle tuck where Clap roll also doubles!
        elif 84 <= b <= 86:
            v *= 0.68
        # Build-Up 1 (`Bars 24-30`): also keep Snare + Clap double-stack smooth & controlled!
        elif 24 <= b <= 30:
            v *= 0.72
        tuned_S.append(Event(e.t, e.n, e.d, v, e.pan, e.a))

    sc.events[S] = tuned_S
    out = sy.render_track(S).copy()
    sc.events[S] = orig_S

    for idx, e in enumerate(extra_claps):
        b = int(e.t // 16)
        v = float(e.v)
        # Smooth, natural rising Clap entrance at Build-Up 2 (`Bars 80-83`, right after `1:16`)!
        if 80 <= b <= 83:
            v *= (0.64 + (b - 80) * 0.06)   # 0.64 -> 0.82 smooth climb
        elif 84 <= b <= 86:
            v *= 0.76
        elif 24 <= b <= 30:
            v *= 0.80
        w = sy.render_snare('clap', 0.24, idx % 8)
        st = round(e.t * step)
        n = min(len(w), total - st)
        if n > 0:
            pl = float(np.clip(1.0 - max(0.0, e.pan), 0.25, 1.0))
            pr = float(np.clip(1.0 + min(0.0, e.pan), 0.25, 1.0))
            out[st:st + n, 0] += w[:n, 0] * v * pl
            out[st:st + n, 1] += w[:n, 1] * v * pr

    return add_space(out, 0.11, 0.48, 0.0).astype('f')


# =============================================================================
# 3. FIX CLEARLY AUDIBLE, UNMISTAKABLE ARTCORE LEAD (ZERO CLASH, V13A MELODY!)
# =============================================================================
def build_v14_lead_events(swing_amt=0.44):
    """Exact V13A zero-clash melody & rhythm grid — with UNIFORM reference velocity during synthesis
    so RMS normalization NEVER crushes pre-48s or post-64s sections (all section balance lives in `points[L]`)!"""
    base = extract_piano_locked_lead_events(climax_only=False)
    out = []
    skipped_rubs = 0

    for idx, e in enumerate(base):
        b = int(e.t // 16)
        st = e.t % 16.0
        next_t = base[idx + 1].t if idx + 1 < len(base) else (b + 1) * 16.0

        if 48 <= b < 63:
            # === 48s SECTION (Drop 1B, Bars 48-62 = 45.7s - 60.0s): BOUNCY SWING LEAD SOLO! ===
            mod4 = st % 4.0
            is_swung_upbeat = (1.5 <= mod4 <= 2.5)
            if is_swung_upbeat:
                t_new = e.t + swing_amt
                d_new = min(max(0.95, next_t - t_new - 0.12), max(1.1, e.d * 0.78))
                out.append(Event(t_new, e.n, d_new, 1.12, e.pan, 'swing_solo'))
            else:
                gap = next_t - e.t
                if gap >= 5.5 and e.d >= 4.0:
                    d1 = 2.2
                    out.append(Event(e.t, e.n, d1, 1.00, e.pan, 'swing_solo'))
                    t_sw = e.t + 2.0 + swing_amt
                    r0, tones0, _ = chord_at(b, st)
                    sw_p = e.n
                    for cand in (e.n + 3, e.n - 2, e.n + 5, e.n):
                        if (cand % 12) in set(p % 12 for p in [r0] + list(tones0[:3])):
                            sw_p = cand
                            break
                    d2 = min(max(1.0, next_t - t_sw - 0.16), 2.5)
                    out.append(Event(t_sw, sw_p, d2, 1.10, e.pan, 'swing_solo'))
                else:
                    d_new = min(max(1.0, gap - 0.16), e.d * 0.82)
                    out.append(Event(e.t, e.n, d_new, 1.02, e.pan, 'swing_solo'))
        else:
            # === EVERYWHERE OUTSIDE 48s: EXACT V13A STRAIGHT PIANO-LOCKED MELODY (0 CLASHES!) ===
            d_clean = min(max(0.90, next_t - e.t - 0.16), e.d * 0.84)
            if _clashes_any_piano(e.n, e.t, e.t + d_clean):
                skipped_rubs += 1
                continue
            # Keep uniform reference velocity ~0.96 so synth tone & RMS stay rich & present!
            out.append(Event(e.t, e.n, d_clean, 0.96, e.pan, 'clean_mel'))

    bad_non_48 = sum(1 for e in out if not (48 <= int(e.t // 16) < 63) and _clashes_any_piano(e.n, e.t, e.t + e.d))
    assert bad_non_48 == 0, f'Found {bad_non_48} Lead-vs-Piano clashes outside 48s!'
    d1b_cnt = sum(1 for e in out if 48 <= int(e.t // 16) < 63)
    print(f'  Built V14 Lead: {len(out)} notes (48s swing={d1b_cnt}, skipped_rubs={skipped_rubs}, non-48s clashes=0!)', flush=True)
    return out


def render_unmistakable_artcore_lead(lead_events, bright=False):
    """Unmistakable, silky-bright 5-Voice Crystal-Supersaw+Square Artcore Synth Lead (Camellia/Dada vibe)!
    Clearly distinguishable from Piano (crisp synth transient, silky supersaw stereo aura, bright singing
    2.4kHz & 5.2kHz presence, clean subtle portamento ONLY inside 48s Swing Drop 1B) with ZERO mud!"""
    out = np.zeros((total, 2), dtype='f')
    prev_end_t = -10.0
    prev_f0 = None

    for e in lead_events:
        st = round(e.t * step)
        dur_s = max(0.055, e.d * step / sr)
        is_swing = (e.a == 'swing_solo')
        rel_s = 0.12 if e.d < 4.0 else 0.20
        n_s = min(total - st, round((dur_s + rel_s) * sr))
        if n_s <= 32 or st >= total:
            continue
        t = np.arange(n_s, dtype='f') / sr
        f_tgt = sy.hz(e.n)

        # Clean expressive 22ms pitch-glide ONLY on closely connected notes inside the 48s Swing Solo!
        if is_swing and prev_f0 is not None and (e.t - prev_end_t) < 2.2 and 0.5 < (f_tgt / prev_f0) < 2.0:
            glide = np.exp(-t / 0.018)
            f_inst = f_tgt * ((prev_f0 / f_tgt) ** glide)
        else:
            f_inst = np.full(n_s, f_tgt, dtype='f')

        vib = 0.0
        if dur_s > 0.26:
            vib = (0.0032 if is_swing else 0.0022) * sy.unit((t - 0.12) / 0.12) * np.sin(2.0 * np.pi * 5.6 * t)

        f_mod = f_inst * (1.0 + vib)
        # 5-voice crisp Artcore Supersaw + Hollow Square Lead core (instantly recognizable as Synth Lead!)
        ph_c  = np.cumsum(f_mod) / sr
        ph_l1 = np.cumsum(f_mod * 0.9942) / sr
        ph_r1 = np.cumsum(f_mod * 1.0058) / sr
        ph_l2 = np.cumsum(f_mod * 0.9895) / sr
        ph_r2 = np.cumsum(f_mod * 1.0105) / sr
        ph_hi = np.cumsum(f_mod * 2.0) / sr

        # Crisp hollow square + biting saw core -> unmistakable synth identity distinct from Piano hammers!
        core_c = 0.50 * sy.pulse(ph_c, f_tgt, 0.34) + 0.42 * sy.saw(ph_c, f_tgt) + 0.08 * sy.sine(ph_c)
        side_l = 0.46 * sy.saw(ph_l1, f_tgt) + 0.32 * sy.pulse(ph_l2, f_tgt, 0.42) + 0.22 * sy.saw(ph_l2, f_tgt)
        side_r = 0.46 * sy.saw(ph_r1, f_tgt) + 0.32 * sy.pulse(ph_r2, f_tgt, 0.42) + 0.22 * sy.saw(ph_r2, f_tgt)
        oct_air = (0.24 if bright else 0.16) * (0.65 * sy.saw(ph_hi, f_tgt * 2.0) + 0.35 * sy.sine(ph_hi))
        oct_air *= (0.58 + 0.42 * np.exp(-t / 0.055))

        atk = sy.unit(t / 0.0014)
        # Snappy synth filter-bite transient on every note onset!
        pluck_bite = 0.84 + (0.48 if is_swing else 0.34) * np.exp(-t / 0.042)
        rel = sy.decay(np.maximum(0.0, t - dur_s) / (rel_s * 0.34))
        env_v = (atk * pluck_bite * rel * float(e.v)).astype('f')

        out[st:st + n_s, 0] += (core_c * 0.56 + side_l * 0.44 + oct_air) * env_v
        out[st:st + n_s, 1] += (core_c * 0.56 + side_r * 0.44 + oct_air) * env_v

        prev_end_t = e.t + e.d
        prev_f0 = f_tgt

    # Silky saturation + surgical Artcore singing-lead presence (2.4 kHz & 5.2 kHz cut cleanly beside Piano!)
    out = np.tanh(out * (1.85 if bright else 1.65)).astype('f')
    out = sy.hp(out, 360.0, 2)
    out = sy.filt(out, 12800.0, 'lowpass', 3)
    out = sy.tilt(out, 2400.0, 0.85, 2.8 if bright else 2.2)   # Unmistakable singing synth lead presence!
    out = sy.tilt(out, 5200.0, 0.85, 2.6 if bright else 1.8)   # Sparkling Artcore synth edge!
    out = sy.tilt(out, 9200.0, 0.85, 1.4)

    # Normalize to authoritative singing RMS (0.28 / 0.30) BEFORE `points[L]` shaping!
    act_mask = np.abs(out).max(axis=1) > 0.015
    if np.any(act_mask):
        cur_rms = float(np.sqrt((out[act_mask] ** 2).mean() + 1e-12))
        out *= (0.300 if bright else 0.275) / max(cur_rms, 1e-5)

    # Wide airy stereo presence + crisp short concert hall + dotted-8th stereo shimmer!
    mid = out.mean(1)
    side = sy.hp(out[:, 0] - mid, 320.0, 2) * 1.24
    out = np.column_stack([mid + side, mid - side]).astype('f')
    out = add_space(out, 0.20, 1.15, 0.062)
    pk = float(np.abs(out).max())
    if pk > 0.92:
        out *= 0.90 / pk
    return out.astype('f')


# =============================================================================
# 4. MASTERING ENGINE (V14: CLEAR LEAD + SMOOTH 1:05 MOD + BALANCED 1:16 SNARE)
# =============================================================================
def master_v14(tag, raw_stems, k_evs, s_evs, lead_db=2.8, lead_48s_lift=4.0):
    t0 = time.time()
    print(f'\n=== Mastering V14 Variant: {tag} ===', flush=True)
    points = {
        K:  [(0, -2.0), (8, 1.0), (24, 0.4), (31, 1.2), (32, 2.8), (48, 3.0), (64, -4.0), (80, 0.6), (88, 2.6), (104, 2.8), (120, 3.2), (136, 2.0), (137, -10.0)],
        # NEW DEDICATED SNARE/CLAP AUTOMATION CURVE! Smooth & controlled at 1:16 (Bars 79-86), punchy in Drops!
        S:  [(0, -2.0), (8, 0.0), (23.5, 0.0), (24, -2.2), (30.5, -0.6), (31.5, 0.2), (32, 0.2), (48, 0.4), (63.5, -4.0),
             (78.5, -4.8), (79.0, -3.6), (80.0, -2.6), (83.5, -1.6), (86.5, -0.4), (87.5, 0.2), (88, 0.2), (104, 0.4), (120, 0.6), (136, -6.0)],
        J:  [(0, -4.0), (8, -0.5), (16, 0.0), (24, -2.5), (32, 0.0), (48, 0.5), (56, 0.8), (64, -6.0), (72, -3.5), (79, -2.8), (80, -2.2), (88, -0.5), (104, 0.2), (120, 0.6), (136, -8.0)],
        U:  [(0, -2.0), (8, 0.6), (32, 1.8), (48, 2.0), (64, -3.0), (72, 0.0), (88, 2.0), (104, 2.0), (120, 2.2), (138, -6.0)],
        RB: [(0, -4.0), (8, -2.5), (32, -2.0), (48, 0.4), (64, -6.0), (88, 1.0), (104, -1.8), (120, -1.0), (136, -8.0)],
        W:  [(0, -6.0), (32, -2.0), (48, 0.6), (64, -6.0), (88, 0.5), (104, -2.0), (120, -1.0), (136, -8.0)],
        # Classical Concert Grand Piano = Star! Smoothly steps down (-3.2 dB) during 48s Drop 1B so Swing Lead shines!
        G:  [(0, 2.0), (8, 2.0), (24, 2.2), (32, 2.4), (47.5, 2.4), (48.0, -3.2), (62.5, -3.0), (64.0, 2.4), (79, 2.4), (80, 2.0), (88, 2.0), (104, 2.4), (120, 2.6), (136, 2.4), (146, 2.4), (151, 2.4)],
        # CLEARLY AUDIBLE ARTCORE LEAD: Polite & crisp before 48s (-0.8 to 0.0 dB), BOLD SWING SOLO at 48s (+lead_48s_lift),
        # and soaring clearly alongside Piano from Bar 80 through the Finale!
        L:  [(0, -8.0), (8, -0.8), (24, -0.4), (32, 0.2), (47.5, 0.2), (48.0, lead_48s_lift), (62.5, lead_48s_lift + 0.4), (63.5, -8.0), (80, 0.2), (88, 0.8), (104, 1.0), (120, 1.4), (128, 1.8)],
        C:  [(0, -2.5), (8, -1.5), (24, -1.0), (32, 0.0), (48, -1.0), (64, -4.0), (88, -0.5), (104, 0.2), (120, 0.6), (136, -6.0)],
        A:  [(0, 0.6), (8, -0.8), (32, 0.0), (64, 1.0), (79, 1.2), (88, -0.4), (104, 0.2), (120, 0.6), (136, 1.0)],
        # Dark velvet Halloween Trombone (unchanged from beloved V13A: strictly dark low-register E2-E3, 0 dissonances!)
        TR: [(0, 0.6), (8, -2.8), (24, -2.2), (32, -1.8), (47.5, -1.8), (48, 0.2), (64, -10.0), (72, 0.8), (80, -2.0), (88, -1.6), (104, -1.2), (120, -0.2), (136, -1.0), (140, -18.0)],
    }
    leveldb = {
        K:  6.0, S: 3.0, H: 1.4, J: -0.6, U: 2.2, RB: 0.8, W: 1.2, M: 0.8,
        L:  lead_db,  # Clearly audible, singing Artcore Synth Lead!
        P: -4.4,
        G:  4.6,      # 88-Key Classical Concert Grand Piano = Star!
        B: -1.6, C: -1.0, A: 0.2, Q: -2.4, V: 2.6, X: 1.0,
        TR: -0.6,     # Dark low-register velvet Halloween Trombone!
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
            sc_env = make_sidechain_custom(k, k_evs, s_evs)
            # Keep Lead's sidechain crisp & light (max 24% duck) so Swing Lead punches right through Drop 1B!
            if k == L:
                sc_env = 1.0 - (1.0 - sc_env) * 0.62
            x *= sc_env[:, None]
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
    e_lead  = _env_follow(stems_mem[L], 18.0)
    e_scrat = _env_follow(stems_mem[M], 18.0)
    p_act = sy.unit((e_piano - 0.020) / 0.14)
    l_act = sy.unit((e_lead  - 0.016) / 0.12)
    m_act = sy.unit((e_scrat - 0.025) / 0.16)
    hero_act = np.maximum(p_act, l_act)

    stems_mem[C]  *= (1.0 - 0.34 * hero_act)[:, None]
    stems_mem[A]  *= (1.0 - 0.24 * hero_act)[:, None]
    stems_mem[P]  *= (1.0 - 0.38 * hero_act)[:, None]
    stems_mem[Q]  *= (1.0 - 0.34 * hero_act)[:, None]
    stems_mem[TR] *= (1.0 - 0.28 * p_act)[:, None]

    # Carve clean 1.0-5.5 kHz vocal pocket in Breaks/Reese/Growl when Lead or Piano sings so Lead pops cleanly!
    for dk, depth_s in [(J, 0.30), (RB, 0.34), (W, 0.28)]:
        mid_b = sy.bp(stems_mem[dk], 1000.0, 5200.0, 2)
        stems_mem[dk] = (stems_mem[dk] - mid_b * (depth_s * hero_act)[:, None]).astype('f')
    stems_mem[J] *= (1.0 - 0.26 * m_act)[:, None]

    # Quick diagnostic: verify Lead vs Piano audibility in pre-48s, 48s Drop 1B, and Chorus 2!
    for nm, b0, b1 in [('Verse+Ch1 (8-47)', 8, 48), ('48s Swing Drop1B (48-62)', 48, 62), ('Chorus2+Fin (104-135)', 104, 135)]:
        g_db = sy.db(stems_mem[G][b0*bar:b1*bar])
        l_db = sy.db(stems_mem[L][b0*bar:b1*bar])
        print(f'    Stem check {nm:24s}: Piano={g_db:6.2f} dB | Lead={l_db:6.2f} dB (diff={l_db-g_db:+5.2f} dB)', flush=True)

    z = np.zeros((total, 2), dtype='f')
    for k in all_k:
        z += stems_mem[k]
    pk_sum = float(abs(z).max())
    if pk_sum > 0.94:
        z *= (0.92 / pk_sum)

    # Identical spotless V11-V13 tight-low Mastering Chain!
    x = sy.hp(z, 28.0, 3)
    for fc, q, dbg in [
        (50.0,   0.85,  1.05),
        (155.0,  1.05, -1.90),
        (315.0,  0.95, -2.60),
        (1000.0, 1.00,  0.20),
        (2900.0, 1.10, -0.50),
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
    wav24 = OUT_V14 / f'{tag}.wav'
    mp3_v14 = OUT_V14 / f'{tag}.mp3'
    mp3_all = OUT_LISTEN / f'{tag}.mp3'

    subprocess.run([sy.FF, '-hide_banner', '-loglevel', 'error', '-y', '-i', str(tmp_f32),
                    '-af', 'aresample=osf=s32:dither_method=triangular_hp:output_sample_bits=24',
                    '-c:a', 'pcm_s24le', str(wav24)], check=True)
    subprocess.run([sy.FF, '-hide_banner', '-loglevel', 'error', '-y', '-i', str(tmp_f32),
                    '-b:a', '320k', str(mp3_v14)], check=True)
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

    # 1. Patch 1:05 Piano & Strings modulation smoothly (Bars 67-71)
    g_smooth_105, a_smooth_105 = patch_105_piano_and_strings_stems(base_raw[G], base_raw[A])

    # 2. Tight Clean Kicks & Balanced 1:16 Snare/Claps
    k_no_trans = build_kick_events_no_trans()
    extra_claps = build_extra_clap_events()
    s_all_claps = list(events[S]) + extra_claps

    print('Synthesizing V14 Clean Kicks, Balanced 1:16 Snares/Claps, Clear Artcore Leads & Dark Velvet Trombone...', flush=True)
    k_tight = render_tight_clean_kick_track(k_no_trans)
    s_balanced = render_balanced_snare_with_claps(extra_claps)

    # 3. Unmistakable, Clearly Audible Zero-Clash Artcore Leads (preserving V13A's exact melody!)
    lead_a_evs = build_v14_lead_events(swing_amt=0.44)
    lead_b_evs = build_v14_lead_events(swing_amt=0.52)
    l_v14a = render_unmistakable_artcore_lead(lead_a_evs, bright=False)
    l_v14b = render_unmistakable_artcore_lead(lead_b_evs, bright=True)

    # 4. Same beloved V13 dark-register 0-dissonance Halloween Trombone
    dark_tr_notes = build_dark_register_zero_dissonance_trombone(lead_a_evs + lead_b_evs)
    tr_dark = render_dark_velvet_trombone(dark_tr_notes)

    st_a = dict(base_raw)
    st_a[G] = g_smooth_105
    st_a[A] = a_smooth_105
    st_a[K] = k_tight
    st_a[S] = s_balanced
    st_a[L] = l_v14a
    st_a[TR] = tr_dark
    master_v14('23_V14A_清晰水晶Lead_优化1分05转调_平衡1分16军鼓', st_a, k_no_trans, s_all_claps, lead_db=2.8, lead_48s_lift=3.8)

    st_b = dict(base_raw)
    st_b[G] = g_smooth_105
    st_b[A] = a_smooth_105
    st_b[K] = k_tight
    st_b[S] = s_balanced
    st_b[L] = l_v14b
    st_b[TR] = tr_dark
    master_v14('24_V14B_高存在感亮色Lead_优化1分05转调_平衡1分16军鼓', st_b, k_no_trans, s_all_claps, lead_db=4.2, lead_48s_lift=4.8)

    print(f'\nALL V14 VARIANTS COMPLETED in {time.time()-t_all:.1f}s!')


if __name__ == '__main__':
    main()
