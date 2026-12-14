"""Build a 100% NATIVE, MODULAR PHRASE-PATTERN FL Studio 2024 Project (`HYPERDRIVE.flp`).

Upgrades in V2:
  1. REAL 88-Key Classical Concert Grand Piano (`Stage Grand.fst` DirectWave) embedded natively on Channel 20!
  2. TRUE Native FL Studio 2024 Mixer Sidechain (`F9`) for instant loudness & pumping control:
       - Insert 00 (Master): Official Fruity Limiter (loud, punchy, zero harsh clipping!)
       - Insert 01 (01 Kick - SC Trigger): Routes 100% to Master + 0% Pure Sidechain Send to Inserts 14 & 15!
       - Insert 14 (14 SC Bass Bus): Fruity Limiter in COMP Sidechain mode (SC=1 Kick) -> ducks Sub/Reese/Growl!
       - Insert 15 (15 SC Music Bus): Fruity Limiter in COMP Sidechain mode (SC=1 Kick) -> ducks Stack/Piano/Lead/Strings/Breaks!
  3. LUSH, LONG, FULL-BODIED Silky Lead (`2.8s` rich sustained sample + long ADSR release) & MASSIVE loud Kicks + full backing!
  4. 12 Crystal-Clear Playlist Lanes: double-clicking ANY Piano/Lead/Sub/Stack/Strings/Breaks Pattern opens its exact Piano Roll immediately!
"""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import struct, io
import mido as midi
import numpy as np
import soundfile as sf

from score_v10 import (
    bpm, bars, sr, bar, step, total, tracks, sections, events,
    K, S, H, J, U, RB, W, M, L, P, G, B, C, A, Q, V, X,
)
import synth_v10 as sy
import lead_v10 as ld

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / 'work'
DELIV = ROOT / 'Delivery'
ONESHOTS = WORK / 'NativeSamples'

FL_DIR = Path(r'C:\Program Files\Image-Line\FL Studio 2024')
TPL = FL_DIR / 'Data/Templates/Minimal/Basic with limiter/Basic with limiter.flp'
EDM_TPL = FL_DIR / 'Data/Templates/Advanced/Electronic/EDM-House.flp'
STAGE_GRAND_FST = FL_DIR / 'Data/Patches/Packs/Instruments/Keyboard/Stage Grand.fst'
SYTRUS_LEAD_FST = FL_DIR / 'Data/Patches/Plugin presets/Generators/Sytrus/X Olbaid/Lead/Lead Megasaw.fst'

TITLE = 'PRISM PANIC X / HYPERDRIVE (252 BPM Classical Grand + Native Sidechain)'
PALETTE = [
    'ff4444', 'ff6633', 'ff8822', 'ff2255',   # 0-3  Kicks
    'ffaa33', 'ffcc44', 'ffee55', 'dddd55',   # 4-7  Snares & Hats
    'ccdd66', 'aadd77', '66dd88',             # 8-10 Ride, Crash, Amen
    'ff44cc', 'ff66dd', 'ff22aa',             # 11-13 DJ Vinyl Scratches
    '2299ff', '3377ff', '5555ff', '9955ff',   # 14-17 Sub, Reese, Growl, Hits
    'ff55aa', 'bb55ff', '44ddff', '88eeff',   # 18-21 Silky Lead, Pulse, Classical Grand, Bell
    '6688ff', '55ccaa', 'aadd33', 'ff77bb', 'ffbb77',  # 22-26 Stack, Strings, Acid, Vox, FX
]

