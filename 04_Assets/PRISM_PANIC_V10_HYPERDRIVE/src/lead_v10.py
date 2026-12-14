"""PRISM PANIC X — Dada-daizu (打打だいず) & Camellia (山茶花) Razor-Sharp Cyber-Metal Lead Engine (V2).

Built for MAXIMUM aggression, bite, electric sheen, and boss-track impact:
  1. Real Downloaded AKWF Aggressive Wavetables (AKWF_distorted_0018, AKWF_bitreduced_0006,
     AKWF_bsaw_0005, AKWF_eguitar_0004) — 5-voice stereo detuned dynamic wavetable morphing!
  2. True Analog Hard-Sync Oscillator (3.6x -> 1.85x pitch-ratio sweep on every attack!)
     + Hot Sustained Through-Zero FM (2:1 + 3.5:1 metallic operators) -> razor blade edge!
  3. Real Chromatic High-Gain Metal Lead Guitar (`DARK STAR METAL_E2..C6`) + Real Downloaded
     Multisampled `Super Saw` layered cleanly in the 700Hz-6.5kHz shred presence zone!
  4. Dual-Stage Asymmetric Tube/Diode Hard-Clipping + 82% Heavy 3-Band OTT + Razor Presence EQ
     + Crisp 0.8ms Laser-Snap Attack + Expressive Portamento & Vibrato!
"""
from pathlib import Path
from functools import lru_cache
import os, subprocess
import numpy as np
import soundfile as sf
from scipy import signal
from scipy.ndimage import uniform_filter1d
import imageio_ffmpeg
from score_v10 import sr, step, total

tau = 2.0 * np.pi
LEADS_DIR = Path(__file__).resolve().parents[1]/'samples'/'leads'
FL_GTR = Path(r'C:\Program Files\Image-Line\FL Studio 2024\Data\Patches\Packs\Legacy\Instruments\Guitar\Guitar\Electric Guitar 01')
FF = os.environ.get('FFMPEG') or imageio_ffmpeg.get_ffmpeg_exe()

def _unit(x):
    return np.clip(x, 0.0, 1.0)

def _filt(x, f, mode='lowpass', o=2):
    return signal.sosfilt(signal.butter(o, f, btype=mode, output='sos', fs=sr), x, axis=0)

def _hp(x, f, o=2):
    return _filt(x, f, 'highpass', o)

def _bp(x, a, b, o=2):
    return _filt(x, [a, b], 'bandpass', o)

def _tilt(x, f, q, db_g):
    a = 10.0 ** (db_g / 40.0)
    w = tau * f / sr
    h = np.sin(w) / (2.0 * q)
    c = -2.0 * np.cos(w)
    return signal.lfilter([1 + h * a, c, 1 - h * a], [1 + h / a, c, 1 - h / a], x, axis=0)

def _polyblep_saw(phase, dt):
    p = phase - np.floor(phase)
    y = 2.0 * p - 1.0
    m1 = p < dt
    t1 = p[m1] / np.maximum(dt[m1], 1e-7)
    y[m1] -= (t1 + t1 - t1 * t1 - 1.0)
    m2 = p > (1.0 - dt)
    t2 = (p[m2] - 1.0) / np.maximum(dt[m2], 1e-7)
    y[m2] -= (t2 * t2 + t2 + t2 + 1.0)
    return y

def _polyblep_pulse(phase, dt, pw=0.25):
    return _polyblep_saw(phase, dt) - _polyblep_saw((phase + pw) % 1.0, dt)

@lru_cache(None)
def _load_akwf(rel):
    """Load downloaded AKWF single-cycle wavetable, normalize to unit RMS, resample to 2048-point table."""
    x, _ = sf.read(LEADS_DIR / rel, dtype='float32')
    if x.ndim > 1:
        x = x.mean(1)
    x = x - x.mean()
    x /= max(1e-6, float(np.sqrt((x * x).mean())))
    # Resample cleanly to 2048 samples with periodic wrap point
    n = 2048
    idx = np.linspace(0, len(x), n, endpoint=False)
    tbl = np.interp(idx, np.arange(len(x)), x, period=len(x)).astype('f')
    return tbl

