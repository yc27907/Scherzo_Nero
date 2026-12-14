"""PRISM PANIC X / HYPERDRIVE — Classical Concert Grand + Lush Silky Lead + Massive Kicks!

Structure (252 BPM, 4/4, 152 Bars = 144.76s = 2:25, A minor -> Bb minor +1 at Bar 120):
  - Bars   0-7  : Intro — Dramatic Original Artcore Classical Grand Piano Overture (NOT user motif!)
  - Bars   8-23 : Act I — Blazing 252 BPM Artcore / DnB Rush (Amen Breaks, Reese, Classical Piano & Lush Lead)
  - Bars  24-31 : Build-Up 1 — User `test` Motif Foreshadow & Redline Charge + "ARE YOU READY?!"
  - Bars  32-47 : CHORUS 1A & 1B — USER'S EXACT `test` MOTIF EXPLOSION! (Classical Grand + Long Silky Lead + Massive 方砖 Kick + Full Stack!)
  - Bars  48-63 : Drop 1B — Natural Explosive Half-Time Drumstep Slam (48-55) -> 252 BPM Neurofunk Rush (56-63) [NO awkward XOOXXOXO!]
  - Bars  64-79 : Breakdown — Tender Classical Concert Grand Solo & Orchestral Strings Swell
  - Bars  80-87 : Build-Up 2 — User `test` Motif Rising Climax Charge + "ARE YOU READY?!"
  - Bars  88-103: Drop 2A — Hi-Tech Psy-Piano 16th Roll & 12/8 Triplet Gallop
  - Bars 104-119: CHORUS 2A & 2B — Full User `test` Motif Symphonic Overdrive + F7(b9) Key Lift
  - Bars 120-135: FINALE — Bb Minor (+1!) User `test` Motif Climax -> Tuned Brick Gabber -> Speedcore Storm!
  - Bars 136-151: PROPER Cinematic Outro — 16 Bars of Authentic Classical Cadence, Ritardando & Natural 6-Bar Decay Tail!
"""
from collections import namedtuple

bpm = 252
bars = 152
sr = 44100
bar = 42000
step = 2625
total = bar * bars

tracks = [
    'Kick', 'Snare', 'Hats', 'Breaks',
    'Sub', 'Reese', 'Growl', 'Metal',
    'FM Lead', 'Pulse', 'Piano', 'Crystal',
    'Stack', 'Halo', 'Acid', 'Vox', 'Transit',
]
K, S, H, J, U, RB, W, M, L, P, G, B, C, A, Q, V, X = tracks

Event = namedtuple('Event', 't n d v pan a')
events = {k: [] for k in tracks}

sections = {
    0:   'Intro - Artcore Classical Grand Overture (Am)',
    8:   'Act I - 252 BPM Artcore DnB Rush Pt.1',
    16:  'Act I - 252 BPM Artcore DnB Rush Pt.2',
    24:  'Build-Up 1 - User Motif Foreshadow & Charge',
    32:  'Chorus 1A - User Motif Explosion & Brick Kick',
    40:  'Chorus 1B - Stratospheric Octave Climax',
    48:  'Drop 1B - Half-Time Drumstep & Neuro Slam',
    56:  'Drop 1B - 252 BPM Neurofunk Breakbeat Rush',
    64:  'Breakdown 1 - Classical Concert Grand Solo',
    72:  'Breakdown 2 - Orchestral & Piano Swell',
    80:  'Build-Up 2 - User Motif Warp Charge',
    88:  'Drop 2A - Hi-Tech Psy-Piano (16th Roll)',
    96:  'Drop 2A - 12/8 Triplet Piano Gallop',
    104: 'Chorus 2A - User Motif Symphonic Overdrive',
    112: 'Chorus 2B - Hardcore Surge & F7(b9) Key Lift',
    120: 'Finale 1 - Bb Minor (+1) User Motif & Brick Gabber',
    128: 'Finale 2 - Zaag Hardcore -> Speedcore Storm',
    136: 'Outro 1 - Post-Climax Strings & Piano Release',
    144: 'Outro 2 - Classical Cadence & Natural Decay Tail',
}

def shift(b):
    return 1 if b >= 120 else 0

# Pitch map in A minor (shift=+1 on Bars 120+ -> Bb minor!)
_PMAP = {
    'e': 64, 'f': 65, 'q': 66, 'g': 67, 's': 68, 'a': 69, 'k': 70, 'b': 71,
    'c': 72, 'w': 73, 'd': 74, 'v': 75, 'E': 76, 'F': 77, 'Q': 78, 'G': 79, 'S': 80, 'A': 81, 'K': 82, 'B': 83,
    'C': 84, 'W': 85, 'D': 86, 'V': 87, '!': 88, '@': 89, '$': 91, '%': 92, '#': 93,
}

def pit(c):
    return c if isinstance(c, int) else _PMAP[c]

def put(k, b, i, n, d=1.0, v=1.0, pan=0.0, a=''):
    t = b * 16.0 + i
    if t < 0 or t >= bars * 16.0 or d <= 0:
        return
    d = min(d, bars * 16.0 - t)
    events[k].append(Event(round(t * 24) / 24.0, int(n), round(d * 24) / 24.0, float(v), float(pan), str(a)))

def drum(k, b, i, a, v=1.0, pan=0.0, d=1.0):
    note_map = {
        'dnb': 36, 'jcore': 36, 'step': 36, 'neuro': 36, 'psy': 36, 'gab': 35, 'zaag': 35, 'sc': 35,
        'big': 38, 'shot': 38, 'clap': 39, 'roll': 38, 'ghost': 37,
        'hat': 42, 'open': 46, 'ride': 51, 'shaker': 70, 'crash': 49, 'splash': 55,
    }
    put(k, b, i, note_map.get(a.split(':')[0], 40), d, v, pan, a)

# =============================================================================
# HARMONIC ARCHITECTURE (A minor -> Bb minor +1 at Bar 120)
# =============================================================================
bank = {
    'Am9':    (33, [52, 55, 57, 60]),
    'Am':     (33, [52, 57, 60, 64]),
    'Am/E':   (40, [52, 57, 60, 64]),
    'Em7':    (40, [52, 55, 59, 62]),
    'G6':     (31, [50, 55, 59, 64]),
    'G':      (31, [50, 55, 59, 62]),
    'E7':     (40, [52, 56, 59, 62]),
    'E7b9':   (40, [52, 56, 59, 65]),
    'Fmaj7':  (29, [53, 57, 60, 64]),
    'Dm9':    (38, [53, 57, 60, 64]),
    'Dm7':    (38, [50, 53, 57, 60]),
    'Bm7b5':  (35, [50, 53, 57, 59]),
    'Cmaj7':  (36, [52, 55, 59, 60]),
    'A7':     (33, [55, 57, 61, 64]),
    'Bbmaj7': (34, [53, 57, 58, 62]),
    'Bb':     (34, [53, 58, 62, 65]),
    'F7b9':   (29, [53, 57, 60, 63]),
}

bar_chords = [None] * bars
def set_prog(b0, seq):
    for j, item in enumerate(seq):
        bar_chords[b0 + j] = item

USER_PROG = ['Am9', 'Em7', 'G6', 'E7', 'Fmaj7', 'Dm9', 'Bm7b5', 'E7b9']

set_prog(0,   ['Am9', 'Fmaj7', 'Dm9', 'E7b9', 'Am9', 'G6', 'Fmaj7', 'E7b9'])                # Intro: Original Dramatic Overture!
set_prog(8,   ['Am9', 'Fmaj7', 'Dm7', 'E7b9', 'Am9', 'A7', 'Dm9', 'E7b9'])                  # Act I DnB Rush Pt.1
set_prog(16,  ['Fmaj7', 'G', 'Cmaj7', 'A7', 'Dm9', 'Bm7b5', 'G', 'E7b9'])                   # Act I DnB Rush Pt.2
set_prog(24,  USER_PROG)                                                                     # Build 1: Foreshadows User Motif!
set_prog(32,  USER_PROG)                                                                     # CHORUS 1A: Full User Motif Explosion!
set_prog(40,  ['Fmaj7', 'G', 'E7', ('Am9', 'A7'), 'Dm9', 'Bbmaj7', ('G', 'E7b9'), 'Am9'])   # CHORUS 1B: Octave Lift Climax
set_prog(48,  ['Am', 'Bb', 'Fmaj7', 'E7b9', 'Dm7', 'Bbmaj7', 'Bm7b5', 'E7b9'])              # Drop 1B: Half-Time Drumstep Slam
set_prog(56,  ['Am', 'Bb', 'Dm7', 'E7b9', 'Fmaj7', 'Bbmaj7', ('G', 'E7b9'), 'Am'])          # Drop 1B: 252 BPM Neurofunk Rush
set_prog(64,  ['Am9', 'Fmaj7', 'Dm9', 'E7b9', 'Cmaj7', 'G6', 'Dm9', 'E7b9'])                # Breakdown 1: Classical Solo
set_prog(72,  ['Fmaj7', 'G', 'Cmaj7', 'A7', 'Dm9', 'Bbmaj7', 'G', 'E7b9'])                  # Breakdown 2: Strings & Piano Swell
set_prog(80,  USER_PROG)                                                                     # Build 2: User Motif Warp Charge!
set_prog(88,  ['Am', 'Bbmaj7', 'Fmaj7', 'E7b9', 'Am', 'G', 'Fmaj7', 'E7b9'])                # Drop 2A: Psy-Piano 16th Roll
set_prog(96,  ['Dm7', 'G', 'Cmaj7', 'Fmaj7', 'Bm7b5', 'Bbmaj7', 'G', 'E7b9'])               # Drop 2A: 12/8 Triplet Gallop
set_prog(104, USER_PROG)                                                                     # CHORUS 2A: Full User Motif Overdrive!
set_prog(112, ['Fmaj7', 'G', 'Am9', 'A7', 'Dm9', 'Bbmaj7', 'E7b9', 'F7b9'])                 # CHORUS 2B: Hardcore + F7(b9) Key Lift!
set_prog(120, USER_PROG)                                                                     # FINALE 1: Bb Minor (+1!) User Motif!
set_prog(128, ['Fmaj7', 'G', 'Am9', 'A7', 'Dm9', 'Bbmaj7', ('G', 'E7b9'), ('Fmaj7', 'E7b9')]) # FINALE 2: Zaag -> Speedcore!
set_prog(136, ['Am9', 'Fmaj7', 'Dm9', 'E7b9', 'Fmaj7', 'Dm9', 'Bm7b5', 'E7b9'])             # Outro 1: Post-Climax Release (in Bbm!)
set_prog(144, ['Dm9', 'E7b9', 'Am9', 'Am9', 'Am9', 'Am9', 'Am9', 'Am9'])                    # Outro 2: Authentic Cadence + 6-Bar Decay!

