import json,html,os,re,shutil
import student_features as sf
import act_reader as ar
import study_tools as st
import learning_hub as lh
import career_tracker as ct
import bilingual_ui as bi
D=json.load(open('data/content.json',encoding='utf-8'));C=D['config'];e=lambda s:html.escape(str(s or ''))
D['posts']=[p for p in D['posts'] if not p.get('demo') and not str(p.get('id','')).startswith('demo-')]
# Editorial data is independent of the periodically updated RSS database.
if os.path.exists('data/editorial.json'):
    from urllib.parse import urlparse
    known={p['id']:p for p in D['posts']}
    for p in json.load(open('data/editorial.json',encoding='utf-8')):
        if not isinstance(p,dict) or p.get('demo') or not re.fullmatch(r'ed-[a-z0-9-]+',str(p.get('id',''))): continue
        if p.get('cat') not in ('current','legal','mcq','notes') or p.get('status')!='published' or not p.get('body') or not p.get('title') or not p.get('date') or urlparse(str(p.get('link',''))).scheme!='https': continue
        if p['cat']=='mcq' and not (isinstance(p.get('options'),list) and len(p['options'])==4 and type(p.get('answer')) is int and 0<=p['answer']<4 and p.get('why')): continue
        known[p['id']]=p
    D['posts']=list(known.values())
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
            if p.get('demo') or p.get('status')!='published' or p.get('application_status') not in ('open','rolling','closed'): continue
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
            if closed: p.pop('application_url',None)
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
CSS=""":root{color-scheme:light;--bg:#f3f5f9;--surface:#fff;--surface2:#eaf0fa;--text:#152440;--muted:#596982;--blue:#2355c1;--blue2:#16449e;--line:#dce4ef;--shadow:0 12px 28px #142d5e0a;--accent:#f0bd51;--good:#147a47;--bad:#b62c39}
html[data-theme=dark]{color-scheme:dark;--bg:#0c1424;--surface:#152139;--surface2:#1b2d4a;--text:#eaf0fa;--muted:#b0bed5;--blue:#a8c8ff;--blue2:#b5d2ff;--line:#314360;--shadow:0 12px 28px #0004;--good:#7be4b0;--bad:#ff9da5}
@media(prefers-color-scheme:dark){html:not([data-theme]){color-scheme:dark;--bg:#0c1424;--surface:#152139;--surface2:#1b2d4a;--text:#eaf0fa;--muted:#b0bed5;--blue:#a8c8ff;--blue2:#b5d2ff;--line:#314360;--shadow:0 12px 28px #0004;--good:#7be4b0;--bad:#ff9da5}}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:125px}body{margin:0;background:var(--bg);color:var(--text);font:16px/1.6 system-ui,-apple-system,sans-serif}a{color:var(--blue);text-underline-offset:3px}a:focus-visible,button:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid #e8ad35;outline-offset:3px}button,input,select{font:inherit;color:inherit}button,a,input,select{touch-action:manipulation}button{cursor:pointer}button[disabled]{cursor:default}button,.pill-link{transition:background .18s,color .18s,transform .18s,border-color .18s}button:active,.pill-link:active{transform:scale(.97)}[hidden]{display:none!important}
#read-progress{position:fixed;top:0;left:0;height:3px;width:0;background:#e9b749;z-index:100;transition:width .12s linear}
header{position:sticky;top:0;z-index:10;background:var(--surface);border-bottom:1px solid var(--line);box-shadow:0 5px 24px #142d5e08}.header-inner{max-width:1180px;margin:auto;padding:14px 24px 0}.brand-row{display:flex;justify-content:space-between;align-items:center;gap:16px}.brand{display:flex;align-items:center;gap:10px;font:700 24px/1.2 Georgia,serif;text-decoration:none;color:var(--text)}.brand-mark{display:grid;place-items:center;width:42px;height:42px;border-radius:12px;background:#183c78;color:#fff;font:bold 15px/1 system-ui;box-shadow:inset 0 -3px 0 #eabd58}.brand span:last-child{letter-spacing:-.6px}.theme-btn{border:1px solid var(--line);border-radius:10px;background:var(--surface2);padding:8px 12px;font-size:13px;font-weight:650;white-space:nowrap}
nav{display:flex;gap:7px;overflow-x:auto;white-space:nowrap;padding:12px 0;scrollbar-width:thin}nav a{padding:7px 12px;text-decoration:none;font-size:14px;font-weight:650;color:var(--muted);border-radius:7px;transition:background .2s,color .2s}nav a:hover,nav a[aria-current=page]{color:var(--blue);background:var(--surface2)}nav a:last-child{color:var(--blue);border:1px solid var(--line)}
main,footer{max-width:1180px;margin:auto;padding:28px 24px}h1{font:700 clamp(30px,4vw,45px)/1.13 Georgia,serif;letter-spacing:-1px;margin:0 0 20px}h2{font-size:19px;line-height:1.4;margin:0 0 10px;overflow-wrap:anywhere}main>p{max-width:840px}p{overflow-wrap:anywhere}p:empty{display:none}
.hero{position:relative;isolation:isolate;overflow:hidden;display:grid;grid-template-columns:minmax(0,1fr) minmax(180px,260px);gap:30px;align-items:end;padding:42px 40px;border-radius:20px;background:linear-gradient(118deg,#101e40 5%,#173c78 65%,#1f599b);color:white;box-shadow:0 20px 44px #0f306226;margin-bottom:25px}.hero:before,.hero:after{content:"";position:absolute;z-index:-1;border:1px solid #ffffff20;border-radius:50%;pointer-events:none}.hero:before{width:400px;height:400px;right:-90px;top:-170px;box-shadow:0 0 0 38px #ffffff08,0 0 0 85px #ffffff05;animation:drift 9s ease-in-out infinite alternate}.hero:after{width:260px;height:260px;bottom:-160px;right:160px;background:#ffffff08}.hero h1{font-size:clamp(36px,5vw,58px);max-width:700px;color:#fff;line-height:1.06;margin:13px 0 16px}.hero p{color:#d1def2;max-width:610px;margin:0 0 22px}.eyebrow{color:#f6cc76;font-size:12px;font-weight:750;letter-spacing:1.4px;text-transform:uppercase}.hero-actions{display:flex;flex-wrap:wrap;gap:10px}.pill-link{display:inline-flex;align-items:center;padding:10px 15px;border-radius:8px;text-decoration:none;font-weight:700;background:#f3c661;color:#162849}.pill-link:hover{background:#ffda8c}.pill-link.secondary{color:white;background:#ffffff17;border:1px solid #ffffff48}.pill-link.secondary:hover{background:#ffffff30}.hero-side{border-left:1px solid #ffffff30;padding-left:24px;align-self:center}.hero-side a{display:block;color:#fff;text-decoration:none;padding:10px 0;border-bottom:1px solid #ffffff25;font-weight:650}.hero-side a:last-child{border:0}.hero-side a:hover{color:#f3c661}.hero-side small{color:#c8d8ee}
.tools{display:flex;flex-wrap:wrap;align-items:center;gap:10px;background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:12px;position:relative;margin:20px 0 12px;box-shadow:var(--shadow)}.search-wrap{display:flex;align-items:center;gap:8px;flex:1;min-width:200px;background:var(--bg);border:1px solid var(--line);border-radius:9px;padding:0 12px}.search-icon{font-size:21px;color:var(--muted)}#s{width:100%;min-width:0;border:0;outline:none;background:transparent;padding:12px 0}#s:focus-visible{outline:none}.search-wrap:focus-within{outline:2px solid var(--blue);outline-offset:1px}.tools select,.tools button,.save-btn{background:var(--surface);border:1px solid var(--line);padding:10px 12px;border-radius:9px;font-size:14px;font-weight:650;white-space:nowrap}.tools button[aria-pressed=true],.save-btn[aria-pressed=true]{background:var(--surface2);color:var(--blue);border-color:var(--blue)}.tools button:hover,.save-btn:hover{background:var(--surface2)}#results{display:block;font-size:13px;color:var(--muted);margin:6px 0 14px}.empty{padding:26px;border:1px dashed var(--line);border-radius:12px;text-align:center;color:var(--muted)}
.cards{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;align-items:stretch}article{position:relative;background:var(--surface);border:1px solid var(--line);border-radius:15px;padding:21px;box-shadow:var(--shadow);margin:16px 0;transition:transform .22s,box-shadow .22s,border-color .22s;overflow-wrap:anywhere}.cards article{margin:0;display:flex;flex-direction:column;min-width:0}.cards article h2{padding-right:3px}.cards article:hover{transform:translateY(-3px);border-color:var(--blue);box-shadow:0 15px 28px #173c7814}.card-top{display:flex;align-items:flex-start;justify-content:space-between;gap:10px;margin-bottom:12px}.category{display:inline-flex;align-items:center;min-height:25px;border-radius:6px;padding:3px 9px;background:var(--surface2);color:var(--blue);font-size:12px;font-weight:750}.save-btn{padding:5px 9px;font-size:12px}.card-date,small{color:var(--muted);font-size:13px}.cards article p{margin:12px 0}.cards article>p:last-child{margin-top:auto;padding-top:10px}.source-link{font-weight:650;text-decoration:none;display:inline-flex;align-items:center;gap:5px}.source-link:hover{text-decoration:underline}.source-link:after{content:"↗";font-size:13px}.demo{display:inline-block;background:#f6e4ac;color:#5a420d;border-radius:4px;padding:1px 6px;font-size:11px;font-weight:650}
[data-a] button{display:block;width:100%;text-align:left;padding:9px 12px;margin:6px 0;background:var(--bg);border:1px solid var(--line);border-radius:8px;font-size:14px}.choice-correct{border-color:var(--good)!important;color:var(--good);font-weight:700}.choice-wrong{border-color:var(--bad)!important;color:var(--bad)}[data-a] output{display:block;font-size:14px;font-weight:650;margin-top:8px;color:var(--muted)}[data-a] output:empty{display:none}[data-a] output.correct{color:var(--good)}[data-a] output.wrong{color:var(--bad)}
.ad{border:1px dashed var(--line);text-align:center;padding:18px;font-size:13px;color:var(--muted);border-radius:10px;margin-top:28px}footer{font-size:14px;color:var(--muted);border-top:1px solid var(--line);padding-bottom:44px}#to-top{position:fixed;right:22px;bottom:22px;border-radius:50%;height:46px;width:46px;background:#1b478b;color:#fff;border:0;font-size:23px;box-shadow:0 8px 24px #16294e45;z-index:20}
@keyframes drift{to{transform:translate(-24px,20px) scale(1.08)}}@keyframes enter{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:translateY(0)}}.hero,.tools{animation:enter .45s ease-out}.cards article{animation:enter .35s ease-out backwards}.cards article:nth-child(2){animation-delay:.04s}.cards article:nth-child(3){animation-delay:.08s}.cards article:nth-child(4){animation-delay:.12s}
@media(max-width:720px){.header-inner{padding:10px 14px 0}.brand{font-size:20px}.brand-mark{width:34px;height:34px;font-size:13px}.theme-btn{padding:7px 9px}main,footer{padding:22px 14px}.hero{grid-template-columns:1fr;padding:27px 22px;gap:14px;border-radius:15px}.hero-side{border-left:0;padding-left:0;display:flex;flex-wrap:wrap;gap:12px}.hero-side small{width:100%}.hero-side a{border:0;padding:0;font-size:14px}.cards{grid-template-columns:1fr}.tools{padding:10px;gap:7px}.search-wrap{flex-basis:100%}.tools select{flex:1;min-width:0}article{padding:17px}nav a{padding:6px 9px}#to-top{right:14px;bottom:14px}}
@media(prefers-reduced-motion:reduce){*,*:before,*:after{animation:none!important;scroll-behavior:auto!important;transition:none!important}}
"""
JS="""(()=>{const $=(s)=>document.querySelector(s), $$=(s)=>Array.from(document.querySelectorAll(s));let saved=new Set();try{saved=new Set(JSON.parse(localStorage.getItem('eh360-saved')||'[]'))}catch(e){}const root=document.documentElement,theme=$('#theme');function themeLabel(){if(!theme)return;const dark=root.dataset.theme==='dark'||(!root.dataset.theme&&matchMedia('(prefers-color-scheme:dark)').matches);theme.textContent=dark?'☀ Light':'☾ Dark';theme.setAttribute('aria-label',dark?'Switch to light theme':'Switch to dark theme')}if(theme){try{const t=localStorage.getItem('eh360-theme');if(t==='light'||t==='dark')root.dataset.theme=t}catch(e){}themeLabel();theme.onclick=()=>{const dark=root.dataset.theme==='dark'||(!root.dataset.theme&&matchMedia('(prefers-color-scheme:dark)').matches);root.dataset.theme=dark?'light':'dark';try{localStorage.setItem('eh360-theme',root.dataset.theme)}catch(e){}themeLabel()}}
const s=$('#s'),cat=$('#category-filter'),savedOnly=$('#saved-only'),results=$('#results'),none=$('#no-results'),cards=$$('.cards article');let only=false;
function render(){if(!s)return;const query=s.value.trim().toLowerCase();let count=0;cards.forEach(a=>{const match=(!cat||!cat.value||a.dataset.category===cat.value)&&(!only||saved.has(a.dataset.key))&&(!query||a.textContent.toLowerCase().includes(query));a.hidden=!match;if(match)count++});if(results)results.textContent=count+' '+(count===1?'result':'results')+(only?' · Saved on this device':'');if(none)none.hidden=count!==0}
function updateSave(){ $$('.save-btn').forEach(b=>{const on=saved.has(b.dataset.save);b.setAttribute('aria-pressed',String(on));b.textContent=on?'★ Saved':'☆ Save';b.setAttribute('aria-label',on?'Remove bookmark':'Bookmark this item')});render()}
$$('.save-btn').forEach(b=>b.onclick=()=>{const key=b.dataset.save;if(saved.has(key))saved.delete(key);else saved.add(key);try{localStorage.setItem('eh360-saved',JSON.stringify([...saved]))}catch(e){}updateSave()});
if(s){s.addEventListener('input',render);document.addEventListener('keydown',ev=>{if(ev.key==='/'&&!['INPUT','TEXTAREA','SELECT'].includes(document.activeElement.tagName)){ev.preventDefault();s.focus()}if(ev.key==='Escape'&&document.activeElement===s){s.value='';render()}})}
if(cat)cat.onchange=render;if(savedOnly)savedOnly.onclick=()=>{only=!only;savedOnly.setAttribute('aria-pressed',String(only));render()};const clear=$('#clear-search');if(clear)clear.onclick=()=>{s.value='';if(cat)cat.value='';only=false;if(savedOnly)savedOnly.setAttribute('aria-pressed','false');render();s.focus()};
$$('[data-a]').forEach(q=>{const options=Array.from(q.querySelectorAll('button')),out=q.querySelector('output');options.forEach((b,i)=>b.onclick=()=>{options.forEach(x=>{x.classList.remove('choice-correct','choice-wrong');x.setAttribute('aria-pressed','false')});const ok=i===Number(q.dataset.a);b.classList.add(ok?'choice-correct':'choice-wrong');b.setAttribute('aria-pressed','true');out.textContent=ok?'Correct! '+q.dataset.w:'Not correct. Try another option.';out.className=ok?'correct':'wrong'})});
const top=$('#to-top'),progress=$('#read-progress');function scroll(){const y=window.scrollY,total=document.documentElement.scrollHeight-innerHeight;if(progress)progress.style.width=(total>0?Math.min(100,y/total*100):0)+'%';if(top)top.hidden=y<500}if(top)top.onclick=()=>window.scrollTo({top:0,behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'instant':'smooth'});window.addEventListener('scroll',scroll,{passive:true});scroll();updateSave()})();"""
CSS+=sf.CSS+ar.CSS+st.CSS+lh.CSS+ct.CSS+bi.CSS
CSS+=""".wa-support{position:fixed;left:22px;bottom:22px;z-index:20;display:inline-flex;align-items:center;gap:9px;background:#117c44;color:#fff;border:1px solid #ffffff30;border-radius:999px;padding:11px 17px;font-size:14px;font-weight:750;text-decoration:none;box-shadow:0 8px 26px #004c2c40;transition:transform .18s,background .18s}.wa-support:hover{background:#0c6938;transform:translateY(-2px)}.wa-support .wa-symbol{font-size:18px;line-height:1}.wa-support:focus-visible{outline:3px solid #e8ad35;outline-offset:2px}@media(max-width:720px){.wa-support{left:12px;bottom:12px;padding:10px 13px;font-size:13px}footer{padding-bottom:90px}}@media(prefers-reduced-motion:reduce){.wa-support{transition:none}.wa-support:hover{transform:none}}"""
CSS+=""" .founder-box{display:grid;grid-template-columns:76px minmax(0,1fr);gap:20px;align-items:start;padding:24px;margin:16px 0 30px;border:1px solid var(--line);border-radius:20px;background:var(--card)}.founder-avatar{display:grid;place-items:center;width:76px;height:76px;border-radius:50%;background:#173c78;color:white;font-size:25px;font-weight:800;letter-spacing:1px}.founder-box h2{margin:0;font-size:24px}.founder-role{font-weight:650;color:var(--ink);margin:4px 0 12px}.founder-box p{line-height:1.6}.founder-box a{font-weight:650}@media(max-width:520px){.founder-box{grid-template-columns:1fr;padding:18px;gap:12px}} """
WA_SUPPORT='https://wa.me/919555160973?text=Hi%2C%20I%20need%20help%20with%20Exam%20Headlines%20360.'
JS+="\n"+sf.JS+"\n"+ar.JS+"\n"+st.JS+"\n"+lh.JS+"\n"+ct.JS+"\n"+bi.JS
def ad():
    if not C.get('adsense_client'): return ''
    return f'<ins class="adsbygoogle" style="display:block" data-ad-client="{e(C["adsense_client"])}" data-ad-slot="{e(C.get("adsense_slot"))}" data-ad-format="auto"></ins><script>(adsbygoogle=window.adsbygoogle||[]).push({{}})</script>'
