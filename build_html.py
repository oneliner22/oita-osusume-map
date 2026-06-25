# -*- coding: utf-8 -*-
import json, io

spots = json.load(io.open('oita-spots/data/spots.json', encoding='utf-8'))
replies = json.load(io.open('oita-spots/data/replies_merged.json', encoding='utf-8'))

# only keep replies referenced by spots (slim payload)
used = set()
for s in spots['spots']:
    for t in s['tweets']:
        used.add(t)
slim = {k: {'handle': replies[k].get('handle', ''), 'text': replies[k].get('text', '')}
        for k in used if k in replies}

payload = {
    'areas': spots['areas'],
    'spots': spots['spots'],
    'replies': slim,
    'source_tweet': spots['source_tweet'],
    'source_user': spots['source_user'],
}
js = 'window.__OITA__ = ' + json.dumps(payload, ensure_ascii=False) + ';'

tpl = io.open('oita-spots/template.html', encoding='utf-8').read()
out = tpl.replace('/*__DATA__*/', js)
io.open('oita-spots/index.html', 'w', encoding='utf-8').write(out)
print('wrote oita-spots/index.html  (', len(out), 'bytes )  replies embedded:', len(slim))
