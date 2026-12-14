"""Upgrade HYPERDRIVE.flp so EVERY SINGLE NON-KICK TRACK has its OWN dedicated Kick Sidechain
Fruity Limiter (COMP mode) AND its OWN color-matched Playlist Sidechain Automation Clip track!

Preserves 100% of user's latest edits on Channels 0..26 & all 182 Patterns!
Replaces the old 2 shared SC bus automation clips (Ch 27..28) with 11 individual per-track
Sidechain Automation Clips (Ch 27..37, Playlist Tracks 13..23) in exact 1-to-1 order & color
matching Tracks 1..12:
  Track 13 (Ch 27) -> 01 Classical Piano   (Insert 9)
  Track 14 (Ch 28) -> 02 Silky Lead        (Insert 8)
  Track 15 (Ch 29) -> 04 Snares & Hats     (Inserts 2 & 3)
  Track 16 (Ch 30) -> 05 Amen Breaks       (Insert 4)
  Track 17 (Ch 31) -> 06 Scratches & Hits  (Insert 5)
  Track 18 (Ch 32) -> 07 Pearl/Prism Sub   (Insert 6)
  Track 19 (Ch 33) -> 08 Reese & Growl     (Insert 7)
  Track 20 (Ch 34) -> 09 Supersaw Stack    (Insert 10)
  Track 21 (Ch 35) -> 10 Strings & Choir   (Insert 11)
  Track 22 (Ch 36) -> 11 Arps, Bell & Acid (Insert 12)
  Track 23 (Ch 37) -> 12 Vox & Impact FX   (Insert 13)
"""
from pathlib import Path
import struct, sys

sys.path.insert(0, str(Path(__file__).parent))
from package_native_flp import parse_flp, save_flp, num, FL_DIR, EDM_TPL
from add_playlist_sidechain import _load_auto_template, build_auto_data

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / 'work'
SRC_FLP = WORK / 'user_latest2_HYPERDRIVE.flp'
DST_FLP = WORK / 'per_track_sc_HYPERDRIVE.flp'

def _make_limiter_state(base_vals, thres, ratio, rel):
    v = list(base_vals)
    v[9]  = thres
    v[11] = ratio
    v[13] = rel
    v[14] = 1   # Sidechain Input = 1 (first track routed into this insert = Insert 1 Kick!)
    v[38] = 1   # COMP tab active
    return struct.pack('<41i4B', *v)

def _scale_curve(base_pts, lo_scale, hi_scale):
    """Build tailored per-instrument curve across all 152 bars."""
    out = []
    for b, v in base_pts:
        sv = lo_scale + (hi_scale - lo_scale) * v
        out.append((b, max(0.0, min(1.0, sv))))
    return out

# Master musical intensity envelope across 152 bars (0=quiet/open, 1=full drop/climax)
BASE_SHAPE = [
    (0.0,   0.00), (7.5,   0.12),   # Intro
    (8.0,   0.65), (23.5,  0.70),   # Act I DnB Rush
    (24.0,  0.42), (31.5,  0.88),   # Build-Up 1
    (32.0,  1.00), (47.5,  1.00),   # Chorus 1A & 1B
    (48.0,  0.96), (63.5,  0.94),   # Drop 1B Half-Time -> Neurofunk
    (64.0,  0.00), (79.5,  0.00),   # Breakdown
    (80.0,  0.42), (87.5,  0.90),   # Build-Up 2
    (88.0,  0.94), (103.5, 0.94),   # Drop 2A Psy & Triplet
    (104.0, 1.00), (119.5, 1.00),   # Chorus 2A & 2B
    (120.0, 1.00), (135.8, 1.00),   # Finale Bbm
    (136.5, 0.00), (152.0, 0.00),   # Outro
]

