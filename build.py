import json,html,os,re,shutil
D=json.load(open('data/content.json',encoding='utf-8'));C=D['config'];e=lambda s:html.escape(str(s or ''))
# Internship records are maintained independently of the RSS news feed.
if os.path.exists('data/internships.json'):
    from datetime import datetime, timezone, timedelta
    now=datetime.now(timezone(timedelta(hours=5,minutes=30)))
    listing=json.load(open('data/internships.json',encoding='utf-8'))
    if isinstance(listing,list):
        posts={p['id']:p for p in D['posts'] if not (p.get('cat')=='intern' and p.get('demo'))}
        for raw in listing:
            if not isinstance(raw,dict) or raw.get('cat')!='intern' or not re.fullmatch(r'intern-[a-z0-9-]+',str(raw.get('id',''))):
                continue
            p=dict(raw)
            deadline=p.get('deadline')
            flag='DEADLINE NOT ANNOUNCED'
            closed=p.get('application_status')=='closed'
            if deadline and re.fullmatch(r'\d{4}-\d{2}-\d{2}',str(deadline)):
                try:
                    days=(datetime.strptime(deadline,'%Y-%m-%d').date()-now.date()).days
                    closed=closed or days<0
                    if p.get('deadline_at'):
                        try:
                            instant=datetime.fromisoformat(p['deadline_at'])
                            if instant.tzinfo is not None: closed=closed or now>instant
                        except (ValueError,TypeError): pass
                    flag='CLOSING TODAY' if days==0 else ('CLOSING SOON' if 0<days<=3 else 'OPEN')
                except ValueError: pass
            elif p.get('application_status')=='rolling':
                flag='ROLLING / CHECK AVAILABILITY'
            if closed: flag='CLOSED'
            p['title']='['+flag+'] '+str(p.get('title','Internship'))
            verified=p.get('verified_on') or 'Not stated'
            fields=[('Organisation','source'),('Eligibility','eligibility'),('Location / mode','location'),('Duration','duration'),('Stipend','stipend'),('Application deadline','deadline_label')]
            p['body']=' '.join([str(p.get('body',''))]+[label+': '+str(p.get(key) or 'Not specified')+'.' for label,key in fields]+['Last verified: '+verified+'.','Check the official notice before applying.'])
            p['link']=p.get('link') if closed else (p.get('application_url') or p.get('link'))
            posts[p['id']]=p
        D['posts']=list(posts.values())
# Supreme Court judgments use an independent, source-verified editorial feed.
if os.path.exists('data/supreme-court.json'):
    from urllib.parse import urlparse
    sc_records=json.load(open('data/supreme-court.json',encoding='utf-8'))
    if isinstance(sc_records,list):
        known={p['id']:p for p in D['posts']}
        for record in sc_records:
            if not isinstance(record,dict) or record.get('cat')!='sc' or not re.fullmatch(r'sc-[a-z0-9-]+',str(record.get('id',''))):
                continue
            link=urlparse(str(record.get('link','')))
            if link.scheme!='https' or link.hostname not in ('www.sci.gov.in','sci.gov.in','api.sci.gov.in','scr.sci.gov.in'):
                continue
            if not all(isinstance(record.get(k),str) and record[k] for k in ('title','date','body')):
                continue
            known[record['id']]=record
        D['posts']=list(known.values())