CSS+=""" .site-date{display:flex;align-items:center;justify-content:flex-end;margin:4px 0 2px;font-size:12px;line-height:1.4;color:var(--muted);font-weight:650;font-variant-numeric:tabular-nums}.site-date[hidden]{display:none}@media(max-width:720px){.site-date{justify-content:flex-start;margin-top:6px}} """
JS+="""
(()=>{const el=document.getElementById('site-date');if(!el)return;const zone='Asia/Kolkata',root=document.documentElement;
function showDate(now=new Date()){const hindi=root.dataset.uiLanguage==='hi';const options={timeZone:zone,weekday:'long',day:'numeric',month:'long',year:'numeric'};
const date=new Intl.DateTimeFormat(hindi?'hi-IN':'en-IN',options).format(now);
const parts=new Intl.DateTimeFormat('en-CA',{timeZone:zone,year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(now);
const p=Object.fromEntries(parts.map(part=>[part.type,part.value]));const iso=p.year+'-'+p.month+'-'+p.day;
const label=date+' · '+(hindi?'भारतीय समय':'IST');if(el.textContent!==label)el.textContent=label;
el.dateTime=iso;el.lang=hindi?'hi-IN':'en-IN';el.hidden=false;}
showDate();document.getElementById('ui-language')?.addEventListener('click',()=>showDate());
document.addEventListener('visibilitychange',()=>{if(!document.hidden)showDate()});window.addEventListener('pageshow',()=>showDate());setInterval(showDate,15000);
})();
"""