# 11 Individual Per-Track Sidechain Specs (exact same order & color as Playlist Tracks 1..12!)
# (lane_label, ch_label, hex_col, target_inserts, thres, ratio, rel, lo_v, hi_v)
SC_SPECS = [
    ('13 SC -> 01 Classical Piano (古典钢琴侧链)',  'SC 01 Classical Piano',   '44ddff', [9],    230, 620, 3000, 0.00, 0.62),
    ('14 SC -> 02 Silky Lead (Lead侧链)',          'SC 02 Silky Lead',        'ff55aa', [8],    230, 620, 3000, 0.00, 0.60),
    ('15 SC -> 04 Snares & Hats (军鼓踩镲侧链)',     'SC 04 Snares & Hats',     'ffaa33', [2, 3], 260, 560, 2600, 0.00, 0.28),
    ('16 SC -> 05 Amen Breaks (碎拍侧链)',          'SC 05 Amen Breaks',       '66dd88', [4],    190, 680, 3000, 0.00, 0.78),
    ('17 SC -> 06 Scratches & Hits (擦碟重击侧链)',  'SC 06 Scratches & Hits',  'ff44cc', [5],    240, 580, 2800, 0.00, 0.38),
    ('18 SC -> 07 Pearl/Prism Sub (Sub低音侧链)',   'SC 07 Pearl/Prism Sub',   '2299ff', [6],    110, 800, 2900, 0.05, 1.00),
    ('19 SC -> 08 Reese & Growl (贝斯咆哮侧链)',     'SC 08 Reese & Growl',     '5555ff', [7],    130, 760, 3000, 0.05, 0.98),
    ('20 SC -> 09 Supersaw Stack (和弦墙侧链)',     'SC 09 Supersaw Stack',    '6688ff', [10],   160, 720, 3400, 0.00, 0.95),
    ('21 SC -> 10 Strings & Choir (弦乐合唱侧链)',   'SC 10 Strings & Choir',   '55ccaa', [11],   190, 660, 3400, 0.00, 0.80),
    ('22 SC -> 11 Arps, Bell & Acid (琶音303侧链)', 'SC 11 Arps & Acid',       'aadd33', [12],   175, 680, 3100, 0.00, 0.86),
    ('23 SC -> 12 Vox & Impact FX (人声特效侧链)',   'SC 12 Vox & FX',          'ff77bb', [13],   240, 580, 2800, 0.00, 0.30),
]

