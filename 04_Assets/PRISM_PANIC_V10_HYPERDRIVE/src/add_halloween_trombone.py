"""Add a REAL, ZERO-LATENCY, SPOOKY HALLOWEEN TROMBONE track (`28_halloween_trombone_a2.wav` built from
FL Studio 2024's genuine recorded `20 TRO MLON A2ogg.wav` orchestral trombone!) + its own dedicated
Playlist Sidechain Automation Track directly to the user's latest HYPERDRIVE.flp!

Preserves 100% of all user edits, all 0x4000 note flags, clean club Kicks, zero-clash Lead, & 11 existing SC tracks!
Adds:
  - Compact 250KB WAV: `28_halloween_trombone_a2.wav` (genuine recorded orchestral Trombone, root A2 = MIDI 45!)
  - Channel 38: `39 Halloween Trombone (万圣节长号)` -> Native FL Sampler (root=45, Volume ADSR enabled, Mixer Insert 14)
  - Mixer Insert 14 (`14 Halloween Trombone`):
      * Receives 0% Pure Sidechain Send from Insert 1 (Kick)
      * Slot 0: Fruity Limiter COMP Sidechain (SC=1)
      * Slot 1: Fruity Reeverb 2 (`Large Hall`, 28% wet -> haunted cathedral trombone atmosphere!)
  - Playlist Track 24 (`24 Halloween Trombone (万圣节长号)`): Modular 8-bar Phrase Patterns (Bars 0-139; Outro 2 silent!)
  - Channel 39 + Playlist Track 25 (`25 SC -> 24 Halloween Trombone (长号侧链)`): Dedicated Sidechain Depth Automation Clip!
"""
from pathlib import Path
import struct, sys
import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).parent))
from package_native_flp import parse_flp, save_flp, num, FL_DIR, EDM_TPL
from add_playlist_sidechain import _load_auto_template, build_auto_data
from add_per_track_sidechain import BASE_SHAPE, _scale_curve, _make_limiter_state
from score_v10 import sr, bars, chord_at
import synth_v10 as sy

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / 'work'
ONESHOTS = WORK / 'NativeSamples'
SRC_FLP = WORK / 'user_latest4_HYPERDRIVE.flp'
DST_FLP = WORK / 'halloween_trombone_HYPERDRIVE.flp'
TROMB_WAV_SRC = FL_DIR / r'Data\Patches\Packs\Legacy\Instruments\Orchestral\Trombone\20 TRO MLON A2ogg.wav'
TROMB_WAV_NAME = '28_halloween_trombone_a2.wav'
HALL_REV_FST = FL_DIR / r'Data\Patches\Plugin presets\Effects\Fruity Reeverb 2\Large Hall.fst'

