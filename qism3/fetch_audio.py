#!/usr/bin/env python3
"""Download ElevenLabs generations listed in a creative_get_flow_run_status result.

Usage: python3 qism3/fetch_audio.py STATUS.json OUTDIR GEN_ID=name [GEN_ID=name ...]
Saves OUTDIR/name.mp3 (signed fallback URL; unsigned links answer 403) and merges
speech word timings into OUTDIR/words.json: {name: [[word, start, end], ...]}.
"""
import json
import os
import subprocess
import sys

status = json.load(open(sys.argv[1]))
outdir = sys.argv[2]
names = dict(a.split('=', 1) for a in sys.argv[3:])
print('completed:', status.get('all_completed'), status.get('status_counts'))
for link in status['generation_links']:
    n = names.get(link['generation_id'])
    if not n:
        continue
    r = subprocess.run(['curl', '-sS', '-f', '-o', os.path.join(outdir, n + '.mp3'), link['fallback_download_url']])
    print(n, 'ok' if r.returncode == 0 else 'FAILED')
wpath = os.path.join(outdir, 'words.json')
words = json.load(open(wpath)) if os.path.exists(wpath) else {}
for m in status.get('media', []):
    n = names.get(m['generation_id'])
    if n and m.get('words'):
        words[n] = [[w['text'], round(w['start'], 2), round(w['end'], 2)] for w in m['words']
                    if w.get('type') == 'word' and not w['text'].startswith('[')]
json.dump(words, open(wpath, 'w'), ensure_ascii=False, indent=0)
for k in sorted(words):
    if k in names.values():
        print(k, ' '.join(f'{t}@{s:.2f}-{e:.2f}' for t, s, e in words[k]))
