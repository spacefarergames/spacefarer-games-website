"""Download only box artwork/hero images referenced by public SteamDB metadata."""
from pathlib import Path
import json, concurrent.futures, urllib.request
from datetime import datetime, timezone
OUT=Path(__file__).parent/'public'
sources=json.loads((OUT/'steamdb-sources.json').read_text(encoding='utf-8'))
def download(item):
    appid,row=item; result={'source':row['source'],'checked_at':datetime.now(timezone.utc).isoformat()}
    for kind in ['capsule','hero']:
        if not row.get(kind):continue
        source=row[kind]
        roots=['https://shared.fastly.steamstatic.com/store_item_assets/steam/apps/','https://cdn.akamai.steamstatic.com/steam/apps/']
        variants=[source,source.replace('_2x','')]
        for path in variants:
            for root in roots:
                url=root+appid+'/'+path
                try:
                    raw=urllib.request.urlopen(url,timeout=12).read()
                    if raw[:2]!=b'\xff\xd8' and raw[:4]!=b'\x89PNG':continue
                    local=f'assets/steamdb-{appid}-{kind}.jpg';(OUT/local).write_bytes(raw)
                    result[kind]={'local':local,'url':url};break
                except Exception:pass
            if kind in result:break
    print('STEAMDB ART',appid,[k for k in ['capsule','hero'] if k in result],flush=True)
    return appid,result
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:results=dict(ex.map(download,sources.items()))
(OUT/'steamdb-art.json').write_text(json.dumps(results,ensure_ascii=False),encoding='utf-8')