def chord_at(b, step_pos=0.0):
    spec = bar_chords[b]
    name = spec[1] if (isinstance(spec, tuple) and step_pos >= 8.0) else (spec[0] if isinstance(spec, tuple) else spec)
    r, tones = bank[name]
    s = shift(b)
    return r + s, [t + s for t in tones], name

def phrase(b0, k, rows, v=1.0, a='hero', octave=0, pan=0.0, gate=1.0):
    cur = None
    notes_out = []
    for j, row in enumerate(rows):
        b = b0 + j
        groups = row.split()
        assert len(groups) == 4, (b, row)
        t_bar = 0.0
        for g_idx, grp in enumerate(groups):
            u = 4.0 / len(grp)
            for c_idx, ch in enumerate(grp):
                abs_t = b * 16.0 + t_bar
                if ch == '_':
                    assert cur is not None, (b, row, g_idx, c_idx)
                    cur[2] += u
                elif ch == '.':
                    if cur is not None:
                        notes_out.append(cur)
                        cur = None
                else:
                    if cur is not None:
                        notes_out.append(cur)
                    n = pit(ch) + shift(b) + octave
                    acc = 1.06 if (g_idx == 0 and c_idx == 0) else (1.02 if c_idx == 0 else (0.96 if c_idx == 2 else 0.90))
                    cur = [abs_t, n, u, v * acc, a]
                t_bar += u
        assert abs(t_bar - 16.0) < 1e-4, (b, t_bar)
    if cur is not None:
        notes_out.append(cur)
    for abs_t, n, d, vel, art in notes_out:
        b = int(abs_t // 16)
        i = abs_t - b * 16
        if d >= 3.0:
            vel *= 1.05
        put(k, b, i, n, max(0.35, d * gate), vel, pan, art)

# =============================================================================
# 1. MELODIES — ORIGINAL DRIVING OPENING + USER'S `test` MOTIF IN BUILD-UP & CLIMAX!
# =============================================================================

# INTRO (Bars 0-7): Original Dramatic Classical Artcore Overture (NOT user's test motif!)
INTRO_PIANO = [
    'E___ __c_ A___ __E_',
    'F___ __c_ A___ G_F_',
    'd___ __F_ A___ F_d_',
    'E___ __S_ B___ S_E_',
    'A___ __E_ C___ B_A_',
    'B___ __G_ D___ B_G_',
    'A___ __F_ C___ A_F_',
    'E___ S___ B___ !___',
]

# ACT I VERSE PT.1 & PT.2 (Bars 8-23): Blazing High-Speed Artcore/DnB Rush!
VERSE1_PIANO = [
    'a__b __c_ E___ d_c_',
    'F___ __c_ A___ G_F_',
    'd__E __F_ A___ F_d_',
    'E___ __S_ B___ S_E_',
    'A__B __C_ !___ D_C_',
    'W___ __A_ E_A_ W_E_',
    'D__C __A_ F_A_ D_C_',
    'B___ __S_ E_S_ B_!_',
]
VERSE1_LEAD = [
    'a___ ____ E___ d_c_',
    'F___ ____ A___ G_F_',
    'd___ ____ A___ F_d_',
    'E___ ____ B___ S___',
    'A___ ____ !___ D_C_',
    'W___ ____ E___ W___',
    'D___ __A_ F___ D_C_',
    'B___ ____ S___ B_!_',
]

VERSE2_PIANO = [
    'A__C __!_ C___ A_F_',
    'B__D __$_ D___ B_G_',
    'C__! __#_ !___ C_G_',
    'W__! __A_ W___ A_E_',
    'D__F __A_ D___ C_A_',
    'B__F __D_ B___ F_d_',
    'G__B __D_ G___ B_D_',
    'E___ __S_ B_S_ E___',
]
VERSE2_LEAD = [
    'A___ __!_ C___ ____',
    'B___ __$_ D___ ____',
    'C___ __#_ !___ ____',
    'W___ ____ A___ ____',
    'D___ ____ D___ C_A_',
    'B___ ____ D___ B___',
    'G___ ____ D___ G___',
    'E___ ____ B___ !___',
]

# USER'S EXACT 8-BAR `test` MOTIF — SAVED FOR BUILD-UPS, CHORUSES & FINALE CLIMAX!!
USER_MOTIF_HERO = [
    'a___ __b_ ____ c___',  # Bar 1: A4(6) B4(6) C5(4)
    'e___ ____ d_c_ b_a_',  # Bar 2: E4(8) D5-C5-B4-A4
    'b___ __a_ ____ b___',  # Bar 3: B4(6) A4(6) B4(4)
    'E___ ____ E_E_ F_G_',  # Bar 4: E5(8) E5-E5-F5-G5
    'A___ __B_ ____ C___',  # Bar 5: A5(6) B5(6) C6(4)
    'F___ __G_ ____ A___',  # Bar 6: F5(6) G5(6) A5(4)
    'd___ __E_ ____ F___',  # Bar 7: D5(6) E5(6) F5(4)
    'E___ ____ B_C_ D_!_',  # Bar 8: E5(8) + soaring pickup!
]

# FULL, LUSH, LONG-SINGING SILKY LEAD FOR USER'S MOTIF (SATURATED & CONNECTED — NOT CHOPPY!)
USER_MOTIF_LEAD_FULL = [
    'a___ __b_ ____ c___',
    'e___ ____ d_c_ b_a_',
    'b___ __a_ ____ b___',
    'E___ ____ E_E_ F_G_',
    'A___ __B_ ____ C___',
    'F___ __G_ ____ A___',
    'd___ __E_ ____ F___',
    'E___ ____ B_C_ D_!_',
]

# BUILD-UP 1 & 2 (Bars 24-31 & 80-87): Foreshadows User's Exact `test` Motif building into Vocal Hype!
BUILD_MOTIF_PIANO = [
    'a___ __b_ ____ c___',
    'e___ ____ d_c_ b_a_',
    'b___ __a_ ____ b___',
    'E___ ____ E_E_ F_G_',
    'A___ __B_ ____ C___',
    'F___ __G_ ____ A___',
    'd___ __E_ ____ F___',
    'E___ .... .... ....',  # Clean bar 31/87 vacuum for "ARE YOU READY?!"
]
BUILD_MOTIF_LEAD = [
    '.... .... .... c___',
    'e___ ____ d_c_ b_a_',
    'b___ ____ .... b___',
    'E___ ____ E_E_ F_G_',
    'A___ __B_ ____ C___',
    'F___ __G_ ____ A___',
    'd___ __E_ ____ F___',
    'E___ .... .... ....',
]

# CHORUS 1B (Bars 40-47): Stratospheric Octave Climax after User's Motif!
CHORUS1B_PIANO = [
    'A___ __B_ ____ C___',
    '!___ __D_ ____ B___',
    'S___ __B_ E_S_ B_!_',
    'C___ __A_ W_E_ A_W_',
    'D___ __!_ ____ @___',
    'K___ __F_ d_k_ d_K_',
    'B___ __G_ E___ S_B_',
    'A_C_ !_#_ A___ ____',
]
CHORUS1B_LEAD = [
    'A___ __B_ ____ C___',
    '!___ __D_ ____ B___',
    'S___ ____ E___ B_!_',
    'C___ __A_ W___ ____',
    'D___ __!_ ____ @___',
    'K___ ____ D___ K___',
    'B___ __G_ E___ S_B_',
    'A___ ____ !___ ____',
]

# DROP 1B (Bars 48-63): NATURAL EXPLOSIVE HALF-TIME DRUMSTEP (48-55) -> 252 BPM NEUROFUNK (56-63)!
# ZERO forced XOOXXOXO! Long, dramatic, head-banging melodies that fit the groove 100%!
DROP1B_HT_PIANO = [
    'A___ ____ E___ d_c_',
    'K___ ____ F___ d_K_',
    'A___ __B_ C___ A_F_',
    'E___ ____ S___ B_!_',
    'D___ ____ A___ F_d_',
    'K___ __F_ D___ K_F_',
    'B___ __F_ D___ B_F_',
    'E___ ____ B_C_ D_!_',
]
DROP1B_HT_LEAD = [
    'A___ ____ E___ ____',
    'K___ ____ F___ ____',
    'A___ ____ C___ A___',
    'E___ ____ S___ B_!_',
    'D___ ____ A___ ____',
    'K___ ____ D___ K___',
    'B___ ____ D___ F___',
    'E___ ____ B___ !___',
]

DROP1B_NF_PIANO = [
    'A_B_ C_!_ d_c_ b_a_',
    'K_F_ d_K_ D_K_ F_d_',
    'D_A_ F_d_ F_G_ A_D_',
    'E_S_ B_E_ E_E_ F_G_',
    'A_B_ C_!_ #_!_ C_A_',
    'K_F_ D_@_ D_K_ F_d_',
    'B_G_ D_B_ E_S_ B_!_',
    'A___ ____ .... ....',
]
DROP1B_NF_LEAD = [
    'A___ C___ d_c_ b_a_',
    'K___ d___ D___ F___',
    'D___ F___ A___ D___',
    'E___ B___ E___ F_G_',
    'A___ C___ #___ C___',
    'K___ D___ @_D_ K___',
    'B___ D___ E___ !___',
    'A___ ____ .... ....',
]

# BREAKDOWN (Bars 64-79): Emotional Classical Concert Grand Solo -> Orchestral Swell
BREAK1_PIANO = [
    'E___ __c_ A___ __E_',
    'F___ __c_ A___ G_F_',
    'd___ __E_ F___ A_F_',
    'E___ ____ S___ ____',
    'C___ __G_ E___ c_G_',
    'B___ __G_ D___ B_G_',
    'A___ __F_ d___ F_A_',
    'E___ ____ B___ ____',
]
BREAK2_PIANO = [
    'A___ __B_ ____ C___',
    '!___ __D_ ____ B___',
    '$___ __!_ ____ C___',
    'W___ __A_ ____ E___',
    'D___ __!_ ____ @___',
    'K___ __F_ ____ D___',
    'B___ __D_ ____ $___',
    'E___ __S_ B_C_ D_!_',
]

# DROP 2A: PSY-PIANO 16TH ROLL (88-95) & 12/8 TRIPLET GALLOP (96-103)
PSY_PIANO_16 = [
    'a_b_ c_E_ d_c_ b_a_',
    'k_d_ F_K_ D_K_ F_d_',
    'F_G_ A_C_ !_C_ A_F_',
    'E_S_ B_!_ %_!_ B_S_',
    'A_B_ C_!_ #_!_ C_A_',
    'G_B_ D_$_ $_D_ B_G_',
    'F_A_ C_@_ @_C_ A_F_',
    'E_S_ B_E_ E_E_ F_G_',
]
PSY_LEAD_16 = [
    'a___ c___ d___ b_a_',
    'k___ F___ D___ F___',
    'F___ A___ !___ A___',
    'E___ B___ %___ B___',
    'A___ C___ #___ C___',
    'G___ D___ $___ B___',
    'F___ C___ @___ A___',
    'E___ B___ E___ F_G_',
]
PSY_PIANO_TRIP = [
    'd_E F_A D_A F_d',
    'G_A B_D $_D B_G',
    'C_D !_G #_! C_G',
    'A_B C_! @_C A_F',
    'B_d F_B D_B F_d',
    'k_d F_K @_D K_F',
    'G_B D_G $_D B_G',
    'E_S B_E %_! B_S',
]
PSY_LEAD_TRIP = [
    'd__ F__ D__ F__',
    'G__ B__ $__ B__',
    'C__ !__ #__ C__',
    'A__ C__ @__ A__',
    'B__ F__ D__ F__',
    'k__ F__ @__ K__',
    'G__ D__ $__ B__',
    'E__ B__ %__ !__',
]

# CHORUS 2B (Bars 112-119): Driving 4-on-the-floor Hardcore Surge + F7(b9) Key Lift!
CHORUS2B_PIANO = [
    'A___ __B_ C___ !_C_',
    'G___ __B_ D___ $_D_',
    'A___ __C_ !___ #_!_',
    'W___ __A_ E___ !_W_',
    'D___ __A_ F___ @_D_',
    'K___ __F_ D___ K_F_',
    'E___ __S_ B_C_ D_!_',
    'F_V_ A_V_ C_V_ @_#_',
]
CHORUS2B_LEAD = [
    'A___ __B_ C___ ____',
    'G___ __B_ D___ $_D_',
    'A___ __C_ !___ #_!_',
    'W___ ____ E___ !_W_',
    'D___ ____ F___ @_D_',
    'K___ ____ D___ K___',
    'E___ __S_ B___ !___',
    'F___ A___ C___ @_#_',
]

# FINALE 2 (Bars 128-135, Bb minor via shift=+1!): Driving Zaag Hardcore -> Speedcore Storm!
FINALE2_PIANO = [
    'A___ __B_ C___ !_C_',
    'G___ __B_ D___ $_D_',
    'A___ __C_ !___ #_!_',
    'W___ __A_ E___ !_W_',
    'D_F_ A_D_ @_D_ A_F_',
    'K_F_ D_@_ D_K_ F_d_',
    'G_B_ D_$_ E_S_ B_!_',
    'A_B_ C_!_ E_S_ B_#_',
]
FINALE2_LEAD = [
    'A___ __B_ C___ !_C_',
    'G___ __B_ D___ $_D_',
    'A___ __C_ !___ #_!_',
    'W___ ____ E___ !_W_',
    'D___ A___ @___ A___',
    'K___ D___ @___ K___',
    'G___ D___ E___ !___',
    'A___ !___ S___ #___',
]

# =============================================================================
# 2. WRITE ALL CLASSICAL GRAND PIANO MELODIES & LUSH LONG SILKY LEAD LINES
# =============================================================================
def hero_piano(b0, rows, v=1.04, oct_double=True):
    phrase(b0, G, rows, v=v, a='hero', octave=0, pan=0.04, gate=1.06)
    if oct_double:
        phrase(b0, G, rows, v=v * 0.60, a='bright', octave=-12, pan=-0.08, gate=1.00)

# Intro (0-7): Original Classical Grand Piano Overture (NO user motif here!)
phrase(0, G, INTRO_PIANO, v=0.98, a='hero', pan=0.04, gate=1.12)
phrase(0, B, INTRO_PIANO, v=0.38, a='bell', octave=12, pan=-0.24, gate=1.00)

# Act I (8-23): Blazing Original Artcore/DnB Rush!
hero_piano(8,  VERSE1_PIANO, v=1.02, oct_double=True)
phrase(8,  L, VERSE1_LEAD, v=0.98, a='verse_lead', pan=0.0, gate=0.99)
hero_piano(16, VERSE2_PIANO, v=1.04, oct_double=True)
phrase(16, L, VERSE2_LEAD, v=1.00, a='anthem', pan=0.0, gate=0.99)

# Build 1 (24-31): Foreshadows User's Exact `test` Motif!
hero_piano(24, BUILD_MOTIF_PIANO, v=1.04, oct_double=True)
phrase(24, L, BUILD_MOTIF_LEAD, v=1.00, a='anthem', pan=0.0, gate=0.99)

# CHORUS 1 (32-47): USER'S EXACT `test` MOTIF EXPLOSION + FULL LUSH LEAD!
hero_piano(32, USER_MOTIF_HERO, v=1.10, oct_double=True)
phrase(32, L, USER_MOTIF_LEAD_FULL, v=1.04, a='anthem', pan=0.0, gate=0.99)
hero_piano(40, CHORUS1B_PIANO, v=1.10, oct_double=True)
phrase(40, L, CHORUS1B_LEAD, v=1.06, a='anthem-high', pan=0.0, gate=0.99)
phrase(40, B, CHORUS1B_PIANO, v=0.36, a='bell', pan=0.28, gate=0.95)

# DROP 1B (48-63): Explosive Half-Time Drumstep -> 252 BPM Neurofunk (NO awkward XOOXXOXO!)
hero_piano(48, DROP1B_HT_PIANO, v=1.06, oct_double=True)
phrase(48, L, DROP1B_HT_LEAD, v=1.06, a='neuro_lead', pan=0.0, gate=0.99)
hero_piano(56, DROP1B_NF_PIANO, v=1.08, oct_double=True)
phrase(56, L, DROP1B_NF_LEAD, v=1.06, a='neuro_lead', pan=0.0, gate=0.99)

# BREAKDOWN (64-79): Classical Concert Grand Solo -> Orchestral Swell
phrase(64, G, BREAK1_PIANO, v=0.98, a='soft', pan=0.04, gate=1.24)
phrase(72, G, BREAK2_PIANO, v=1.04, a='hero', pan=0.04, gate=1.16)
phrase(72, B, BREAK2_PIANO, v=0.40, a='bell', pan=-0.26, gate=1.05)

# BUILD 2 (80-87): User's Exact `test` Motif Warp Charge!
hero_piano(80, BUILD_MOTIF_PIANO, v=1.06, oct_double=True)
phrase(80, L, BUILD_MOTIF_LEAD, v=1.02, a='anthem', pan=0.0, gate=0.99)

# DROP 2A (88-103): Psy-Piano 16th Roll & 12/8 Triplet Gallop!
hero_piano(88, PSY_PIANO_16, v=1.06, oct_double=True)
phrase(88, L, PSY_LEAD_16, v=1.04, a='psy_lead', pan=0.0, gate=0.99)
hero_piano(96, PSY_PIANO_TRIP, v=1.08, oct_double=True)
phrase(96, L, PSY_LEAD_TRIP, v=1.06, a='psy_lead', pan=0.0, gate=0.99)

# CHORUS 2 (104-119): Full User `test` Motif Overdrive -> Hardcore Surge -> F7(b9) Key Lift!
hero_piano(104, USER_MOTIF_HERO, v=1.10, oct_double=True)
phrase(104, L, USER_MOTIF_LEAD_FULL, v=1.06, a='anthem', pan=0.0, gate=0.99)
hero_piano(112, CHORUS2B_PIANO, v=1.10, oct_double=True)
phrase(112, L, CHORUS2B_LEAD, v=1.08, a='anthem-high', pan=0.0, gate=0.99)

# FINALE (120-135): Bb MINOR (+1!) USER'S `test` MOTIF CLIMAX -> ZAAG -> SPEEDCORE STORM!
hero_piano(120, USER_MOTIF_HERO, v=1.12, oct_double=True)
phrase(120, L, USER_MOTIF_LEAD_FULL, v=1.10, a='anthem-high', pan=0.0, gate=0.99)
hero_piano(128, FINALE2_PIANO, v=1.12, oct_double=True)
phrase(128, L, FINALE2_LEAD, v=1.10, a='anthem-high', pan=0.0, gate=0.99)
phrase(120, B, USER_MOTIF_HERO, v=0.40, a='bell', pan=0.30, gate=0.95)

# =============================================================================
# PROPER CINEMATIC RESOLVING OUTRO (Bars 136-151 = 15.2 Seconds — ZERO ABRUPT CUTOFF!)
# =============================================================================
# Bars 136-143: Tender Classical Concert Grand unwinding in Bb minor (via shift=+1)
OUTRO1_PIANO = [
    'A___ ____ E___ ____',   # Bar 136: Bbm9 grand release (Bb5 -> F5)
    'F___ __G_ A___ ____',   # Bar 137: Gb soaring sigh
    'd___ __E_ F___ ____',   # Bar 138: Ebm9 descending echo
    'E___ ____ ____ ....',   # Bar 139: F7b9 warm breath
    'A___ __B_ ____ C___',   # Bar 140: Final tender echo of user's high motif!
    'F___ __G_ ____ A___',   # Bar 141
    'd___ __E_ ____ F___',   # Bar 142
    'E___ ____ ____ ....',   # Bar 143: Poignant dominant pause before final cadence!
]
phrase(136, G, OUTRO1_PIANO, v=0.90, a='soft', pan=0.04, gate=1.28)
phrase(136, B, OUTRO1_PIANO, v=0.34, a='bell', octave=12, pan=-0.22, gate=1.15)

# Bars 144-145: Authentic Classical Ritardando Cadence (Ebm9 -> F7 -> Bbm(add9)!)
# Deliberately widens note spacing (4 -> 6 -> 8 steps) to create a true natural ritardando!
put(G, 144, 0.0,  75, 10.0, 0.80, -0.05, 'soft')  # Eb5
put(G, 144, 6.0,  77, 10.0, 0.78,  0.02, 'soft')  # F5
put(G, 144, 12.0, 78, 10.0, 0.76,  0.08, 'soft')  # Gb5
put(G, 145, 0.0,  77, 16.0, 0.82,  0.04, 'soft')  # F5 (dominant resolution)
put(G, 145, 8.0,  72, 12.0, 0.72, -0.06, 'soft')  # C5 (warm 9th anticipation)

# Bar 146-151: FINAL ROLLED Bbm(add9) CLASSICAL CONCERT GRAND CHORD (6 FULL BARS = 5.7s NATURAL DECAY!)
final_roll = [
    (0.0, 34, 0.82, -0.32),  # Bb1 deep concert grand bass
    (0.5, 41, 0.74, -0.24),  # F2
    (1.0, 46, 0.78, -0.16),  # Bb2
    (1.6, 53, 0.72, -0.08),  # F3
    (2.2, 58, 0.76,  0.00),  # Bb3
    (2.8, 60, 0.74,  0.08),  # C4 (lush add9!)
    (3.5, 61, 0.76,  0.14),  # Db4 (minor 3rd)
    (4.2, 65, 0.74,  0.20),  # F4
    (5.0, 70, 0.84,  0.06),  # Bb4 tonic crown
    (5.8, 72, 0.68,  0.18),  # C5 shimmering 9th bell
]
for off, midi_n, vel, pn in final_roll:
    put(G, 146, off, midi_n, 84.0 - off, vel, pn, 'soft')
put(B, 146, 5.0, 82, 64.0, 0.34, -0.20, 'bell')  # Bb5 crystal afterglow
put(B, 146, 5.8, 84, 60.0, 0.28,  0.22, 'bell')  # C6 crystal afterglow

# =============================================================================
# 3. ACCOMPANIMENT, CHORDS, STRINGS, HARPSICHORD, VINYL SCRATCHES & ACID
# =============================================================================
def add_chord(k, b, i, d, v, art='wall', up=0, spread=0.44):
    _, tones, _ = chord_at(b, i)
    pans = [-spread, -spread * 0.38, spread * 0.38, spread]
    for j, n in enumerate(tones):
        put(k, b, i, n + up, d, v * (0.90 if j == 0 else 1.0), pans[j % 4], art)

def add_arp(k, b, start, end, spd, v, up=0, pat=(0, 1, 2, 3, 2, 1, 3, 2), art='bright', pan_w=0.42):
    n_steps = round((end - start) / spd)
    for idx in range(n_steps):
        pos = start + idx * spd
        _, tones, _ = chord_at(b, pos)
        deg = pat[idx % len(pat)]
        n = tones[deg % len(tones)] + 12 * (deg // len(tones)) + up
        vel = v * (1.0 if idx % 4 == 0 else (0.85 if idx % 2 == 0 else 0.72))
        put(k, b, pos, n, spd * 0.86, vel, pan_w if idx % 2 else -pan_w, art)

for b in range(bars):
    r0, t0, _ = chord_at(b, 0)
    r8, t8, _ = chord_at(b, 8)
    has_split = isinstance(bar_chords[b], tuple)

    if b < 8:
        add_chord(A, b, 0, 15.8, 0.82 if b < 4 else 0.94, 'strings', up=0, spread=0.48)
        put(G, b, 0, r0 + 12, 15.0, 0.76, -0.24, 'soft')
        put(G, b, 0, r0 + 19, 15.0, 0.64, -0.18, 'soft')
        if b < 4:
            add_arp(G, b, 0, 16, 2.0, 0.62, up=0, pat=(0, 1, 2, 3, 2, 3, 1, 2), art='soft', pan_w=0.22)
        else:
            add_arp(G, b, 0, 16, 1.0, 0.66, up=0, pat=(0, 1, 2, 3, 4, 3, 2, 1), art='bright', pan_w=0.28)
            add_arp(P, b, 0, 16, 1.0, 0.48, up=12, pat=(0, 2, 1, 3, 2, 3, 1, 2), art='harpsy', pan_w=0.44)
            add_chord(C, b, 0, 15.6, 0.52 + (b - 4) * 0.08, 'wall', up=0)

    elif b < 24:
        if b < 16:
            for pos, dur in [(0, 2.5), (3, 2.5), (6, 2.0), (10, 2.5), (14, 1.8)]:
                add_chord(G, b, pos, dur, 0.64, 'bright', up=0, spread=0.34)
            for pos, dur in [(0, 2.8), (6, 2.0), (10, 3.0)]:
                add_chord(C, b, pos, dur, 0.68, 'stab', up=0)
            add_chord(A, b, 0, 15.8, 0.76, 'strings', up=0)
            add_arp(P, b, 0, 16, 1.0, 0.52, up=12, pat=(0, 1, 2, 3, 2, 1, 0, 2), art='harpsy', pan_w=0.44)
        else:
            add_arp(G, b, 0, 16, 1.0, 0.62, up=0, pat=(0, 1, 2, 3, 2, 1, 3, 2), art='bright', pan_w=0.32)
            for pos, dur in [(0, 2.7), (3, 2.7), (6, 1.8), (8, 7.6)]:
                add_chord(C, b, pos, dur, 0.78, 'stab' if dur < 4 else 'wall', up=0)
            add_chord(A, b, 0, 15.8, 0.86, 'strings', up=0)
            add_arp(P, b, 0, 16, 1.0, 0.56, up=12, pat=(0, 2, 1, 3, 4, 3, 2, 1), art='chip', pan_w=0.46)

    elif b < 32:
        if b < 31:
            for pos in (0, 4, 8, 12):
                add_chord(C, b, pos, 3.2, 0.70 + (b - 24) * 0.04, 'stab', up=0)
            add_chord(A, b, 0, 15.8, 0.86, 'strings', up=0)
            add_arp(Q, b, 0, 16, 1.0, 0.58 + (b - 24) * 0.05, up=-12, pat=(0, 0, 2, 0, 3, 2, 1, 3), art='acid', pan_w=0.22)
        else:
            add_chord(C, b, 0, 2.5, 0.92, 'stab', up=0)
            put(M, b, 0, r0 + 12, 3.0, 1.00, 0.0, 'orch_hit')

    elif b < 48:
        add_arp(G, b, 0, 16, 1.0, 0.58, up=0, pat=(0, 2, 1, 3, 2, 3, 1, 2), art='bright', pan_w=0.34)
        if has_split:
            add_chord(C, b, 0, 7.6, 0.94, 'wall', up=0)
            add_chord(C, b, 8, 7.6, 0.96, 'wall', up=0)
        elif b % 4 in (0, 2):
            for pos, dur in [(0, 2.7), (3, 2.7), (6, 1.8), (8, 7.6)]:
                add_chord(C, b, pos, dur, 0.94, 'stab' if dur < 4 else 'wall', up=0)
        else:
            add_chord(C, b, 0, 15.6, 0.92, 'wall', up=0)
        add_chord(A, b, 0, 15.6, 0.86 if b < 40 else 0.96, 'choir' if b >= 40 else 'strings', up=0)
        add_arp(P, b, 0, 16, 1.0, 0.58 if b >= 40 else 0.46, up=12, pat=(0, 1, 2, 3, 4, 3, 2, 1), art='chip', pan_w=0.48)
        if b in (32, 36, 40, 44, 45):
            put(M, b, 0, r0 + 12, 3.5, 0.98, 0.0, 'orch_hit')
        if b == 47:
            put(M, b, 12, r0 + 12, 3.8, 1.04, 0.0, 'scratch_drag')

    # --- DROP 1B (48-63): EXPLOSIVE HALF-TIME DRUMSTEP (48-55) -> 252 BPM NEUROFUNK (56-63) ---
    elif b < 64:
        if b < 56:
            # Powerful Half-Time chords + dramatic orchestral hits + tasteful DJ Scratch fills!
            add_chord(C, b, 0, 7.6, 0.84, 'wall', up=0)
            add_chord(C, b, 8, 7.6, 0.80, 'stab', up=0)
            add_chord(A, b, 0, 15.6, 0.84, 'choir', up=0)
            put(M, b, 0, r0 + 12, 2.5, 0.96, 0.0, 'brass_hit' if b % 2 == 0 else 'orch_hit')
            if b % 2 == 1:
                put(M, b, 14, r0 + 12, 2.0, 0.96, 0.0, 'scratch_drag')
            else:
                put(M, b, 14, r0 + 12, 1.8, 0.90, 0.22, 'scratch_chirp')
        elif b < 63:
            add_chord(C, b, 0, 7.6, 0.86, 'wall', up=0)
            add_chord(C, b, 8, 7.6, 0.86, 'wall', up=0)
            add_chord(A, b, 0, 15.6, 0.86, 'strings', up=0)
            put(M, b, 0, r0 + 12, 2.2, 0.94, 0.0, 'rave_stab')
            add_arp(Q, b, 0, 16, 1.0, 0.72, up=-12, pat=(0, 0, 3, 0, 2, 1, 0, 3), art='acid', pan_w=0.28)
            add_arp(P, b, 0, 16, 1.0, 0.54, up=12, pat=(0, 2, 1, 3, 2, 1, 3, 0), art='chip', pan_w=0.46)
        else:
            put(M, b, 0, r0 + 12, 3.0, 0.98, 0.0, 'orch_hit')
            put(M, b, 4, r0 + 12, 4.0, 0.96, 0.0, 'scratch_drag')

    elif b < 80:
        put(G, b, 0, r0 + 12, 15.2, 0.78, -0.24, 'soft')
        put(G, b, 0, r0 + 19, 15.2, 0.66, -0.16, 'soft')
        if b < 72:
            add_arp(G, b, 0, 16, 2.0, 0.58, up=0, pat=(0, 1, 2, 3, 2, 1, 3, 2), art='soft', pan_w=0.24)
            add_chord(A, b, 0, 15.8, 0.90, 'strings', up=0, spread=0.50)
        else:
            add_arp(G, b, 0, 16, 1.0, 0.66, up=0, pat=(0, 1, 2, 3, 4, 2), art='bright', pan_w=0.34)
            add_chord(A, b, 0, 15.8, 0.98, 'choir', up=0, spread=0.52)
            add_arp(P, b, 0, 16, 1.0, 0.48, up=12, pat=(0, 2, 3, 1, 4, 2), art='harpsy', pan_w=0.45)

    elif b < 88:
        if b < 87:
            for pos in (0, 4, 8, 12):
                add_chord(C, b, pos, 3.2, 0.74 + (b - 80) * 0.04, 'stab', up=0)
            add_arp(Q, b, 0, 16, 1.0, 0.68 + (b - 80) * 0.05, up=-12, pat=(0, 1, 0, 2, 3, 2, 1, 3), art='acid', pan_w=0.28)
            add_chord(A, b, 0, 15.8, 0.88, 'strings', up=0)
        else:
            add_chord(C, b, 0, 2.5, 0.94, 'stab', up=0)
            put(M, b, 0, r0 + 12, 3.0, 1.00, 0.0, 'orch_hit')

    elif b < 104:
        if b < 96:
            add_arp(Q, b, 0, 16, 1.0, 0.82, up=-12, pat=(0, 0, 2, 3, 0, 2, 1, 3), art='acid', pan_w=0.30)
            add_chord(C, b, 0, 7.6, 0.82, 'wall', up=0)
            add_chord(C, b, 8, 7.6, 0.82, 'wall', up=0)
            add_arp(P, b, 0, 16, 1.0, 0.52, up=12, pat=(0, 2, 1, 3), art='harpsy', pan_w=0.44)
            if b % 2 == 1:
                put(M, b, 14, r0 + 24, 1.8, 0.90, 0.34, 'laser')
        else:
            t_spd = 4.0 / 3.0
            for idx in range(12):
                pos = idx * t_spd
                _, tones, _ = chord_at(b, pos)
                put(Q, b, pos, tones[(0, 1, 2, 3, 2, 1)[idx % 6]] - 12, t_spd * 0.80, 0.84 if idx % 3 == 0 else 0.72, 0.28 if idx % 2 else -0.28, 'acid')
            add_chord(C, b, 0, 15.6, 0.86, 'wall', up=0)
            add_chord(A, b, 0, 15.6, 0.88, 'strings', up=0)

    elif b < 120:
        if b < 118:
            add_arp(G, b, 0, 16, 1.0, 0.62, up=0, pat=(0, 2, 1, 3, 4, 3, 2, 1), art='bright', pan_w=0.36)
            add_chord(C, b, 0, 15.6, 0.94, 'wall', up=0)
            add_chord(A, b, 0, 15.6, 0.96, 'choir', up=0)
            add_arp(P, b, 0, 16, 1.0, 0.60, up=12, pat=(0, 1, 2, 3, 4, 3, 2, 1), art='chip', pan_w=0.48)
            if b in (104, 108, 112, 116):
                put(M, b, 0, r0 + 12, 3.5, 1.00, 0.0, 'orch_hit')
        else:
            add_chord(C, b, 0, 15.8, 1.00, 'wall', up=0)
            add_chord(A, b, 0, 15.8, 1.04, 'choir', up=0)
            put(M, b, 0, r0 + 12, 4.0, 1.06, 0.0, 'brass_hit')
            put(M, b, 8, r0 + 12, 4.0, 1.06, 0.0, 'orch_hit')
            add_arp(P, b, 0, 16, 0.5, 0.68, up=12, pat=(0, 1, 2, 3, 4, 5, 6, 7), art='chip', pan_w=0.50)

    elif b < 136:
        add_arp(G, b, 0, 16, 1.0, 0.66, up=0, pat=(0, 2, 1, 3, 4, 3, 2, 1), art='bright', pan_w=0.38)
        if has_split:
            add_chord(C, b, 0, 7.6, 0.98, 'wall', up=0)
            add_chord(C, b, 8, 7.6, 1.00, 'wall', up=0)
        else:
            add_chord(C, b, 0, 15.6, 0.98, 'wall', up=0)
        add_chord(A, b, 0, 15.6, 1.04, 'choir', up=0)
        add_arp(P, b, 0, 16, 1.0 if b < 132 else 0.5, 0.64, up=12, pat=(0, 1, 2, 3, 4, 3, 2, 1), art='chip', pan_w=0.50)
        if b in (120, 124, 128, 132, 134):
            put(M, b, 0, r0 + 12, 3.5, 1.06, 0.0, 'orch_hit')
        if b in (122, 126, 130, 133, 135):
            put(M, b, 0, r0 + 12, 3.0, 1.00, 0.0, 'brass_hit')

    else:
        # PROPER CINEMATIC OUTRO ACCOMPANIMENT (Bars 136-151)
        if b < 144:
            fade_k = 1.0 - (b - 136) * 0.06
            put(G, b, 0, r0 + 12, 15.5, 0.78 * fade_k, -0.22, 'soft')
            put(G, b, 0, r0 + 19, 15.5, 0.64 * fade_k, -0.14, 'soft')
            add_arp(G, b, 0, 16, 2.0 if b < 140 else 4.0, 0.52 * fade_k, up=0, pat=(0, 1, 2, 3, 2, 1, 3, 2), art='soft', pan_w=0.22)
            add_chord(A, b, 0, 15.8, 0.86 * fade_k, 'strings', up=0, spread=0.52)
        elif b < 146:
            put(G, b, 0, r0 + 12, 15.5, 0.70, -0.20, 'soft')
            put(G, b, 0, r0 + 19, 15.5, 0.58, -0.12, 'soft')
            add_chord(A, b, 0, 15.8, 0.58, 'strings', up=0, spread=0.54)
        elif b == 146:
            # Final sustained pianissimo Bb minor strings holding gracefully for 6 bars!
            add_chord(A, 146, 0, 82.0, 0.52, 'strings', up=0, spread=0.56)

# =============================================================================
# 4. PEARL / PRISM ENRICHED BASSLINES (U, RB, W)
# =============================================================================
for b in range(bars):
    r0, _, _ = chord_at(b, 0)
    r8, _, _ = chord_at(b, 8)
    def sub_n(r):
        while r > 41:
            r -= 12
        while r < 29:
            r += 12
        return r
    s0, s8 = sub_n(r0), sub_n(r8)

    if 4 <= b < 8:
        put(U, b, 0, s0, 14.5, 0.84, 0.0, 'sub')

    elif 8 <= b < 16:
        for pos, dur, off in [(0, 2.8, 0), (3, 2.8, 12), (6, 1.8, 0), (8, 1.8, 0), (10, 2.8, 12), (13, 2.6, 7)]:
            sr_n = s8 if pos >= 8 else s0
            put(U, b, pos, sr_n, dur, 1.00 if pos in (0, 10) else 0.88, 0.0, 'sub')
            put(RB, b, pos, sr_n + 12 + (12 if off == 12 else 0), dur, 0.94, 0.0, 'offbeat')

    elif 16 <= b < 24:
        for pos, dur in [(0, 2.7), (3, 2.7), (6, 1.8), (8, 2.7), (11, 2.7), (14, 1.8)]:
            sr_n = s8 if pos >= 8 else s0
            put(U, b, pos, sr_n, dur, 1.02, 0.0, 'sub')
            put(RB, b, pos, sr_n + 12, dur, 0.98, 0.0, 'offbeat')

    elif 24 <= b < 31:
        for i in range(0, 16, 2):
            sr_n = s8 if i >= 8 else s0
            vel = 0.86 + (b - 24) * 0.03
            put(U, b, i, sr_n, 1.7, vel, 0.0, 'sub')
            put(RB, b, i, sr_n + 12 + (12 if i % 4 == 2 else 0), 1.7, vel * 0.94, 0.0, 'offbeat')

    elif 32 <= b < 48:
        for beat_i in range(4):
            base = beat_i * 4
            sr_n = s8 if base >= 8 else s0
            put(U, b, base + 2, sr_n, 1.85, 1.06, 0.0, 'sub')
            put(RB, b, base + 2, sr_n + 12, 1.85, 1.08, 0.0, 'offbeat')
            if beat_i in (1, 3):
                put(RB, b, base + 3, sr_n + 24, 0.90, 0.92, 0.0, 'offbeat')

    # DROP 1B (48-63): Massive Half-Time Drumstep Growl (48-55) -> 252 BPM Neurofunk Reese (56-63)!
    elif 48 <= b < 64:
        if b < 56:
            growl_seq = [
                (0,  4.0, 'neuro_wub' if b % 2 == 0 else 'yell'),
                (4,  3.6, 'chew'),
                (10, 3.6, 'neuro_wub'),
                (14, 1.8, 'chop_growl'),
            ]
            for pos, dur, ga in growl_seq:
                put(U, b, pos, s0, dur, 1.10, 0.0, 'sub')
                put(W, b, pos, s0 + 12, dur, 1.10, 0.0, ga)
                put(RB, b, pos, s0 + 12, dur, 0.96, 0.0, 'neuro')
        elif b < 63:
            for pos, dur in [(0, 3.6), (4, 3.6), (8, 3.6), (12, 3.6)]:
                sr_n = s8 if pos >= 8 else s0
                put(U, b, pos, sr_n, dur, 1.08, 0.0, 'sub')
                put(RB, b, pos, sr_n + 12, dur, 1.08, 0.0, 'neuro')
                if pos in (0, 8):
                    put(W, b, pos, sr_n + 12, 2.4, 1.02, 0.0, 'chop_growl' if pos == 8 else 'neuro_wub')
        else:
            put(U, b, 0, s0, 4.0, 1.04, 0.0, 'sub')

    elif 72 <= b < 80:
        put(U, b, 0, s0, 15.5, 0.86, 0.0, 'sub')

    elif 80 <= b < 87:
        for i in range(0, 16, 2):
            vel = 0.88 + (b - 80) * 0.03
            put(U, b, i, s0, 1.7, vel, 0.0, 'sub')
            put(RB, b, i, s0 + 12, 1.7, vel * 0.96, 0.0, 'psy_bass')

    elif 88 <= b < 104:
        if b < 96:
            for beat_i in range(4):
                base = beat_i * 4
                for sub_i, vel in [(1, 0.92), (2, 1.06), (3, 0.98)]:
                    put(U, b, base + sub_i, s0, 0.86, vel, 0.0, 'sub')
                    put(RB, b, base + sub_i, s0 + 12, 0.86, vel * 1.08, 0.0, 'psy_bass')
        else:
            t_spd = 4.0 / 3.0
            for beat_i in range(4):
                base = beat_i * 4.0
                for sub_i, vel in [(1, 1.00), (2, 1.08)]:
                    put(U, b, base + sub_i * t_spd, s0, t_spd * 0.86, vel, 0.0, 'sub')
                    put(RB, b, base + sub_i * t_spd, s0 + 12, t_spd * 0.86, vel * 1.10, 0.0, 'psy_bass')

    elif 104 <= b < 120:
        if b < 118:
            for beat_i in range(4):
                base = beat_i * 4
                sr_n = s8 if base >= 8 else s0
                put(U, b, base + 2, sr_n, 1.85, 1.06, 0.0, 'sub')
                put(RB, b, base + 2, sr_n + 12, 1.85, 1.08, 0.0, 'offbeat')
                if beat_i in (1, 3):
                    put(RB, b, base + 3, sr_n + 24, 0.90, 0.94, 0.0, 'offbeat')
        else:
            put(U, b, 0, s0, 15.8, 1.06, 0.0, 'sub')
            put(RB, b, 0, s0 + 12, 15.8, 1.02, 0.0, 'neuro')

    elif 120 <= b < 136:
        if b < 132:
            for beat_i in range(4):
                base = beat_i * 4
                sr_n = s8 if base >= 8 else s0
                put(U, b, base + 2, sr_n, 1.85, 1.08, 0.0, 'sub')
                put(RB, b, base + 2, sr_n + 12, 1.85, 1.08, 0.0, 'offbeat')
        else:
            put(RB, b, 0, s0 + 12, 7.8, 1.08, 0.0, 'neuro')
            put(RB, b, 8, s8 + 12, 7.8, 1.10, 0.0, 'neuro')

    elif b == 136:
        put(U, b, 0, s0, 24.0, 0.88, 0.0, 'sub')

# =============================================================================
# 5. MASSIVE MULTI-GROOVE DRUMS (NO AWKWARD XOOXXOXO — 100% NATURAL SLAMMING GROOVE!)
# =============================================================================
def kick(b, i, kind, v=1.0, d=2.4):
    r, _, _ = chord_at(b, i)
    while r > 41:
        r -= 12
    while r < 29:
        r += 12
    put(K, b, i, 35 if kind in ('gab', 'zaag', 'sc', 'jcore') else 36, d, v, 0.0, f'{kind}:{r}')

def amen_bar_chop(b, mode='raw', v=0.86, filt_mode='clean'):
    if mode == 'raw':
        order = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 4, 5, 12, 4, 14, 4] if b % 4 == 3 else list(range(16))
        for pos, sl in enumerate(order):
            put(J, b, pos, 40 + sl, 1.0, v * (1.04 if pos in (4, 12) else 0.90), 0.0, f'raw:{sl}:{filt_mode}')
    elif mode == 'amen':
        bi = 2 if b % 4 == 3 else (b % 2)
        order = [0, 1, 2, 3, 4, 5, 6, 7, 4, 5, 4, 5, 4, 12, 4, 12] if b % 8 == 7 else list(range(16))
        for pos, sl in enumerate(order):
            put(J, b, pos, 56 + sl, 1.0, v * (1.06 if pos in (4, 12) else 0.90), 0.0, f'amen{bi}:{sl}:{filt_mode}')
    else:
        order = [0, 1, 4, 5, 4, 7, 0, 1, 0, 5, 10, 4, 12, 4, 14, 4]
        for pos, sl in enumerate(order):
            put(J, b, pos, 56 + sl, 1.0, v * (1.06 if pos in (0, 4, 6, 8, 12) else 0.84), 0.0, f'amen1:{sl}:{filt_mode}')

for b in range(bars):
    if 4 <= b < 8:
        amen_bar_chop(b, 'raw', v=0.52 + (b - 4) * 0.11, filt_mode='hp_build')
        if b == 7:
            for idx, pos in enumerate([8, 10, 12, 13, 14, 15]):
                drum(S, b, pos, 'shot', 0.68 + idx * 0.07, (-0.18 if idx % 2 else 0.18), 0.9)

    elif 8 <= b < 24:
        if b in (8, 16):
            drum(H, b, 0, 'crash', 0.96, -0.18 if b == 8 else 0.18, 8.0)
        kick(b, 0, 'dnb', 1.10, 2.4)
        kick(b, 10, 'dnb', 1.06, 2.4)
        if b % 4 == 3:
            kick(b, 14, 'dnb', 0.96, 1.6)
        drum(S, b, 4, 'shot', 1.04, 0.0, 2.0)
        drum(S, b, 12, 'shot', 1.06, 0.0, 2.0)
        drum(S, b, 7, 'ghost', 0.44, -0.16, 0.7)
        drum(S, b, 9, 'ghost', 0.38, 0.16, 0.7)
        amen_bar_chop(b, 'raw' if b < 16 else 'amen', v=0.80 if b < 16 else 0.86, filt_mode='clean')
        for i in range(16):
            drum(H, b, i, 'open' if (b >= 16 and i in (2, 6, 10, 14)) else 'hat',
                 0.74 if i % 4 == 0 else (0.58 if i % 2 == 0 else 0.36), -0.20 if i % 2 else 0.20, 0.9)
        if b in (15, 23):
            for idx, pos in enumerate([12, 13, 14, 15]):
                drum(S, b, pos, 'shot', 0.82 + idx * 0.06, (-0.2 if idx % 2 else 0.2), 0.9)

    elif 24 <= b < 32:
        if b == 24:
            drum(H, b, 0, 'crash', 0.92, 0.18, 8.0)
        if b < 28:
            for pos in (0, 4, 8, 12):
                kick(b, pos, 'jcore', 0.96 + (b - 24) * 0.04, 2.2)
                drum(S, b, pos, 'roll', 0.58 + (b - 24) * 0.08, 0.0, 1.4)
            amen_bar_chop(b, 'raw', v=0.66, filt_mode='hp_build')
        elif b < 30:
            for pos in range(0, 16, 2):
                drum(S, b, pos, 'roll', 0.78 + (pos / 16.0) * 0.18, (-0.14 if pos % 4 else 0.14), 1.1)
                if pos % 4 == 0:
                    kick(b, pos, 'jcore', 1.04, 1.8)
        elif b == 30:
            for i in range(12):
                drum(S, b, i, 'roll', 0.84 + i * 0.02, (-0.18 if i % 2 else 0.18), 0.8)
            for i in range(8):
                drum(S, b, 12 + i * 0.5, 'roll', 0.96 + i * 0.02, (-0.22 if i % 2 else 0.22), 0.45)
        elif b == 31:
            kick(b, 0, 'jcore', 1.14, 2.8)
            drum(H, b, 0, 'crash', 1.00, 0.0, 6.0)
            drum(S, b, 13, 'shot', 0.98, -0.18, 1.0)
            drum(S, b, 14, 'shot', 1.06, 0.18, 1.0)
            drum(S, b, 15, 'big', 1.14, 0.0, 1.0)

    elif 32 <= b < 48:
        if b in (32, 36, 40, 44):
            drum(H, b, 0, 'crash', 1.06, -0.22 if b % 8 == 0 else 0.22, 8.0)
        for pos in (0, 4, 8, 12):
            if b == 47 and pos == 12:
                continue
            kick(b, pos, 'jcore', 1.16, 3.5)
        if b % 4 == 3 and b < 47:
            kick(b, 14, 'jcore', 1.04, 1.8)
            kick(b, 15, 'jcore', 1.00, 1.0)
        drum(S, b, 4, 'clap', 1.02, 0.0, 2.2)
        if b < 47:
            drum(S, b, 12, 'clap', 1.04, 0.0, 2.2)
        for beat_i in range(4):
            base = beat_i * 4
            if b == 47 and base >= 12:
                continue
            drum(H, b, base + 2, 'open', 0.94, 0.20 if beat_i % 2 else -0.20, 1.8)
            drum(H, b, base + 1, 'shaker', 0.52, -0.28, 0.8)
            drum(H, b, base + 3, 'shaker', 0.60, 0.28, 0.8)
            if b >= 40:
                drum(H, b, base, 'ride', 0.68, -0.24, 1.8)
                drum(H, b, base + 2, 'ride', 0.78, 0.24, 1.8)
        if b < 47:
            amen_bar_chop(b, 'amen', v=0.84 if b < 40 else 0.90, filt_mode='jcore_top')
        if b == 39:
            for idx, pos in enumerate([12, 13, 14, 15]):
                drum(S, b, pos, 'shot', 0.88 + idx * 0.06, (-0.22 if idx % 2 else 0.22), 0.9)

    # --- DROP 1B (48-63): EXPLOSIVE HALF-TIME DRUMSTEP (48-55) -> 252 BPM NEUROFUNK (56-63) ---
    elif 48 <= b < 64:
        if b in (48, 52, 56, 60):
            drum(H, b, 0, 'crash', 1.08, 0.0, 8.0)
        if b < 56:
            # Massive, natural, head-banging 126 BPM Half-Time Drumstep Slam!
            kick(b, 0,  'jcore', 1.20, 3.2)
            kick(b, 10, 'jcore', 1.16, 2.8)
            if b % 2 == 1:
                kick(b, 3, 'step', 1.04, 1.6)
            drum(S, b, 8, 'big', 1.20, 0.0, 4.0)
            for i in range(0, 16, 2):
                drum(H, b, i, 'open' if i in (4, 12) else 'hat', 0.82 if i in (4, 12) else 0.62, 0.22 if i % 4 else -0.22, 1.4)
            amen_bar_chop(b, 'amen', v=0.76, filt_mode='jcore_top')
        elif b < 63:
            # Blazing 252 BPM Neurofunk Breakbeat Rush!
            kick(b, 0,  'dnb', 1.16, 2.4)
            kick(b, 10, 'dnb', 1.14, 2.4)
            if b % 2 == 1:
                kick(b, 14, 'dnb', 1.04, 1.6)
            drum(S, b, 4,  'big', 1.12, 0.0, 2.2)
            drum(S, b, 12, 'big', 1.14, 0.0, 2.2)
            amen_bar_chop(b, 'step_chop', v=0.88, filt_mode='clean')
            for i in range(0, 16, 2):
                drum(H, b, i, 'open' if i % 4 == 2 else 'hat', 0.80, -0.22 if i % 4 else 0.22, 1.4)
        else:
            kick(b, 0, 'jcore', 1.16, 2.8)
            drum(H, b, 0, 'crash', 1.06, 0.0, 10.0)

    elif 72 <= b < 80:
        amen_bar_chop(b, 'raw', v=0.42 + (b - 72) * 0.07, filt_mode='hp_build')
        if b == 79:
            for idx, pos in enumerate([12, 13, 14, 15]):
                drum(S, b, pos, 'shot', 0.70 + idx * 0.08, 0.0, 0.9)

    elif 80 <= b < 88:
        if b < 84:
            for pos in (0, 4, 8, 12):
                kick(b, pos, 'jcore', 1.00 + (b - 80) * 0.04, 2.0)
            drum(S, b, 4, 'shot', 0.88, 0.0, 1.5)
            drum(S, b, 12, 'shot', 0.92, 0.0, 1.5)
            amen_bar_chop(b, 'amen', v=0.72, filt_mode='hp_build')
        elif b < 86:
            for pos in range(0, 16, 2):
                drum(S, b, pos, 'roll', 0.80 + (pos / 16.0) * 0.18, (-0.16 if pos % 4 else 0.16), 1.1)
                if pos % 4 == 0:
                    kick(b, pos, 'jcore', 1.08, 1.6)
        elif b == 86:
            for i in range(12):
                drum(S, b, i, 'roll', 0.84 + i * 0.02, (-0.2 if i % 2 else 0.2), 0.75)
            for i in range(8):
                drum(S, b, 12 + i * 0.5, 'roll', 0.98 + i * 0.02, (-0.25 if i % 2 else 0.25), 0.45)
        elif b == 87:
            kick(b, 0, 'psy', 1.14, 2.0)
            drum(H, b, 0, 'crash', 1.00, 0.0, 6.0)
            drum(S, b, 13, 'shot', 0.98, -0.18, 0.9)
            drum(S, b, 14, 'shot', 1.06, 0.18, 0.9)
            drum(S, b, 15, 'big', 1.14, 0.0, 0.9)

    elif 88 <= b < 104:
        if b in (88, 96):
            drum(H, b, 0, 'crash', 1.06, 0.20, 8.0)
        for pos in (0, 4, 8, 12):
            kick(b, pos, 'psy', 1.14, 1.7)
        drum(S, b, 4, 'clap', 0.96, 0.0, 1.8)
        drum(S, b, 12, 'clap', 0.98, 0.0, 1.8)
        if b < 96:
            for beat_i in range(4):
                base = beat_i * 4
                drum(H, b, base + 2, 'open', 0.94, 0.18 if beat_i % 2 else -0.18, 1.6)
                drum(H, b, base + 1, 'hat', 0.56, -0.24, 0.7)
                drum(H, b, base + 3, 'hat', 0.64, 0.24, 0.7)
            if b >= 92:
                amen_bar_chop(b, 'raw', v=0.74, filt_mode='jcore_top')
        else:
            t_spd = 4.0 / 3.0
            for beat_i in range(4):
                base = beat_i * 4.0
                drum(H, b, base + t_spd, 'hat', 0.68, -0.24, 0.8)
                drum(H, b, base + 2 * t_spd, 'open', 0.94, 0.24, 1.2)
            if b == 103:
                for idx in range(6):
                    drum(S, b, 8 + idx * t_spd, 'shot', 0.80 + idx * 0.05, (-0.2 if idx % 2 else 0.2), 1.0)

    elif 104 <= b < 120:
        if b in (104, 108, 112, 116):
            drum(H, b, 0, 'crash', 1.08, -0.20 if b % 8 == 0 else 0.20, 8.0)
        if b < 118:
            for pos in (0, 4, 8, 12):
                kick(b, pos, 'jcore', 1.18, 3.5)
            if b % 4 == 3:
                kick(b, 14, 'jcore', 1.06, 1.8)
                kick(b, 15, 'jcore', 1.02, 1.0)
            drum(S, b, 4, 'clap' if b < 112 else 'big', 1.06, 0.0, 2.2)
            drum(S, b, 12, 'clap' if b < 112 else 'big', 1.08, 0.0, 2.2)
            amen_bar_chop(b, 'amen', v=0.88, filt_mode='jcore_top')
        else:
            drum(H, b, 0, 'crash', 1.10, 0.0, 10.0)
            kick(b, 0, 'jcore', 1.18, 3.5)
            kick(b, 8, 'jcore', 1.18, 3.5)
            if b == 118:
                for pos in (0, 4, 8, 12):
                    drum(S, b, pos, 'big', 0.98, 0.0, 2.0)
            else:
                for i in range(8):
                    drum(S, b, i, 'roll', 0.84 + i * 0.03, (-0.18 if i % 2 else 0.18), 0.9)
                for i in range(8):
                    drum(S, b, 8 + i, 'shot', 0.96 + i * 0.025, (-0.22 if i % 2 else 0.22), 0.85)
        if b < 118:
            for beat_i in range(4):
                base = beat_i * 4
                drum(H, b, base + 2, 'open', 0.94, 0.22 if beat_i % 2 else -0.22, 1.8)
                drum(H, b, base, 'ride', 0.70, -0.26, 1.8)
                drum(H, b, base + 2, 'ride', 0.80, 0.26, 1.8)

    elif 120 <= b < 136:
        if b in (120, 124, 128, 132):
            drum(H, b, 0, 'crash', 1.12, -0.22 if b % 8 == 0 else 0.22, 8.0)
        if b < 128:
            for pos in (0, 4, 8, 12):
                kick(b, pos, 'gab', 1.20, 3.6)
            if b % 4 == 3:
                kick(b, 14, 'zaag', 1.10, 1.8)
                kick(b, 15, 'zaag', 1.06, 1.0)
            drum(S, b, 4, 'big', 1.08, 0.0, 2.2)
            drum(S, b, 12, 'big', 1.10, 0.0, 2.2)
            amen_bar_chop(b, 'amen', v=0.90, filt_mode='jcore_top')
        elif b < 132:
            for pos in (0, 4, 8, 12):
                kick(b, pos, 'zaag', 1.20, 3.4)
            if b % 2 == 1:
                kick(b, 14, 'zaag', 1.12, 1.8)
            drum(S, b, 4, 'big', 1.12, 0.0, 2.2)
            drum(S, b, 12, 'big', 1.14, 0.0, 2.2)
            amen_bar_chop(b, 'step_chop', v=0.90, filt_mode='jcore_top')
        else:
            if b < 135:
                for pos in range(0, 16, 2):
                    kick(b, pos, 'sc', 1.16 if pos % 4 == 0 else 1.06, 1.85)
                drum(S, b, 4, 'big', 1.10, 0.0, 2.0)
                drum(S, b, 12, 'big', 1.12, 0.0, 2.0)
                amen_bar_chop(b, 'step_chop', v=0.90, filt_mode='jcore_top')
            else:
                for pos in range(0, 12, 2):
                    kick(b, pos, 'sc', 1.16, 1.85)
                for pos in [12, 13, 14, 15]:
                    kick(b, pos, 'sc', 1.20, 0.95)
                    drum(S, b, pos, 'big', 1.10, 0.0, 0.9)
        for beat_i in range(4):
            base = beat_i * 4
            drum(H, b, base + 2, 'open', 0.98, 0.24 if beat_i % 2 else -0.24, 1.6)
            if b < 132:
                drum(H, b, base, 'ride', 0.74, -0.26, 1.8)

    elif b == 136:
        # Massive final tonic downbeat crash & kick landing into the 16-bar resolving Outro!
        kick(b, 0, 'gab', 1.18, 3.6)
        drum(H, b, 0, 'crash', 1.14, 0.0, 16.0)

# =============================================================================
# 6. VOCAL HYPE & PRO TRANSITIONS
# =============================================================================
put(V, 31, 3.0, 69, 9.5, 1.08, 0.0, 'are_you_ready')
put(V, 87, 3.0, 69, 9.5, 1.10, 0.0, 'are_you_ready')

put(X, 6,   0, 69, 32.0, 0.78, 0.0, 'riser_cymbal')
put(X, 8,   0, 33, 12.0, 0.92, 0.0, 'impact_sub')
put(X, 24,  0, 69, 112.0, 0.94, 0.0, 'riser_overdrive')
put(X, 29,  0, 69, 32.0, 0.88, 0.0, 'riser_takeoff')
put(X, 32,  0, 33, 16.0, 1.12, 0.0, 'impact_explode')
put(X, 47,  8, 69, 8.0,  0.86, 0.0, 'riser_cymbal')
put(X, 48,  0, 33, 16.0, 1.12, 0.0, 'impact_explode')
put(X, 63,  2, 69, 14.0, 1.00, 0.0, 'spindown')
put(X, 64,  0, 33, 16.0, 0.92, 0.0, 'impact_sub')
put(X, 78,  0, 69, 32.0, 0.82, 0.0, 'riser_cymbal')
put(X, 80,  0, 69, 112.0, 0.96, 0.0, 'riser_jetbike')
put(X, 85,  0, 69, 32.0, 0.92, 0.0, 'riser_storm')
put(X, 88,  0, 33, 16.0, 1.12, 0.0, 'impact_explode')
put(X, 102, 0, 69, 32.0, 0.86, 0.0, 'riser_cymbal')
put(X, 104, 0, 33, 16.0, 1.12, 0.0, 'impact_explode')
put(X, 118, 0, 69, 32.0, 1.04, 0.0, 'riser_overdrive')
put(X, 120, 0, 34, 18.0, 1.16, 0.0, 'impact_explode')
put(X, 134, 0, 70, 32.0, 0.96, 0.0, 'riser_takeoff')
put(X, 136, 0, 34, 28.0, 1.16, 0.0, 'impact_explode')

for k in tracks:
    uniq = {}
    for e in events[k]:
        key = (e.t, e.n, e.a)
        if key not in uniq or uniq[key].v < e.v:
            uniq[key] = e
    events[k][:] = sorted(uniq.values(), key=lambda e: (e.t, e.n))

if __name__ == '__main__':
    print(f'PRISM PANIC X (Classical Grand + Climax Motif @ 252 BPM Am -> Bbm): {bars} bars, {total/sr:.2f}s')
    for k in tracks:
        print(f'  {k:10s}: {len(events[k]):5d} events')
    lead = events[L]
    overlaps = sum(1 for a, b in zip(lead, lead[1:]) if a.t + a.d > b.t + 0.01)
    print(f'Lead events: {len(lead)} (overlaps: {overlaps}), Classical Piano events: {len(events[G])}')