def page(path,title,desc,body):
    body=lh.enhance_case(path,body)
    url=C['site_url'].rstrip('/')+'/'+path.replace('index.html','')
    ads=f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={e(C["adsense_client"])}" crossorigin="anonymous"></script>' if C.get('adsense_client') else ''
    nav_items=[('index.html','Home')]+[(k+'.html',v) for k,v in CATS.items()]+[('bare-acts.html','Bare Acts'),('landmark-cases.html','Landmark Cases'),('mock-test.html','Mock Test'),('maxims.html','Legal Maxims')]+ct.PAGES+st.PAGES+[('learning-hub.html','Learning Hub'),('search.html','Search All')]
    nav=''.join(f'<a href="/{k if k!="index.html" else ""}"'+(' aria-current="page"' if path==k else '')+f'>{v}</a>' for k,v in nav_items)
    open('site/'+path,'w',encoding='utf-8').write(f'''<!doctype html><html lang="en-IN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#173c78"><link rel="manifest" href="/manifest.webmanifest"><link rel="icon" href="/icon-192.png"><link rel="apple-touch-icon" href="/icon-192.png"><title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{e(url)}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><link rel="alternate" type="application/rss+xml" href="/feed.xml">{ads}<style>{CSS}</style></head><body><div id="read-progress" aria-hidden="true"></div><header><div class="header-inner"><div class="brand-row"><a class="brand" href="/"><span class="brand-mark" aria-hidden="true">360</span><span>Exam Headlines 360</span></a><div class="brand-controls">{bi.CONTROL}<button id="theme" class="theme-btn" type="button">Theme</button><button id="install-app" class="install-button" type="button">Install</button></div></div><time id="site-date" class="site-date" hidden></time><nav aria-label="Main navigation">{nav}</nav><p id="install-note" class="app-note" hidden>Use your browser menu and choose Install app or Add to Home Screen, if supported. Internet is required for current content and official PDFs.</p></div></header><main>{bi.HELP}<div class="reading-controls"><button id="reading-size" type="button" aria-label="Change reading text size">Text size: normal</button></div>{body}{ad()}</main><footer><a href="/sources.html">Official sources</a> | <a href="/about.html">About, privacy and disclaimer</a> | <a href="{WA_SUPPORT}" target="_blank" rel="noopener noreferrer">WhatsApp Support</a><p style="text-align:center;">© 2026 Exam Headlines 360. All Rights Reserved. Founded by Ashutosh.</p></footer><a class="wa-support" href="{WA_SUPPORT}" target="_blank" rel="noopener noreferrer" aria-label="Contact Exam Headlines 360 on WhatsApp"><span class="wa-symbol" aria-hidden="true">☎</span> WhatsApp Support</a><button id="to-top" type="button" aria-label="Back to top" hidden>↑</button><script>{JS}</script></body></html>''')
