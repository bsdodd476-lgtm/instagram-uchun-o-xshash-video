#!/usr/bin/env python3
"""Audio mix for «Raketa Oyga uchadimi? — 3-qism».

The names line (qism3/audio/<crew.json vo2.file>) is recorded on the day of
posting; everything after it moves by SH = max(0, its length - 6.53 s), the
same shift qism3/scene.html applies. -14 LUFS / -1.5 dBTP.
Run from the repository root:  python3 qism3/mix.py  ->  qism3/mix.wav
"""
import json
import subprocess

A, A1 = 'qism3/audio', 'audio'
crew = json.load(open('qism3/crew.json'))
SH = max(0.0, crew['vo2']['dur'] - 6.53)
S = lambda x: x + SH
DUR = S(30.8)
VO = [(f'{A}/vo1.mp3', 0.15), (f'{A}/{crew["vo2"]["file"]}', 3.5), (f'{A}/vo3.mp3', S(10.4)),
      (f'{A}/vo4.mp3', S(14.7)), (f'{A}/vo5.mp3', S(18.6)), (f'{A}/vo6.mp3', S(22.4)), (f'{A}/vo7.mp3', S(26.2))]
T_START = S(13.45)
# (path, start, volume, trim or None, fade-out s)
SFX = [
    (f'{A}/sfx_launch.mp3', T_START - 0.1, 1.3, (0.0, 6.0), 1.5),
    (f'{A}/sfx_clouds.mp3', S(17.6), 0.9, None, 0),
    (f'{A}/sfx_beacon.mp3', S(23.5), 0.9, None, 0),
    (f'{A1}/sfx_whoosh.mp3', 3.4 - 0.45, 0.4, None, 0),
    (f'{A1}/sfx_whoosh.mp3', S(10.2) - 0.45, 0.4, None, 0),
    (f'{A1}/sfx_whoosh.mp3', S(26.0) - 0.45, 0.7, None, 0),
]
for t in [S(10.4), S(11.44), S(12.4)]:                     # countdown beeps
    SFX.append((f'{A1}/sfx_beep.mp3', t, 0.55, None, 0))
for w in crew['vo2']['words'][:5]:                          # a pop for each name
    SFX.append((f'{A1}/sfx_beep.mp3', 3.5 + w[1], 0.25, None, 0))

inputs, fc = [], []


def add(path):
    inputs.extend(['-i', path])
    return len(inputs) // 2 - 1


labels = []
for path, t in VO:
    i = add(path)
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
# music: the 28 s track, stretched by the shift with a pause before the countdown section
m = add(f'{A}/music.mp3')
if SH > 0.05:
    fc.append(f'[{m}:a]aresample=48000,aformat=channel_layouts=stereo,asplit=2[m1][m2]')
    fc.append(f'[m1]atrim=0:10.2,afade=t=out:st=9.4:d=0.8[ma]')
    fc.append(f'[m2]atrim=10.2:28,asetpts=PTS-STARTPTS,afade=t=in:d=0.4,adelay={int(S(10.2) * 1000)}:all=1[mb]')
    fc.append('[ma][mb]amix=inputs=2:normalize=0[mraw]')
else:
    fc.append(f'[{m}:a]aresample=48000,aformat=channel_layouts=stereo[mraw]')
fc.append(f'[mraw]volume=0.42,apad,atrim=0:{DUR:.3f},afade=t=out:st={DUR - 1.4:.2f}:d=1.4[mus]')
fc.append('[vsc]aformat=channel_layouts=stereo[vsc2]')
fc.append('[mus][vsc2]sidechaincompress=threshold=0.03:ratio=5:attack=20:release=300[musd]')
fc.append('[vox]aformat=channel_layouts=stereo[vox2]')
fc.append(f'[vox2][musd][sfx]amix=inputs=3:normalize=0,apad=whole_dur={DUR:.3f},atrim=0:{DUR:.3f},'
          'loudnorm=I=-14:TP=-1.5:LRA=11[out]')
subprocess.run(['ffmpeg', '-y', '-v', 'error', *inputs, '-filter_complex', ';'.join(fc),
                '-map', '[out]', '-ar', '48000', '-c:a', 'pcm_s16le', 'qism3/mix.wav'], check=True)
print(f'qism3/mix.wav written ({DUR:.2f} s, shift {SH:.2f} s)')