def _wt_read(tbl, ph):
    """Linearly interpolated periodic wavetable lookup (0..1 phase)."""
    n = len(tbl)
    p = (ph % 1.0) * n
    i0 = p.astype(np.int32)
    frac = p - i0
    i1 = (i0 + 1) % n
    return tbl[i0] * (1.0 - frac) + tbl[i1] * frac

_NOTES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']

@lru_cache(None)
def _read_audio_stereo(p_str):
    p = Path(p_str)
    try:
        x, s = sf.read(p, dtype='float32')
        if s != sr:
            g = np.gcd(sr, s)
            x = signal.resample_poly(x, sr // g, s // g, axis=0).astype('f')
        return np.column_stack([x, x]).astype('f') if x.ndim == 1 else x.astype('f')
    except Exception:
        raw = p.read_bytes()
        if b'OggS' in raw:
            out = subprocess.check_output(
                [FF, '-v', 'error', '-f', 'ogg', '-i', 'pipe:', '-ar', str(sr), '-ac', '2', '-f', 'f32le', '-'],
                input=raw[raw.index(b'OggS'):]
            )
        else:
            out = subprocess.check_output(
                [FF, '-v', 'error', '-i', str(p), '-ar', str(sr), '-ac', '2', '-f', 'f32le', '-']
            )
        return np.frombuffer(out, dtype='<f4').reshape(-1, 2).copy()

@lru_cache(None)
def _metal_guitar_bank():
    items = []
    for f in FL_GTR.glob('*DARK STAR METAL_*OGG.wav'):
        tag = f.stem.split('METAL_')[-1].replace('OGG', '')
        oct_i = int(tag[-1])
        nm = tag[:-1]
        if nm in _NOTES:
            midi_n = (oct_i + 1) * 12 + _NOTES.index(nm)
            items.append((midi_n, str(f)))
    return sorted(items)

@lru_cache(256)
def _render_metal_gtr_note(n, l_sec):
    """Pitch-accurate high-gain heavy metal lead guitar note (DARK STAR METAL) for Dada/Camellia shred layer!"""
    bank = _metal_guitar_bank()
    # Keep guitar in screaming lead register (MIDI 64..84 -> E4..C6)
    n_g = n
    while n_g > 86:
        n_g -= 12
    base_n, p_str = min(bank, key=lambda kv: abs(kv[0] - n_g))
    src = _read_audio_stereo(p_str)
    # Trim leading silence
    m_env = np.abs(src).max(axis=1)
    st_i = max(0, int(np.argmax(m_env > 0.02)) - 8)
    src = src[st_i:]
    rate = 2.0 ** ((n_g - base_n) / 12.0)
    t = np.arange(max(1, round((l_sec + 0.09) * sr)), dtype='f') / sr
    pos = t * sr * rate
    lo_s = min(len(src) // 3, round(sr * 0.25))
    hi_s = max(lo_s + 1000, len(src) - round(sr * 0.15))
    span = hi_s - lo_s
    idx = np.clip(np.where(pos < hi_s, pos, lo_s + span - np.abs(((pos - lo_s) % (2 * span)) - span)), 0, len(src) - 1)
    y = np.column_stack([np.interp(idx, np.arange(len(src)), src[:, c]) for c in range(2)]).astype('f')
    # Aggressive high-gain tube amp shred push + clean HPF so it locks tightly into the lead!
    y = _hp(y, 380.0, 2)
    y = np.tanh(y * 3.8 + 0.18 * np.clip(y * 3.8, -1.5, 1.5) ** 2)
    y = _tilt(_bp(y, 420.0, 11500.0, 2), 2800.0, 0.90, 3.6)
    e = _unit(t / 0.0012) * np.exp(-np.maximum(0.0, t - l_sec) / 0.032)
    y *= e[:, None]
    r = float(np.sqrt((y[:max(1, round(l_sec * sr))] ** 2).mean() + 1e-12))
    return (y * (0.20 / max(r, 1e-5))).astype('f')

@lru_cache(None)
def _supersaw_sample_bank():
    sdir = LEADS_DIR / 'supersaw'
    items = []
    for f in sdir.rglob('*.ogg'):
        # e.g. "Super Saw A#4.ogg"
        tag = f.stem.replace('Super Saw ', '').strip()
        if len(tag) >= 2 and tag[-1].isdigit():
            oct_i = int(tag[-1])
            nm = tag[:-1]
            if nm in _NOTES:
                midi_n = (oct_i + 1) * 12 + _NOTES.index(nm)
                items.append((midi_n, str(f)))
    return sorted(items)

@lru_cache(256)
def _render_supersaw_sample(n, l_sec):
    """Real downloaded multisampled Super Saw note for massive physical oscillator grit!"""
    bank = _supersaw_sample_bank()
    if not bank:
        return np.zeros((max(1, round((l_sec + 0.08) * sr)), 2), dtype='f')
    base_n, p_str = min(bank, key=lambda kv: abs(kv[0] - n))
    src = _read_audio_stereo(p_str)
    rate = 2.0 ** ((n - base_n) / 12.0)
    t = np.arange(max(1, round((l_sec + 0.08) * sr)), dtype='f') / sr
    pos = t * sr * rate
    lo_s = min(len(src) // 4, round(sr * 0.25))
    hi_s = max(lo_s + 1000, len(src) - round(sr * 0.20))
    span = hi_s - lo_s
    idx = np.clip(np.where(pos < hi_s, pos, lo_s + span - np.abs(((pos - lo_s) % (2 * span)) - span)), 0, len(src) - 1)
    y = np.column_stack([np.interp(idx, np.arange(len(src)), src[:, c]) for c in range(2)]).astype('f')
    y = _bp(y, 260.0, 15200.0, 2)
    e = _unit(t / 0.0012) * np.exp(-np.maximum(0.0, t - l_sec) / 0.030)
    y *= e[:, None]
    r = float(np.sqrt((y[:max(1, round(l_sec * sr))] ** 2).mean() + 1e-12))
    return (y * (0.18 / max(r, 1e-5))).astype('f')

def _ott_aggressive(x, gate, amount=0.82):
    """Ferocious 3-Band Camellia / Dada-daizu OTT Multiband Smash (solid electrified wall of presence!)."""
    b_lo = _bp(x, 190.0, 1150.0, 2).astype('f')
    b_mid = _bp(x, 1150.0, 4800.0, 2).astype('f')
    b_hi = _bp(x, 4800.0, 15800.0, 2).astype('f')
    win = round(sr * 0.018)
    out = np.zeros_like(x)
    # Push upper-mid & crystal air HARD — zero softness!
    specs = [
        (b_lo,  0.19, 1.24, 2.2),
        (b_mid, 0.16, 1.00, 2.2),
        (b_hi,  0.11, 0.84, 1.8),
    ]
    active = uniform_filter1d((gate > 0.04).astype('f'), round(sr * 0.014))
    for band, tgt, gain_w, max_boost in specs:
        r = np.sqrt(np.maximum(1e-7, uniform_filter1d((band * band).mean(1), win)))
        ratio = np.clip((tgt / r) ** 0.64, 0.36, max_boost)
        g = 1.0 + active * amount * (ratio - 1.0)
        out += band * (g * gain_w)[:, None]
    return out.astype('f')

def _hyper_chorus(x):
    """Tight Serum Hyper/Dimension chorus keeping center razor-focused and sides huge."""
    n = len(x)
    t = np.arange(n, dtype='f') / sr
    idx = np.arange(n, dtype='f')
    wl = np.zeros(n, dtype='f')
    wr = np.zeros(n, dtype='f')
    taps = [
        (0.0052, 0.0012, 0.72, 0.00, 0, 0.28),
        (0.0094, 0.0016, 0.88, 1.57, 1, 0.28),
        (0.0136, 0.0014, 0.56, 3.14, 0, 0.20),
        (0.0172, 0.0018, 0.78, 4.71, 1, 0.20),
    ]
    for bd, dp, rt, ph, ch, w in taps:
        d_s = (bd + dp * np.sin(tau * rt * t + ph)) * sr
        pos = np.clip(idx - d_s, 0, n - 1)
        s = np.interp(pos, idx, x[:, ch]).astype('f')
        if ch == 0:
            wl += s * w; wr -= s * (w * 0.30)
        else:
            wr += s * w; wl -= s * (w * 0.30)
    return np.column_stack([x[:, 0] * 0.94 + wl * 0.34, x[:, 1] * 0.94 + wr * 0.34]).astype('f')

def _ducked_space(x, dry_gate):
    """Lush singing plate reverb + dotted-8th ping-pong delay so Silky Lead notes bloom FULL & LONG!"""
    rng = np.random.default_rng(20261)
    src = _bp(x, 480.0, 11200.0, 2).astype('f')
    duck = 1.0 - 0.52 * uniform_filter1d(dry_gate, round(sr * 0.045))
    dly = np.zeros_like(x)
    q = round(3 * step)
    for tap, w in enumerate((0.32, 0.18, 0.09, 0.04)):
        off = (tap + 1) * q
        if off < len(x):
            dly[off:] += (src[:-off, ::-1] if tap % 2 == 0 else src[:-off]) * w
    ir_len = round(sr * 1.85)
    t_ir = np.arange(ir_len, dtype='f') / sr
    rev = np.zeros_like(x)
    for c in range(2):
        ir = _bp(rng.standard_normal(ir_len), 450.0, 10200.0, 2).astype('f')
        ir *= _unit(t_ir / 0.024) * np.exp(-t_ir * 3.4)
        ir[:round(sr * 0.016)] = 0.0
        ir /= (np.linalg.norm(ir) + 1e-9)
        rev[:, c] = signal.oaconvolve(src[:, c], ir)[:len(x)]
    return (x + (dly * 0.28 + rev * 0.30) * duck[:, None]).astype('f')

def render_hyperdrive_lead(lead_events, violin_fn=None):
    """Render Lead (L) as a fierce, razor-sharp Dada-daizu / Camellia Cyber-Metal Synth Lead!"""
    n_tot = total
    target_midi = np.full(n_tot, 78.0, dtype='f')
    amp = np.zeros(n_tot, dtype='f')
    atk_env = np.zeros(n_tot, dtype='f')
    fm_env = np.zeros(n_tot, dtype='f')
    sync_env = np.zeros(n_tot, dtype='f')
    vib_env = np.zeros(n_tot, dtype='f')
    pitch_zap = np.zeros(n_tot, dtype='f')

    w_anthem = np.zeros(n_tot, dtype='f')
    w_high = np.zeros(n_tot, dtype='f')
    w_verse = np.zeros(n_tot, dtype='f')
    w_neuro = np.zeros(n_tot, dtype='f')
    w_psy = np.zeros(n_tot, dtype='f')

    gtr_layer = np.zeros((n_tot, 2), dtype='f')
    ss_layer = np.zeros((n_tot, 2), dtype='f')

    evs = sorted(lead_events, key=lambda e: e.t)
    last_midi = 78.0
    prev_end = -999999

    for idx, e in enumerate(evs):
        st = round(e.t * step)
        dur_s = max(round(sr * 0.042), round(e.d * step))
        en = min(n_tot, st + dur_s)
        if st >= n_tot or en <= st:
            continue

        gap_s = st - prev_end
        is_legato = (0 <= gap_s <= round(sr * 0.036))
        next_st = round(evs[idx + 1].t * step) if idx + 1 < len(evs) else n_tot
        has_next_legato = (0 <= (next_st - en) <= round(sr * 0.036))

        base_a = e.a.split('-')[0]
        is_verse = (base_a == 'verse_lead')
        is_neuro = (base_a == 'neuro_lead')
        is_psy = (base_a == 'psy_lead')
        is_high = ('high' in e.a)

        seg_len = en - st
        t_seg = np.arange(seg_len, dtype='f') / sr

        # Snappy expressive portamento + electric pitch-snap attack!
        if is_legato and abs(e.n - last_midi) >= 1:
            glide_tau = 0.012 if abs(e.n - last_midi) >= 4 else 0.0085
            target_midi[st:en] = e.n + (last_midi - e.n) * np.exp(-t_seg / glide_tau)
        else:
            target_midi[st:en] = float(e.n)

        # Signature Dada/Camellia razor laser-click pitch transient on note onsets!
        if is_psy:
            pitch_zap[st:en] = 6.5 * np.exp(-t_seg / 0.0055)
        elif not is_legato or e.d >= 2.0:
            pitch_zap[st:en] = (4.2 if is_neuro else 2.8) * np.exp(-t_seg / 0.0042)

        rel_len = min(n_tot - en, round(sr * (0.38 if not is_psy else 0.18)))
        if rel_len > 0 and not has_next_legato:
            target_midi[en:en + rel_len] = float(e.n)

        # FULL, SATURATED, LONG-SINGING SUSTAIN (no choppy thin stabs!)
        atk_t = 0.0014 if not is_legato else 0.0028
        a_seg = np.minimum(1.0, t_seg / atk_t) * e.v
        if is_verse:
            a_seg *= (0.86 + 0.24 * np.exp(-t_seg / 0.11))
        elif is_psy:
            a_seg *= (0.82 + 0.30 * np.exp(-t_seg / 0.08))
        else:
            # Thick, full, sustained singing body!
            a_seg *= (1.00 + 0.18 * np.exp(-t_seg / 0.035))
            if has_next_legato and seg_len > round(sr * 0.018):
                dip = np.ones(seg_len, dtype='f')
                d_n = round(sr * 0.005)
                dip[-d_n:] = np.linspace(1.0, 0.86, d_n)
                a_seg *= dip
        amp[st:en] = np.maximum(amp[st:en], a_seg)
        if rel_len > 0 and not has_next_legato:
            t_rel = np.arange(rel_len, dtype='f') / sr
            amp[en:en + rel_len] = np.maximum(amp[en:en + rel_len], a_seg[-1] * np.exp(-t_rel / (0.15 if not is_psy else 0.08)))

        # Fast wavetable & hard-sync attack sweep (sweeps aggressive distorted wavetable & sync ratio!)
        atk_env[st:en] = np.maximum(atk_env[st:en], np.exp(-t_seg / 0.048))
        sync_env[st:en] = np.maximum(sync_env[st:en], 0.28 + 0.72 * np.exp(-t_seg / (0.042 if not is_neuro else 0.070)))
        fm_flr = 0.52 if not is_neuro else 0.78
        fm_env[st:en] = np.maximum(fm_env[st:en], fm_flr + (1.0 - fm_flr) * np.exp(-t_seg / 0.045))

        if dur_s >= round(sr * 0.17) and not is_psy:
            vib_env[st:en] = _unit((t_seg - 0.08) / 0.12)

        tail_end = en + (rel_len if not has_next_legato else 0)
        if is_verse:
            w_verse[st:tail_end] = 1.0
        elif is_neuro:
            w_neuro[st:tail_end] = 1.0
        elif is_psy:
            w_psy[st:tail_end] = 1.0
        else:
            w_anthem[st:tail_end] = 1.0
            if is_high:
                w_high[st:tail_end] = 1.0

        # LAYER REAL HIGH-GAIN METAL GUITAR (`DARK STAR METAL`) + DOWNLOADED `Super Saw` SAMPLE!
        l_sec = e.d * step / sr
        if not is_psy:
            gy = _render_metal_gtr_note(e.n, l_sec)
            ge = min(n_tot, st + len(gy))
            gw = 0.72 if is_neuro else (0.48 if not is_verse else 0.34)
            gtr_layer[st:ge] += gy[:ge - st] * (e.v * gw)

        if not is_neuro:
            sy = _render_supersaw_sample(e.n, l_sec)
            se = min(n_tot, st + len(sy))
            sw = 0.38 if not is_psy else 0.28
            ss_layer[st:se] += sy[:se - st] * (e.v * sw)

        last_midi = float(e.n)
        prev_end = en

    w_sum = np.maximum(1e-5, w_anthem + w_verse + w_neuro + w_psy)
    w_anthem = uniform_filter1d(w_anthem / w_sum, 96)
    w_high = uniform_filter1d(w_high, 96)
    w_verse = uniform_filter1d(w_verse / w_sum, 96)
    w_neuro = uniform_filter1d(w_neuro / w_sum, 96)
    w_psy = uniform_filter1d(w_psy / w_sum, 96)

    t_all = np.arange(n_tot, dtype='f') / sr
    vib = 0.17 * vib_env * np.sin(tau * 5.8 * t_all)
    f0 = (440.0 * (2.0 ** ((target_midi + pitch_zap + vib - 69.0) / 12.0))).astype('f')
    dt0 = f0 / sr
    rng = np.random.default_rng(77777)

    # =========================================================================
    # LAYER 1: REAL DOWNLOADED AKWF AGGRESSIVE WAVETABLES (5-Voice Stereo Morph!)
    # =========================================================================
    wt_dist = _load_akwf('akwf_distorted/AKWF_distorted_0018.wav')
    wt_dist2 = _load_akwf('akwf_distorted/AKWF_distorted_0008.wav')
    wt_bit = _load_akwf('akwf_bitreduced/AKWF_bitreduced_0006.wav')
    wt_bsaw = _load_akwf('akwf_sawbright/AKWF_bsaw_0005.wav')
    wt_egtr = _load_akwf('akwf_eguitar/AKWF_eguitar_0004.wav')

    wt_l = np.zeros(n_tot, dtype='f')
    wt_r = np.zeros(n_tot, dtype='f')
    wt_voices = [
        (0.0,   0.00, 1.15, wt_dist),
        (-7.5, -0.55, 0.88, wt_bsaw),
        (7.8,   0.55, 0.88, wt_bsaw),
        (-16.5,-0.92, 0.78, wt_dist2),
        (17.1,  0.92, 0.78, wt_egtr),
    ]
    for cents, pan_v, w, tbl in wt_voices:
        dt_v = dt0 * float(2.0 ** (cents / 1200.0))
        ph = (float(rng.random()) + np.cumsum(dt_v, dtype='d')) % 1.0
        osc = _wt_read(tbl, ph.astype('f')) * w
        # Morph in vicious AKWF_bitreduced harmonic grit on every attack!
        osc = osc * (1.0 - 0.42 * atk_env) + _wt_read(wt_bit, ph.astype('f')) * (0.52 * atk_env * w)
        wt_l += osc * float(np.sqrt(0.5 * (1.0 - pan_v)))
        wt_r += osc * float(np.sqrt(0.5 * (1.0 + pan_v)))

    # =========================================================================
    # LAYER 2: TRUE ANALOG HARD-SYNC + HOT METALLIC FM SCREAM CORE!
    # =========================================================================
    ph0 = (np.cumsum(dt0, dtype='d') % 1.0).astype('f')
    ph_sub = (np.cumsum(dt0 * 0.5, dtype='d') % 1.0).astype('f')
    # Hard-Sync slave oscillator resets every master cycle (sweeps 3.6x -> 1.85x!)
    sync_ratio = 1.65 + 2.10 * sync_env
    ph_sync_l = (ph0 * sync_ratio) % 1.0
    ph_sync_r = (((ph0 + 0.005) % 1.0) * (sync_ratio * 1.008)) % 1.0
    hs_l = (2.0 * ph_sync_l - 1.0) * (1.0 - 0.15 * ph0)
    hs_r = (2.0 * ph_sync_r - 1.0) * (1.0 - 0.15 * ph0)

    # Hot metallic FM (2:1 + 3.5:1 + feedback)
    mod2 = np.sin(tau * (2.0 * ph0) + 0.52 * np.sin(tau * (4.0 * ph0)))
    mod35 = np.sin(tau * (3.5 * ph0) + 0.45 * np.sin(tau * (7.0 * ph0)))
    fm_idx = 0.85 + 2.40 * fm_env
    fm_l = np.sin(tau * ph0 + fm_idx * (0.62 * mod2 + 0.38 * mod35))
    fm_r = np.sin(tau * (ph0 + 0.003) + fm_idx * (0.62 * np.sin(tau * (2.0 * ph0 + 0.12)) + 0.38 * mod35))

    # =========================================================================
    # LAYER 3: RAZOR +1 OCTAVE 25% SQUARE / CHIPTUNE BLADE + SUB-OCTAVE POWER!
    # =========================================================================
    ph_hi_l = (np.cumsum(dt0 * 2.0 * 0.996, dtype='d') % 1.0).astype('f')
    ph_hi_r = (np.cumsum(dt0 * 2.0 * 1.004, dtype='d') % 1.0).astype('f')
    blade_l = _polyblep_pulse(ph_hi_l, dt0 * 2.0, 0.25)
    blade_r = _polyblep_pulse(ph_hi_r, dt0 * 2.0, 0.25)
    blade = _bp(np.column_stack([blade_l, blade_r]).astype('f'), 1400.0, 9200.0, 2)

    power = (0.56 * _polyblep_saw(ph_sub, dt0 * 0.5) + 0.40 * _polyblep_pulse(ph_sub, dt0 * 0.5, 0.35)).astype('f')
    # Gentle breath transient (no piercing hiss)
    click_nz = _bp(rng.standard_normal((n_tot, 2)).astype('f'), 2800.0, 8800.0, 2) * (0.06 * atk_env[:, None])

    # Combine 4 fat, silky-aggressive voices (tamed top-end blade so zero shrillness!)
    sig_ant = np.column_stack([
        wt_l * 0.46 + hs_l * 0.26 + fm_l * 0.28 + power * 0.42,
        wt_r * 0.46 + hs_r * 0.26 + fm_r * 0.28 + power * 0.42,
    ]).astype('f') + blade * (0.10 + 0.08 * w_high[:, None]) + click_nz

    sig_ver = np.column_stack([
        wt_l * 0.44 + hs_l * 0.36 + fm_l * 0.24 + power * 0.34,
        wt_r * 0.44 + hs_r * 0.36 + fm_r * 0.24 + power * 0.34,
    ]).astype('f') + blade * 0.08 + click_nz

    sig_neu = np.column_stack([
        fm_l * 0.50 + hs_l * 0.34 + wt_l * 0.34 + power * 0.44,
        fm_r * 0.50 + hs_r * 0.34 + wt_r * 0.34 + power * 0.44,
    ]).astype('f') + click_nz

    sig_psy = np.column_stack([
        hs_l * 0.42 + fm_l * 0.42 + wt_l * 0.34 + power * 0.26,
        hs_r * 0.42 + fm_r * 0.42 + wt_r * 0.34 + power * 0.26,
    ]).astype('f') + blade * 0.10 + click_nz

    sig = (sig_ant * w_anthem[:, None]
           + sig_ver * w_verse[:, None]
           + sig_neu * w_neuro[:, None]
           + sig_psy * w_psy[:, None]) * amp[:, None]

    # Blend in the REAL High-Gain Metal Guitar (`DARK STAR METAL`) + Real Downloaded `Super Saw`!
    sig = (sig + gtr_layer + ss_layer).astype('f')

    # =========================================================================
    # LAYER 4: HYPER CHORUS + DUAL-STAGE HARD DIODE SATURATION + 82% HEAVY OTT!
    # =========================================================================
    sig = _hyper_chorus(sig)

    # Stage 1: 2x Oversampled Fierce Asymmetric Diode Hard-Clipper (gives razor-sharp electric grit!)
    drv = (2.40 * w_verse + 2.85 * w_anthem + 3.60 * w_neuro + 2.95 * w_psy)[:, None]
    up = signal.resample_poly(sig * drv, 2, 1, axis=0)
    up = up + 0.18 * np.clip(up, -1.6, 1.6) ** 2
    sat_up = up / np.power(1.0 + np.abs(up) ** 3.8, 1.0 / 3.8)
    sig = signal.resample_poly(sat_up, 1, 2, axis=0)[:n_tot].astype('f')

    # Stage 2: Rich 64% 3-Band OTT (thick, lush, singing body, zero shrill fizz!)
    sig = _ott_aggressive(sig, _unit(amp * 2.5), amount=0.64)

    # Stage 3: Full-Bodied Silky EQ (thick warm low-mids + smooth singing presence, zero ear-piercing spikes!)
    sig = _filt(_hp(sig, 165.0, 2), 11400.0, 'lowpass', 3)
    sig = _tilt(sig, 450.0,  0.85,  2.8)   # Thick, full low-mid body!
    sig = _tilt(sig, 1050.0, 0.85,  1.8)   # Muscular singing core
    sig = _tilt(sig, 3600.0, 1.25, -2.8)   # Smooth anti-shrill notch
    sig = _tilt(sig, 6800.0, 1.10, -2.2)   # Silky non-fatiguing sheen

    # Lush singing plate & ping-pong space so notes feel full & connected!
    sig = _ducked_space(sig, _unit(amp * 2.5))

    # Strong, full-bodied, authoritative RMS (0.280!)
    active = sig[amp > 0.05]
    if len(active) > 0:
        cur_rms = float(np.sqrt((active * active).mean() + 1e-12))
        sig *= (0.280 / max(cur_rms, 1e-5))
    pk = float(abs(sig).max())
    if pk > 0.92:
        sig *= (0.92 / pk)
    return sig.astype('f')