def card(p):
    key=e(p['id'])
    h=f'<article data-key="{key}" data-category="{e(p["cat"])}"><div class="card-top"><span class="category">{e(CATS[p["cat"]])}</span><button class="save-btn" type="button" data-save="{key}" aria-pressed="false">☆ Save</button></div><h2><a href="/{key}.html">{e(p["title"])}</a></h2><small class="card-date">{e(p["date"])}{", "+e(p["source"]) if p.get("source") else ""}</small> '+('<span class="demo">Demo content</span>' if p.get('demo') else '')
    h+=f'<p>{e(p.get("body"))}</p>'+sf.deadline_label(p)
    if p.get('options'):
        h+=f'<div data-a="{int(p["answer"])}" data-w="{e(p.get("why"))}">'+''.join(f'<button type="button" aria-pressed="false">{e(o)}</button>' for o in p['options'])+'<output aria-live="polite"></output></div>'
    if str(p.get('link','')).startswith('https://'): h+=f'<p><a class="source-link" href="{e(p["link"])}" rel="noopener">Read the official source</a></p>'
    if p.get('cat')=='intern' and str(p.get('application_url','')).startswith('https://') and p.get('application_url')!=p.get('link'):
        h+=f'<p><a class="pill-link" href="{e(p["application_url"])}" rel="noopener">Application portal</a></p>'
    return h+sf.share_link(C['site_url'].rstrip('/')+'/'+p['id']+'.html',p['title'])+'</article>'
