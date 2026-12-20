"""Source-checked recruitment and legislative tracker. No paid services."""
import html, json, re
from datetime import datetime, date, timedelta, timezone
from urllib.parse import urlparse
PAGES=[('judiciary-vacancies.html','Judiciary Vacancies'),('exam-calendar.html','Exam Calendar'),('legal-jobs.html','Legal Jobs'),('amendments.html','Amendments')]
E=lambda s:html.escape(str(s or ''),quote=True)
HC='https://hcservices.ecourts.gov.in/hcservices/static_pages_for_HC/static/highcourts.php'
PSC='https://www.upsc.gov.in/state-public-service-commissions/'
# Jurisdiction coverage and official links from the eCourts and UPSC directories.
STATES=[
('Andaman and Nicobar Islands','calcuttahighcourt.gov.in',''),('Andhra Pradesh','aphc.gov.in','psc.ap.gov.in'),('Arunachal Pradesh','ghconline.gov.in','appsc.gov.in'),('Assam','ghconline.gov.in','apsc.nic.in'),('Bihar','patnahighcourt.gov.in','bpsc.bihar.gov.in'),('Chandigarh','highcourtchd.gov.in',''),('Chhattisgarh','highcourt.cg.gov.in','psc.cg.gov.in'),('Dadra and Nagar Haveli and Daman and Diu','bombayhighcourt.gov.in',''),('Delhi','delhihighcourt.nic.in',''),('Goa','bombayhighcourt.gov.in','gpsc.goa.gov.in'),('Gujarat','gujarathighcourt.nic.in','gpsc.gujarat.gov.in'),('Haryana','highcourtchd.gov.in','hpsc.gov.in'),('Himachal Pradesh','highcourt.hp.gov.in','hppsc.hp.gov.in'),('Jammu and Kashmir','jkhighcourt.nic.in','jkpsc.nic.in'),('Jharkhand','jharkhandhighcourt.nic.in','www.jpsc.gov.in'),('Karnataka','judiciary.karnataka.gov.in','kpsc.kar.nic.in'),('Kerala','highcourt.kerala.gov.in','www.keralapsc.gov.in'),('Ladakh','jkhighcourt.nic.in',''),('Lakshadweep','highcourt.kerala.gov.in',''),('Madhya Pradesh','mphc.gov.in','mppsc.mp.gov.in'),('Maharashtra','bombayhighcourt.gov.in','mpsc.gov.in'),('Manipur','hcmimphal.nic.in','mpscmanipur.gov.in'),('Meghalaya','meghalayahighcourt.nic.in','mpsc.meghalaya.gov.in'),('Mizoram','ghconline.gov.in','mpsc.mizoram.gov.in'),('Nagaland','ghconline.gov.in','npsc.nagaland.gov.in'),('Odisha','www.orissahighcourt.nic.in','www.opsc.gov.in'),('Puducherry','hcmadras.tn.gov.in',''),('Punjab','highcourtchd.gov.in','www.ppsc.gov.in'),('Rajasthan','hcraj.nic.in','rpsc.rajasthan.gov.in'),('Sikkim','hcs.gov.in','spsc.sikkim.gov.in'),('Tamil Nadu','hcmadras.tn.gov.in','www.tnpsc.gov.in'),('Telangana','tshc.gov.in','www.tgpsc.gov.in'),('Tripura','thc.nic.in','tpsc.tripura.gov.in'),('Uttar Pradesh','www.allahabadhighcourt.in','uppsc.up.nic.in'),('Uttarakhand','highcourtofuttarakhand.gov.in','psc.uk.gov.in'),('West Bengal','calcuttahighcourt.gov.in','psc.wb.gov.in')]
HOSTS={v for _,h,p in STATES for v in (h,p) if v}|{'www.legalaffairs.gov.in','legalaffairs.gov.in','egazette.gov.in','www.egazette.gov.in','www.sci.gov.in','sci.gov.in','www.indiacode.nic.in','hckrecruitment.keralacourts.in','cdnbbsr.s3waas.gov.in','southtripura.dcourts.gov.in','upsc.gov.in','www.upsc.gov.in','cms.upsc.gov.in','upsconline.nic.in'}
def safe(u):
    try:
        p=urlparse(u)
        return p.scheme=='https' and not p.username and not p.password and (p.hostname or '') in HOSTS
    except (ValueError,TypeError): return False
