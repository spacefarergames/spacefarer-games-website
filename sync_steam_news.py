"""Refresh official Steam announcements without fetching media or game files."""
import concurrent.futures, json, re, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parent
target=ROOT/'public/steam-news.json'
previous=json.loads(target.read_text(encoding='utf-8')) if target.exists() else {'games':{}}
games=re.findall(r"\{title:'([^']+)',path:'([^']+)',id:(\d+)",(ROOT/'public/app.js').read_text(encoding='utf-8'))
def read(game):
    title,path,appid=game
    url=f'https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid={appid}&count=12&maxlength=1200&feeds=steam_community_announcements,steam_community_events&format=json'
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'SpacefarerGames-OfficialWebsite/1.0'})
        with urllib.request.urlopen(req,timeout=30) as r:data=json.load(r)['appnews']
        items=[{k:n.get(k) for k in ['gid','title','url','contents','date','tags','feedlabel']} for n in data.get('newsitems',[])]
        return appid,{'title':title,'path':path,'checked_at':datetime.now(timezone.utc).isoformat(),'items':items}
    except Exception as e:
        print('Retaining saved Steam news for',appid,type(e).__name__)
        return appid,previous['games'].get(appid,{'title':title,'path':path,'checked_at':None,'items':[]})
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:rows=dict(pool.map(read,games))
if not any(x.get('checked_at') for x in rows.values()):raise SystemExit('Steam news unavailable; retained previous snapshot.')
target.write_text(json.dumps({'fetched_at':datetime.now(timezone.utc).isoformat(),'games':rows},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Saved official Steam news for',len(rows),'games;',sum(len(x['items']) for x in rows.values()),'announcements')
