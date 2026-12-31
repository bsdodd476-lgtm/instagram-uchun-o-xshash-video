#!/usr/bin/env python3
"""Audio mix for «Tandirdan chiqqan sir» (25.8 s).

Voiceover (ElevenLabs, Akmal - Reels & Shorts), new music ducked under the
voice, and SFX on the video timeline; -14 LUFS / -1.5 dBTP.
Run from the repository root:  python3 tandir/mix.py  ->  tandir/mix.wav
"""
import subprocess

DUR = 25.8
A, A1 = 'tandir/audio', 'audio'
VO = [('vo1.mp3', 0.15), ('vo2.mp3', 3.60), ('vo3.mp3', 7.00),
      ('vo4.mp3', 11.90), ('vo5.mp3', 15.90), ('vo6.mp3', 20.30)]
# (path, start s, volume, trim (a, b) or None, fade-out s)
SFX = [
    (f'{A}/sfx_fire.mp3', 0.0, 0.8, (0.0, 3.6), 0.5),       # tandir fire
    (f'{A}/sfx_bread.mp3', 4.45, 2.2, None, 0),              # crack lands at 5.13
    (f'{A}/sfx_scroll.mp3', 6.6, 1.2, None, 0),              # unrolling at 7.0-7.6
    (f'{A}/sfx_dig.mp3', 11.95, 1.6, (0.0, 2.9), 0.3),       # digs at 12.1, 13.0, 13.73, 14.35
    (f'{A}/sfx_dig.mp3', 14.6, 1.3, (6.5, 7.6), 0.3),        # wooden thunk at 14.7
    (f'{A}/sfx_chest.mp3', 15.85, 1.2, None, 0),             # rattles at 16.2, 17.75, 19.5
]
for cut in [3.6, 7.0, 11.7, 15.8, 18.0, 20.2]:
    SFX.append((f'{A1}/sfx_whoosh.mp3', cut - 0.45, 0.7 if cut == 20.2 else 0.35, None, 0))
for t in [8.72, 21.74, 22.34, 23.02]:                       # X on the map, the three answers
    SFX.append((f'{A1}/sfx_beep.mp3', t, 0.4, None, 0))

inputs, fc = [], []


def add(path):
    inputs.extend(['-i', path])
    return len(inputs) // 2 - 1


labels = []
for name, t in VO:
    i = add(f'{A}/{name}')
    fc.append(f'[{i}:a]aresample=48000,aformat=channel_layouts=mono,adelay={int(t * 1000)}:all=1[v{i}]')
    labels.append(f'[v{i}]')
fc.append(''.join(labels) + f'amix=inputs={len(labels)}:normalize=0,asplit=2[vox][vsc]')

labels = []
for path, t, vol, trim, fo in SFX:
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

m = add(f'{A}/music.mp3')
fc.append(f'[{m}:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.45,afade=t=out:st={DUR - 1.3}:d=1.3[mus]')
fc.append('[vsc]aformat=channel_layouts=stereo[vsc2]')
fc.append('[mus][vsc2]sidechaincompress=threshold=0.03:ratio=5:attack=20:release=300[musd]')
fc.append('[vox]aformat=channel_layouts=stereo[vox2]')
fc.append(f'[vox2][musd][sfx]amix=inputs=3:normalize=0,apad=whole_dur={DUR},atrim=0:{DUR},'
          'loudnorm=I=-14:TP=-1.5:LRA=11[out]')

subprocess.run(['ffmpeg', '-y', '-v', 'error', *inputs, '-filter_complex', ';'.join(fc),
                '-map', '[out]', '-ar', '48000', '-c:a', 'pcm_s16le', 'tandir/mix.wav'], check=True)
print('tandir/mix.wav written')