def toolsbar(group=False):
    cats='<select id="category-filter" aria-label="Filter category"><option value="">All categories</option>'+''.join(f'<option value="{k}">{e(v)}</option>' for k,v in CATS.items())+'</select>' if group else ''
    return '<div class="tools"><label class="search-wrap"><span class="search-icon" aria-hidden="true">⌕</span><input id="s" type="search" placeholder="Search by topic or keyword" aria-label="Search this page"></label>'+cats+'<button id="saved-only" type="button" aria-pressed="false">☆ Saved</button><button id="clear-search" type="button">Reset</button></div><output id="results" aria-live="polite"></output><p id="no-results" class="empty" hidden>No matching items. Try another search or reset the filters.</p>'
def grid(cards): return '<section class="cards" aria-label="Results">'+''.join(cards)+'</section>'
shutil.rmtree('site',True);os.mkdir('site')
# Avoid displaying tax identifiers accidentally included in imported headlines.
for p in D['posts']:
    for field in ('title','body'):
        if isinstance(p.get(field),str):
            p[field]=re.sub(r'\b[A-Z]{5}\d{4}[A-Z]\b','[identifier redacted]',p[field],flags=re.I)
# English-first presentation: retain untranslated source records without showing mixed-language headlines.
for p in D['posts']:
    p['title']=bi.TITLE_EN.get(p.get('title',''),p.get('title',''))
