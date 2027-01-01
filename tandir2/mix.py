#!/usr/bin/env python3
"""Audio mix for «Tandirdan chiqqan sir — 2-qism» (25.0 s).

Voiceover (ElevenLabs, Akmal - Reels & Shorts), new music ducked under the
voice, and SFX on the video timeline; -14 LUFS / -1.5 dBTP.
Run from the repository root:  python3 tandir2/mix.py  ->  tandir2/mix.wav
"""
import subprocess

DUR = 25.0
A, A1 = 'tandir2/audio', 'audio'
VO = [('vo1.mp3', 0.15), ('vo2.mp3', 3.70), ('vo3.mp3', 7.55),
      ('vo4.mp3', 11.35), ('vo5.mp3', 15.30), ('vo6.mp3', 18.90)]
# (path, start s, volume, trim (a, b) or None, fade-out s)
SFX = [
    (f'{A}/sfx_chest.mp3', 0.25, 1.3, None, 0),              # lid opens at 0.45, coins jingle
    (f'{A}/sfx_coin.mp3', 4.05, 1.5, None, 0.4),             # coin pops at 4.1, rolls, stops ~7.9
    (f'{A}/sfx_crack.mp3', 9.3, 1.4, None, 0.3),             # cracks at 9.4, 9.95, 10.5
    (f'{A}/sfx_dragon.mp3', 16.45, 1.3, None, 0),            # eyes open at 16.45
]
for cut in [3.6, 7.3, 10.9, 15.2, 18.6]:
    SFX.append((f'{A1}/sfx_whoosh.mp3', cut - 0.45, 0.7 if cut == 18.6 else 0.35, None, 0))
for t in [11.05]:                                           # burst
    SFX.append((f'{A1}/sfx_whoosh.mp3', t - 0.2, 0.9, None, 0))
for t in [20.35, 23.2]:                                     # comment pill, 3-qismda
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

m = add('tandir/audio/music.mp3')
fc.append(f'[{m}:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.45,afade=t=out:st={DUR - 1.3}:d=1.3[mus]')
fc.append('[vsc]aformat=channel_layouts=stereo[vsc2]')
fc.append('[mus][vsc2]sidechaincompress=threshold=0.03:ratio=5:attack=20:release=300[musd]')
fc.append('[vox]aformat=channel_layouts=stereo[vox2]')
fc.append(f'[vox2][musd][sfx]amix=inputs=3:normalize=0,apad=whole_dur={DUR},atrim=0:{DUR},'
          'loudnorm=I=-14:TP=-1.5:LRA=11[out]')

subprocess.run(['ffmpeg', '-y', '-v', 'error', *inputs, '-filter_complex', ';'.join(fc),
                '-map', '[out]', '-ar', '48000', '-c:a', 'pcm_s16le', 'tandir2/mix.wav'], check=True)
print('tandir2/mix.wav written')
