#!/usr/bin/env python3
"""Audio mix for «Tandirdan chiqqan sir — 3-qism» (21.7 s).

Voiceover (ElevenLabs, Akmal - Reels & Shorts), new music ducked under the
voice, and SFX on the video timeline; -14 LUFS / -1.5 dBTP.
Run from the repository root:  python3 tandir3/mix.py  ->  tandir3/mix.wav
"""
import subprocess

DUR = 21.7
A, A1 = 'tandir3/audio', 'audio'
VO = [('vo1.mp3', 0.30), ('vo2.mp3', 4.00), ('vo3.mp3', 8.20), ('vo4.mp3', 12.50), ('vo5.mp3', 15.80)]
# (path, start s, volume, trim (a, b) or None, fade-out s)
SFX = [
    (f'{A}/sfx_hatch.mp3', 0.85, 1.4, None, 0),              # cap pops at 0.95
    (f'{A}/sfx_dragon.mp3', 2.05, 1.2, None, 0),             # dragon peeks out
    (f'{A}/sfx_dragon.mp3', 7.15, 1.2, None, 0),             # happy hop after the name
    (f'{A}/sfx_sneeze.mp3', 8.45, 1.6, None, 0),             # inhale, achoo at 9.0
    (f'{A}/sfx_fire.mp3', 9.8, 1.5, None, 0.5),              # tandir ignites at 9.9
]
for cut in [3.9, 8.1, 9.45, 12.3, 15.6]:
    SFX.append((f'{A1}/sfx_whoosh.mp3', cut - 0.45, 0.35, None, 0))
for t in [6.95, 7.4, 17.65, 19.8]:                          # name pop, pill, comment pill, 4-qismda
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
                '-map', '[out]', '-ar', '48000', '-c:a', 'pcm_s16le', 'tandir3/mix.wav'], check=True)
print('tandir3/mix.wav written')
