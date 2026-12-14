"""Add TWO native editable FL Studio 2024 Sidechain Depth Automation Clip tracks directly onto the Playlist
of the user's latest HYPERDRIVE.flp (preserving 100% of all user edits!).

- Playlist Track 13 (Ch 27): `28 SC Bass Depth (低音侧链强度)`  -> automates Insert 14 Slot 1 Fruity Limiter Mix Level (0x23801f01)
- Playlist Track 14 (Ch 28): `29 SC Music Depth (旋律铺底侧链强度)` -> automates Insert 15 Slot 1 Fruity Limiter Mix Level (0x23c01f01)

Dragging points UP/DOWN on Playlist Tracks 13 & 14 dynamically controls Sidechain intensity (0%..100%)
throughout the song without ever needing to open the Mixer (F9)!
"""
from pathlib import Path
import struct, sys

sys.path.insert(0, str(Path(__file__).parent))
from package_native_flp import parse_flp, save_flp, num, FL_DIR

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / 'work'
SRC_FLP = WORK / 'user_latest_HYPERDRIVE.flp'
DST_FLP = WORK / 'sc_auto_HYPERDRIVE.flp'
DNB_TPL = FL_DIR / r'Data\Templates\Advanced\Electronic\Drum & Bass.flp'

def _load_auto_template():
    """Extract an official FL Studio 2024 Automation Clip channel template & ev=234 footer from Drum & Bass.flp."""
    _, evs = parse_flp(DNB_TPL)
    # Find first Automation Clip channel (ev=64 followed by ev=21 == 5)
    start = end = None
    for idx, (e, d) in enumerate(evs):
        if e == 64 and idx + 1 < len(evs) and evs[idx + 1] == (21, b'\x05'):
            start = idx
            break
    assert start is not None
    for idx in range(start + 1, len(evs)):
        if evs[idx][0] == 64:
            end = idx
            break
    assert end is not None
    ch_tpl = evs[start:end]
    d234 = next(d for e, d in ch_tpl if e == 234)
    n_pts = struct.unpack('<I', d234[17:21])[0]
    hdr_prefix = d234[:17]
    footer = d234[21 + n_pts * 24:]
    assert len(hdr_prefix) == 17 and len(footer) == 112
    return ch_tpl, hdr_prefix, footer

def build_auto_data(hdr_prefix, footer, bar_val_pts):
    """Build valid ev=234 Automation Clip bytes from [(bar, val_0_to_1), ...].
    Points use delta_beats relative to previous point!
    """
    pts = []
    prev_beats = 0.0
    for b, v in bar_val_pts:
        beats = float(b) * 4.0
        delta = max(0.0, beats - prev_beats)
        prev_beats = beats
        # mode = 0 (single linear/smooth curve), tension = 0.0
        pts.append(struct.pack('<ddfI', delta, float(max(0.0, min(1.0, v))), 0.0, 0))
    return hdr_prefix + struct.pack('<I', len(pts)) + b''.join(pts) + footer