P=sorted([p for p in D['posts'] if p.get('status')=='published' and p.get('cat') in CATS and not p.get('demo') and re.fullmatch(r'[a-z0-9-]+',p['id']) and not re.search(r'[\u0900-\u097f]',p.get('title','')+' '+p.get('body',''))],key=lambda p:p['date'],reverse=True)
def latest_strip():
    rows=[]
    for key in ('current','legal','sc','intern','mcq','notes'):
        records=[p for p in P if p['cat']==key]
        dates=[p.get('verified_on') or p['date'] for p in records]
        label='Latest '+('verification' if key=='intern' else 'entry')
        date=max(dates) if dates else 'No verified entries'
        rows.append(f'<a href="/{key}.html"><strong>{e(CATS[key])}</strong><small>{label}: {e(date)}</small></a>')
    return '<section class="publication-strip" aria-label="Latest publication dates">'+''.join(rows)+'</section>'
CSS+=""".publication-strip{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1px;background:var(--line);border:1px solid var(--line);border-radius:14px;overflow:hidden;margin:0 0 26px;box-shadow:var(--shadow)}.publication-strip a{display:grid;gap:3px;padding:15px 19px;background:var(--surface);text-decoration:none}.publication-strip strong{color:var(--text);font-size:15px}.publication-strip small{font-size:12px}.publication-strip a:hover{background:var(--surface2)}.section-intro{max-width:760px;color:var(--muted)}.founder-box{background:var(--surface)!important}.founder-role{color:var(--muted)!important}.cards article h2 a{color:var(--text);text-decoration:none}.cards article h2 a:hover{color:var(--blue);text-decoration:underline}article .card-date{font-variant-numeric:tabular-nums}.reading-controls{margin-bottom:10px}@media(max-width:720px){.publication-strip{grid-template-columns:repeat(2,minmax(0,1fr))}.publication-strip a{padding:12px}}"""