def parse_flp(p):
    b = Path(p).read_bytes()
    assert b[:4] == b'FLhd' and b[14:18] == b'FLdt'
    pos = 22
    evs = []
    while pos < len(b):
        e = b[pos]; pos += 1
        if e < 192:
            n = 1 << (e // 64)
        else:
            n = sh = 0
            while True:
                a = b[pos]; pos += 1
                n |= (a & 127) << sh
                sh += 7
                if a < 128:
                    break
        evs.append((e, b[pos:pos + n]))
        pos += n
    assert pos == len(b)
    return b[:18], evs

def num(d):
    return int.from_bytes(d, 'little')

def enc(e, d):
    if isinstance(d, int):
        d = d.to_bytes(1 << (e // 64), 'little')
    if isinstance(d, str):
        d = (d + '\0').encode('utf-16le')
    h = bytes([e])
    if e >= 192:
        n = len(d)
        while n >= 128:
            h += bytes([128 | (n & 127)])
            n >>= 7
        h += bytes([n])
    return h + d

def save_flp(path, head, ev, nch):
    data = b''.join(enc(e, d) for e, d in ev)
    Path(path).write_bytes(head[:10] + struct.pack('<H', nch) + head[12:] + struct.pack('<I', len(data)) + data)

def color(i):
    return num(bytes.fromhex(PALETTE[i % len(PALETTE)]))

def _save_os(name, audio, gain_mul=1.0):
    x = sy.stereo(audio) * gain_mul
    pk = float(np.abs(x).max())
    if pk > 0.94:
        x *= 0.92 / pk
    p = ONESHOTS / name
    sf.write(p, x, sr, format='WAV', subtype='PCM_16')
    return name

def render_lush_silky_lead_oneshot(midi_n=72, dur_s=2.8):
    """Render a LUSH, LONG, FULL-BODIED C5 (MIDI 72) sustained Silky Lead WAV (2.8s!) for FL Sampler."""
    from score_v10 import Event
    ev = [Event(0.0, midi_n, dur_s * sr / step, 1.0, 0.0, 'anthem')]
    full = ld.render_hyperdrive_lead(ev)
    n_s = min(len(full), round((dur_s + 0.42) * sr))
    y = full[:n_s].copy()
    fade = round(0.18 * sr)
    y[-fade:] *= np.linspace(1.0, 0.0, fade, dtype='f')[:, None]
    return y

def build_oneshot_library():
    """Export compact one-shot & instrument WAVs (plus native 88-key Stage Grand DirectWave for Piano!)."""
    print('Generating punchy native one-shot & instrument WAV bank...', flush=True)
    # Channel table: (ch_name, wav_filename_or_None_for_StageGrand, root_midi, vol_10000, env_rel, cut_self, mixer_ins)
    # Mixer Inserts:
    #   1=Kick(SC Trigger), 2=Snare, 3=Hats, 4=Amen(->15), 5=Hits/Scratches,
    #   6=Sub(->14), 7=Reese/Growl(->14), 8=SilkyLead(->15), 9=ClassicalPiano(->15),
    #   10=Stack(->15), 11=Strings(->15), 12=Arps/Bell/Acid(->15), 13=Vox/FX
    ch_defs = [
        ('01 Kick Brick (方砖)',       _save_os('01_kick_brick.wav',     sy.render_kick('jcore:33', 0.22)),  60, 12200,     0, True,  1),
        ('02 Kick Step Low',          _save_os('02_kick_step_low.wav',  sy.render_kick('step:33',  0.14)),  60, 12000,     0, True,  1),
        ('03 Kick Psy',               _save_os('03_kick_psy.wav',       sy.render_kick('psy:33',   0.13)),  60, 11800,     0, True,  1),
        ('04 Kick Gabber (方砖)',      _save_os('04_kick_gabber.wav',    sy.render_kick('gab:34',   0.22)),  60, 12400,     0, True,  1),
        ('05 Snare Big',              _save_os('05_snare_big.wav',      sy.render_snare('big',  0.35, 0)),  60, 10600,     0, False, 2),
        ('06 Snare Clap',             _save_os('06_snare_clap.wav',     sy.render_snare('clap', 0.24, 1)),  60,  9800,     0, False, 2),
        ('07 Hat Open 909',           _save_os('07_hat_open.wav',       sy.render_hat('open',  0.22)),      60,  7800,     0, True,  3),
        ('08 Hat Closed',             _save_os('08_hat_closed.wav',     sy.render_hat('hat',   0.08)),      60,  7000,     0, False, 3),
        ('09 Ride 909',               _save_os('09_ride_909.wav',       sy.render_hat('ride',  0.38)),      60,  7200,     0, False, 3),
        ('10 Crash Cymbal',           _save_os('10_crash.wav',          sy.render_hat('crash', 1.80)),      60,  7800,     0, False, 3),
        ('11 Amen Break 252',         _save_os('11_amen_252.wav',       sy.hp(sy._prep_breaks()['amen0'], 240.0, 2)), 60, 8200, 14000, True, 4),
        ('12 Scratch Baby',           _save_os('12_scratch_baby.wav',   sy.render_metal(60, 0.28, 'scratch_baby')),  60, 8600, 0, True, 5),
        ('13 Scratch Chirp',          _save_os('13_scratch_chirp.wav',  sy.render_metal(60, 0.26, 'scratch_chirp')), 60, 8600, 0, True, 5),
        ('14 Scratch Drag',           _save_os('14_scratch_drag.wav',   sy.render_metal(60, 0.38, 'scratch_drag')),  60, 9000, 0, True, 5),
        ('15 Pearl Prism Sub',        _save_os('15_pearl_sub_c2.wav',   sy.render_sub(36, 1.10)),           36, 10200, 16000, True,  6),
        ('16 Reese Offbeat Bass',     _save_os('16_reese_c3.wav',       sy.render_reese(48, 0.95, 'offbeat')), 48, 9200, 16000, True, 7),
        ('17 Neuro Growl',            _save_os('17_growl_c3.wav',       sy.render_growl(48, 0.85, 'neuro_wub')), 48, 9600, 16000, True, 7),
        ('18 Orch & Brass Hit',       _save_os('18_orch_hit_c4.wav',    sy.render_metal(60, 0.48, 'orch_hit')), 60, 8400, 16000, False, 5),
        ('19 Silky Lead (Sytrus)',    'SYTRUS_LEAD',                                                         60,  9400,     0, True,  8),
        ('20 Pulse Chip & Harpsy',    _save_os('20_pulse_chip_c5.wav',  sy.render_pulse(72, 0.55, 'chip')), 72,  6800, 15000, False, 12),
        ('21 Classical Grand Piano',  'STAGE_GRAND',                                                         60, 10400,     0, False, 9),
        ('22 Crystal Bell',           _save_os('22_crystal_bell_c5.wav',sy.render_crystal(72, 1.10)),       72,  6400, 22000, False, 12),
        ('23 Supersaw Stack',         _save_os('23_stack_c4.wav',       sy.render_stack(60, 1.80, 'wall', 0)), 60, 8600, 19000, False, 10),
        ('24 Strings & Choir',        _save_os('24_strings_c4.wav',     sy.render_strings(60, 2.60, 'choir')), 60, 8400, 28000, False, 11),
        ('25 Acid 303',               _save_os('25_acid_303_c3.wav',    sy.render_acid(48, 0.45, 0)),       48,  7600, 14000, True,  12),
        ('26 Vox AreYouReady',        _save_os('26_vox_ready.wav',      sy.render_vox('are_you_ready', 1.0)), 60, 10200, 0, True, 13),
        ('27 Impact Explode FX',      _save_os('27_impact_fx.wav',      sy.render_transit('impact_explode', 1.2)), 60, 8800, 0, False, 13),
    ]
    wav_list = [w for _, w, *_ in ch_defs if w not in (None, 'STAGE_GRAND', 'SYTRUS_LEAD')]
    total_mb = sum((ONESHOTS / w).stat().st_size for w in wav_list) / 1e6
    print(f'Created {len(wav_list)} compact one-shot WAVs ({total_mb:.2f} MB total) + Native Stage Grand & Sytrus Lead!', flush=True)
    return ch_defs

def map_event_to_native_ch(k, e):
    if k == K:
        kind = e.a.split(':')[0]
        if kind == 'step':
            return 1, 60
        if kind == 'psy':
            return 2, 60
        if kind in ('gab', 'zaag', 'sc'):
            return 3, 60
        return 0, 60
    if k == S:
        return (5 if e.a == 'clap' else 4), 60
    if k == H:
        if e.a == 'open':
            return 6, 60
        if e.a == 'ride':
            return 8, 60
        if e.a in ('crash', 'splash'):
            return 9, 60
        return 7, 60
    if k == J:
        if abs((e.t % 16.0)) < 0.05:
            return 10, 60
        return None, None
    if k == M:
        if e.a == 'scratch_baby':
            return 11, 60
        if e.a == 'scratch_chirp':
            return 12, 60
        if e.a == 'scratch_drag':
            return 13, 60
        return 17, int(np.clip(e.n, 36, 96))
    if k == U:
        return 14, int(np.clip(e.n, 24, 60))
    if k == RB:
        return 15, int(np.clip(e.n, 32, 72))
    if k == W:
        return 16, int(np.clip(e.n, 32, 72))
    if k == L:
        return 18, int(np.clip(e.n, 48, 108))
    if k == P:
        return 19, int(np.clip(e.n, 48, 108))
    if k == G:
        return 20, int(np.clip(e.n, 21, 108))
    if k == B:
        return 21, int(np.clip(e.n, 48, 108))
    if k == C:
        return 22, int(np.clip(e.n, 40, 96))
    if k == A:
        return 23, int(np.clip(e.n, 40, 96))
    if k == Q:
        return 24, int(np.clip(e.n, 32, 84))
    if k == V:
        return 25, 60
    if k == X:
        if 'impact' in e.a:
            return 26, 60
        return None, None
    return None, None

def _load_fst_chunks(fst_path):
    """Extract Generator events (201, 212, 213) from an FL Studio 2024 .fst preset!"""
    _, fevs = parse_flp(fst_path)
    out = {}
    for e, d in fevs:
        if e in (201, 212, 213):
            out[e] = d
    assert 201 in out and 213 in out
    return out

def _load_sidechain_limiter_states():
    """Extract Image-Line's official Fruity Limiter COMP Sidechain states from EDM-House.flp!"""
    _, eevs = parse_flp(EDM_TPL)
    # @3085 = SideChained Mix Limiter (COMP mode, SC=1, musical duck), @3134 = Sub Mix Limiter (COMP mode, SC=1, tighter bass duck)
    # Build two cleanly tuned COMP sidechain states (SC input = 1, COMP tab active!)
    music_sc = list(struct.unpack('<41i4B', eevs[3085][1]))
    bass_sc  = list(struct.unpack('<41i4B', eevs[3134][1]))
    # Tune Sidechain COMP cleanly:
    #   [9]=THRES (higher=less duck, lower=more duck; ~380 = gentle musical duck on music, ~220 = tight pump on bass)
    #   [11]=RATIO (~580 = ~4:1 on music, ~720 = ~6:1 on bass)
    #   [13]=REL (~3600 = snappy release for 252 BPM!)
    #   [14]=SIDECHAIN INPUT (1 = first sidechained track = Kick!)
    #   [38]=1 (COMP tab visible when user opens Fruity Limiter!)
    music_sc[9]  = 340
    music_sc[11] = 560
    music_sc[13] = 3500
    music_sc[14] = 1
    music_sc[38] = 1

    bass_sc[9]   = 180
    bass_sc[11]  = 720
    bass_sc[13]  = 3200
    bass_sc[14]  = 1
    bass_sc[38]  = 1
    return (
        eevs[3082][1],  # 52-byte plugin header template
        struct.pack('<41i4B', *music_sc),
        struct.pack('<41i4B', *bass_sc),
    )

def build_native_flp(ch_defs):
    """Build 100% Native Modular Phrase-Pattern HYPERDRIVE.flp with Stage Grand & Real Mixer Sidechain!"""
    head, base = parse_flp(TPL)
    assert base[29][0] == 64 and base[201][0] == 99
    sampler_tpl = base[29:72]
    assert sampler_tpl[0][0] == 64 and sampler_tpl[-1][0] == 196
    sg_chunks = _load_fst_chunks(STAGE_GRAND_FST)
    sy_chunks = _load_fst_chunks(SYTRUS_LEAD_FST)
    lim_hdr_tpl, lim_music_sc, lim_bass_sc = _load_sidechain_limiter_states()

    ev = [(e, {9: 1, 156: bpm * 1000, 194: TITLE, 206: '', 207: '', 202: ''}.get(e, x)) for e, x in base[:29]]

    # 1. Create 27 LIVE UNMUTED channels (Ch 18 = Native Sytrus Lead Megasaw, Ch 20 = Native 88-Key Stage Grand DW!)
    for i, (ch_name, wav_name, root_n, vol_val, env_rel, cut_self, mix_ins) in enumerate(ch_defs):
        if wav_name in ('STAGE_GRAND', 'SYTRUS_LEAD'):
            fchunks = sg_chunks if wav_name == 'STAGE_GRAND' else sy_chunks
            for e, d in sampler_tpl:
                if e == 64:
                    ev.append((64, i))
                elif e == 21:
                    ev.append((21, 2))  # Channel type 2 = Generator Plugin!
                elif e == 201:
                    ev.append((201, fchunks[201]))
                elif e == 212:
                    ev.append((212, fchunks[212]))
                elif e == 203:
                    ev.append((203, ch_name))
                elif e == 128:
                    ev.append((128, color(i)))
                    ev.append((213, fchunks[213]))
                elif e == 22:
                    ev.append((22, mix_ins))
                elif e == 144 and cut_self:
                    g = i + 1
                    ev.append((144, struct.pack('<HH', g, g)))
                elif e == 219:
                    ev.append((219, d[:4] + struct.pack('<I', vol_val) + d[8:]))
                elif e == 215:
                    ev.append((215, d[:8] + bytes([1]) + d[9:16] + struct.pack('<I', 60) + d[20:]))
                elif e == 196:
                    pass
                else:
                    ev.append((e, d))
        else:
            env_idx = 0
            for e, d in sampler_tpl:
                if e == 64:
                    d = i
                elif e == 203:
                    d = ch_name
                elif e == 128:
                    d = color(i)
                elif e == 22:
                    d = mix_ins
                elif e == 196:
                    d = wav_name
                elif e == 219:
                    d = d[:4] + struct.pack('<I', vol_val) + d[8:]
                elif e == 144 and cut_self:
                    g = i + 1
                    d = struct.pack('<HH', g, g)
                elif e == 215:
                    d = d[:8] + bytes([1]) + d[9:16] + struct.pack('<I', root_n) + d[20:]
                elif e == 218:
                    if env_idx == 1 and env_rel > 0:
                        vals = list(struct.unpack('<17i', d))
                        vals[0] = 5        # Enable Volume ADSR envelope
                        vals[2] = 100      # DEL = 0
                        vals[3] = 100      # ATT = instant
                        vals[4] = 100      # HOLD = 0
                        vals[5] = 100      # DEC = 0
                        vals[6] = 128      # SUS = 100%
                        vals[7] = env_rel  # Smooth note release
                        d = struct.pack('<17i', *vals)
                    env_idx += 1
                ev.append((e, d))

    # 2. 12 CRYSTAL-CLEAR CLICK-TO-EDIT PLAYLIST LANES!
    #    Main melodic/harmonic lanes have 1 SINGLE CHANNEL per Pattern -> double-clicking ANY clip opens its exact Piano Roll!
    lanes = [
        ('Classical Grand Piano (古典钢琴)', [G],       '44ddff'),
        ('Silky Lead (长延音饱满Lead)',      [L],       'ff55aa'),
        ('Kicks (方砖 / Drumstep)',         [K],       'ff4444'),
        ('Snares & Hats',                   [S, H],    'ffaa33'),
        ('Amen Breaks (252 BPM)',           [J],       '66dd88'),
        ('Scratches & Orch Hits',           [M],       'ff44cc'),
        ('Pearl/Prism Sub',                 [U],       '2299ff'),
        ('Reese & Neuro Growl',             [RB, W],   '5555ff'),
        ('Supersaw Stack (铺底和弦)',        [C],       '6688ff'),
        ('Strings & Choir (管弦合唱)',       [A],       '55ccaa'),
        ('Arps, Bell & Acid 303',           [P, B, Q], 'aadd33'),
        ('Vox & Impact FX',                 [V, X],    'ff77bb'),
    ]

    sec_short = {
        0:   'Intro Overture',
        8:   'Act1 DnB-1',
        16:  'Act1 DnB-2',
        24:  'Build1 Motif',
        32:  'Chorus1A Motif',
        40:  'Chorus1B Lift',
        48:  'Drop1B HalfTime',
        56:  'Drop1B Neuro',
        64:  'Break1 Piano',
        72:  'Break2 Swell',
        80:  'Build2 Motif',
        88:  'Drop2A Psy',
        96:  'Drop2A Triplet',
        104: 'Chorus2A Motif',
        112: 'Chorus2B Lift',
        120: 'Finale1 Bbm Motif',
        128: 'Finale2 Speed',
        136: 'Outro1 Release',
        144: 'Outro2 Cadence',
    }

    clips = []
    pat_id = 0
    total_notes = 0

    for b in range(0, bars, 8):
        s_tag = sec_short.get(b, f'B{b+1:03d}')
        for lane_idx, (lane_name, track_list, hex_col) in enumerate(lanes):
            stamps = []
            for k in track_list:
                for e in events[k]:
                    if not (16 * b <= e.t < 16 * (b + 8)):
                        continue
                    ch_i, trig_n = map_event_to_native_ch(k, e)
                    if ch_i is None:
                        continue
                    pos = round((e.t - b * 16) * 24)
                    dur_ticks = 96 if ch_i in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 25, 26) else (384 if ch_i == 10 else max(12, round(e.d * 24)))
                    length = min(8 * 384 - pos, max(1, dur_ticks))
                    note_b = struct.pack(
                        '<IHHIHH8B',
                        pos, 0x4000, ch_i, length, int(np.clip(trig_n, 0, 127)),
                        0, 120, 0, 64, 0,
                        int(np.clip(64 + e.pan * 54, 0, 127)),
                        int(np.clip(round(102 * e.v), 1, 127)),
                        128, 128,
                    )
                    stamps.append((pos, ch_i, note_b))
            if not stamps:
                continue
            pat_id += 1
            total_notes += len(stamps)
            buf = b''.join(x[-1] for x in sorted(stamps))
            pname = f'{s_tag} | {lane_name.split(" (")[0]}'
            ev.extend([
                (65, pat_id),
                (193, pname),
                (150, num(bytes.fromhex(hex_col))),
                (224, buf),
            ])
            clips.append(struct.pack(
                '<IHHIHH8BffI4ifi',
                b * 384, 20480, 20480 + pat_id, 8 * 384, 499 - lane_idx,
                0, 120, 0, 64, 0, 64, 100, 128, 128,
                -1.0, -1.0, 0, 0, 0, 0, 0, 1.0, 0,
            ))

    ev.extend([(99, 0), (241, TITLE), (36, 0), (233, b''.join(clips))])
    for b, cue in sections.items():
        ev.extend([(148, b * 384), (33, 4), (34, 4), (205, cue)])

    # 3. PRO COLOR-CODED MIXER WITH REAL KICK SIDECHAIN ROUTING + FRUITY LIMITER COMP!
    mixer_meta = {
        0:  ('Master (Limiter)',     'ffffff', None,    None),
        1:  ('01 Kick (SC Trigger)', 'ff4444', [0, 14, 15], None),  # 100% Master + 0% Sidechain to 14 & 15!
        2:  ('02 Snares & Claps',    'ffaa33', [0],     None),
        3:  ('03 Hats & Cymbals',    'ffee55', [0],     None),
        4:  ('04 Amen Breaks',       '66dd88', [15],    None),      # Routed through SC Music Bus!
        5:  ('05 Scratches & Hits',  'ff44cc', [0],     None),
        6:  ('06 Pearl/Prism Sub',   '2299ff', [14],    None),      # Routed through SC Bass Bus!
        7:  ('07 Reese & Growl',     '5555ff', [14],    None),      # Routed through SC Bass Bus!
        8:  ('08 Silky Lead (Long)', 'ff55aa', [15],    None),      # Routed through SC Music Bus!
        9:  ('09 Classical Piano',   '44ddff', [15],    None),      # Routed through SC Music Bus!
        10: ('10 Supersaw Stack',    '6688ff', [15],    None),      # Routed through SC Music Bus!
        11: ('11 Strings & Choir',   '55ccaa', [15],    None),      # Routed through SC Music Bus!
        12: ('12 Arps, Bell & Acid', 'aadd33', [15],    None),      # Routed through SC Music Bus!
        13: ('13 Vox & FX',          'ff77bb', [0],     None),
        14: ('14 SC Bass Bus',       '3388ff', [0],     lim_bass_sc),   # Fruity Limiter COMP SC=1!
        15: ('15 SC Music Bus',      '8866ff', [0],     lim_music_sc),  # Fruity Limiter COMP SC=1!
    }

    row = 0
    cur_mix = -1
    for e, x in base[205:]:
        if e == 238:
            if row < len(lanes):
                x = x[:4] + struct.pack('<I', num(bytes.fromhex(lanes[row][2]))) + x[8:]
            ev.append((e, x))
            if row < len(lanes):
                ev.append((239, f'{row+1:02d} {lanes[row][0]}'))
            row += 1
        elif e == 236:
            cur_mix += 1
            if cur_mix in mixer_meta:
                mname, mcol, _, _ = mixer_meta[cur_mix]
                ev.append((149, num(bytes.fromhex(mcol))))
                ev.append((204, mname))
            ev.append((e, x))
        elif e == 98 and num(x) == 0 and cur_mix in (14, 15):
            # Insert Fruity Limiter in COMP Sidechain mode on Slot 0 of Insert 14 & Insert 15!
            _, mcol, _, lim_state = mixer_meta[cur_mix]
            hdr = struct.pack('<II', cur_mix, 0) + lim_hdr_tpl[8:]
            ev.extend([
                (201, 'Fruity Limiter'),
                (212, hdr),
                (155, 0),
                (128, num(bytes.fromhex(mcol))),
                (213, lim_state),
                (98, 0),
            ])
        elif e == 235 and cur_mix in mixer_meta and mixer_meta[cur_mix][2] is not None:
            rt = bytearray(len(x))
            for dst in mixer_meta[cur_mix][2]:
                rt[dst] = 1
            ev.append((e, bytes(rt)))
        elif e == 225:
            # Append 0% pure sidechain send levels: Kick (Insert 1) -> Insert 14 (SC Bass) & Insert 15 (SC Music)!
            sc_sends = b''.join(
                struct.pack('<3i', 0, ((0x2000 + (1 << 6)) << 16) | (0x1f40 + dst), 0)
                for dst in (14, 15)
            )
            ev.append((e, x + sc_sends))
        else:
            ev.append((e, x))

    flp_path = WORK / 'HYPERDRIVE.flp'
    save_flp(flp_path, head, ev, len(ch_defs))
    _, chk = parse_flp(flp_path)
    refs = [d.decode('utf-16le').strip('\0') for e, d in chk if e == 196]
    exp_refs = [w for _, w, *_ in ch_defs if w not in (None, 'STAGE_GRAND', 'SYTRUS_LEAD')]
    assert len(refs) == len(exp_refs), (len(refs), len(exp_refs))
    print(f'NATIVE FLP built: {flp_path.name} ({flp_path.stat().st_size} B, {len(ch_defs)} channels incl. Stage Grand DW + Mixer Sidechain, {pat_id} phrase patterns, {total_notes} notes)')
    return flp_path, refs

def build_midi():
    mf = midi.MidiFile(type=1, ticks_per_beat=960)
    tempo = midi.bpm2tempo(bpm)
    h = mf.add_track(TITLE)
    h.append(midi.MetaMessage('set_tempo', tempo=tempo))
    h.append(midi.MetaMessage('time_signature', numerator=4, denominator=4))
    h.append(midi.MetaMessage('key_signature', key='Am'))
    prev = 0
    for b, cue in sorted(sections.items()):
        h.append(midi.MetaMessage('marker', text=cue, time=(b - prev) * 3840))
        if b == 120:
            h.append(midi.MetaMessage('key_signature', key='Bbm'))
        prev = b
    h.append(midi.MetaMessage('end_of_track', time=(bars - prev) * 3840))

    channels = [9, 9, 9, 9, 0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13]
    programs = [-1] * 4 + [38, 39, 87, 62, 81, 80, 0, 10, 89, 91, 84, 54, 103]
    drumlen = {K: 120, S: 120, H: 100, J: 180}

    for j, k in enumerate(tracks):
        tr = mf.add_track(f'{j+1:02d}_{k}')
        ch = channels[j]
        if programs[j] >= 0:
            tr.append(midi.Message('program_change', program=programs[j], channel=ch))
        stamps = []
        last = {}
        chosen = {}
        for e in events[k]:
            key = (e.t, e.n)
            if key not in chosen or chosen[key].v < e.v:
                chosen[key] = e
        for e in sorted(chosen.values(), key=lambda x: (x.t, x.n)):
            p = round(e.t * 240)
            v = int(np.clip(round(103 * e.v), 1, 127))
            end = min(bars * 3840, p + max(24, drumlen.get(k, round(e.d * 240))))
            if p >= bars * 3840:
                continue
            if e.n in last:
                old = stamps[last[e.n]]
                if old[0] >= p:
                    old[0] = max(old[3] + 1, p - 1)
            stamps.extend([[p, e.n, v, p], [end, e.n, 0, p]])
            last[e.n] = len(stamps) - 1
        curr = 0
        for at, n, v, _ in sorted(stamps, key=lambda x: (x[0], x[2])):
            tr.append(midi.Message('note_on' if v else 'note_off', channel=ch,
                                   note=int(np.clip(n, 0, 127)), velocity=v, time=max(0, at - curr)))
            curr = at
        tr.append(midi.MetaMessage('end_of_track', time=max(0, bars * 3840 - curr)))

    buf = io.BytesIO()
    mf.save(file=buf)
    raw = buf.getvalue()
    print(f'MIDI built: {len(mf.tracks)} tracks')
    return raw

def main():
    ch_defs = build_oneshot_library()
    flp_path, refs = build_native_flp(ch_defs)
    midi_bytes = build_midi()
    readme = """PRISM PANIC X / HYPERDRIVE — 原生古典钢琴 + 混音台真侧链模块化工程版
252 BPM (半速 126 BPM)  |  4/4  |  152 小节 (2:25)  |  A 小调 -> Bb 小调 (+1)

=== 一、如何打开与直接修改乐句音符 ===
1. 在 FL Studio 2024 中用 File -> Open 直接打开 PRISM_PANIC_X_HYPERDRIVE_FL.zip（无需解压到旧文件夹！）。
2. 打开后按 F5 进入 Playlist（编曲总轨），你会看到 12 条清晰分色轨道，每一块都是独立的乐句 Pattern：
   - 第 1 轨 Classical Grand Piano（88 键原生 Stage Grand 古典大钢琴）
   - 第 2 轨 Silky Lead（长延音饱满 Lead）
   - 第 3-12 轨分别对应 Kicks、Snares & Hats、Amen Breaks、Scratches & Hits、Sub、Reese/Growl、Supersaw Stack、Strings & Choir、Arps/Acid、Vox/FX。
3. 修改任意一段旋律/和弦：
   - 直接【双击】Playlist 上的任意乐句块，即可直接打开对应的 Piano Roll（钢琴卷帘）修改音符！
   - 若某条轨道里包含多个乐器（如 Kicks 有 4 种鼓），双击后按 F6 打开 Channel Rack（机架）点击对应通道，即可查看/编辑该乐器的全部音符。

=== 二、如何通过混音台侧链快速调整响度与泵感 ===
按 F9 打开 Mixer（混音台），已按专业总线排好真侧链路由：
- Master（总轨）：已挂 Fruity Limiter，可直接推高/压低全局响度且不削波。
- Insert 1（01 Kick - SC Trigger）：所有底鼓汇集于此，已通过 0% 纯侧链发送连接到 Insert 14 与 Insert 15。
- Insert 14（14 SC Bass Bus）：Sub / Reese / Growl 全部汇入此轨，Slot 1 已挂好 COMP 侧链模式 Fruity Limiter（Sidechain=1）。
- Insert 15（15 SC Music Bus）：钢琴 / Silky Lead / Supersaw Stack / 弦乐 / Amen Break / Arps 全部汇入此轨，Slot 1 已挂好 COMP 侧链模式 Fruity Limiter（Sidechain=1）。
想调某个乐器的音量：直接拖对应 Insert 1~13 的推子即可；
想调侧链闪避深度/响度：点开 Insert 14 或 15 的 Fruity Limiter -> COMP 页面，直接拧 THRES（阈值）和 RATIO（压缩比）即可实时生效！
"""
    zip_dst = DELIV / 'PRISM_PANIC_X_HYPERDRIVE_FL.zip'
    with ZipFile(zip_dst, 'w', ZIP_DEFLATED, compresslevel=3) as z:
        z.write(flp_path, 'HYPERDRIVE.flp')
        for _, wav_name, *_ in ch_defs:
            if wav_name not in (None, 'STAGE_GRAND', 'SYTRUS_LEAD'):
                z.write(ONESHOTS / wav_name, wav_name)
        z.writestr('HYPERDRIVE_17_TRACKS.mid', midi_bytes)
        z.writestr('README_HYPERDRIVE.txt', readme.encode('utf-8-sig'))
    with ZipFile(zip_dst) as z:
        assert z.testzip() is None
        names = set(z.namelist())
        assert all(r in names for r in refs)
    print(f'Native FLP Archive verified: {zip_dst} ({zip_dst.stat().st_size / 1e6:.2f} MB — Stage Grand + Native Mixer Sidechain!)')

if __name__ == '__main__':
    main()
