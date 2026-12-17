"""Free, browser-only study features for Exam Headlines 360."""
import html, json, re, struct, zlib
from pathlib import Path
from urllib.parse import quote

def esc(s): return html.escape(str(s), quote=True)

MAXIMS=[
("Audi alteram partem","Hear the other side.","A person affected by a decision should ordinarily receive a fair opportunity to respond."),
("Nemo judex in causa sua","No one should judge their own cause.","Decision-makers should be impartial and avoid conflicts of interest."),
("Ubi jus ibi remedium","Where there is a right, there is a remedy.","A recognised legal right may be enforced through an available legal remedy."),
("Res judicata","A matter already adjudicated.","Subject to statutory conditions, a finally decided matter cannot be relitigated."),
("Actus non facit reum nisi mens sit rea","An act does not make a person guilty unless the mind is guilty.","Mental elements matter in many offences; statutory exceptions exist."),
("Volenti non fit injuria","To a willing person, no injury is done.","In tort law, freely accepting a known risk may operate as a defence, subject to exceptions."),
("Ignorantia juris non excusat","Ignorance of the law is no excuse.","Not knowing a legal rule ordinarily does not remove liability."),
("Delegatus non potest delegare","A delegate cannot further delegate.","Further delegation generally requires authority under the relevant legal framework."),
]
CASES=[
("kesavananda","Constitutional law","Kesavananda Bharati v. State of Kerala (1973)","(1973) 4 SCC 225","Parliament may amend the Constitution, but cannot destroy its basic structure.","https://judgments.ecourts.gov.in/"),
("maneka","Constitutional law","Maneka Gandhi v. Union of India (1978)","(1978) 1 SCC 248","A procedure affecting personal liberty must be fair, just and reasonable; Articles 14, 19 and 21 are read together.","https://www.sci.gov.in/judgements-case-no/"),
("bommai","Federalism","S. R. Bommai v. Union of India (1994)","(1994) 3 SCC 1","A proclamation under Article 356 is subject to judicial review; federalism and secularism are central constitutional principles.","https://www.sci.gov.in/judgements-case-no/"),
("puttaswamy","Fundamental rights","K. S. Puttaswamy v. Union of India (2017)","(2017) 10 SCC 1","A nine-judge bench recognised privacy as constitutionally protected within fundamental rights.","https://www.sci.gov.in/landmark-judgment-summaries/?judgment_year=2017"),
("vishaka","Gender justice","Vishaka v. State of Rajasthan (1997)","(1997) 6 SCC 241","The Court laid down workplace sexual harassment prevention guidelines before statutory legislation was enacted.","https://www.sci.gov.in/judgements-case-no/"),
("dk-basu","Criminal procedure","D. K. Basu v. State of West Bengal (1997)","(1997) 1 SCC 416","The Court laid down safeguards concerning arrest and detention to protect against custodial abuse.","https://www.sci.gov.in/judgements-case-no/"),
]
QUESTIONS=[
("Which Article guarantees equality before law?",["Article 14","Article 19","Article 21","Article 32"],0,"Article 14 guarantees equality before law and equal protection of laws."),
("Which Article provides a right to approach the Supreme Court for enforcement of fundamental rights?",["Article 226","Article 32","Article 136","Article 143"],1,"Article 32 provides this constitutional remedy."),
("Which Article empowers High Courts to issue writs?",["Article 227","Article 124","Article 226","Article 368"],2,"Article 226 concerns High Court writ jurisdiction."),
("Which case is associated with the basic structure doctrine?",["Maneka Gandhi","D. K. Basu","Vishaka","Kesavananda Bharati"],3,"Kesavananda Bharati (1973) established the limitation on constitutional amendment power."),
("Which Article concerns the protection of life and personal liberty?",["Article 21","Article 20","Article 22","Article 15"],0,"Article 21 protects life and personal liberty."),
("Which judgment recognised privacy as a fundamental constitutional right?",["S. R. Bommai","K. S. Puttaswamy (2017)","Vishaka","D. K. Basu"],1,"The nine-judge bench in Puttaswamy recognised constitutional protection of privacy."),
("Which Article governs President's Rule on failure of constitutional machinery in a State?",["Article 352","Article 360","Article 356","Article 368"],2,"Article 356 concerns a failure of constitutional machinery in a State."),
("Which maxim refers to the right to be heard?",["Res judicata","Nemo judex in causa sua","Ubi jus ibi remedium","Audi alteram partem"],3,"Audi alteram partem means hearing the other side."),
("Which case relates to arrest and detention safeguards?",["D. K. Basu","Kesavananda Bharati","S. R. Bommai","Maneka Gandhi"],0,"D. K. Basu laid down safeguards relating to arrest and detention."),
("Which Article provides for amendment of the Constitution?",["Article 324","Article 368","Article 356","Article 226"],1,"Article 368 sets out the power and procedure for constitutional amendments."),
]
def home_extras(posts):
    news=[p for p in posts if p.get('cat') in ('current','legal','sc') and not p.get('demo')][:6]
    ticker=''
    if news:
        items=''.join(f'<a class="ticker-item" href="/{esc(p["id"])}.html"'+('' if i==0 else ' hidden')+f'>{esc(p["title"])}</a>' for i,p in enumerate(news))
        ticker='<section class="ticker" aria-label="Latest headlines"><strong>Latest updates</strong><div class="ticker-items">'+items+'</div><button id="ticker-pause" type="button" aria-label="Pause headlines">Pause</button><button id="ticker-next" type="button" aria-label="Next headline">→</button></section>'
    return ticker+'<section class="study-strip"><div class="study-panel"><span class="category">Daily legal maxim</span><h2 id="daily-maxim">Audi alteram partem</h2><p id="daily-meaning">Hear the other side.</p><a href="/maxims.html">Explore the dictionary →</a></div><div class="study-panel"><span class="category">Practice</span><h2>10-question legal mock test</h2><p>5 minutes · instant result and explanations</p><a href="/mock-test.html">Start mock test →</a></div><div class="study-panel"><span class="category">Case library</span><h2>Landmark judgments</h2><p>Revise key constitutional and procedural decisions.</p><a href="/landmark-cases.html">Browse cases →</a></div></section>'