CATS={'current':'Current affairs','legal':'Legal updates','mcq':'MCQs','intern':'Internships','notes':'Study notes','sc':'SC Judgments'}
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
    nav=''.join(f'<a href="/{k}.html">{v}</a>' for k,v in CATS.items())+'<a href="/bare-acts.html">Bare Acts</a><a href="https://www.sci.gov.in/live-streaming/" target="_blank" rel="noopener noreferrer">Court Live (Official)</a>'
    open('site/'+path,'w',encoding='utf-8').write(f'''<!doctype html><html lang="en-IN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{e(url)}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><link rel="alternate" type="application/rss+xml" href="/feed.xml">{ads}<style>{CSS}</style></head><body><header><a class="brand" href="/">Exam Headlines 360</a><nav>{nav}</nav></header><main>{body}{ad()}</main><footer><a href="/sources.html">Official sources</a> | <a href="/about.html">About, privacy and disclaimer</a><p style="text-align:center;">© 2026 Exam Headlines 360. All Rights Reserved. Founded by Ashutosh.</p></footer><script>{JS}</script></body></html>''')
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
sc_tools='<article><h2>Supreme Court official resources</h2><p><a href="https://www.sci.gov.in/live-streaming/" target="_blank" rel="noopener noreferrer">Watch available court hearings and previous sessions</a> | <a href="https://www.sci.gov.in/cause-list/" target="_blank" rel="noopener noreferrer">Cause list</a> | <a href="https://www.sci.gov.in/judgements-case-no/" target="_blank" rel="noopener noreferrer">Search judgments</a></p><p>Live streams are hosted by the Supreme Court; availability depends on the Court. This website does not record or rebroadcast hearings. Read full judgments before relying on any educational commentary.</p></article>'
for k,v in CATS.items(): page(k+'.html',v+' | Exam Headlines 360',v+' for Indian exam aspirants.',f'<h1>{v}</h1>'+ (sc_tools if k=='sc' else '')+search+''.join(card(p) for p in P if p['cat']==k))
for p in P: page(p['id']+'.html',p['title'],p.get('body','')[:155],card(p))
# Public legal texts are linked to official government PDF hosts.
from urllib.parse import urlparse
acts = json.load(open('data/bare-acts.json', encoding='utf-8'))
act_cards = []
for act in acts:
    u = urlparse(act['url'])
    if u.scheme != 'https' or u.hostname not in ('www.indiacode.nic.in','upload.indiacode.nic.in','www.legislative.gov.in'):
        continue
    act_cards.append(f'<article><h2>{e(act["title"])}</h2><small>{e(act["group"])}</small><p><a href="{e(act["url"])}" target="_blank" rel="noopener noreferrer">Open official PDF</a></p></article>')
