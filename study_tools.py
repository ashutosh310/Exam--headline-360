"""Free static study tools. Personal study history stays in the browser."""
import html, json, re
from datetime import date
import student_features as sf

def e(v): return html.escape(str(v or ''), quote=True)

PAGES=[('case-finder.html','Case Law Finder'),('legal-dictionary.html','Legal Dictionary'),('internship-tracker.html','Deadline Tracker'),('daily-quiz.html','Daily Quiz'),('study-dashboard.html','Study Dashboard')]

TERMS=[
('Affidavit','A written statement confirmed by oath or affirmation.'),
('Appeal','A request for a higher court or authorised body to review a decision.'),
('Appellant','A party who brings an appeal.'),
('Respondent','A party responding to an appeal or petition.'),
('Jurisdiction','The authority of a court or body to hear and decide a matter.'),
('Plaintiff','A party who brings a civil suit.'),
('Defendant','A party against whom a civil claim is brought.'),
('Plaint','The document setting out a civil suit and the relief requested.'),
('Pleadings','Formal statements of the parties’ claims and defences.'),
('Injunction','A court order requiring or prohibiting a particular act.'),
('Precedent','An earlier judicial decision used as authority in a later case.'),
('Ratio decidendi','The legal reasoning necessary to decide an issue in a judgment.'),
('Obiter dictum','An observation not necessary to the decision of the case.'),
('Caveat','A formal notice requesting to be heard before certain action is taken.'),
('Limitation','A time limit within which a legal proceeding or remedy may be pursued.'),
('Estoppel','A principle restricting a person from contradicting a previous representation in certain circumstances.'),
('Remand','Sending a matter back to a lower court or authority for further proceedings.'),
('Review','Reconsideration of a decision by the court or authority that made it, where permitted.'),
('Revision','Supervisory examination of a decision under a specific legal power.'),
('Decree','The formal expression of an adjudication determining rights in a civil suit, subject to statutory definitions.'),
('Interim relief','Temporary relief granted while a matter is pending.'),
('Sub judice','A matter that is under judicial consideration.'),
('Amicus curiae','A person who assists a court with submissions or expertise.'),
('Locus standi','The standing or legal entitlement to bring a matter before a court.'),
('Bona fide','In good faith.'),
('Mala fide','In bad faith.'),
('Acquittal','A finding that an accused is not guilty of the charged offence.'),
('Conviction','A finding of guilt in a criminal proceeding.'),
('Bail','Release from custody subject to applicable conditions and legal requirements.'),
('Mens rea','The mental element relevant to an offence, where required by law.'),
('Actus reus','The conduct or external element of an offence.'),
('Ultra vires','Beyond the legal powers of a person or authority.'),
('Writ','A formal judicial order or remedy issued under applicable legal authority.'),
('Damages','Monetary compensation sought or awarded for legally recognised harm.'),
('Arbitration','A dispute resolution process in which an arbitrator decides a dispute.'),
('Mediation','A process in which a neutral third party helps people seek a voluntary settlement.'),
]

def home():
    descriptions=['Search landmark and recent judgments','Revise common legal terms','See listed application deadlines','Practice a rotating set of 10 questions','Track your study goals and quiz scores']
    return '<section class="study-tool-hub" aria-labelledby="study-tools-title"><h2 id="study-tools-title">Student Study Centre</h2><div class="study-tool-grid">'+''.join(f'<a class="study-tool-link" href="/{path}"><strong>{label}</strong><span>{desc}</span><span aria-hidden="true" class="tool-arrow">→</span></a>' for (path,label),desc in zip(PAGES,descriptions))+'</div></section>'