def add_sidechain_automation_tracks(src_path, dst_path):
    head, evs = parse_flp(src_path)
    ch_tpl, hdr_prefix, footer = _load_auto_template()

    # Check how many channels currently exist
    existing_chs = [struct.unpack('<H', d)[0] for e, d in evs if e == 64]
    n_orig = max(existing_chs) + 1
    assert n_orig == 27, f'Expected 27 channels, got {n_orig}'

    ch_sc_bass = n_orig       # Channel 27
    ch_sc_music = n_orig + 1  # Channel 28
    n_new_ch = n_orig + 2     # 29 channels total

    # Pre-drawn musical sidechain intensity curves across all 152 bars (bar, depth 0.0..1.0)!
    bass_curve = [
        (0.0,   0.20), (7.5,   0.25),   # Intro: gentle breathing
        (8.0,   0.78), (23.5,  0.80),   # Act I DnB Rush
        (24.0,  0.55), (31.5,  0.92),   # Build-Up 1: ramps up!
        (32.0,  1.00), (47.5,  1.00),   # Chorus 1A & 1B: FULL sidechain slam!
        (48.0,  1.00), (63.5,  0.95),   # Drop 1B Half-Time -> Neurofunk
        (64.0,  0.10), (79.5,  0.20),   # Breakdown: open natural breathing!
        (80.0,  0.55), (87.5,  0.95),   # Build-Up 2: ramps up!
        (88.0,  0.96), (103.5, 0.96),   # Drop 2A Psy & Triplet
        (104.0, 1.00), (119.5, 1.00),   # Chorus 2A & 2B: FULL slam!
        (120.0, 1.00), (135.8, 1.00),   # Finale Bbm: MAXIMUM slam!
        (136.5, 0.15), (152.0, 0.00),   # Outro: fades smoothly to zero sidechain!
    ]
    music_curve = [
        (0.0,   0.00), (7.5,   0.15),   # Intro: pure un-ducked Classical Grand Piano!
        (8.0,   0.52), (23.5,  0.58),   # Act I DnB Rush: musical groove
        (24.0,  0.35), (31.5,  0.75),   # Build-Up 1: builds tension!
        (32.0,  0.85), (47.5,  0.85),   # Chorus 1A & 1B: strong punchy pump!
        (48.0,  0.80), (63.5,  0.78),   # Drop 1B Half-Time -> Neurofunk
        (64.0,  0.00), (79.5,  0.00),   # Breakdown: ZERO sidechain for solo Classical Piano!
        (80.0,  0.35), (87.5,  0.78),   # Build-Up 2: ramps up!
        (88.0,  0.76), (103.5, 0.78),   # Drop 2A Psy & Triplet
        (104.0, 0.88), (119.5, 0.88),   # Chorus 2A & 2B: strong symphonic pump!
        (120.0, 0.94), (135.8, 0.95),   # Finale Bbm: explosive pumping!
        (136.5, 0.00), (152.0, 0.00),   # Outro: ZERO sidechain for 16-bar classical decay!
    ]

    def make_auto_ch(ch_idx, name, hex_col, curve):
        auto_bytes = build_auto_data(hdr_prefix, footer, curve)
        out = []
        for e, d in ch_tpl:
            if e == 64:
                out.append((64, ch_idx))
            elif e == 203:
                out.append((203, name))
            elif e == 128:
                out.append((128, num(bytes.fromhex(hex_col))))
            elif e == 234:
                out.append((234, auto_bytes))
            else:
                out.append((e, d))
        return out

    auto_ch_27 = make_auto_ch(ch_sc_bass,  '28 SC Bass Depth (低音侧链强度)',   '00ccff', bass_curve)
    auto_ch_28 = make_auto_ch(ch_sc_music, '29 SC Music Depth (旋律铺底侧链强度)', 'cc66ff', music_curve)

    # Find insertion point right after last channel (before ev=99 Arrangement start)
    idx_99 = next(i for i, (e, d) in enumerate(evs) if e == 99)

    # Also find where to place ev=227 links (right before first ev=65, or right after ev=156 header!)
    idx_link_ins = next(i for i, (e, d) in enumerate(evs) if e == 65)

    # Build ev=227 controller links:
    #   Ch 27 (0x1b0000) -> Insert 14 Slot 0 Mix Level (0x23801f01)
    #   Ch 28 (0x1c0000) -> Insert 15 Slot 0 Mix Level (0x23c01f01)
    link_bass  = (227, struct.pack('<5I', ch_sc_bass << 16,  0, ((0x2000 + (14 << 6) + 0) << 16) | 0x1f01, 0x8, 0x1d5))
    link_music = (227, struct.pack('<5I', ch_sc_music << 16, 0, ((0x2000 + (15 << 6) + 0) << 16) | 0x1f01, 0x8, 0x1d5))

    # Build Playlist Clips (ev=233) placing Ch 27 on Track 13 (499-12=487) and Ch 28 on Track 14 (499-13=486)!
    # Note: 152 bars * 384 ticks = 58368 ticks; end_offset = 608.0 beats!
    song_ticks = 152 * 384
    clip_bass = struct.pack(
        '<IHHIHH8BffI4ifi',
        0, 20480, ch_sc_bass, song_ticks, 499 - 12,
        0, 120, 0, 64, 0, 64, 100, 128, 128,
        0.0, 608.0, 901, 0, 0, 0, 0, 1.0, 0,
    )
    clip_music = struct.pack(
        '<IHHIHH8BffI4ifi',
        0, 20480, ch_sc_music, song_ticks, 499 - 13,
        0, 120, 0, 64, 0, 64, 100, 128, 128,
        0.0, 608.0, 902, 0, 0, 0, 0, 1.0, 0,
    )

    # Also deepen Fruity Limiter COMP threshold slightly on Inserts 14 & 15 so 0%->100% curve has clear audible range!
    out_evs = []
    cur_mix = -1
    track_row = 0
    for idx, (e, d) in enumerate(evs):
        if idx == idx_link_ins:
            out_evs.append(link_bass)
            out_evs.append(link_music)
        if idx == idx_99:
            out_evs.extend(auto_ch_27)
            out_evs.extend(auto_ch_28)

        if e == 233:
            out_evs.append((233, d + clip_bass + clip_music))
        elif e == 238:
            tid = struct.unpack('<I', d[:4])[0]
            if tid == 13:
                d = d[:4] + struct.pack('<I', num(bytes.fromhex('00ccff'))) + d[8:]
                out_evs.append((238, d))
                out_evs.append((239, '13 SC Bass Depth (低音侧链强度曲线)'))
            elif tid == 14:
                d = d[:4] + struct.pack('<I', num(bytes.fromhex('cc66ff'))) + d[8:]
                out_evs.append((238, d))
                out_evs.append((239, '14 SC Music Depth (旋律铺底侧链强度曲线)'))
            else:
                out_evs.append((238, d))
            track_row += 1
        elif e == 236:
            cur_mix += 1
            out_evs.append((e, d))
        elif e == 213 and cur_mix in (14, 15) and len(d) == 168:
            # Make COMP sidechain distinctly responsive so dragging the Playlist curve 0%..100% is immediately audible!
            vals = list(struct.unpack('<41i4B', d))
            if cur_mix == 14:
                vals[9]  = 140   # Strong Bass ducking at 100% Mix
                vals[11] = 760
                vals[13] = 3100
            else:
                vals[9]  = 240   # Clear audible Music pumping at 100% Mix, 0% = totally dry!
                vals[11] = 640
                vals[13] = 3300
            out_evs.append((213, struct.pack('<41i4B', *vals)))
        else:
            out_evs.append((e, d))

    save_flp(dst_path, head, out_evs, n_new_ch)
    print(f'Added 2 Playlist Sidechain Automation Tracks -> {dst_path} ({dst_path.stat().st_size} B, {n_new_ch} channels)')

if __name__ == '__main__':
    add_sidechain_automation_tracks(SRC_FLP, DST_FLP)