def link(u,label):
    return '<a class="source-link" href="'+E(u)+'" rel="noopener noreferrer">'+E(label)+'</a>' if safe(u) else ''
def day(v):
    try: return date.fromisoformat(v)
    except (ValueError,TypeError): return None
def today(): return datetime.now(timezone(timedelta(hours=5,minutes=30))).date()
def load():
    with open('data/recruitment.json',encoding='utf8') as f: data=json.load(f)
    def valid(row):
        return isinstance(row,dict) and re.fullmatch(r'[a-z0-9-]+',str(row.get('id',''))) and row.get('title') and safe(row.get('source')) and day(row.get('verified'))
    return ([r for r in data.get('recruitments',[]) if valid(r) and r.get('kind') in ('judiciary','job') and r.get('state') in [s[0] for s in STATES]+['All India']], [r for r in data.get('amendments',[]) if valid(r) and day(r.get('date'))])
def status(r):
    t=today(); d=day(r.get('deadline')); start=day(r.get('start'))
    if r.get('application_status') in ('cancelled','closed','suspended'): return r['application_status'].title()
    if d and d<t:return 'Closed'
    if start and start>t:return 'Upcoming'
    if not d or not start:return 'Check official notice'
    return 'Closing today' if d==t else ('Closing soon' if (d-t).days<=3 else 'Open')
def nav():
    return '<div class="career-nav">'+''.join(f'<a href="/{p}">{E(n)}</a>' for p,n in PAGES)+'</div>'
def home():
    return '<article class="career-home"><h2>Judiciary & Legal Career Updates</h2><p>State-wise recruitment, application deadlines, official notices and legislative changes.</p>'+nav()+'</article>'
def filters(states=True):
    return '<div class="tools career-tools"><label class="search-wrap"><input type="search" class="career-query" placeholder="Search title, state or authority" aria-label="Search notices"></label>'+('<select class="career-state" aria-label="State or union territory"><option value="">All locations</option>'+''.join('<option>'+E(s)+'</option>' for s in ['All India']+[r[0] for r in STATES])+'</select><select class="career-status" aria-label="Application status"><option value="">All statuses</option><option value="active">Open / closing soon</option><option>Closed</option><option>Upcoming</option><option>Check official notice</option><option>Cancelled</option><option>Suspended</option></select>' if states else '')+'</div><output class="career-count" aria-live="polite"></output><p class="career-empty empty" hidden>No matching verified records. Check official directories below.</p>'
def listing(r):
    stat=status(r); fields=[('Notice number','notice_number'),('Notice date','notice_date'),('Vacancies','vacancies'),('Eligibility','eligibility'),('Age','age'),('Fee','fee'),('Application starts','start'),('Application deadline','deadline')]
    details=''.join('<dt>'+E(label)+'</dt><dd>'+E(r.get(key) or 'See official notice')+'</dd>' for label,key in fields)
    events=''.join('<li>'+E(x.get('date'))+' — '+E(x.get('label'))+'</li>' for x in r.get('events',[]) if isinstance(x,dict) and day(x.get('date')))
    return f'<article class="career-item" data-state="{E(r["state"])}" data-status="{E(stat)}" data-career-start="{E(r.get("start"))}" data-career-deadline="{E(r.get("deadline"))}" data-fixed="{E(r.get("application_status"))}"><div class="card-top"><span class="category">{E(r["state"])}</span><strong class="career-badge">{E(stat)}</strong></div><h2>{E(r["title"])}</h2><small>{E(r.get("authority"))} · Verified {E(r["verified"])}</small><p>{E(r.get("summary"))}</p><dl class="career-details">{details}</dl>'+ ('<h3>Other milestones</h3><ul>'+events+'</ul>' if events else '')+f'<p class="career-countdown" aria-live="polite"></p><p>{link(r["source"],"Official notice")} &nbsp; {link(r.get("apply"),"Recruitment portal / apply")}</p></article>'