def upgrade_per_track_sidechain(src_path, dst_path):
    head, evs = parse_flp(src_path)
    ch_tpl, hdr_prefix, footer = _load_auto_template()

    # Load official Fruity Limiter header + base COMP state from EDM-House.flp
    _, eevs = parse_flp(EDM_TPL)
    lim_hdr_tpl = eevs[3082][1]
    lim_base_vals = struct.unpack('<41i4B', eevs[3085][1])

    # Build per-insert Fruity Limiter state map for Inserts 2..13!
    ins_lim_map = {}
    for _, _, hex_col, ins_list, th, ra, rl, _, _ in SC_SPECS:
        st = _make_limiter_state(lim_base_vals, th, ra, rl)
        for ins in ins_list:
            ins_lim_map[ins] = (hex_col, st)
    assert set(ins_lim_map.keys()) == set(range(2, 14))

    # Identify any existing Automation Clip channels (ch_id >= 27) in src_path so we cleanly replace them!
    old_auto_ids = set()
    ch_ranges_to_drop = set()
    i = 0
    while i < len(evs):
        if evs[i][0] == 64:
            cid = struct.unpack('<H', evs[i][1])[0]
            if cid >= 27:
                old_auto_ids.add(cid)
                j = i + 1
                while j < len(evs) and evs[j][0] not in (64, 99):
                    j += 1
                for k in range(i, j):
                    ch_ranges_to_drop.add(k)
                i = j
                continue
        i += 1

    # Build the 11 new individual Automation Clip channels (Ch 27..37) + ev=227 links + ev=233 Playlist clips!
    new_auto_chs = []
    new_links = []
    new_clips = []
    song_ticks = 152 * 384
    base_ch = 27
    n_new_ch = base_ch + len(SC_SPECS)  # 27 + 11 = 38 channels!

    for idx_s, (lane_label, ch_label, hex_col, ins_list, _, _, _, lo_v, hi_v) in enumerate(SC_SPECS):
        ch_id = base_ch + idx_s
        curve = _scale_curve(BASE_SHAPE, lo_v, hi_v)
        auto_bytes = build_auto_data(hdr_prefix, footer, curve)

        for e, d in ch_tpl:
            if e == 64:
                new_auto_chs.append((64, ch_id))
            elif e == 203:
                new_auto_chs.append((203, ch_label))
            elif e == 128:
                new_auto_chs.append((128, num(bytes.fromhex(hex_col))))
            elif e == 234:
                new_auto_chs.append((234, auto_bytes))
            else:
                new_auto_chs.append((e, d))

        # Link this Automation Clip to Slot 0 Mix Level (0x1f01) of each target Mixer Insert!
        for ins in ins_list:
            param_id = ((0x2000 + (ins << 6) + 0) << 16) | 0x1f01
            new_links.append((227, struct.pack('<5I', ch_id << 16, 0, param_id, 0x8, 0x1d5)))

        # Place on Playlist Track 13..23 (499 - 12 .. 499 - 22)!
        track_idx = 499 - (12 + idx_s)
        new_clips.append(struct.pack(
            '<IHHIHH8BffI4ifi',
            0, 20480, ch_id, song_ticks, track_idx,
            0, 120, 0, 64, 0, 64, 100, 128, 128,
            0.0, 608.0, 910 + idx_s, 0, 0, 0, 0, 1.0, 0,
        ))

    # Cleanly rebuild event stream:
    # 1. Strip old ev=227 links belonging to old_auto_ids and inject new_links right before first ev=65
    # 2. Strip old_auto_ids channels and inject new_auto_chs right before ev=99
    # 3. Strip old_auto_ids clips from ev=233 and append new_clips
    # 4. Name & color Playlist Tracks 13..23 cleanly (strip any old ev=239 immediately after track 13..23)
    # 5. Update Mixer routing (ev=235):
    #      Insert 1 (Kick) -> Master (0) + Sidechain to Inserts 2..13!
    #      Inserts 2..13   -> Master (0) directly (each has its own Fruity Limiter COMP SC=1 in Slot 0!)
    #      Inserts 14..15  -> Clean/unused (remove old shared Fruity Limiters on 14 & 15)
    # 6. Update ev=225: set 0% pure sidechain send levels from Insert 1 -> Inserts 2..13!
    idx_first_65 = next(idx for idx, (e, d) in enumerate(evs) if e == 65)
    idx_99 = next(idx for idx, (e, d) in enumerate(evs) if e == 99)

    out_evs = []
    cur_mix = -1
    skip_next_239 = False
    skip_old_fx_until_slot0 = False

    for idx, (e, d) in enumerate(evs):
        if idx in ch_ranges_to_drop:
            continue

        if idx == idx_first_65:
            out_evs.extend(new_links)
        if idx == idx_99:
            out_evs.extend(new_auto_chs)

        # Drop old auto links
        if e == 227 and len(d) == 20:
            src_ch = struct.unpack('<5I', d)[0] >> 16
            if src_ch in old_auto_ids:
                continue

        # Strip old auto clips from ev=233 & append all 11 new per-track clips
        if e == 233:
            kept = bytearray()
            for off in range(0, len(d), 60):
                item_id = struct.unpack_from('<H', d, off + 6)[0]
                if item_id in old_auto_ids:
                    continue
                kept.extend(d[off:off + 60])
            out_evs.append((233, bytes(kept) + b''.join(new_clips)))
            continue

        # Name & color Playlist Tracks 13..23 cleanly
        if skip_next_239 and e == 239:
            skip_next_239 = False
            continue
        skip_next_239 = False
        if e == 238:
            tid = struct.unpack('<I', d[:4])[0]
            if 13 <= tid <= 23:
                spec_i = tid - 13
                lane_label, _, hex_col, *_ = SC_SPECS[spec_i]
                d = d[:4] + struct.pack('<I', num(bytes.fromhex(hex_col))) + d[8:]
                out_evs.append((238, d))
                out_evs.append((239, lane_label))
                skip_next_239 = True
                continue
            out_evs.append((238, d))
            continue

        # Track mixer insert index
        if e == 236:
            cur_mix += 1
            skip_old_fx_until_slot0 = False
            out_evs.append((e, d))
            continue

        # Clear old shared Fruity Limiter on Slot 0 of Inserts 14 & 15
        if cur_mix in (14, 15):
            if e == 201 and d.decode('utf-16le', errors='ignore').strip('\0') == 'Fruity Limiter':
                skip_old_fx_until_slot0 = True
                continue
            if skip_old_fx_until_slot0:
                if e == 98 and struct.unpack('<H', d)[0] == 0:
                    skip_old_fx_until_slot0 = False
                    out_evs.append((98, 0))
                continue

        # Insert individual Fruity Limiter COMP Sidechain on Slot 0 of EVERY Insert 2..13!
        if e == 98 and struct.unpack('<H', d)[0] == 0 and cur_mix in ins_lim_map:
            hex_col, lim_state = ins_lim_map[cur_mix]
            hdr = struct.pack('<II', cur_mix, 0) + lim_hdr_tpl[8:]
            out_evs.extend([
                (201, 'Fruity Limiter'),
                (212, hdr),
                (155, 0),
                (128, num(bytes.fromhex(hex_col))),
                (213, lim_state),
                (98, 0),
            ])
            continue

        # Mixer routing (ev=235): Insert 1 Kick -> Master (0) + Sidechain to Inserts 2..13; Inserts 2..15 -> Master (0)!
        if e == 235 and 1 <= cur_mix <= 15:
            rt = bytearray(len(d))
            rt[0] = 1  # Always route to Master (0)
            if cur_mix == 1:
                for dst in range(2, 14):
                    rt[dst] = 1  # Pure 0% sidechain send from Kick to EVERY track 2..13!
            out_evs.append((235, bytes(rt)))
            continue

        # Mixer send levels (ev=225): ensure 0% pure sidechain send from Insert 1 -> Inserts 2..13!
        if e == 225:
            # Remove any stale Insert 1 -> 2..15 send records and write fresh 0% sends for 2..13!
            kept = bytearray()
            stale_ids = {((0x2000 + (1 << 6)) << 16) | (0x1f40 + dst) for dst in range(2, 16)}
            for off in range(0, len(d), 12):
                pid = struct.unpack_from('<I', d, off + 4)[0]
                if pid in stale_ids:
                    continue
                kept.extend(d[off:off + 12])
            for dst in range(2, 14):
                kept.extend(struct.pack('<3i', 0, ((0x2000 + (1 << 6)) << 16) | (0x1f40 + dst), 0))
            out_evs.append((225, bytes(kept)))
            continue

        # Rename Inserts 14 & 15 cleanly so Mixer stays tidy
        if e == 204:
            nm = d.decode('utf-16le', errors='ignore').strip('\0')
            if nm in ('14 SC Bass Bus', '15 SC Music Bus'):
                out_evs.append((204, ''))
                continue

        out_evs.append((e, d))

    save_flp(dst_path, head, out_evs, n_new_ch)
    print(f'Per-Track Sidechain FLP built: {dst_path} ({dst_path.stat().st_size} B, {n_new_ch} channels, 11 dedicated Playlist SC tracks!)')

if __name__ == '__main__':
    upgrade_per_track_sidechain(SRC_FLP, DST_FLP)