def share_link(url,title):
    return '<a class="share-link" href="https://wa.me/?text='+esc(quote(str(title)+' '+str(url),safe=''))+'" target="_blank" rel="noopener noreferrer">Share on WhatsApp ↗</a>'
def deadline_label(p):
    d=str(p.get('deadline') or '')
    if p.get('cat')!='intern' or not re.fullmatch(r'\d{4}-\d{2}-\d{2}',d): return ''
    if p.get('application_status')=='closed': return '<p class="deadline closed">Applications closed</p>'
    return f'<p class="deadline" data-deadline="{esc(d)}" data-deadline-at="{esc(p.get("deadline_at") or "")}">Application deadline: {esc(d)} (check official notice)</p>'
def add_pages(page, toolsbar, grid):
    maxima=[]
    for i,(term,translation,context) in enumerate(MAXIMS):
        key=f'maxim-{i}'
        maxima.append(f'<article data-key="{key}"><div class="card-top"><span class="category">Legal maxim</span><button type="button" class="save-btn" data-save="{key}" aria-pressed="false">☆ Save</button></div><h2>{esc(term)}</h2><p><strong>{esc(translation)}</strong></p><p>{esc(context)}</p></article>')
    page('maxims.html','Legal Maxims | Exam Headlines 360','Common legal maxims with simple explanations.','<h1>Legal Maxims</h1><p>Quick revision of common principles. Their application depends on the relevant law and facts.</p>'+toolsbar()+grid(maxima))
    cases=[]
    for key,topic,title,cite,principle,url in CASES:
        cases.append(f'<article data-key="case-{key}"><div class="card-top"><span class="category">{esc(topic)}</span><button type="button" class="save-btn" data-save="case-{key}" aria-pressed="false">☆ Save</button></div><h2>{esc(title)}</h2><small>{esc(cite)}</small><p>{esc(principle)}</p><p><a class="source-link" href="{esc(url)}" target="_blank" rel="noopener noreferrer">Find judgment on official portal</a></p></article>')
    page('landmark-cases.html','Landmark Judgments | Exam Headlines 360','Landmark Indian case law for revision.','<h1>Landmark Judgments</h1><p>Brief educational case principles; verify the full decision and subsequent law using the official portal.</p>'+toolsbar()+grid(cases))
    questions=[]
    for i,(question,opts,answer,explain) in enumerate(QUESTIONS):
        options=''.join(f'<label class="mock-option"><input type="radio" name="q{i}" value="{j}"> {esc(option)}</label>' for j,option in enumerate(opts))
        questions.append(f'<fieldset class="mock-question" data-answer="{answer}" data-explain="{esc(explain)}"><legend>{i+1}. {esc(question)}</legend>{options}<p class="mock-feedback" hidden></p></fieldset>')
    page('mock-test.html','Legal Mock Test | Exam Headlines 360','Free timed constitutional law and landmark case practice test.','<h1>Legal Mock Test</h1><p>10 questions · 5 minutes · 1 mark each · no negative marking. Original practice questions, not an official exam paper.</p><div id="mock-controls" class="tools"><button id="mock-start" type="button">Start test</button><button id="mock-restart" type="button" hidden>Restart test</button><strong id="mock-time" aria-live="off">05:00</strong><span id="mock-progress">0 / 10 answered</span></div><p id="mock-score" class="mock-score" role="status" hidden></p><form id="mock-form" hidden>'+''.join(questions)+'<button class="mock-submit" type="submit">Submit test</button></form><p>Study sources: <a href="/bare-acts.html">Constitution and Bare Acts</a> · <a href="/landmark-cases.html">Landmark judgments</a>.</p>')
