import json,html,os,re,shutil
D=json.load(open('data/content.json',encoding='utf-8'));C=D['config'];e=lambda s:html.escape(str(s or ''))
CATS={'current':'Current affairs','legal':'Legal updates','mcq':'MCQs','intern':'Internships','notes':'Study notes'}
CSS=""":root{--bg:#f5f6fa;--fg:#141b33;--card:#fff;--ink:#1f36a8;--mark:#ffcf33;--line:#dde1ee;color-scheme:light dark}
@media(prefers-color-scheme:dark){:root{--bg:#0e1326;--fg:#e9ecf8;--card:#171e37;--ink:#a9b9ff;--mark:#766000;--line:#2b355c}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.6 system-ui,sans-serif}a{color:var(--ink)}
header{position:sticky;top:0;background:var(--card);border-bottom:3px solid var(--ink);padding:10px max(16px,calc(50% - 480px))}
.brand{font:700 26px Georgia,serif;text-decoration:none;color:var(--fg);background:linear-gradient(transparent 62%,var(--mark) 62%)}
nav{display:flex;gap:18px;overflow-x:auto;white-space:nowrap;margin-top:6px}nav a{text-decoration:none;font-weight:600}
main,footer{max-width:992px;margin:auto;padding:16px}h1{font:700 30px/1.25 Georgia,serif}h2{font-size:18px;line-height:1.4;margin:4px 0}
article{background:var(--card);border:1px solid var(--line);border-radius:6px;padding:12px 16px;margin:10px 0}article h2 a{text-decoration:none;color:var(--fg)}
.demo{background:var(--mark);padding:0 6px;font-size:12px}.ad{border:1px dashed var(--line);text-align:center;padding:18px;font-size:13px}
input,button{font:inherit;color:inherit;background:var(--card);border:1px solid var(--line);border-radius:6px;padding:10px}input{width:100%}button{display:block;width:100%;text-align:left;margin:6px 0;cursor:pointer}"""
JS="""document.querySelectorAll('[data-a]').forEach(q=>q.querySelectorAll('button').forEach((b,i)=>b.onclick=()=>q.querySelector('output').textContent=i==q.dataset.a?'Correct. '+q.dataset.w:'Not correct. Try again.'));
const s=document.getElementById('s');if(s)s.oninput=()=>document.querySelectorAll('article').forEach(a=>a.hidden=!a.textContent.toLowerCase().includes(s.value.toLowerCase()))"""
def ad():
    if not C.get('adsense_client'): return '<div class="ad">Advertisement space</div>'
    return f'<ins class="adsbygoogle" style="display:block" data-ad-client="{e(C["adsense_client"])}" data-ad-slot="{e(C.get("adsense_slot"))}" data-ad-format="auto"></ins><script>(adsbygoogle=window.adsbygoogle||[]).push({{}})</script>'
def page(path,title,desc,body):
    url=C['site_url'].rstrip('/')+'/'+path.replace('index.html','')
    ads=f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={e(C["adsense_client"])}" crossorigin="anonymous"></script>' if C.get('adsense_client') else ''
    nav=''.join(f'<a href="/{k}.html">{v}</a>' for k,v in CATS.items())
    open('site/'+path,'w',encoding='utf-8').write(f'''<!doctype html><html lang="en-IN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{e(url)}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><link rel="alternate" type="application/rss+xml" href="/feed.xml">{ads}<style>{CSS}</style></head><body><header><a class="brand" href="/">Exam Headlines 360</a><nav>{nav}</nav></header><main>{body}{ad()}</main><footer><a href="/sources.html">Official sources</a> | <a href="/about.html">About, privacy and disclaimer</a></<p style="text-align:center;">© 2026 Exam Headlines 360. All Rights Reserved. Founded by Ashutosh.</p></footer>><script>{JS}</script></body></html>''')
def card(p):
    h=f'<article><h2><a href="/{p["id"]}.html">{e(p["title"])}</a></h2><small>{e(p["date"])}, {CATS[p["cat"]]}{", "+e(p["source"]) if p.get("source") else ""}</small> '+('<span class="demo">Demo content</span>' if p.get('demo') else '')
    h+=f'<p>{e(p.get("body"))}</p>'
    if p.get('options'):
        h+=f'<div data-a="{int(p["answer"])}" data-w="{e(p.get("why"))}">'+''.join(f'<button>{e(o)}</button>' for o in p['options'])+'<output aria-live="polite"></output></div>'
    if str(p.get('link','')).startswith('https://'): h+=f'<p><a href="{e(p["link"])}" rel="noopener">Read the official source</a></p>'
    return h+'</article>'
shutil.rmtree('site',True);os.mkdir('site')
P=sorted([p for p in D['posts'] if p.get('status')=='published' and re.fullmatch(r'[a-z0-9-]+',p['id'])],key=lambda p:p['date'],reverse=True)
search='<input id="s" placeholder="Search this page" aria-label="Search this page">'
page('index.html','Exam Headlines 360: UPSC, Judiciary and Law','Current affairs, legal updates, MCQs, notes and internships.','<h1>Today’s reading for UPSC, Judiciary and law exams</h1>'+search+''.join(map(card,P[:60])))
for k,v in CATS.items(): page(k+'.html',v+' | Exam Headlines 360',v+' for Indian exam aspirants.',f'<h1>{v}</h1>'+search+''.join(card(p) for p in P if p['cat']==k))
for p in P: page(p['id']+'.html',p['title'],p.get('body','')[:155],card(p))
page('about.html','About and privacy','Privacy and disclaimer.',f'<h1>About</h1><p>Educational information only, not legal advice. Verify with official sources. Items marked demo are examples. If ads are enabled, Google and its partners may use cookies. Contact: {e(C["email"])}</p>')
S=[('PIB','https://pib.gov.in'),('Supreme Court of India','https://www.sci.gov.in'),('e-Gazette','https://egazette.gov.in'),('India Code','https://www.indiacode.nic.in'),('PRS Legislative Research (independent, not government)','https://prsindia.org'),('RBI','https://www.rbi.org.in'),('SEBI','https://www.sebi.gov.in'),('Ministry of External Affairs','https://www.mea.gov.in'),('UPSC','https://upsc.gov.in')]
page('sources.html','Official sources | Exam Headlines 360','Primary sources for exam preparation.','<h1>Official sources</h1>'+''.join(f'<article><h2><a href="{u}">{n}</a></h2></article>' for n,u in S))
B=C['site_url'].rstrip('/')
open('site/sitemap.xml','w').write('<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{e(B)}/{p["id"]}.html</loc><lastmod>{p["date"]}</lastmod></url>' for p in P)+'</urlset>')
open('site/feed.xml','w',encoding='utf-8').write(f'<?xml version="1.0"?><rss version="2.0"><channel><title>Exam Headlines 360</title><link>{e(B)}</link><description>Updates</description>'+''.join(f'<item><title>{e(p["title"])}</title><link>{e(B)}/{p["id"]}.html</link></item>' for p in P[:20])+'</channel></rss>')
open('site/robots.txt','w').write(f'User-agent: *\nAllow: /\nSitemap: {B}/sitemap.xml\n')
if C.get('adsense_client'): open('site/ads.txt','w').write(f'google.com, {C["adsense_client"].replace("ca-","")}, DIRECT, f08c47fec0942fa0\n')
shutil.copy('admin.html','site/admin.html');print(len(P),'posts built')