def build_trombone_oneshot():
    """Create a rich, warm, dark, 2.8-second sustained real recorded Orchestral Trombone WAV (root A2 = MIDI 45)."""
    src = sy.read_audio(str(TROMB_WAV_SRC))
    # Trim leading silence while keeping authentic brass mouthpiece attack!
    m_env = np.abs(src).max(axis=1)
    st_i = max(0, int(np.argmax(m_env > 0.01)) - 10)
    src = src[st_i:]
    # Smoothly extend sustain to 2.8s via seamless crossfaded middle loop if needed
    target_n = round(2.8 * sr)
    if len(src) < target_n:
        lo = min(len(src) // 3, round(0.45 * sr))
        hi = max(lo + 4000, len(src) - round(0.25 * sr))
        span = hi - lo
        pos = np.arange(target_n, dtype='d')
        idx = np.clip(np.where(pos < hi, pos, lo + span - np.abs(((pos - lo) % (2 * span)) - span)), 0, len(src) - 1)
        y = np.column_stack([np.interp(idx, np.arange(len(src)), src[:, c]) for c in range(2)]).astype('f')
    else:
        y = src[:target_n].copy()
    # Add rich gothic brass warmth & gentle concert stereo width (zero harshness!)
    y = sy.hp(y, 65.0, 2)
    y = sy.tilt(sy.tilt(y, 240.0, 0.85, 2.2), 1150.0, 0.90, 1.8)
    y = sy.filt(y, 5800.0, 'lowpass', 2)
    # Subtle wide brass section feel (2ms stereo micro-spread)
    q = round(sr * 0.0022)
    y = np.column_stack([y[:, 0], np.roll(y[:, 1], q) * 0.96 + y[:, 0] * 0.04]).astype('f')
    fade = round(0.18 * sr)
    y[-fade:] *= np.linspace(1.0, 0.0, fade, dtype='f')[:, None]
    pk = float(np.abs(y).max())
    if pk > 1e-6:
        y *= 0.90 / pk
    out_p = ONESHOTS / TROMB_WAV_NAME
    sf.write(out_p, y, sr, format='WAV', subtype='PCM_16')
    print(f'Created real Orchestral Trombone WAV: {out_p.name} ({out_p.stat().st_size/1e3:.0f} KB, root=A2/45)')
    return out_p

def make_note(pos, ch, length, key, vel, pan=64):
    return struct.pack(
        '<IHHIHH8B',
        int(pos), 0x4000, int(ch), max(24, int(length)), int(key),
        0, 120, 0, 64, 0, int(pan), max(1, min(127, int(vel))), 128, 128,
    )

def _tromb_root(r):
    while r < 41:
        r += 12
    while r > 55:
        r -= 12
    return r

def _tromb_fifth(r, cname):
    tr = _tromb_root(r)
    return tr + (6 if 'b5' in cname else 7)

def _tromb_third(r, tones):
    tr = _tromb_root(r)
    for t in tones:
        iv = (t - r) % 12
        if iv in (3, 4):
            n = tr + iv
            return n if n <= 62 else n - 12
    return tr + 7

def compose_halloween_trombone_section(sb, ch_id):
    """Compose authentic Gothic / Halloween Trombone swells, Phrygian blasts & fanfares (Bars 0-139; Outro 2 silent!)."""
    notes = []
    if sb in (64, 144):
        return notes

    for lb in range(8):
        b = sb + lb
        if b >= bars:
            break
        r0, t0, c0 = chord_at(b, 0.0)
        r8, t8, c8 = chord_at(b, 8.0)
        tr0, tf0, t3_0 = _tromb_root(r0), _tromb_fifth(r0, c0), _tromb_third(r0, t0)
        tr8, tf8, t3_8 = _tromb_root(r8), _tromb_fifth(r8, c8), _tromb_third(r8, t8)
        sh = 1 if b >= 120 else 0

        if sb == 0:
            # Intro (0-7): Haunted Cathedral Overture — deep mysterious sustained Trombone swells!
            vel = 62 + lb * 3
            notes.append(make_note(lb * 384, ch_id, 340, tr0, vel, 58))
            notes.append(make_note(lb * 384, ch_id, 340, tf0, vel - 8, 70))
            if lb in (3, 7):
                notes.append(make_note(lb * 384 + 192, ch_id, 176, 56 + sh, vel + 4, 64))

        elif sb in (8, 16):
            # Act I (8-23): Gothic Ballroom stabs & spooky harmonic-minor descending sighs!
            if lb % 2 == 0:
                notes.append(make_note(lb * 384,       ch_id, 132, tr0, 82, 58))
                notes.append(make_note(lb * 384,       ch_id, 132, tf0, 74, 70))
                notes.append(make_note(lb * 384 + 240, ch_id, 110, t3_8, 76, 64))
            elif lb in (3, 7):
                notes.append(make_note(lb * 384,       ch_id, 176, 53 + sh, 84, 60))  # F3 (b9!)
                notes.append(make_note(lb * 384 + 192, ch_id, 176, 52 + sh, 88, 68))  # E3
                notes.append(make_note(lb * 384 + 192, ch_id, 176, 56 + sh, 80, 62))  # G#3
            else:
                notes.append(make_note(lb * 384,       ch_id, 220, tr0, 74, 60))
                notes.append(make_note(lb * 384,       ch_id, 220, t3_0, 68, 68))

        elif sb in (24, 80):
            # Build-Ups (24-31 & 80-87): Ominous Rising Haunted Brass Crescendo!
            if lb < 7:
                vel = 68 + lb * 6
                notes.append(make_note(lb * 384, ch_id, 340, tr0, vel, 58))
                notes.append(make_note(lb * 384, ch_id, 340, tf0, vel - 6, 70))
                if lb >= 4:
                    notes.append(make_note(lb * 384, ch_id, 340, tr0 + 12, vel - 4, 64))
            else:
                notes.append(make_note(lb * 384, ch_id, 96, 52 + sh, 100, 58))
                notes.append(make_note(lb * 384, ch_id, 96, 56 + sh, 94, 70))

        elif sb in (32, 40, 104, 112, 120, 128):
            # Choruses & Finale: Epic Castlevania / Haunted Ballroom Brass Fanfare!
            vel = 94 if sb >= 120 else 88
            if b in (118, 119):
                for step_pos in ((0, 192) if b == 118 else (0, 96, 192, 288)):
                    notes.append(make_note(lb * 384 + step_pos, ch_id, 86 if b == 119 else 176, tr0, vel + 8, 58))
                    notes.append(make_note(lb * 384 + step_pos, ch_id, 86 if b == 119 else 176, tf0, vel + 4, 70))
            elif 'Bb' in c0:
                # SIGNATURE HALLOWEEN NEAPOLITAN Bb BRASS BLAST!
                notes.append(make_note(lb * 384,       ch_id, 268, tr0, vel + 10, 56))
                notes.append(make_note(lb * 384,       ch_id, 268, tf0, vel + 6,  72))
                notes.append(make_note(lb * 384,       ch_id, 268, t3_0, vel + 2, 64))
                notes.append(make_note(lb * 384 + 288, ch_id, 84,  tr0 - 1, vel + 4, 64))
            elif lb in (0, 4):
                notes.append(make_note(lb * 384,       ch_id, 264, tr0, vel, 58))
                notes.append(make_note(lb * 384,       ch_id, 264, tf0, vel - 6, 70))
                notes.append(make_note(lb * 384 + 288, ch_id, 88,  t3_8, vel - 2, 64))
            elif lb in (3, 7):
                notes.append(make_note(lb * 384,       ch_id, 176, tr0, vel + 2, 58))
                notes.append(make_note(lb * 384,       ch_id, 176, t3_0, vel - 2, 70))
                notes.append(make_note(lb * 384 + 192, ch_id, 88,  tf8, vel + 4, 60))
                notes.append(make_note(lb * 384 + 288, ch_id, 88,  tr8 + 12, vel + 6, 68))
            else:
                notes.append(make_note(lb * 384,       ch_id, 176, tr0, vel - 4, 58))
                notes.append(make_note(lb * 384 + 192, ch_id, 176, tr8, vel - 2, 70))
                notes.append(make_note(lb * 384 + 192, ch_id, 176, tf8, vel - 8, 60))

        elif sb in (48, 56):
            # Drop 1B (48-63, PHRYGIAN Am -> Bb): PEAK HALLOWEEN TROMBONE "BWAAAAM" SECTION!!
            if b == 63:
                notes.append(make_note(lb * 384, ch_id, 180, tr0, 96, 58))
                notes.append(make_note(lb * 384, ch_id, 180, tf0, 90, 70))
            elif sb == 48:
                vel = 100 if lb in (0, 1, 5) else 92
                notes.append(make_note(lb * 384,       ch_id, 224, tr0, vel, 56))
                notes.append(make_note(lb * 384,       ch_id, 224, tf0, vel - 4, 72))
                notes.append(make_note(lb * 384 + 240, ch_id, 124, t3_0, vel - 6, 64))
            else:
                notes.append(make_note(lb * 384,       ch_id, 132, tr0, 92, 58))
                notes.append(make_note(lb * 384,       ch_id, 132, tf0, 86, 70))
                if lb % 2 == 1:
                    notes.append(make_note(lb * 384 + 240, ch_id, 118, t3_8, 86, 64))

        elif sb == 72:
            # Breakdown 2 (72-79): Haunting warm low Trombone cathedral swells!
            vel = 56 + lb * 4
            notes.append(make_note(lb * 384, ch_id, 340, tr0, vel, 58))
            notes.append(make_note(lb * 384, ch_id, 340, tf0, vel - 8, 70))

        elif sb in (88, 96):
            # Drop 2A Psy & Triplet: Dark Halloween Brass stabs on phrase starts!
            if lb in (0, 1, 4, 5):
                notes.append(make_note(lb * 384, ch_id, 232, tr0, 88, 58))
                notes.append(make_note(lb * 384, ch_id, 232, tf0, 82, 70))
            elif lb == 7:
                notes.append(make_note(lb * 384,       ch_id, 176, tr0, 90, 58))
                notes.append(make_note(lb * 384 + 192, ch_id, 176, t3_0, 94, 70))

        elif sb == 136:
            # Outro 1 (136-139): Gentle dying low Trombone sighs -> completely silent by Bar 140!
            if lb < 4:
                vel = max(42, 66 - lb * 8)
                notes.append(make_note(lb * 384, ch_id, 330, tr0, vel, 58))
                notes.append(make_note(lb * 384, ch_id, 330, tf0, vel - 8, 70))

    return notes

def add_halloween_trombone(src_path, dst_path, wav_ref=TROMB_WAV_NAME):
    head, evs = parse_flp(src_path)
    ch_tpl_auto, hdr_prefix, footer = _load_auto_template()

    _, rv_evs = parse_flp(HALL_REV_FST)
    rv_map = {e: d for e, d in rv_evs if e in (212, 213)}
    _, eevs = parse_flp(EDM_TPL)
    lim_hdr_tpl = eevs[3082][1]
    lim_base_vals = struct.unpack('<41i4B', eevs[3085][1])
    lim_tromb_state = _make_limiter_state(lim_base_vals, 195, 650, 3200)

    # Extract Ch 23 (Strings & Choir Sampler) template — already has clean Sampler Volume ADSR & polyphony!
    sm_start = sm_end = None
    for idx, (e, d) in enumerate(evs):
        if e == 64:
            cid = struct.unpack('<H', d)[0]
            if cid == 23:
                sm_start = idx
            elif cid == 24 and sm_start is not None:
                sm_end = idx
                break
    assert sm_start is not None and sm_end is not None
    sm_tpl = evs[sm_start:sm_end]

    existing_chs = [struct.unpack('<H', d)[0] for e, d in evs if e == 64]
    n_orig_ch = max(existing_chs) + 1
    assert n_orig_ch == 38, f'Expected 38 channels, got {n_orig_ch}'
    ch_tromb = 38       # Channel 38: Halloween Trombone (Real Recorded Sampler, ZERO latency!)
    ch_tromb_sc = 39    # Channel 39: Sidechain Depth Automation Clip
    n_new_ch = 40

    existing_pids = [struct.unpack('<H', d)[0] for e, d in evs if e == 65]
    next_pid = max(existing_pids) + 1

    # 1. Build Channel 38 (Native Sampler with real `28_halloween_trombone_a2.wav`, root=45 A2, smooth ADSR!)
    tromb_hex = 'dd6622'
    tromb_ch_evs = []
    env_idx = 0
    for e, d in sm_tpl:
        if e == 64:
            tromb_ch_evs.append((64, ch_tromb))
        elif e == 203:
            tromb_ch_evs.append((203, '39 Halloween Trombone (万圣节长号)'))
        elif e == 128:
            tromb_ch_evs.append((128, num(bytes.fromhex(tromb_hex))))
        elif e == 22:
            tromb_ch_evs.append((22, 14))  # Mixer Insert 14!
        elif e == 196:
            tromb_ch_evs.append((196, wav_ref))
        elif e == 219:
            tromb_ch_evs.append((219, d[:4] + struct.pack('<I', 9600) + d[8:]))
        elif e == 215:
            # Root MIDI = 45 (A2 = exact recorded pitch of 20 TRO MLON A2ogg.wav!)
            tromb_ch_evs.append((215, d[:8] + bytes([1]) + d[9:16] + struct.pack('<I', 45) + d[20:]))
        elif e == 218:
            if env_idx == 1:
                vals = list(struct.unpack('<17i', d))
                vals[0] = 5       # Volume ADSR ON
                vals[2] = 100     # DEL = 0
                vals[3] = 2800    # Natural 18ms warm brass bow/breath attack
                vals[4] = 100     # HOLD = 0
                vals[5] = 100     # DEC = 0
                vals[6] = 128     # SUS = 100%
                vals[7] = 21000   # Smooth natural brass hall release
                d = struct.pack('<17i', *vals)
            env_idx += 1
            tromb_ch_evs.append((218, d))
        else:
            tromb_ch_evs.append((e, d))

    # 2. Build Channel 39 (Automation Clip for Insert 14 Trombone Sidechain Depth!)
    tromb_curve = _scale_curve(BASE_SHAPE, 0.00, 0.78)
    tromb_auto_bytes = build_auto_data(hdr_prefix, footer, tromb_curve)
    tromb_sc_ch_evs = []
    for e, d in ch_tpl_auto:
        if e == 64:
            tromb_sc_ch_evs.append((64, ch_tromb_sc))
        elif e == 203:
            tromb_sc_ch_evs.append((203, 'SC 24 Halloween Trombone'))
        elif e == 128:
            tromb_sc_ch_evs.append((128, num(bytes.fromhex(tromb_hex))))
        elif e == 234:
            tromb_sc_ch_evs.append((234, tromb_auto_bytes))
        else:
            tromb_sc_ch_evs.append((e, d))

    # 3. Compose 8-bar modular Halloween Trombone Patterns -> Playlist Track 24 (track_idx = 499 - 23 = 476)!
    sec_names = {
        0: 'Intro Haunted', 8: 'Act1 Gothic-1', 16: 'Act1 Gothic-2', 24: 'Build1 Brass',
        32: 'Chorus1A Fanfare', 40: 'Chorus1B Neapolitan', 48: 'Drop1B Phrygian', 56: 'Drop1B Neuro',
        72: 'Break2 Swell', 80: 'Build2 Brass', 88: 'Drop2A Psy', 96: 'Drop2A Triplet',
        104: 'Chorus2A Fanfare', 112: 'Chorus2B KeyLift', 120: 'Finale1 Bbm Brass', 128: 'Finale2 Storm',
        136: 'Outro1 Midnight',
    }
    new_pat_note_evs = []
    new_pat_meta_evs = []
    new_clips = []
    total_tromb_notes = 0

    for sb in range(0, bars, 8):
        pnotes = compose_halloween_trombone_section(sb, ch_tromb)
        if not pnotes:
            continue
        pid = next_pid
        next_pid += 1
        total_tromb_notes += len(pnotes)
        pname = f'{sec_names.get(sb, f"B{sb+1}")} | Halloween Trombone'
        buf = b''.join(sorted(pnotes, key=lambda b: (struct.unpack_from('<I', b, 0)[0], struct.unpack_from('<H', b, 12)[0])))
        new_pat_note_evs.extend([(65, pid), (224, buf)])
        new_pat_meta_evs.extend([(65, pid), (193, pname), (150, num(bytes.fromhex(tromb_hex)))])
        new_clips.append(struct.pack(
            '<IHHIHH8BffI4ifi',
            sb * 384, 20480, 20480 + pid, 8 * 384, 499 - 23,
            0, 120, 0, 64, 0, 64, 100, 128, 128,
            -1.0, -1.0, 950 + (sb // 8), 0, 0, 0, 0, 1.0, 0,
        ))

    new_clips.append(struct.pack(
        '<IHHIHH8BffI4ifi',
        0, 20480, ch_tromb_sc, 152 * 384, 499 - 24,
        0, 120, 0, 64, 0, 64, 100, 128, 128,
        0.0, 608.0, 980, 0, 0, 0, 0, 1.0, 0,
    ))

    tromb_sc_link = (227, struct.pack('<5I', ch_tromb_sc << 16, 0, ((0x2000 + (14 << 6) + 0) << 16) | 0x1f01, 0x8, 0x1d5))

    idx_first_65 = next(i for i, (e, d) in enumerate(evs) if e == 65)
    idx_first_64 = next(i for i, (e, d) in enumerate(evs) if e == 64)
    idx_99 = next(i for i, (e, d) in enumerate(evs) if e == 99)

    out_evs = []
    cur_mix = -1
    skip_next_239 = False

    for idx, (e, d) in enumerate(evs):
        if idx == idx_first_65:
            out_evs.append(tromb_sc_link)
        if idx == idx_first_64:
            out_evs.extend(new_pat_note_evs)
        if idx == idx_99:
            out_evs.extend(tromb_ch_evs)
            out_evs.extend(tromb_sc_ch_evs)
            out_evs.extend(new_pat_meta_evs)

        if e == 233:
            # CRITICAL FL Studio 2024 requirement: ALL 60-byte Playlist clips in ev=233 MUST be sorted by ascending position!
            all_clips = [d[o:o + 60] for o in range(0, len(d), 60)] + new_clips
            all_clips.sort(key=lambda c: (struct.unpack_from('<I', c, 0)[0], struct.unpack_from('<H', c, 12)[0]))
            out_evs.append((233, b''.join(all_clips)))
            continue

        if skip_next_239 and e == 239:
            skip_next_239 = False
            continue
        skip_next_239 = False
        if e == 238:
            tid = struct.unpack('<I', d[:4])[0]
            if tid == 24:
                d = d[:4] + struct.pack('<I', num(bytes.fromhex(tromb_hex))) + d[8:]
                out_evs.append((238, d))
                out_evs.append((239, '24 Halloween Trombone (万圣节长号)'))
                skip_next_239 = True
                continue
            if tid == 25:
                d = d[:4] + struct.pack('<I', num(bytes.fromhex(tromb_hex))) + d[8:]
                out_evs.append((238, d))
                out_evs.append((239, '25 SC -> 24 Halloween Trombone (长号侧链)'))
                skip_next_239 = True
                continue
            out_evs.append((238, d))
            continue

        if e == 236:
            cur_mix += 1
            if cur_mix == 14:
                out_evs.append((149, num(bytes.fromhex(tromb_hex))))
                out_evs.append((204, '14 Halloween Trombone'))
            out_evs.append((e, d))
            continue

        if cur_mix == 14 and e == 204 and d.decode('utf-16le', errors='ignore').strip('\0') == '':
            continue

        if cur_mix == 14 and e == 98:
            slot = struct.unpack('<H', d)[0]
            if slot == 0:
                hdr = struct.pack('<II', 14, 0) + lim_hdr_tpl[8:]
                out_evs.extend([
                    (201, 'Fruity Limiter'),
                    (212, hdr),
                    (155, 0),
                    (128, num(bytes.fromhex(tromb_hex))),
                    (213, lim_tromb_state),
                    (98, 0),
                ])
                continue
            if slot == 1:
                hdr = struct.pack('<II', 14, 1) + rv_map[212][8:]
                out_evs.extend([
                    (201, 'Fruity Reeverb 2'),
                    (212, hdr),
                    (155, 0),
                    (128, num(bytes.fromhex(tromb_hex))),
                    (213, rv_map[213]),
                    (98, 1),
                ])
                continue

        if e == 235 and cur_mix == 1:
            rt = bytearray(d)
            rt[14] = 1
            out_evs.append((235, bytes(rt)))
            continue

        if e == 225:
            extra = b''.join([
                struct.pack('<3i', 0, ((0x2000 + (1 << 6)) << 16) | (0x1f40 + 14), 0),
                struct.pack('<3i', 0, ((0x2000 + (14 << 6) + 1) << 16) | 0x1f01, 3584),  # 28% Large Hall Reverb!
            ])
            out_evs.append((225, d + extra))
            continue

        out_evs.append((e, d))

    save_flp(dst_path, head, out_evs, n_new_ch)
    print(f'Halloween Trombone Sampler FLP saved: {dst_path} ({dst_path.stat().st_size} B, {n_new_ch} chs, {total_tromb_notes} Trombone notes!)')

if __name__ == '__main__':
    build_trombone_oneshot()
    # Point to the user's folder path for local playback, while zip uses relative filename!
    user_wav_path = str(ONESHOTS / TROMB_WAV_NAME)
    add_halloween_trombone(SRC_FLP, DST_FLP, wav_ref=user_wav_path)