def directory():
    return '<h2>Official sources — all states and UTs</h2><p>Directory coverage does not mean every authority has been checked today. Not all state PSCs recruit judges; check the relevant High Court and commission.</p><p><a href="'+HC+'">eCourts High Court directory</a> · <a href="'+PSC+'">UPSC State PSC directory</a></p><div class="career-directory">'+''.join(f'<article><h3>{E(s)}</h3>{link("https://"+h,"High Court")}'+(' · '+link("https://"+p,"State PSC") if p else '')+'</article>' for s,h,p in STATES)+'</div>'
def add_pages(page):
    jobs,amends=load()
    jobs=sorted(jobs,key=lambda r:(r.get('notice_date',''),r['id']),reverse=True)
    advice='<p>Independent educational tracker. Dates are in Indian time; verify eligibility, exact closing hour, amendments and extensions in the official notice. Applications and payments are made only on the recruiting authority’s own portal.</p>'
    for kind,path,title in [('judiciary','judiciary-vacancies.html','All India Judiciary Vacancy Tracker'),('job','legal-jobs.html','Legal Jobs & Law Clerk Recruitment')]:
        rows=[r for r in jobs if r['kind']==kind]
        body=f'<h1>{title}</h1>'+nav()+advice+filters()+'<section class="career-list cards">'+''.join(listing(r) for r in rows)+'</section>'
        if kind=='judiciary':body+=directory()
        else:body+='<h2>More official opportunities</h2><p>'+link('https://www.sci.gov.in/recruitments/','Supreme Court recruitment')+' · '+link('https://www.legalaffairs.gov.in/offerings/vacancies?page=1','Department of Legal Affairs vacancies')+' · <a href="/intern.html">Internships</a> · <a href="/judiciary-vacancies.html">State recruitment directory</a></p>'
        page(path,title+' | Exam Headlines 360', 'Official recruitment notices, deadlines and application portals.',body)
    events=[]
    for r in jobs:
        for field,label in [('start','Applications begin'),('deadline','Application deadline')]:
            if day(r.get(field)): events.append((r[field],label,r))
        for event in r.get('events',[]):
            if isinstance(event,dict) and day(event.get('date')):events.append((event['date'],event.get('label','Official milestone'),r))
    calendar=''.join(f'<article class="career-event" data-date="{E(d)}"><span class="category">{E(d)}</span><h2>{E(label)} — {E(r["title"])}</h2><small>{E(r["state"])}</small><p>{link(r["source"],"Official notice")}</p></article>' for d,label,r in sorted(events,key=lambda x:x[0]) if day(d)>=today())
    page('exam-calendar.html','Exam and Recruitment Calendar | Exam Headlines 360','Upcoming verified application, correction, exam and other dates.','<h1>Exam & Recruitment Calendar</h1>'+nav()+advice+'<h2>Upcoming milestones</h2><div class="career-calendar">'+(calendar or '<p>No upcoming verified dates recorded yet.</p>')+'</div><p><a href="https://www.upsc.gov.in/">UPSC examination calendar and official notices</a></p>')
    cards=[]
    for r in sorted(amends,key=lambda x:x['date'],reverse=True):
        cards.append(f'<article class="career-item"><span class="category">{E(r.get("status"))}</span><h2>{E(r["title"])}</h2><small>Published {E(r["date"])} · Verified {E(r["verified"])}</small><p>{E(r.get("summary"))}</p><p>Commencement: {E(r.get("commencement") or "Verify separately")}</p><p>{link(r["source"],"Official text")} &nbsp; {link(r.get("commencement_source"),"Commencement notification")}</p></article>')
    page('amendments.html','Legal Amendment Tracker | Exam Headlines 360','Track published Indian legal amendments and commencement notices.','<h1>Legal Amendment Tracker</h1>'+nav()+'<p>Publication and commencement are different. This tracker is selective; always consult the latest official text and commencement notifications. It does not automatically rewrite Bare Acts.</p>'+filters(False)+'<section class="career-list cards">'+''.join(cards)+'</section><p>'+link('https://egazette.gov.in/','Gazette of India')+' · '+link('https://www.indiacode.nic.in/','India Code')+' · <a href="/bare-acts.html">Bare Acts Library</a></p>')
