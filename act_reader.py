"""Generate in-site reader pages from official, machine-readable legal texts."""
import datetime, html, json, re, subprocess, tempfile, urllib.request
from pathlib import Path
from urllib.parse import urlparse

HOSTS={'www.indiacode.nic.in','upload.indiacode.nic.in','indiacode.nic.in','indiacode.gov.in','www.indiacode.gov.in','www.legislative.gov.in','legislative.gov.in'}
def esc(x): return html.escape(str(x),quote=True)
def key(act): return 'act-'+re.sub(r'[^a-z0-9]+','-',act['title'].lower()).strip('-')
def allowed(url):
    u=urlparse(url)
    return u.scheme=='https' and u.hostname in HOSTS and not u.username and not u.password
class Redirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        if not allowed(newurl): raise ValueError('Unexpected redirect host')
        return super().redirect_request(req,fp,code,msg,headers,newurl)
def extract():
    target=Path('data/act-text'); target.mkdir(exist_ok=True)
    opener=urllib.request.build_opener(Redirect())
    acts=json.loads(Path('data/bare-acts.json').read_text(encoding='utf-8'))
    success=0
    for act in acts:
        try:
            if not allowed(act['url']): raise ValueError('Source not allowed')
            req=urllib.request.Request(act['url'],headers={'User-Agent':'ExamHeadlines360 legal study reader/1.0','Accept':'application/pdf'})
            with opener.open(req,timeout=25) as response:
                if not allowed(response.geturl()): raise ValueError('Unexpected final host')
                raw=response.read(24*1024*1024+1)
            if not raw.startswith(b'%PDF-') or len(raw)>24*1024*1024: raise ValueError('Not a permitted PDF')
            with tempfile.TemporaryDirectory() as td:
                f=Path(td)/'source.pdf';f.write_bytes(raw)
                result=subprocess.run(['pdftotext','-layout','-enc','UTF-8',str(f),'-'],capture_output=True,timeout=40,check=True)
            pages=[p.strip() for p in result.stdout.decode('utf-8',errors='replace').split('\f')]
            while pages and not pages[-1]:pages.pop()
            if not pages or sum(len(p) for p in pages)<300 or len(result.stdout)>6*1024*1024:raise ValueError('Text unavailable or too large')
            # Avoid publishing an unrelated PDF or a mostly scanned document.
            expected=[w for w in re.findall(r'[a-z]+',act['title'].lower()) if w not in ('the','of','and','act','india','indian','code','for','to','in','from')]
            first=' '.join(pages[:4]).lower()
            if expected and not all(w in first for w in expected[:3]):raise ValueError('Title check failed')
            if sum(bool(p.strip()) for p in pages)<len(pages)*0.8:raise ValueError('Too many scanned pages')
            record={'source':act['url'],'title':act['title'],'pages':pages}
            dest=target/(key(act)+'.json')
            data=json.dumps(record,ensure_ascii=False,separators=(',',':'))+'\n'
            if not dest.exists() or dest.read_text(encoding='utf-8')!=data:dest.write_text(data,encoding='utf-8')
            success+=1;print('Extracted:',act['title'],len(pages),'pages')
        except Exception as exc:print('::warning::Text unavailable for '+act['title']+' ('+type(exc).__name__+'); retained existing text if present.')
    print(f'Extracted {success} of {len(acts)} acts.')
    if not success:raise SystemExit('No official legal text could be extracted.')

def reader(act):
    title=act['title'];source=act['url'];k=key(act)
    intro=(f'<h1>{esc(title)}</h1><p><a href="/bare-acts.html">← Back to Bare Acts</a> · <a href="{esc(source)}" target="_blank" rel="noopener noreferrer">Official source ↗</a></p>'
           f'<section class="reader-intro"><strong>Study guide · {esc(act["group"])}</strong><p>For revision, identify the scope and definitions first, then read the substantive provisions, exceptions and schedules together. Compare relevant amendments and commencement dates against the official source. This reading aid is not an authoritative legal edition.</p></section>')
    file=Path('data/act-text')/(k+'.json');pages=[]
    try:
        data=json.loads(file.read_text(encoding='utf-8'))
        if data.get('source')==source and data.get('title')==title and isinstance(data.get('pages'),list):
            pages=[p if isinstance(p,str) else '' for p in data['pages']]
    except (OSError,ValueError,TypeError):pass
    if pages:
        content=''.join(f'<section class="reader-page" data-page="{i+1}"><h2>Source page {i+1}</h2><pre>{esc(p) if p.strip() else "No machine-readable text on this source page; consult the official document."}</pre></section>' for i,p in enumerate(pages))
        return intro+f'<p class="reader-warn">Text extracted from the official PDF; line breaks, footnotes, tables or scanned pages may be imperfect. Verify the original before citing.</p><div class="reader-toolbar"><label>Find in this Act <input id="act-search" type="search" placeholder="Section number or keyword"></label><button id="act-find-next" type="button">Next match</button><button id="act-clear" type="button">Clear</button><span id="act-matches" aria-live="polite"></span><div class="reader-nav"><button id="act-prev" type="button">← Previous</button><label>Page <input id="act-page" type="number" min="1" max="{len(pages)}" value="1"></label><span>of {len(pages)}</span><button id="act-next" type="button">Next →</button><button id="act-smaller" type="button" aria-label="Smaller text">A−</button><button id="act-larger" type="button" aria-label="Larger text">A+</button><button id="act-save-page" type="button">Save place</button><span id="act-status" role="status"></span></div></div><div class="reader-document" id="act-reader" data-act-key="{esc(k)}">'+content+'</div>'
    return intro+f'<p class="reader-warn">Searchable text is being prepared or is unavailable for this document. Read the official version inside this page when your browser supports embedded documents. If the official host blocks embedding, use the source link above.</p><div class="reader-toolbar"><label>PDF page <input id="pdf-page" type="number" min="1" value="1"></label><button id="pdf-prev" type="button">← Previous</button><button id="pdf-next" type="button">Next →</button><button id="pdf-open" type="button">Go to page</button></div><iframe id="act-embed" class="act-embed" title="{esc(title)} official document" src="{esc(source)}#page=1" loading="lazy" referrerpolicy="no-referrer"></iframe>'