search=toolsbar()
page('index.html','Exam Headlines 360: UPSC, Judiciary and Law','Current affairs, legal updates, MCQs, notes and internships.','<section class="hero"><div><span class="eyebrow">UPSC · Judiciary · Law</span><h1>Stay informed.<br>Study smarter.</h1><p>Current affairs, court decisions, internships and legal resources for your exam preparation.</p><div class="hero-actions"><a class="pill-link" href="/bare-acts.html">Browse Bare Acts</a><a class="pill-link secondary" href="/mcq.html">Practice MCQs</a></div></div><div class="hero-side"><small>Quick access</small><a href="/sc.html">Supreme Court judgments ↗</a><a href="/intern.html">Internship opportunities ↗</a><a href="/current.html">Latest current affairs ↗</a></div></section>'+latest_strip()+ct.home()+lh.home()+st.home()+sf.home_extras(P)+'<h2>Latest updates</h2>'+toolsbar(True)+grid(map(card,[p for p in P if not (p['cat']=='intern' and p['title'].startswith('[CLOSED]'))][:60])))
sc_tools='<article><h2>Supreme Court official resources</h2><p><a href="https://www.sci.gov.in/live-streaming/" target="_blank" rel="noopener noreferrer">Watch available court hearings and previous sessions</a> | <a href="https://www.sci.gov.in/cause-list/" target="_blank" rel="noopener noreferrer">Cause list</a> | <a href="https://www.sci.gov.in/judgements-case-no/" target="_blank" rel="noopener noreferrer">Search judgments</a></p><p>Live streams are hosted by the Supreme Court; availability depends on the Court. This website does not record or rebroadcast hearings. Read full judgments before relying on any educational commentary.</p></article>'
for k,v in CATS.items():
    items=[p for p in P if p['cat']==k]
    if k=='intern':
        items.sort(key=lambda p:(not p['title'].startswith('[CLOSED]'),p.get('verified_on','')),reverse=True)
    intro={'intern':'Source-reviewed internship opportunities. Closed notices are listed after active opportunities. Confirm the deadline and availability on the official website.','mcq':'Practice original, source-backed questions with answer explanations.','notes':'Concise, source-backed revision notes for law and competitive examinations.'}.get(k,'')
    page(k+'.html',v+' | Exam Headlines 360',v+' for Indian exam aspirants.',f'<h1>{v}</h1>'+ (f'<p class="section-intro">{e(intro)}</p>' if intro else '')+(sc_tools if k=='sc' else '')+(search+grid(card(p) for p in items) if items else '<p class="empty">No verified entries yet. Check back for the next update.</p>'))
for p in P: page(p['id']+'.html',p['title'],p.get('body','')[:155],card(p))
# Public legal texts open in dedicated reader pages.
acts = json.load(open('data/bare-acts.json', encoding='utf-8'))
act_cards = []
act_paths = []
for act in acts:
    if not ar.allowed(act['url']): continue
    key=ar.key(act)
    act_paths.append(key+'.html')
    act_cards.append(f'<article data-key="{e(key)}"><div class="card-top"><span class="category">{e(act["group"])}</span><button class="save-btn" type="button" data-save="{e(key)}" aria-pressed="false">☆ Save</button></div><h2><a href="/{e(key)}.html">{e(act["title"])}</a></h2><p><a class="reader-link" href="/{e(key)}.html">Read Act →</a></p></article>')
    page(key+'.html',act['title']+' | Bare Act Reader','Read the legal text and study guide for '+act['title']+'.',ar.reader(act))