CSS=""".career-nav{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0 18px}.career-nav a{background:var(--surface2);border:1px solid var(--line);padding:8px 12px;border-radius:9px;font-weight:700;text-decoration:none}.career-home{border-left:4px solid var(--accent)}.career-query{padding:10px 0;width:100%;border:0;background:transparent}.career-details{display:grid;grid-template-columns:minmax(95px,1fr) 2fr;gap:6px 12px;font-size:14px}.career-details dt{color:var(--muted);font-weight:650}.career-details dd{margin:0}.career-badge{font-size:12px;color:var(--muted)}.career-item[data-status="Open"] .career-badge,.career-item[data-status^="Closing"] .career-badge{color:var(--good)}.career-directory{display:grid;grid-template-columns:repeat(auto-fit,minmax(205px,1fr));gap:10px}.career-directory article{margin:0;padding:15px}.career-directory h3{font-size:16px;margin:0 0 6px}.career-countdown{font-weight:700;color:var(--blue)}.career-count{display:block;margin-bottom:12px;color:var(--muted)}"""
JS="""(()=>{const box=document.querySelector('.career-list');const tz='Asia/Kolkata';const parts=new Intl.DateTimeFormat('en-CA',{timeZone:tz,year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(new Date());const get=t=>parts.find(p=>p.type===t).value;const today=get('year')+'-'+get('month')+'-'+get('day');document.querySelectorAll('.career-event').forEach(a=>a.hidden=a.dataset.date<today);if(!box)return;const rows=[...box.querySelectorAll('.career-item')],q=document.querySelector('.career-query'),state=document.querySelector('.career-state'),status=document.querySelector('.career-status');rows.forEach(a=>{if(!a.dataset.status)return;const deadline=a.dataset.careerDeadline,start=a.dataset.careerStart,fixed=a.dataset.fixed;let s='Check official notice';if(['cancelled','closed','suspended'].includes(fixed))s=fixed[0].toUpperCase()+fixed.slice(1);else if(deadline&&deadline<today)s='Closed';else if(start&&start>today)s='Upcoming';else if(start&&deadline){const days=Math.round((Date.parse(deadline)-Date.parse(today))/86400000);s=days===0?'Closing today':days<=3?'Closing soon':'Open';a.querySelector('.career-countdown').textContent=days===0?'Closes today — verify exact time':days+' calendar days until application deadline';}a.dataset.status=s;a.querySelector('.career-badge').textContent=s});function filter(){let count=0;rows.forEach(a=>{const st=status?status.value:'';a.hidden=!!((q&&q.value&&!a.textContent.toLowerCase().includes(q.value.toLowerCase()))||(state&&state.value&&state.value!==a.dataset.state)||(st&&(st==='active'?!(a.dataset.status==='Open'||a.dataset.status.startsWith('Closing')):st!==a.dataset.status)));if(!a.hidden)count++});document.querySelector('.career-count').textContent=count+' verified record'+(count===1?'':'s');document.querySelector('.career-empty').hidden=count>0}for(const input of [q,state,status])if(input)input.addEventListener('input',filter);filter()})();"""