CSS=""" .reader-intro,.reader-toolbar,.reader-document{border:1px solid var(--line);border-radius:13px;padding:18px;background:var(--surface);margin:18px 0}.reader-intro p,.reader-warn{color:var(--muted);font-size:14px;margin:8px 0}.reader-toolbar{display:flex;flex-wrap:wrap;align-items:center;gap:10px;position:sticky;top:105px;z-index:5;box-shadow:var(--shadow)}.reader-toolbar label{display:flex;align-items:center;gap:7px;font-size:14px;font-weight:650;flex-wrap:wrap}.reader-toolbar input,.reader-toolbar button{border:1px solid var(--line);background:var(--bg);color:var(--text);border-radius:8px;padding:8px 10px;font:inherit;font-size:14px}.reader-toolbar input[type=number]{width:75px}.reader-toolbar input[type=search]{width:min(260px,100%)}.reader-nav{display:flex;align-items:center;flex-wrap:wrap;gap:8px;flex-basis:100%;font-size:14px}.reader-document{max-width:900px;margin:18px auto}.reader-page pre{white-space:pre-wrap;overflow-wrap:anywhere;font:inherit;font-size:var(--reader-size,17px);line-height:1.75;tab-size:4}.reader-page mark{background:#f1ce6a;color:#17233b;border-radius:3px}.act-embed{width:100%;height:75vh;border:1px solid var(--line);border-radius:12px;background:var(--surface)}.reader-link{display:inline-block;background:var(--surface2);border:1px solid var(--line);border-radius:8px;padding:9px 13px;color:var(--blue);font-weight:750;text-decoration:none}.reader-link:hover{border-color:var(--blue)}@media(max-width:720px){.reader-toolbar{position:static;padding:12px}.reader-toolbar label{flex-basis:100%}.reader-document{padding:13px}.reader-page pre{font-size:var(--reader-size,15px)}}"""
JS="""(()=>{const q=s=>document.querySelector(s),root=q('#act-reader'),frame=q('#act-embed');if(frame){const field=q('#pdf-page'),base=frame.getAttribute('src').split('#')[0];function go(n){n=Math.max(1,Math.floor(Number(n)||1));field.value=n;frame.src=base+'#page='+n}q('#pdf-prev').onclick=()=>go(+field.value-1);q('#pdf-next').onclick=()=>go(+field.value+1);q('#pdf-open').onclick=()=>go(field.value);field.onkeydown=e=>{if(e.key==='Enter')go(field.value)}}if(!root)return;const pages=Array.from(root.querySelectorAll('.reader-page')),texts=pages.map(p=>p.querySelector('pre').textContent),field=q('#act-page'),search=q('#act-search'),matchesLabel=q('#act-matches'),status=q('#act-status');let index=0,size=17,matched=[],query='';function render(){pages.forEach((p,j)=>p.hidden=j!==index);const pre=pages[index].querySelector('pre'),text=texts[index];pre.replaceChildren();if(query){const lower=text.toLowerCase();let pos=0,hit=lower.indexOf(query);while(hit!==-1){pre.append(document.createTextNode(text.slice(pos,hit)));const mark=document.createElement('mark');mark.textContent=text.slice(hit,hit+query.length);pre.append(mark);pos=hit+query.length;hit=lower.indexOf(query,pos)}pre.append(document.createTextNode(text.slice(pos)))}else pre.textContent=text;field.value=index+1;q('#act-prev').disabled=index===0;q('#act-next').disabled=index===pages.length-1;root.style.setProperty('--reader-size',size+'px')}function go(n){index=Math.max(0,Math.min(pages.length-1,Math.floor(Number(n)||0)));render()}try{let v=Number(localStorage.getItem('eh360-reader-'+root.dataset.actKey));if(v>0)index=Math.min(v-1,pages.length-1)}catch(e){}q('#act-prev').onclick=()=>go(index-1);q('#act-next').onclick=()=>go(index+1);field.onchange=()=>go(+field.value-1);field.onkeydown=e=>{if(e.key==='Enter')go(+field.value-1)};q('#act-smaller').onclick=()=>{size=Math.max(13,size-2);render()};q('#act-larger').onclick=()=>{size=Math.min(31,size+2);render()};q('#act-save-page').onclick=()=>{try{localStorage.setItem('eh360-reader-'+root.dataset.actKey,index+1);status.textContent='Saved page '+(index+1)+' on this device'}catch(e){status.textContent='Browser storage unavailable'}};function find(){query=search.value.trim().toLowerCase();matched=[];if(query){texts.forEach((x,i)=>{if(x.toLowerCase().includes(query))matched.push(i)});matchesLabel.textContent=matched.length+' matching pages';if(matched.length)index=matched.includes(index)?index:matched[0]}else matchesLabel.textContent='';render()}search.oninput=find;q('#act-find-next').onclick=()=>{if(!matched.length)return;let n=matched.find(x=>x>index);go(n===undefined?matched[0]:n)};q('#act-clear').onclick=()=>{search.value='';find();search.focus()};render()})();"""
if __name__=='__main__':extract()