def png_icon(size):
    # Generate an original 360 wordmark PNG using a small grid, no external packages.
    glyphs=["1110011110111","0010010000101","1110011100101","0010010100101","1110011100111"]
    scale=max(1,size//19); w=len(glyphs[0])*scale; h=len(glyphs)*scale
    x0=(size-w)//2;y0=(size-h)//2
    raw=bytearray()
    for y in range(size):
        raw.append(0)
        for x in range(size):
            gx=(x-x0)//scale;gy=(y-y0)//scale
            ink=0<=gx<len(glyphs[0]) and 0<=gy<len(glyphs) and glyphs[gy][gx]=='1'
            col=(255,244,213) if ink else ((240,189,81) if y>size*0.85 else (23,60,120))
            raw.extend(col)
    def chunk(t,b):return struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b)&0xffffffff)
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',size,size,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b'')
def app_assets():
    for n in (192,512):
        Path(f'site/icon-{n}.png').write_bytes(png_icon(n))
    Path('site/manifest.webmanifest').write_text(json.dumps({"id":"/","name":"Exam Headlines 360","short_name":"EH360","start_url":"/","scope":"/","display":"standalone","theme_color":"#173c78","background_color":"#f3f5f9","icons":[{"src":f"/icon-{n}.png","sizes":f"{n}x{n}","type":"image/png","purpose":"any"} for n in (192,512)]}),encoding='utf-8')
    Path('site/offline.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>EH360 offline</title><h1>You are offline</h1><p>Connect to the internet to open the latest updates and official PDFs.</p><a href="/">Try again</a></html>',encoding='utf-8')
    Path('site/sw.js').write_text("""const CACHE='eh360-offline-v1';self.addEventListener('install',e=>e.waitUntil(caches.open(CACHE).then(c=>c.add('/offline.html'))));self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith('eh360-offline-')&&k!==CACHE).map(k=>caches.delete(k))))));self.addEventListener('fetch',e=>{if(e.request.mode==='navigate'&&new URL(e.request.url).origin===self.location.origin&&!new URL(e.request.url).pathname.startsWith('/admin'))e.respondWith(fetch(e.request).catch(()=>caches.match('/offline.html')))});""",encoding='utf-8')
