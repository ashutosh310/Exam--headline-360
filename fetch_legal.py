"""Fetch public notices and official judgment links; no API keys or paid services.
Never infer a holding, eligibility, application status or deadline from a headline.
"""
import datetime as dt
import hashlib
import json
import re
import sys
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit, parse_qs

TODAY = dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30))).date()
class Links(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links, self.href, self.words = [], None, []
    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            self.href = dict(attrs).get('href')
            self.words = []
    def handle_data(self, data):
        if self.href is not None:
            self.words.append(data)
    def handle_endtag(self, tag):
        if tag == 'a' and self.href is not None:
            self.links.append((self.href, ' '.join(' '.join(self.words).split())))
            self.href = None

def links(url):
    req=urllib.request.Request(url,headers={'User-Agent':'ExamHeadlines360 public notice reader/1.0'})
    with urllib.request.urlopen(req,timeout=25) as response:
        if urlsplit(response.geturl()).scheme!='https':
            raise ValueError('Non-HTTPS redirect')
        raw=response.read(4000000)
    parser=Links()
    parser.feed(raw.decode('utf-8', errors='replace'))
    return [(urljoin(url,h),t) for h,t in parser.links if t]

def load(path):
    return {p['id']:p for p in json.loads(Path(path).read_text(encoding='utf-8'))}
def save(path, records, prioritize_published=False):
    data=sorted(records.values(), key=lambda p:(
        prioritize_published and p.get('status')=='published', p['date']
    ),reverse=True)[:500]
    Path(path).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def safe(t):
    return not re.search(r'\b[A-Z]{5}\d{4}[A-Z]\b|\b\d{10,}\b|[\w.+-]+@[\w.-]+\.[a-z]{2,}|\b(?:POCSO|rape|sexual assault|victim|minor child)\b',t,re.I)
def sc():
    path='data/supreme-court.json'
    rows=load(path)
    found=0
    for source in ('https://www.sci.gov.in/latest-judgements/','https://www.sci.gov.in/'):
        try:
            for href,title in links(source):
                u=urlsplit(href)
                q=parse_qs(u.query)
                if u.scheme!='https' or u.hostname not in ('www.sci.gov.in','sci.gov.in','api.sci.gov.in') or u.path.rstrip('/')!='/view-pdf' or q.get('type')!=['j']:
                    continue
                diary=q.get('diary_no',[''])[0]
                date=q.get('order_date',[''])[0]
                if not re.fullmatch(r'\d{5,12}',diary): continue
                try: day=dt.date.fromisoformat(date)
                except ValueError: continue
                if day>TODAY: continue
                key='sc-'+diary+'-'+day.strftime('%Y%m%d')
                found+=1
                if key in rows: continue
                # Only publish case names when the anchor explicitly describes a case.
                name=re.split(r'\s+-\s+(?:[A-Z][A-Z.() ]* No\.|Diary Number)',title, maxsplit=1)[0].strip()
                if not re.search(r'\b(?:VS\.?|VERSUS|V\.)\s',name,re.I) or not safe(name) or len(name)>240:
                    name='Supreme Court judgment — diary '+diary
                rows[key]=dict(id=key,cat='sc',title=name,date=date,body='Official judgment link, automatically indexed from the Supreme Court website. The holding has not been independently reviewed; read the full judgment.',link=href,source='Supreme Court of India',status='published',verified_on=str(TODAY))
        except Exception as ex: print('SC source failed:',type(ex).__name__,source)
    if not found: print('::warning::No judgment links extracted; retained existing records.')
    else: print('Judgment links found:',found);save(path,rows)
    return bool(found)

SOURCES=[
('National Legal Services Authority','https://nalsa.gov.in/'),
('Law Commission of India','https://lawcommissionofindia.nic.in/notice-category/whats-new/'),
('PRS Legislative Research','https://prsindia.org/careers/opportunities-at-prs'),
('National Human Rights Commission','https://nhrc.nic.in/whats-new'),
('Department of Legal Affairs','https://www.legalaffairs.gov.in/'),
]
def internships():
    path='data/internships.json'
    rows=load(path)
    ok=0
    seen={p.get('link') for p in rows.values()}
    for org,source in SOURCES:
        try:
            items=links(source)
            if not items: raise ValueError('No links')
            ok+=1
            for href,title in items:
                u=urlsplit(href)
                if u.scheme!='https' or u.hostname!=urlsplit(source).hostname or href in seen: continue
                if not re.search(r'\binternship[s]?\b',title,re.I) or len(title)<20 or len(title)>220 or not safe(title): continue
                if re.search(r'\b(?:selected|selection list|result|cancelled|cancellation|certificate|shortlisted|merit list)\b',title,re.I): continue
                if not re.search(r'\b(?:notice|application|programme|program|scheme|invitation|opportunit)',title,re.I): continue
                key='intern-notice-'+hashlib.sha256(href.encode()).hexdigest()[:16]
                if key in rows: continue
                rows[key]=dict(id=key,cat='intern',title=title,date=str(TODAY),body='Automatically discovered official internship notice; application availability and deadline must be confirmed from the source.',status='draft',source=org,link=href,deadline=None,application_status='unverified')
                seen.add(href)
        except Exception as ex: print('Internship source failed:',type(ex).__name__,org)
    if ok: save(path,rows,prioritize_published=True)
    else: print('::warning::All internship sources failed; retained existing notices.')
    print('Internship sources reached:',ok,'of',len(SOURCES))
    return bool(ok)
if __name__=='__main__':
    sc_ok=sc()
    intern_ok=internships()
    if not sc_ok and not intern_ok: sys.exit('No source could be extracted')