page('bare-acts.html','Bare Acts Reader | Exam Headlines 360','Read Indian bare acts inside the site with official source references.','<h1>Bare Acts Library</h1><p>Select an Act to read it within Exam Headlines 360. Searchable text is provided where official documents can be extracted; otherwise the reader uses the official embedded document. Verify amendments and commencement using the original source.</p><p><a href="https://www.indiacode.nic.in/" target="_blank" rel="noopener noreferrer">Browse all Central and State Acts on India Code</a></p>'+search+grid(act_cards))
sf.add_pages(page,toolsbar,grid)
st.add_pages(page,toolsbar,grid,P,card)
lh.add_pages(page,toolsbar,grid,P,acts)
ct.add_pages(page)
sf.app_assets()
page('about.html', 'About, Privacy Policy and Terms | Exam Headlines 360', 'Privacy policy, terms of use, copyright and legal disclaimer.', f'''
<h1>About Exam Headlines 360</h1>
<section class="founder-box" aria-labelledby="founder-name"><div class="founder-avatar" aria-hidden="true">AK</div><div><h2 id="founder-name">Ashutosh Kumar</h2><p class="founder-role">Founder, Exam Headlines 360</p><p>Ashutosh founded Exam Headlines 360 with the aim of making exam-relevant resources more accessible. The independent educational platform brings together current affairs, legal developments, Supreme Court judgments, internship opportunities and study resources for UPSC, Judiciary and law students.</p><p><strong>Mission:</strong> Make reliable educational and legal information easier to discover, understand and access.</p><a href="{WA_SUPPORT}" target="_blank" rel="noopener noreferrer">Contact website support</a></div></section>

<h1>Privacy Policy</h1>

<h2>1. Information Collection</h2>
<p>Bookmarks, theme settings, daily quiz history, study plans, checklist progress, flashcard marks and last-read resource are handled locally on your device; the installable app uses a service worker for an offline fallback. Our website does not currently require visitors to create an account. Hosting providers may process IP addresses, browser information and technical logs for website operation and security.</p>

<h2>2. Cookies and Advertising</h2>
<p>If advertising is enabled, third-party vendors, including Google, may use cookies, web beacons, IP addresses and other identifiers to deliver and measure advertisements based on visits to this or other websites.</p>
<p>Users can manage personalised advertising through <a href="https://myadcenter.google.com/">Google My Ad Center</a>. Learn more about <a href="https://policies.google.com/technologies/partner-sites">how Google uses data</a>.</p>

<h2>3. External Links</h2>
<p>We provide links to government websites and other external resources. Their respective privacy policies govern their services. If you choose WhatsApp Support, WhatsApp opens separately, and a message reaches our support team only when you choose to send it. Do not send passwords, OTPs or unnecessary sensitive information.</p>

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

<h2>Student Support</h2><p>For website support, contact <a href="{WA_SUPPORT}" target="_blank" rel="noopener noreferrer">Exam Headlines 360 on WhatsApp</a>. Please do not share passwords or OTPs.</p>\n<h2>Corrections and Copyright Complaints</h2>
<p>For corrections, privacy concerns or copyright-related complaints, please use <a href="{WA_SUPPORT}" target="_blank" rel="noopener noreferrer">website support</a>.</p>

<p>Last updated: 17 December 2026.</p>
<p>© 2026 Exam Headlines 360. All rights reserved in original content.</p>
''')
S=[('PIB','https://pib.gov.in'),('Supreme Court of India','https://www.sci.gov.in'),('e-Gazette','https://egazette.gov.in'),('India Code','https://www.indiacode.nic.in'),('PRS Legislative Research (independent, not government)','https://prsindia.org'),('RBI','https://www.rbi.org.in'),('SEBI','https://www.sebi.gov.in'),('Ministry of External Affairs','https://www.mea.gov.in'),('UPSC','https://upsc.gov.in')]
page('sources.html','Official sources | Exam Headlines 360','Primary sources for exam preparation.','<h1>Official sources</h1>'+''.join(f'<article><h2><a href="{u}">{n}</a></h2></article>' for n,u in S))
B=C['site_url'].rstrip('/')
open('site/sitemap.xml','w').write('<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{e(B)}/{p["id"]}.html</loc><lastmod>{p["date"]}</lastmod></url>' for p in P)+''.join(f'<url><loc>{e(B)}/{path}</loc></url>' for path in ['','bare-acts.html','about.html','sources.html','landmark-cases.html','maxims.html','mock-test.html']+[k+'.html' for k in CATS]+[path for path,label in st.PAGES]+[path for path,label in lh.PAGES]+[path for path,label in ct.PAGES]+[sf.case_path(row[0]) for row in sf.CASES]+act_paths)+'</urlset>')
open('site/feed.xml','w',encoding='utf-8').write(f'<?xml version="1.0"?><rss version="2.0"><channel><title>Exam Headlines 360</title><link>{e(B)}</link><description>Updates</description>'+''.join(f'<item><title>{e(p["title"])}</title><link>{e(B)}/{p["id"]}.html</link></item>' for p in P[:20])+'</channel></rss>')
open('site/robots.txt','w').write(f'User-agent: *\nAllow: /\nSitemap: {B}/sitemap.xml\n')
if C.get('adsense_client'): open('site/ads.txt','w').write(f'google.com, {C["adsense_client"].replace("ca-","")}, DIRECT, f08c47fec0942fa0\n')
shutil.copy('admin.html','site/admin.html');print(len(P),'posts built')