CSS=""" .ticker{display:flex;align-items:center;gap:12px;padding:12px 16px;border:1px solid var(--line);background:var(--surface);border-radius:12px;margin:0 0 17px;box-shadow:var(--shadow)}.ticker strong{font-size:13px;color:var(--blue);white-space:nowrap}.ticker-items{flex:1;min-width:0}.ticker-item{display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;text-decoration:none;color:var(--text);font-weight:650;animation:enter .25s ease-out}.ticker button,.install-button{border:1px solid var(--line);background:var(--surface2);color:var(--text);border-radius:8px;padding:7px 10px;font-size:13px;font-weight:650}.study-strip{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin:0 0 28px}.study-panel{background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:19px;box-shadow:var(--shadow)}.study-panel h2{margin:12px 0 6px}.study-panel p{font-size:14px;color:var(--muted);margin:6px 0 12px}.study-panel a,.share-link{font-weight:650;text-decoration:none}.share-link{font-size:13px;align-self:flex-start;margin-top:10px;color:var(--blue)}.deadline{background:var(--surface2);color:var(--blue);font-weight:700;font-size:13px;padding:8px 12px;border-radius:8px}.deadline.closed{color:var(--bad)}.deadline.soon{color:var(--text);border:1px solid #e7a528}.mock-question{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:16px;margin:20px 0}.mock-question legend{font-weight:750;padding:0 8px;max-width:100%}.mock-option{display:block;padding:8px;border-radius:7px;cursor:pointer}.mock-option:hover{background:var(--surface2)}.mock-option input{appearance:auto;width:auto;margin-right:8px}.mock-feedback{font-weight:650;margin:8px;color:var(--muted)}.mock-score{background:var(--surface2);padding:18px;border-radius:10px;font-size:20px;font-weight:750}.mock-submit{border:0;border-radius:9px;padding:12px 22px;background:#2355c1;color:white;font-weight:700}.founder-box{background:var(--surface);border:1px solid var(--line);padding:24px;border-radius:14px;margin-bottom:28px}.founder-box h2{font-family:Georgia,serif;font-size:26px}.app-note{color:var(--muted);font-size:13px}.brand-controls{display:flex;gap:8px;align-items:center}@media(max-width:720px){.study-strip{grid-template-columns:1fr}.ticker{flex-wrap:wrap;gap:7px}.ticker-items{flex-basis:60%}.ticker strong{font-size:12px}.install-button{padding:6px;font-size:12px}.brand-controls{gap:4px}.brand-row{gap:5px}.brand{font-size:18px}.theme-btn{font-size:12px}}"""
JS="""(()=>{const q=s=>document.querySelector(s),qa=s=>Array.from(document.querySelectorAll(s));
const headlines=qa('.ticker-item'),pause=q('#ticker-pause'),next=q('#ticker-next');let index=0,paused=matchMedia('(prefers-reduced-motion:reduce)').matches;
function advance(){if(!headlines.length)return;headlines[index].hidden=true;index=(index+1)%headlines.length;headlines[index].hidden=false}function syncPause(){if(pause){pause.textContent=paused?'Play':'Pause';pause.setAttribute('aria-label',paused?'Play headlines':'Pause headlines')}}if(pause){syncPause();pause.onclick=()=>{paused=!paused;syncPause()};next.onclick=advance;setInterval(()=>{if(!paused&&!document.hidden&&!document.querySelector('.ticker:focus-within'))advance()},7000)}
const dayParts=()=>Object.fromEntries(new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Kolkata',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(new Date()).filter(p=>p.type!=='literal').map(p=>[p.type,p.value]));
function dayNumber(){const p=dayParts();return Math.floor(Date.UTC(+p.year,+p.month-1,+p.day)/86400000)}
const maxims=MAXIM_DATA;const maxim=q('#daily-maxim');if(maxim){const m=maxims[dayNumber()%maxims.length];maxim.textContent=m[0];q('#daily-meaning').textContent=m[1]+' '+m[2]}
function deadlines(){qa('[data-deadline]').forEach(el=>{const [y,m,d]=el.dataset.deadline.split('-').map(Number);const n=Math.floor(Date.UTC(y,m-1,d)/86400000)-dayNumber();const at=el.dataset.deadlineAt;const exact=at&&/[Zz]|[+-][0-9]{2}:[0-9]{2}$/.test(at)?Date.parse(at):NaN;const closed=n<0||(Number.isFinite(exact)&&Date.now()>exact);el.classList.toggle('closed',closed);el.classList.toggle('soon',!closed&&n<=3);el.textContent=closed?'Application deadline passed':n===0?'Closes today (check official deadline time)':n+' day'+(n===1?'':'s')+' left · closes '+el.dataset.deadline})}deadlines();if(q('[data-deadline]'))setInterval(deadlines,60000);
const form=q('#mock-form');if(form){const start=q('#mock-start'),restart=q('#mock-restart'),clock=q('#mock-time'),progress=q('#mock-progress'),score=q('#mock-score'),questions=qa('.mock-question');let interval,ends=0,finished=false;function sync(){progress.textContent=questions.filter(x=>x.querySelector('input:checked')).length+' / '+questions.length+' answered'}function finish(){if(finished)return;finished=true;clearInterval(interval);let correct=0,answered=0;questions.forEach(x=>{const choice=x.querySelector('input:checked'),answer=Number(x.dataset.answer);if(choice)answered++;const ok=choice&&Number(choice.value)===answer;if(ok)correct++;const feedback=x.querySelector('.mock-feedback');feedback.hidden=false;feedback.textContent=(ok?'Correct. ':choice?'Incorrect. ':'Unanswered. ')+'Answer: '+x.querySelectorAll('label')[answer].textContent.trim()+'. '+x.dataset.explain;x.querySelectorAll('input').forEach(i=>i.disabled=true)});form.querySelector('button[type=submit]').disabled=true;score.hidden=false;score.textContent='Score: '+correct+' / '+questions.length+' · '+answered+' answered';restart.hidden=false;score.scrollIntoView({block:'nearest'})}function tick(){const n=Math.max(0,Math.ceil((ends-Date.now())/1000));clock.textContent=String(Math.floor(n/60)).padStart(2,'0')+':'+String(n%60).padStart(2,'0');if(n===0)finish()}function begin(){clearInterval(interval);form.reset();finished=false;score.hidden=true;start.hidden=true;restart.hidden=false;form.hidden=false;questions.forEach(x=>{x.querySelector('.mock-feedback').hidden=true;x.querySelectorAll('input').forEach(i=>i.disabled=false)});form.querySelector('button[type=submit]').disabled=false;ends=Date.now()+300000;sync();tick();interval=setInterval(tick,250)}start.onclick=begin;restart.onclick=begin;form.onchange=sync;form.onsubmit=e=>{e.preventDefault();finish()}}
let installEvent;const install=q('#install-app'),note=q('#install-note');if(install){window.addEventListener('beforeinstallprompt',e=>{e.preventDefault();installEvent=e});install.onclick=async()=>{if(installEvent){await installEvent.prompt();installEvent=null}else{note.hidden=!note.hidden}};window.addEventListener('appinstalled',()=>{install.hidden=true;note.hidden=true})}if('serviceWorker'in navigator&&location.protocol==='https:')navigator.serviceWorker.register('/sw.js').catch(()=>{});
})();""".replace('MAXIM_DATA',json.dumps(MAXIMS,ensure_ascii=False))