def add_pages(page,toolsbar,grid,posts,card):
    cases=[]
    for key,topic,title,cite,principle,url in sf.CASES:
        cases.append(f'<article data-key="case-{e(key)}" data-category="{e(sf.case_subject(topic))}"><div class="card-top"><span class="category">{e(topic)}</span><button type="button" class="save-btn" data-save="case-{e(key)}" aria-pressed="false">☆ Save</button></div><h2>{e(title)}</h2><small>{e(cite)}</small><p>{e(principle)}</p><p><a href="{e(url)}" target="_blank" rel="noopener noreferrer">Find full judgment / source</a></p></article>')
    cases.extend(card(p) for p in posts if p.get('cat')=='sc' and not p.get('demo'))
    page('case-finder.html','Case Law Finder | Exam Headlines 360','Search landmark Indian cases and recent Supreme Court judgment entries.','<h1>Case Law Finder</h1><p>Search case names, citations, keywords and years within our curated library. For the complete court database, use the <a href="https://www.sci.gov.in/judgements-case-no/" target="_blank" rel="noopener noreferrer">official Supreme Court search</a>. Verify the full decision and later law.</p>'+sf.case_filter(toolsbar,include_recent=True)+grid(cases))
    terms=[f'<article data-key="term-{i}"><div class="card-top"><span class="category">Legal vocabulary</span><button type="button" class="save-btn" data-save="term-{i}" aria-pressed="false">☆ Save</button></div><h2>{e(term)}</h2><p>{e(meaning)}</p></article>' for i,(term,meaning) in enumerate(sorted(TERMS))]
    page('legal-dictionary.html','Legal Dictionary | Exam Headlines 360','Search plain-English legal vocabulary and study definitions.','<h1>Legal Dictionary</h1><p>Plain-English study definitions. The exact legal meaning depends on the applicable statute and context. <a href="/maxims.html">Explore legal maxims</a>.</p>'+toolsbar()+grid(terms))
    entries=[]
    for p in posts:
        if p.get('cat')!='intern' or p.get('demo'): continue
        d=str(p.get('deadline') or '')
        try: d=date.fromisoformat(d).isoformat()
        except ValueError: d=''
        status=e(p.get('application_status'))
        url=p.get('link') or ''
        apply=f'<a href="{e(url)}" target="_blank" rel="noopener noreferrer">Official notice / apply ↗</a>' if str(url).startswith('https://') else ''
        title=re.sub(r'^\[[^\]]+\]\s*','',p['title'])
        entries.append(f'<article class="tracker-item" data-date="{e(d)}" data-at="{e(p.get("deadline_at"))}" data-status="{status}"><h2><a href="/{e(p["id"])}.html">{e(title)}</a></h2><small>{e(p.get("source"))}</small><p class="tracker-state" role="status">{e(d) or "Deadline not announced"}</p><small>Last verified: {e(p.get("verified_on") or "Not stated")}</small><p>{apply}</p></article>')
    page('internship-tracker.html','Internship Deadline Tracker | Exam Headlines 360','Track announced application dates from current internship listings.','<h1>Internship Deadline Tracker</h1><p>Dates are based on our published internship notices. A future date does not guarantee that applications remain open; check the official notice and closing time before applying. Countdown uses India Standard Time.</p><div class="tools"><label>Filter <select id="tracker-filter"><option value="active">Upcoming / unconfirmed</option><option value="soon">Closing within 3 days</option><option value="unknown">Deadline not announced</option><option value="closed">Closed</option><option value="all">All listings</option></select></label></div><p id="tracker-count" role="status"></p><div id="tracker-list" class="cards">'+''.join(entries)+'</div>')
    bank=list(sf.QUESTIONS)
    for i,(term,meaning) in enumerate(TERMS):
        distractors=[TERMS[(i+j)%len(TERMS)][0] for j in (1,7,13)]
        options=distractors[:];answer=i%4;options.insert(answer,term)
        bank.append(('Which legal term best matches this definition: '+meaning,options,answer,term+' — '+meaning))
    data=html.escape(json.dumps(bank,ensure_ascii=False),quote=True)
    page('daily-quiz.html','Daily Legal Quiz | Exam Headlines 360','Practice ten rotating legal vocabulary and constitutional law questions each day.','<h1>Daily Legal Quiz</h1><p>10 rotating practice questions from our study bank, selected by Indian calendar date. Questions can repeat. Your results stay on this device.</p><p id="quiz-date" class="category"></p><p id="quiz-result" class="mock-score" role="status" hidden></p><form id="daily-form" data-bank="'+data+'"><div id="daily-questions"></div><button class="mock-submit" type="submit">Submit quiz</button></form><noscript>Enable JavaScript to take the quiz.</noscript><p><a href="/study-dashboard.html">View my study progress →</a></p>')
    page('study-dashboard.html','My Study Dashboard | Exam Headlines 360','Personal local study goals, quiz scores and bookmarks.','<h1>My Study Dashboard</h1><p>Private to this browser; no account or phone number required. Clearing browser storage removes your history.</p><div class="dash-stats"><article><small>Quiz days completed</small><strong id="stat-days">0</strong></article><article><small>Best score</small><strong id="stat-best">—</strong></article><article><small>Saved items</small><strong id="stat-saved">0</strong></article></div><article><h2>My study plan</h2><form id="plan-form"><label>Exam or goal <input id="plan-name" type="text" maxlength="80" placeholder="e.g. Judiciary 2027"></label><label>Target date <input id="plan-date" type="date"></label><label>Daily study target (minutes) <input id="plan-minutes" type="number" min="5" max="720" value="60"></label><button type="submit" class="mock-submit">Save plan</button></form><p id="plan-message" role="status"></p></article><article><h2>Today’s study checklist</h2><div id="study-checklist"><label><input type="checkbox" value="news"> Read current affairs</label><label><input type="checkbox" value="case"> Revise a judgment</label><label><input type="checkbox" value="act"> Read a Bare Act section</label><label><input type="checkbox" value="quiz"> Complete daily quiz</label></div><p id="check-progress" role="status"></p></article><article><h2>Recent quiz scores</h2><ol id="quiz-history"></ol><p id="history-empty">No quiz attempts yet. <a href="/daily-quiz.html">Start today’s quiz</a>.</p></article>'+home())