page('bare-acts.html','Bare Acts PDF Library | Exam Headlines 360','Official Indian bare acts PDFs for law, judiciary and UPSC students.','<h1>Bare Acts Library</h1><p>Search by act name or subject. PDFs are hosted by official government sources; use India Code to check the latest amendments and commencement provisions. Legacy IPC, CrPC and Evidence Act entries are for historical and transitional study.</p><p><a href="https://www.indiacode.nic.in/" target="_blank" rel="noopener noreferrer">Browse all Central and State Acts on India Code</a></p>'+search+''.join(act_cards))
page('about.html', 'About, Privacy Policy and Terms | Exam Headlines 360', 'Privacy policy, terms of use, copyright and legal disclaimer.', f'''
<h1>About Exam Headlines 360</h1>
<p>Exam Headlines 360 is an independent educational platform founded by Ashutosh, dedicated to UPSC, Judiciary, law students and competitive examination aspirants.</p>

<h1>Privacy Policy</h1>

<h2>1. Information Collection</h2>
<p>Our website does not currently require visitors to create an account. Hosting providers may process IP addresses, browser information and technical logs for website operation and security.</p>

<h2>2. Cookies and Advertising</h2>
<p>If advertising is enabled, third-party vendors, including Google, may use cookies, web beacons, IP addresses and other identifiers to deliver and measure advertisements based on visits to this or other websites.</p>
<p>Users can manage personalised advertising through <a href="https://myadcenter.google.com/">Google My Ad Center</a>. Learn more about <a href="https://policies.google.com/technologies/partner-sites">how Google uses data</a>.</p>

<h2>3. External Links</h2>
<p>We provide links to government websites and other external resources. Their respective privacy policies govern their services.</p>

<h2>4. Data Protection</h2>
<p>We aim to take reasonable measures to protect personal information. Visitors may contact us regarding privacy concerns, corrections or applicable data protection rights.</p>

<h1>Terms and Conditions</h1>

<h2>1. Educational Purpose</h2>
<p>All materials are provided for educational and informational purposes only.</p>

<h2>2. Intellectual Property</h2>
<p>Original content owned by Exam Headlines 360 is protected under applicable copyright law. Unauthorised commercial reproduction or redistribution is prohibited, subject to applicable legal exceptions.</p>

<h2>3. Third-Party Content</h2>
<p>Government publications, judgments, external articles and third-party materials remain subject to their respective ownership and usage terms. Exam Headlines 360 does not claim ownership of such materials.</p>

<h2>4. Acceptable Use</h2>
<p>Users must not misuse the website, distribute malicious software, attempt unauthorised access or interfere with website operations.</p>

<h2>5. Accuracy of Information</h2>
<p>Although we aim to provide accurate information, users should independently verify examination notices, judgments, internship deadlines and legal developments from official sources.</p>

<h2>6. Limitation of Liability</h2>
<p>To the extent permitted by applicable law, Exam Headlines 360 is not responsible for losses arising from reliance on website information or third-party services.</p>

<h2>7. Amendments</h2>
<p>These policies may be updated to reflect changes in our services, advertising practices or applicable law.</p>

<h2>8. Governing Law</h2>
<p>These terms are governed by the applicable laws of India, subject to mandatory legal protections.</p>

<h1>Legal Disclaimer</h1>
<p>Exam Headlines 360 is not affiliated with UPSC, any court, government ministry or recruitment authority. Website content does not constitute professional legal advice or guarantee examination success or internship selection.</p>

<h2>Corrections and Copyright Complaints</h2>
<p>For corrections, privacy concerns or copyright-related complaints, please contact: {e(C["email"])}.</p>

<p>Last updated: 17 December 2026.</p>
<p>© 2026 Exam Headlines 360. All rights reserved in original content.</p>
''')
S=[('PIB','https://pib.gov.in'),('Supreme Court of India','https://www.sci.gov.in'),('e-Gazette','https://egazette.gov.in'),('India Code','https://www.indiacode.nic.in'),('PRS Legislative Research (independent, not government)','https://prsindia.org'),('RBI','https://www.rbi.org.in'),('SEBI','https://www.sebi.gov.in'),('Ministry of External Affairs','https://www.mea.gov.in'),('UPSC','https://upsc.gov.in')]
page('sources.html','Official sources | Exam Headlines 360','Primary sources for exam preparation.','<h1>Official sources</h1>'+''.join(f'<article><h2><a href="{u}">{n}</a></h2></article>' for n,u in S))
B=C['site_url'].rstrip('/')
open('site/sitemap.xml','w').write('<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{e(B)}/{p["id"]}.html</loc><lastmod>{p["date"]}</lastmod></url>' for p in P)+''.join(f'<url><loc>{e(B)}/{path}</loc></url>' for path in ['','bare-acts.html','about.html','sources.html']+[k+'.html' for k in CATS])+'</urlset>')
open('site/feed.xml','w',encoding='utf-8').write(f'<?xml version="1.0"?><rss version="2.0"><channel><title>Exam Headlines 360</title><link>{e(B)}</link><description>Updates</description>'+''.join(f'<item><title>{e(p["title"])}</title><link>{e(B)}/{p["id"]}.html</link></item>' for p in P[:20])+'</channel></rss>')
open('site/robots.txt','w').write(f'User-agent: *\nAllow: /\nSitemap: {B}/sitemap.xml\n')
if C.get('adsense_client'): open('site/ads.txt','w').write(f'google.com, {C["adsense_client"].replace("ca-","")}, DIRECT, f08c47fec0942fa0\n')
shutil.copy('admin.html','site/admin.html');print(len(P),'posts built')
