import json,sys,urllib.request,hashlib,datetime,xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
D=json.load(open('data/content.json',encoding='utf-8'));seen={p['id'] for p in D['posts']};ok=0
for f in D['config']['feeds']:
    try:
        raw=urllib.request.urlopen(urllib.request.Request(f['url'],headers={'User-Agent':'Mozilla/5.0 (EH360 feed reader)'}),timeout=30).read().strip()
        items=list(ET.fromstring(raw).iter('item'))[:25]
        if not items: raise ValueError('no items')
        for i in items:
            t=(i.findtext('title') or '').strip();l=(i.findtext('link') or '').strip().replace('http://','https://')
            n='n-'+hashlib.sha1(l.encode()).hexdigest()[:10]
            if not t or not l.startswith('https://') or n in seen: continue
            try: day=parsedate_to_datetime(i.findtext('pubDate')).date()
            except Exception: day=datetime.date.today()
            seen.add(n);D['posts'].append(dict(id=n,cat=f['cat'],title=t,body='',link=l,source=f['source'],date=str(day),status='published' if f.get('auto') else 'draft'))
        ok+=1;print('OK',f['source'])
    except Exception as ex: print('FAILED',f['source'],ex)
# keep the data file small enough for the admin panel: newest 1000 fetched items
auto=sorted([p for p in D['posts'] if p['id'].startswith('n-')],key=lambda p:p['date'],reverse=True)[:1000]
D['posts']=[p for p in D['posts'] if not p['id'].startswith('n-')]+auto[::-1]
json.dump(D,open('data/content.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
if not ok: sys.exit('All feeds failed')