CSS="""
.study-tool-hub{margin:24px 0}.study-tool-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(165px,1fr));gap:12px}.study-tool-link{display:grid;gap:6px;position:relative;padding:18px 18px 36px;background:var(--surface);border:1px solid var(--line);border-radius:12px;color:var(--text);text-decoration:none;box-shadow:var(--shadow)}.study-tool-link:hover{border-color:var(--blue);transform:translateY(-2px)}.study-tool-link strong{color:var(--blue)}.study-tool-link span{font-size:13px;color:var(--muted)}.tool-arrow{position:absolute;bottom:10px;right:14px;font-size:18px!important;color:var(--blue)!important}.dash-stats{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}.dash-stats article{margin:0}.dash-stats strong{display:block;font-size:30px;color:var(--blue)}#plan-form{display:grid;gap:12px;max-width:530px}#plan-form label{display:grid;gap:4px;font-weight:600}#plan-form input{min-width:0;width:100%;padding:10px 12px;background:var(--bg);border:1px solid var(--line);border-radius:8px}#study-checklist label{display:block;padding:8px 0}.tracker-state{font-weight:700;color:var(--blue)}.tracker-item[data-kind=closed] .tracker-state{color:var(--bad)}.tracker-item[data-kind=soon] .tracker-state{color:var(--good)}#daily-form fieldset{margin:12px 0}.mock-submit{max-width:100%}@media(max-width:520px){.dash-stats{grid-template-columns:1fr}.dash-stats article{padding:12px 16px;display:flex;align-items:center;justify-content:space-between}}
"""

