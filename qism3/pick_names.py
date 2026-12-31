#!/usr/bin/env python3
"""Pick the 5 crew names for «Raketa — 3-qism» from the comments on 2-qism.

Part 2 promised: "the five names with the most likes go on the rocket".
Input: a JSON file with Windsor.ai get_data rows for media 17965207731278360
(fields comment_text, comment_like_count, comment_timestamp, comment_username),
either the raw tool result ({"data": [...]}) or a plain list of rows.

Rules
- one entry per Instagram user: the user's best-liked comment counts
  (repeating a name does not add likes);
- the account's own comments are skipped;
- the name is the first word that reads as a first name: emoji, punctuation,
  e-mail addresses and "iltimos/layk/men..." filler are removed; Cyrillic is
  transliterated to Uzbek Latin; other scripts, digits, single letters and
  joke/celebrity names are skipped;
- ties: more likes first, then the earlier comment;
- the same first name is used only once.

Usage: python3 qism3/pick_names.py comments.json [qism3/crew.json]
Keeps the other keys of crew.json (vo2); usernames go to crew_detail.json, which is not committed.
"""
import json
import re
import sys
import unicodedata

OWN = {'ai.vi.1'}
SKIP_WORDS = {
    'men', 'man', 'iltimos', 'layk', 'like', 'bos', 'bosin', 'bosing', 'bosila', 'bosib', 'turilaa',
    'hahaha', 'haha', 'kut', 'va', 'ham', 'yn', 'ga', 'siz', 'lar', 'daxuya', 'odam', 'sigmaydiyu',
    'messi', 'ronaldo', 'neymar', 'mbappe', 'pubg', 'free', 'fire',
}
CYR = dict(zip('абвгдеёжзийклмнопрстуфхцчшщъыьэюяўқғҳ',
               ['a', 'b', 'v', 'g', 'd', 'e', 'yo', 'j', 'z', 'i', 'y', 'k', 'l', 'm', 'n', 'o', 'p', 'r', 's', 't',
                'u', 'f', 'x', 's', 'ch', 'sh', 'sh', '', 'i', '', 'e', 'yu', 'ya', 'o‘', 'q', 'g‘', 'h']))
MAX_LEN = 12


def translit(word):
    out = []
    for ch in word:
        lo = ch.lower()
        if lo in CYR:
            out.append(CYR[lo])
        else:
            out.append(lo)
    return ''.join(out)


def clean_word(w):
    w = w.replace('ʻ', '‘').replace('ʼ', '‘').replace("'", '‘').replace('`', '‘').replace('’', '‘')
    w = w.replace('ğ', 'g‘').replace('Ğ', 'G‘')
    w = translit(w)
    w = unicodedata.normalize('NFKD', w)
    w = ''.join(c for c in w if not unicodedata.combining(c))
    w = re.sub(r"[^a-z‘]", '', w.lower())
    w = w.strip('‘')
    return w


def name_of(text):
    if not text:
        return None
    text = re.sub(r'\S+@\S+', ' ', text)          # e-mail addresses
    text = re.sub(r'@\w[\w.]*', ' ', text)         # mentions
    for raw in re.split(r'[\s,.;:!?()\-–—>]+', text):
        if not raw:
            continue
        if re.search(r'[\u0600-\u06FF]', raw):    # Arabic script: cannot be shown with the font
            continue
        w = clean_word(raw)
        if len(w) < 3 or w in SKIP_WORDS or any(c.isdigit() for c in raw):
            continue
        if len(w) > MAX_LEN:
            continue
        if not re.search(r'[aeiou]', w):
            continue
        return w[0].upper() + w[1:]
    return None


def main():
    src = json.load(open(sys.argv[1]))
    rows = src.get('data', src) if isinstance(src, dict) else src
    out_path = sys.argv[2] if len(sys.argv) > 2 else 'qism3/crew.json'
    best = {}
    for r in rows:
        user = (r.get('comment_username') or '').strip()
        if not user or user in OWN:
            continue
        name = name_of(r.get('comment_text'))
        if not name:
            continue
        cand = (int(r.get('comment_like_count') or 0), r.get('comment_timestamp') or '', name, user)
        cur = best.get(user)
        if cur is None or cand[0] > cur[0] or (cand[0] == cur[0] and cand[1] < cur[1]):
            best[user] = cand
    ranked = sorted(best.values(), key=lambda c: (-c[0], c[1]))
    picked, seen = [], set()
    for likes, ts, name, user in ranked:
        if name.lower() in seen:
            continue
        seen.add(name.lower())
        picked.append({'name': name, 'likes': likes, 'user': user, 'time': ts})
        if len(picked) == 5:
            break
    try:
        crew = json.load(open(out_path))
    except (OSError, ValueError):
        crew = {}
    crew['names'] = [p['name'] for p in picked]
    crew['comments_read'] = len(rows)
    crew.pop('note', None)
    json.dump(crew, open(out_path, 'w'), ensure_ascii=False, indent=1)
    # usernames and like counts stay out of the public repository (git-ignored)
    json.dump(picked, open(out_path.replace('.json', '_detail.json'), 'w'), ensure_ascii=False, indent=1)
    for i, p in enumerate(picked, 2):
        print(f"{i}. {p['name']:<13} {p['likes']:>3} layk  @{p['user']}  {p['time']}")
    print('->', out_path)


if __name__ == '__main__':
    main()
