#!/usr/bin/env python3
"""Audio mix for "Raketa Oyga uchadimi? — 2-qism" (31.15 s).

Voiceover (ElevenLabs, Akmal - Reels & Shorts) on the video timeline, the
1-qism music track looped under it and ducked by the voice, and SFX from both
parts. Events are placed in source time and moved through EDL, the same
edit list as qism2/scene.html; events inside a removed part are dropped.
Normalised to -14 LUFS / -1.5 dBTP. Run from the repository root:
    python3 qism2/mix.py   ->  qism2/mix.wav
"""
import subprocess

EDL = [(0.15, 4.60), (9.15, 21.30), (21.45, 36.0)]
DUR = sum(b - a for a, b in EDL)


def to_out(t):
    o = 0.0
    for a, b in EDL:
        if a <= t < b:
            return o + t - a
        o += b - a
    return None


A2, A1 = 'qism2/audio', 'audio'
VO = [('vo1.mp3', 0.30), ('vo2.mp3', 4.70), ('vo3.mp3', 9.30),
      ('vo4.mp3', 13.20), ('vo5.mp3', 21.70), ('vo6.mp3', 28.90)]

# (path, start s, volume, trim (a, b) or None, fade-out seconds)
SFX = [(f'{A2}/sfx_engine.mp3', 0.15, 0.8, (0.0, 4.45), 0.5)]   # ignition and roar of the hook
for p in [5.35, 6.5, 7.6]:                                       # button presses
    SFX.append((f'{A2}/sfx_click.mp3', p - 0.05, 0.9, None, 0))
    SFX.append((f'{A2}/sfx_engine.mp3', p, 0.45, (0.2, 1.0), 0.4))
for cut in [4.7, 9.1, 11.1, 17.45, 21.3, 27.0, 28.75, 31.65, 33.0]:
    SFX.append((f'{A1}/sfx_whoosh.mp3', cut - 0.45, 0.7 if cut in (11.1, 33.0) else 0.35, None, 0))
SFX.append((f'{A2}/sfx_cabin.mp3', 11.1, 0.5, (0.0, 10.2), 0.5))  # inside the cabin
SFX.append((f'{A2}/sfx_cabin.mp3', 28.75, 0.5, (10.0, 12.9), 0.4))
for i in range(6):                                                # seat numbers light up
    SFX.append((f'{A1}/sfx_beep.mp3', 15.6 + i * 0.18, 0.35, None, 0))
SFX.append((f'{A1}/sfx_beep.mp3', 18.32, 0.45, None, 0))          # crew 1/6
for i in range(5):                                                # five free seats
    SFX.append((f'{A1}/sfx_beep.mp3', 19.52 + i * 0.14, 0.3, None, 0))
for i in range(6):                                                # typing the name
    SFX.append((f'{A2}/sfx_click.mp3', 24.0 + i * 0.15, 0.25, None, 0))
SFX.append((f'{A1}/sfx_glug.mp3', 25.4, 0.4, None, 0))            # likes start counting
for i in range(5):                                                # names stamped on the rocket
    SFX.append((f'{A2}/sfx_click.mp3', 27.2 + i * 0.2, 0.5, None, 0))
SFX.append((f'{A1}/sfx_beep.mp3', 29.0, 0.45, None, 0))           # @friend
for k in range(5):                                                # crew fills up 2..6
    SFX.append((f'{A1}/sfx_beep.mp3', 31.85 + k * 0.17, 0.35, None, 0))
SFX.append((f'{A2}/sfx_engine.mp3', 31.65, 0.45, (1.0, 2.75), 0.3))  # engine idling before the freeze

inputs, fc = [], []


def add(path):
    inputs.extend(['-i', path])
    return len(inputs) // 2 - 1


labels = []
for name, ts in VO:
    t = to_out(ts)
    if t is None:
        continue
    i = add(f'{A2}/{name}')
    fc.append(f'[{i}:a]aresample=48000,aformat=channel_layouts=mono,adelay={int(t * 1000)}:all=1[v{i}]')
    labels.append(f'[v{i}]')
fc.append(''.join(labels) + f'amix=inputs={len(labels)}:normalize=0,asplit=2[vox][vsc]')

labels = []
for path, ts, vol, trim, fo in SFX:
    t = to_out(ts)
    if t is None:
        continue
    i = add(path)
    f = ''
    if trim:
        a, b = trim
        f = f'atrim={a}:{b},asetpts=PTS-STARTPTS,'
        if fo:
            f += f'afade=t=out:st={b - a - fo}:d={fo},'
    fc.append(f'[{i}:a]aresample=48000,aformat=channel_layouts=stereo,{f}volume={vol},adelay={int(t * 1000)}:all=1[s{i}]')
    labels.append(f'[s{i}]')
fc.append(''.join(labels) + f'amix=inputs={len(labels)}:normalize=0[sfx]')

# the 1-qism track goes quiet near 32.5 s, so loop an early section under the end card
m1, m2 = add(f'{A1}/music.mp3'), add(f'{A1}/music.mp3')
fc.append(f'[{m1}:a]atrim=0:31.5,asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo[ma]')
fc.append(f'[{m2}:a]atrim=2:9,asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo[mb]')
fc.append(f'[ma][mb]acrossfade=d=1.0,volume=0.42,afade=t=out:st={DUR - 1.2:.2f}:d=1.2[mus]')
fc.append('[vsc]aformat=channel_layouts=stereo[vsc2]')
fc.append('[mus][vsc2]sidechaincompress=threshold=0.03:ratio=5:attack=20:release=300[musd]')
fc.append('[vox]aformat=channel_layouts=stereo[vox2]')
fc.append(f'[vox2][musd][sfx]amix=inputs=3:normalize=0,apad=whole_dur={DUR},atrim=0:{DUR},'
          'loudnorm=I=-14:TP=-1.5:LRA=11[out]')

subprocess.run(['ffmpeg', '-y', '-v', 'error', *inputs, '-filter_complex', ';'.join(fc),
                '-map', '[out]', '-ar', '48000', '-c:a', 'pcm_s16le', 'qism2/mix.wav'], check=True)
print('qism2/mix.wav written')
