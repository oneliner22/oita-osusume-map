# -*- coding: utf-8 -*-
"""旧・単一HTML方式のデータ (data/spots_legacy.json + data/replies_merged.json) を
現行テンプレ方式の data/{config,spots,videos}.json に変換する。
リポ直下で: python tools/migrate_to_data.py
"""
import json, io, datetime

legacy = json.load(io.open('data/spots_legacy.json', encoding='utf-8'))
replies = json.load(io.open('data/replies_merged.json', encoding='utf-8'))

def tweet_date(tid):
    # Snowflake ID の上位ビットが投稿時刻 (ms, 2010-11-04 起点)
    ms = (int(tid) >> 22) + 1288834974657
    jst = datetime.timezone(datetime.timedelta(hours=9))
    return datetime.datetime.fromtimestamp(ms / 1000, jst).strftime('%Y-%m-%d')

areas = [{'id': a['id'], 'name': a['name'], 'color': a['color']} for a in legacy['areas']]
spots = []
for s in legacy['spots']:
    out = {k: s[k] for k in ('slug', 'name', 'area', 'cat', 'lat', 'lng', 'approx', 'desc')}
    srcs = []
    for tid in dict.fromkeys(s['tweets']):  # 順序を保って重複除去
        r = replies[tid]
        srcs.append({'type': 'x', 'url': f"https://x.com/{r['handle']}/status/{tid}",
                     'author': r['handle'], 'date': tweet_date(tid), 'quote': r.get('text', '')})
    if not srcs:
        # 会場など出典リプのないスポットは募集ポスト自体を出典にする
        tid, h = legacy['source_tweet'], legacy['source_user']
        srcs.append({'type': 'x', 'url': f'https://x.com/{h}/status/{tid}', 'author': h,
                     'date': tweet_date(tid), 'quote': replies.get(tid, {}).get('text', '')})
    out['sources'] = srcs
    spots.append(out)

src_url = f"https://x.com/{legacy['source_user']}/status/{legacy['source_tweet']}"
config = {
    'title': '大分おすすめスポットMAP｜ぽんぽこ回覧板 in 大分',
    'description': '甲賀流忍者ぽんぽこさんの「大分のおすすめ情報教えてほしーい！！」に集まったリプライから、大分県のおすすめスポットをエリア別に地図化。スポットをクリックすると元のリプライが見られます。',
    'favicon': '🍃',
    'h1': '🍃 大分おすすめスポット MAP',
    'lead': f'甲賀流忍者ぽんぽこさんの「<a href="{src_url}" target="_blank" rel="noopener">大分のおすすめ情報教えてほしーい！！</a>」に集まったリプライを、<b>エリア別の地図</b>と一覧にまとめました。スポット名を<b>クリック（タップ）</b>すると、元のリプライが表示されます。',
    'meta': f'出典: <a href="{src_url}" target="_blank" rel="noopener">@{legacy["source_user"]} のポスト</a> へのリプライ（非公式ファンメイド・有志まとめ）',
    'footer': '🍃 ぽんぽこ回覧板 in 大分 応援ファンメイド企画 / データ出典: X上のリプライ ・ 地図: © OpenStreetMap contributors / Leaflet<br>位置に「およその位置」と付いたものは番地未確定のため周辺に配置しています。',
    'map_center': [33.20, 131.45],
    'map_zoom': 9,
}

def dump(obj, path):
    json.dump(obj, io.open(path, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)

dump({'areas': areas, 'spots': spots}, 'data/spots.json')
dump({}, 'data/videos.json')
dump(config, 'data/config.json')
print('spots', len(spots), 'sources', sum(len(s['sources']) for s in spots))
