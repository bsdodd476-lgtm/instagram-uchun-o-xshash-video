#!/usr/bin/env python3
"""Audio mix for "Raketa Oyga uchadimi? — 1-qism".

Voiceover (ElevenLabs, Akmal - Reels & Shorts), music ducked under the voice,
and SFX placed on the video timeline, normalised to -14 LUFS / -1.5 dBTP.
Writes mix.wav (39.0 s). Run from the repository root.
"""
import subprocess

DUR = 39.0
VO = [('vo1.mp3', 0.30), ('vo2.mp3', 4.30), ('vo3.mp3', 8.20),
      ('vo4.mp3', 14.10), ('vo5.mp3', 24.90), ('vo6.mp3', 33.10)]
# (file, start s, volume, optional trim (a, b))
SFX = [('sfx_sputter.mp3', 0.0, 0.9, None)]  # its thud lands at ~2.95 s, when the rocket drops
for cut in [4.1, 8.0, 11.2, 14.1, 24.7, 27.45, 30.15, 33.0, 35.92]:
    SFX.append(('sfx_whoosh.mp3', cut - 0.45, 0.7 if cut == 35.92 else 0.35, None))
for drop in [14.5, 16.3, 18.3, 20.4, 22.9]:  # fuel drops reach the HUD
    SFX.append(('sfx_glug.mp3', drop, 0.55, None))
for beep in [33.1, 34.18, 35.1]:  # "Uch... ikki... bir..."
    SFX.append(('sfx_beep.mp3', beep, 0.45, None))
SFX.append(('sfx_sputter.mp3', 33.0, 0.45, (0.35, 2.9)))  # engine rumble under the countdown

inputs, fc = [], []


def add(name):
    inputs.extend(['-i', f'audio/{name}'])
    return len(inputs) // 2 - 1


labels = []
for name, t in VO:
    i = add(name)
    fc.append(f'[{i}:a]aresample=48000,aformat=channel_layouts=mono,adelay={int(t * 1000)}:all=1[v{i}]')
    labels.append(f'[v{i}]')
fc.append(''.join(labels) + f'amix=inputs={len(labels)}:normalize=0,asplit=2[vox][vsc]')

labels = []
for name, t, vol, trim in SFX:
    i = add(name)
    tr = ''
    if trim:
        a, b = trim
        tr = f'atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.3,afade=t=out:st={b - a - 0.8}:d=0.8,'
    fc.append(f'[{i}:a]aresample=48000,aformat=channel_layouts=stereo,{tr}volume={vol},adelay={int(t * 1000)}:all=1[s{i}]')
    labels.append(f'[s{i}]')
fc.append(''.join(labels) + f'amix=inputs={len(labels)}:normalize=0[sfx]')

m = add('music.mp3')
fc.append(f'[{m}:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.42,afade=t=out:st=31.8:d=1.0[mus]')
fc.append('[vsc]aformat=channel_layouts=stereo[vsc2]')
fc.append('[mus][vsc2]sidechaincompress=threshold=0.03:ratio=5:attack=20:release=300[musd]')
fc.append('[vox]aformat=channel_layouts=stereo[vox2]')
fc.append(f'[vox2][musd][sfx]amix=inputs=3:normalize=0,apad=whole_dur={DUR},atrim=0:{DUR},'
          'loudnorm=I=-14:TP=-1.5:LRA=11[out]')

subprocess.run(['ffmpeg', '-y', '-v', 'error', *inputs, '-filter_complex', ';'.join(fc),
                '-map', '[out]', '-ar', '48000', '-c:a', 'pcm_s16le', 'mix.wav'], check=True)
print('mix.wav written')