JS=r"""(()=>{
const q=s=>document.querySelector(s),qa=s=>Array.from(document.querySelectorAll(s));
const get=(k,f)=>{try{return JSON.parse(localStorage.getItem(k))??f}catch{return f}},put=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v));return true}catch{return false}};
const dayParts=()=>Object.fromEntries(new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Kolkata',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(new Date()).filter(p=>p.type!=='literal').map(p=>[p.type,p.value]));
const p=dayParts(),today=p.year+'-'+p.month+'-'+p.day,day=Math.floor(Date.parse(today+'T00:00:00Z')/86400000);
const validHistory=()=>{const h=get('eh360-quiz-history',{});return h&&typeof h==='object'&&!Array.isArray(h)?h:{}};
const tracker=q('#tracker-filter');if(tracker){const entries=qa('.tracker-item');function refresh(){let shown=0;entries.forEach(el=>{const d=el.dataset.date,at=el.dataset.at,days=d?Math.floor(Date.parse(d+'T00:00:00Z')/86400000)-day:NaN,precise=at&&/[Zz]|[+-]\d{2}:\d{2}$/.test(at)?Date.parse(at):NaN;const closed=el.dataset.status==='closed'||days<0||(Number.isFinite(precise)&&Date.now()>precise);const kind=closed?'closed':!Number.isFinite(days)?'unknown':days<=3?'soon':'upcoming';el.dataset.kind=kind;el.querySelector('.tracker-state').textContent=closed?'Closed / deadline passed':kind==='unknown'?'Deadline not announced — check notice':(days===0?'Closes today':days+' day'+(days===1?'':'s')+' left')+' · '+d;const f=tracker.value;el.hidden=!(f==='all'||f===kind||(f==='active'&&kind!=='closed'));if(!el.hidden)shown++});entries.sort((a,b)=>(a.dataset.kind==='closed')-(b.dataset.kind==='closed')||(a.dataset.date||'9999').localeCompare(b.dataset.date||'9999')).forEach(el=>q('#tracker-list').appendChild(el));q('#tracker-count').textContent=shown+' matching listings'+(shown?'':' — try another filter')};tracker.onchange=refresh;refresh();setInterval(refresh,60000)}
const form=q('#daily-form');if(form){const bank=JSON.parse(form.dataset.bank),selected=[],offset=((day*7)%bank.length+bank.length)%bank.length;for(let i=0;i<10;i++)selected.push(bank[(offset+i)%bank.length]);q('#quiz-date').textContent=today+' · India time';const root=q('#daily-questions');selected.forEach(([question,opts,answer,explain],i)=>{const fs=document.createElement('fieldset');fs.className='mock-question';const lg=document.createElement('legend');lg.textContent=(i+1)+'. '+question;fs.append(lg);opts.forEach((option,j)=>{const l=document.createElement('label');l.className='mock-option';const inp=document.createElement('input');inp.type='radio';inp.name='daily-'+i;inp.value=j;l.append(inp,document.createTextNode(' '+option));fs.append(l)});const feedback=document.createElement('p');feedback.className='mock-feedback';feedback.hidden=true;fs.append(feedback);root.append(fs)});form.onsubmit=ev=>{ev.preventDefault();let score=0;const fields=Array.from(root.querySelectorAll('fieldset'));fields.forEach((fs,i)=>{const chosen=fs.querySelector('input:checked'),[,opts,answer,explain]=selected[i],ok=chosen&&Number(chosen.value)===answer;if(ok)score++;const fb=fs.querySelector('.mock-feedback');fb.hidden=false;fb.textContent=(ok?'Correct. ':chosen?'Incorrect. ':'Unanswered. ')+'Answer: '+opts[answer]+'. '+explain;fs.querySelectorAll('input').forEach(x=>x.disabled=true)});const h=validHistory();h[today]=Math.max(Number(h[today])||0,score);const keys=Object.keys(h).sort().slice(-365);const saved=put('eh360-quiz-history',Object.fromEntries(keys.map(k=>[k,h[k]])));const out=q('#quiz-result');out.hidden=false;out.textContent='Score: '+score+' / 10'+(saved?' · Best score for today saved.':' · Browser storage unavailable.');form.querySelector('button').disabled=true;out.scrollIntoView({block:'nearest'})}}
const plan=q('#plan-form');if(plan){const h=validHistory(),keys=Object.keys(h).filter(k=>/^\d{4}-\d{2}-\d{2}$/.test(k)).sort();q('#stat-days').textContent=keys.length;q('#stat-best').textContent=keys.length?Math.max(...keys.map(k=>Number(h[k])||0))+' / 10':'—';const bookmarks=get('eh360-saved',[]);q('#stat-saved').textContent=Array.isArray(bookmarks)?bookmarks.length:0;q('#history-empty').hidden=keys.length>0;keys.slice(-7).reverse().forEach(k=>{const li=document.createElement('li');li.textContent=k+' — '+(Number(h[k])||0)+' / 10';q('#quiz-history').append(li)});const old=get('eh360-study-plan',{})||{};q('#plan-name').value=old.name||'';q('#plan-date').value=old.date||'';q('#plan-minutes').value=old.minutes||60;function describe(v){const remaining=v.date?Math.floor(Date.parse(v.date+'T00:00:00Z')/86400000)-day:NaN;return (v.name?v.name+' · ':'')+(Number.isFinite(remaining)?(remaining<0?'Target date passed':remaining===0?'Target date is today':remaining+' days to target date')+' · ':'')+(v.minutes||60)+' minutes per day'}if(old.name||old.date)q('#plan-message').textContent=describe(old);plan.onsubmit=ev=>{ev.preventDefault();const v={name:q('#plan-name').value.trim(),date:q('#plan-date').value,minutes:Number(q('#plan-minutes').value)};const saved=put('eh360-study-plan',v);q('#plan-message').textContent=(saved?'Saved on this device. ':'Browser storage unavailable. ')+describe(v)};const checks=qa('#study-checklist input');const check=get('eh360-study-checks',{})||{};checks.forEach(x=>{x.checked=check.date===today&&Array.isArray(check.items)&&check.items.includes(x.value);if(x.value==='quiz'&&Object.hasOwn(h,today))x.checked=true});function sync(){const items=checks.filter(x=>x.checked).map(x=>x.value);const ok=put('eh360-study-checks',{date:today,items});q('#check-progress').textContent=items.length+' / '+checks.length+' completed today'+(ok?'':' · Storage unavailable')};checks.forEach(x=>x.onchange=sync);sync()}
})();"""
