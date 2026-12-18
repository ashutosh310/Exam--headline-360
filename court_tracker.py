"""Read-only public court board viewer; official live data, no fake records."""
import html

def e(s):
    return html.escape(s,quote=True)

def pair(en,hi):
    return f'<span class="court-en" lang="en">{e(en)}</span><span class="court-hi" lang="hi">{e(hi)}</span>'

NAV_LABEL=pair("Live Court Tracker","लाइव न्यायालय ट्रैकर")
CSS=r"""
.court-hi{display:none}html[data-ui-language=hi] .court-en{display:none}html[data-ui-language=hi] .court-hi{display:inline}
.court-hub{margin:16px 0 24px;padding:20px;border:1px solid var(--line);border-radius:16px;background:var(--surface);display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px}
.court-hub h2{font-size:20px;margin:0 0 5px}.court-hub p{margin:0;color:var(--muted)}.court-tabs{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0}.court-tabs button{flex:1;min-width:150px;text-align:center;border:1px solid var(--line);border-radius:10px;padding:12px;background:var(--surface);color:var(--text);font-weight:700;cursor:pointer}.court-tabs [aria-pressed=true]{background:var(--blue);color:white;border-color:var(--blue)}.court-source{border:1px solid var(--line);border-radius:14px;padding:16px;margin:12px 0;background:var(--surface)}.court-source h2{font-size:19px;margin:0 0 7px}.court-source p{color:var(--muted);margin:4px 0 12px}.court-source-links{display:flex;flex-wrap:wrap;gap:8px}.court-source-links a{color:var(--blue);padding:8px 12px;border:1px solid var(--line);border-radius:8px;font-size:14px;text-decoration:none;font-weight:650}.court-source-links a:hover{border-color:var(--blue)}
.court-controls{display:flex;align-items:center;flex-wrap:wrap;gap:10px;margin:20px 0 12px}.court-controls input[type=search]{flex:1;min-width:min(100%,240px);padding:10px 12px;border:1px solid var(--line);border-radius:9px;color:var(--text);background:var(--surface)}.court-controls button{padding:10px 15px;font-weight:700;border:1px solid var(--line);border-radius:9px;background:var(--surface);color:var(--blue);cursor:pointer}.court-controls button:disabled{opacity:.55;cursor:wait}.court-controls label{display:flex;align-items:center;gap:6px;font-size:14px}.court-status{font-size:14px;color:var(--muted);padding:10px 12px;border-radius:9px;background:var(--surface2);margin:12px 0}.court-status[data-error=true]{border:1px solid var(--bad);color:var(--text)}
.court-summary{display:flex;gap:10px;flex-wrap:wrap;margin:12px 0}.court-summary>div{flex:1;min-width:120px;border:1px solid var(--line);border-radius:12px;background:var(--surface);padding:12px}.court-summary strong{display:block;font-size:23px;line-height:1.25}.court-summary small{font-size:12px;color:var(--muted)}
.court-table-wrap{overflow:auto;max-height:630px;border:1px solid var(--line);border-radius:12px;background:var(--surface)}.court-table{border-collapse:collapse;width:100%;min-width:760px;font-size:14px;text-align:left}.court-table th,.court-table td{padding:10px 12px;border-bottom:1px solid var(--line);vertical-align:top}.court-table th{position:sticky;top:0;background:var(--surface2);z-index:1;font-size:12px;color:var(--text)}.court-table td:first-child{font-weight:750;white-space:nowrap}.court-table .court-item{font-weight:700;color:var(--blue);white-space:nowrap}.court-table td:nth-child(4){max-width:160px;overflow-wrap:anywhere}.court-table td:nth-child(5){min-width:160px;max-width:310px;overflow-wrap:anywhere}.court-note{display:block;font-size:12px;color:var(--muted);margin-top:5px;max-width:300px}.court-disclaimer{color:var(--muted);font-size:13px;margin-top:16px}.court-empty{padding:16px;color:var(--muted)}#live-courts [hidden]{display:none!important}.court-sources-all a{color:var(--blue)}
@media(max-width:600px){.court-hub{padding:15px}.court-tab button{min-width:120px}.court-controls{align-items:flex-start}.court-controls input[type=search]{flex-basis:100%}.court-table{font-size:13px}.court-table th,.court-table td{padding:9px}.court-summary>div{min-width:90px}.court-source{padding:13px}}
"""
def link(url,en,hi):
    return f'<a href="{e(url)}" target="_blank" rel="noopener noreferrer">{pair(en,hi)} ↗</a>'

def home():
    return '<section class="court-hub"><div><h2>'+NAV_LABEL+'</h2><p>'+pair("See the official courtroom item numbers and case information for the Supreme Court and Delhi High Court.","सुप्रीम कोर्ट और दिल्ली उच्च न्यायालय के आधिकारिक कोर्ट, आइटम नंबर और केस की जानकारी देखें।")+'</p></div><a class="pill-link" href="/live-courts.html">'+pair("Open court tracker →","कोर्ट ट्रैकर खोलें →")+'</a></section>'

def page_body():
    sc='<div class="court-source" id="court-sc-links"><h2>'+pair("Supreme Court of India","भारत का सर्वोच्च न्यायालय")+'</h2><p>'+pair("Official display board. Bench names are not supplied in this feed; verify them in the cause list.","आधिकारिक डिस्प्ले बोर्ड। इस फ़ीड में पीठ के नाम उपलब्ध नहीं हैं; वाद सूची में जाँचें।")+'</p><div class="court-source-links">'+''.join([
        link('https://cdb.sci.gov.in/','Official display board','आधिकारिक डिस्प्ले बोर्ड'),
        link('https://www.sci.gov.in/display-boards/','Alternative display boards','अन्य डिस्प्ले बोर्ड'),
        link('https://www.sci.gov.in/cause-list/','Cause list','वाद सूची'),
        link('https://www.sci.gov.in/case-status-case-no/','Case status','केस की स्थिति'),
        link('https://www.sci.gov.in/live-streaming/','Live hearings','लाइव सुनवाई')])+'</div></div>'
    dh='<div class="court-source" id="court-delhi-links" hidden><h2>'+pair("Delhi High Court","दिल्ली उच्च न्यायालय")+'</h2><p>'+pair("The official court display includes the reported item, judge and publicly listed case details when available.","आधिकारिक कोर्ट डिस्प्ले में उपलब्ध होने पर आइटम, न्यायाधीश और सार्वजनिक केस विवरण दिखाए जाते हैं।")+'</p><div class="court-source-links">'+''.join([
        link('https://delhihighcourt.nic.in/app/physical-display-board','Official display board','आधिकारिक डिस्प्ले बोर्ड'),
        link('https://delhihighcourt.nic.in/app/online-causelist','Cause list','वाद सूची'),
        link('https://delhihighcourt.nic.in/app/get-case-type-status','Case status','केस की स्थिति'),
        link('https://delhihighcourt.nic.in/web/live-streaming','Live hearings','लाइव सुनवाई')])+'</div></div>'
    headers=[("Court","कोर्ट"),("Item no.","आइटम संख्या"),("Judge / bench","न्यायाधीश / पीठ"),("Case number","केस संख्या"),("Case title","केस शीर्षक"),("Board status","बोर्ड की स्थिति")]
    return '<section id="live-courts"><h1>'+NAV_LABEL+'</h1><p>'+pair("View the latest publicly reported court items. Select a court, filter the board, or open the official source for exact status.","नवीनतम सार्वजनिक कोर्ट आइटम देखें। कोर्ट चुनें, बोर्ड खोजें या सही स्थिति के लिए आधिकारिक स्रोत खोलें।")+'</p><div class="court-tabs" role="group" aria-label="Select court"><button type="button" data-court="sc" aria-pressed="true">'+pair("Supreme Court","सुप्रीम कोर्ट")+'</button><button type="button" data-court="delhi" aria-pressed="false">'+pair("Delhi High Court","दिल्ली उच्च न्यायालय")+'</button></div>'+sc+dh+'''
    <div class="court-controls">
      <input id="court-search" type="search" aria-label="Search courtroom, item or case" placeholder="Search courtroom, item or case">
      <button id="court-refresh" type="button">'''+pair("Refresh board","बोर्ड रीफ़्रेश करें")+'''</button>
      <label><input id="court-auto" type="checkbox">'''+pair("Auto-refresh (60 s)","स्वतः रीफ़्रेश (60 सेकंड)")+'''</label>
      <label><input id="court-called" type="checkbox">'''+pair("Items reported only","केवल रिपोर्ट किए गए आइटम")+'''</label>
    </div><div id="court-status" class="court-status" role="status" aria-live="polite">'''+pair("Waiting for the official board…","आधिकारिक बोर्ड की प्रतीक्षा…")+'''</div>
    <div id="court-summary" class="court-summary" hidden><div><strong id="court-total">0</strong><small>'''+pair("Courts shown","दिखाए गए कोर्ट")+'''</small></div><div><strong id="court-report-count">0</strong><small>'''+pair("With reported items","रिपोर्ट किए गए आइटम")+'''</small></div><div><strong id="court-filter-count">0</strong><small>'''+pair("Matching rows","मिलते परिणाम")+'''</small></div></div>
    <div id="court-table-wrap" class="court-table-wrap" hidden><table class="court-table"><thead><tr>'''+''.join('<th scope="col">'+pair(a,b)+'</th>' for a,b in headers)+'''</tr></thead><tbody id="court-rows"></tbody></table></div>
    <p id="court-empty" class="court-empty" hidden></p><noscript>'''+pair("JavaScript is required for the on-site board. The official source links above remain available.","वेबसाइट में बोर्ड देखने के लिए JavaScript आवश्यक है। ऊपर आधिकारिक लिंक उपलब्ध हैं।")+'''</noscript>
    <p class="court-disclaimer">'''+pair("The board can be delayed, incomplete or unavailable. A reported item is not proof that a hearing is currently taking place. Confirm exact court status on the official display board. The website does not record or broadcast hearings.","बोर्ड में देरी हो सकती है या जानकारी अधूरी हो सकती है। रिपोर्ट किया गया आइटम वर्तमान सुनवाई का प्रमाण नहीं है। सही स्थिति आधिकारिक डिस्प्ले बोर्ड से जाँचें। यह वेबसाइट सुनवाई रिकॉर्ड या प्रसारित नहीं करती।")+'''</p>
    <div class="court-sources-all"><h2>'''+pair("Other High Courts","अन्य उच्च न्यायालय")+'''</h2><p>'''+pair("Use eCourts to search by High Court, bench, case number or cause list. Live feeds for other courts are not integrated yet.","उच्च न्यायालय, पीठ, केस संख्या या वाद सूची के लिए ई-कोर्ट्स का उपयोग करें। अन्य कोर्ट की लाइव फ़ीड अभी एकीकृत नहीं है।")+'''</p>'''+link('https://hcservices.ecourts.gov.in/hcservices/','eCourts High Court services','ई-कोर्ट्स उच्च न्यायालय सेवाएँ')+'</div></section>'

JS=r"""
(()=>{const main=document.getElementById('live-courts');if(!main)return;
const $=id=>document.getElementById(id),root=document.documentElement;
const tabs=[...main.querySelectorAll('[data-court]')],search=$('court-search'),refresh=$('court-refresh'),auto=$('court-auto'),called=$('court-called'),status=$('court-status'),tbody=$('court-rows'),wrap=$('court-table-wrap'),summary=$('court-summary'),empty=$('court-empty');
let court='sc',board=null,state='loading',generation=0,controller=null,lastRequest=0;
const hi=()=>root.dataset.uiLanguage==='hi',t=(en,h)=>hi()?h:en;
function fmt(value){try{return new Intl.DateTimeFormat(hi()?'hi-IN':'en-IN',{timeZone:'Asia/Kolkata',dateStyle:'medium',timeStyle:'medium'}).format(new Date(value))}catch{return '—'}}
function setStatus(){
 status.dataset.error=String(state==='error');
 if(state==='loading')status.textContent=t('Loading official court board…','आधिकारिक कोर्ट बोर्ड लोड हो रहा है…');
 else if(state==='error')status.textContent=t('Official data could not be retrieved. Use the official display board above or try refreshing later.','आधिकारिक डेटा नहीं मिल पाया। ऊपर दिए गए बोर्ड का उपयोग करें या बाद में रीफ़्रेश करें।');
 else if(board){status.textContent=t('Retrieved: ','डेटा प्राप्त: ')+fmt(board.fetchedAt)+' IST'+(board.sourceTime?t(' · Source clock: ',' · स्रोत का समय: ')+board.sourceTime:t(' · Source update time not supplied',' · स्रोत का अपडेट समय उपलब्ध नहीं'))+(board.partial?t(' · Partial results',' · आंशिक परिणाम'):'');}
}
function labels(x){return {'not-session':t('Not in session','सत्र में नहीं'),'exhausted':t('Board exhausted','सूची समाप्त'),'reported':t('Item reported','आइटम रिपोर्ट किया गया'),'not-reported':t('No item reported','आइटम रिपोर्ट नहीं हुआ')}[x]||t('Unknown','अज्ञात')}
function render(){
 search.placeholder=t('Search court, item, case or judge','कोर्ट, आइटम, केस या न्यायाधीश खोजें');search.setAttribute('aria-label',search.placeholder);
 setStatus();tbody.replaceChildren();summary.hidden=!board;wrap.hidden=!board;empty.hidden=true;if(!board)return;
 const q=search.value.trim().toLowerCase(),all=board.rows.filter(r=>r&&typeof r==='object'),rows=all.filter(r=>(!called.checked||r.status==='reported')&&[r.court,r.item,r.judge,r.caseNo,r.title,r.note,labels(r.status)].some(v=>String(v||'').toLowerCase().includes(q)));
 $('court-total').textContent=all.length;$('court-report-count').textContent=all.filter(r=>r.status==='reported').length;$('court-filter-count').textContent=rows.length;
 const fragment=document.createDocumentFragment();
 for(const row of rows){const tr=document.createElement('tr');[row.court,row.item,row.judge,row.caseNo,row.title,labels(row.status)].forEach((value,i)=>{const td=document.createElement('td');td.textContent=value||'—';if(i===1)td.className='court-item';if(i===5&&(row.sourceStatus||row.note)){const small=document.createElement('small');small.className='court-note';small.textContent=[row.sourceStatus,row.note].filter(Boolean).join(' · ');td.append(small)}tr.append(td)});fragment.append(tr)}
 tbody.append(fragment);wrap.hidden=rows.length===0;empty.hidden=rows.length!==0;
 if(!rows.length)empty.textContent=all.length?t('No rows match your filters.','आपके फ़िल्टर से कोई परिणाम नहीं मिला।'):t('The official source reported no court rows. Check the official display board.','आधिकारिक स्रोत ने कोई कोर्ट रिकॉर्ड नहीं दिया। आधिकारिक बोर्ड देखें।');
}
async function load(force=false){
 if(!force&&Date.now()-lastRequest<55000)return;lastRequest=Date.now();if(controller)controller.abort();controller=new AbortController();const token=++generation;const selected=court;state='loading';board=null;refresh.disabled=true;render();
 // No page-wide requests: this fetch only runs on the dedicated public court page.
 try{const r=await fetch('/api/court-board?court='+selected,{signal:controller.signal,headers:{Accept:'application/json'}});const d=await r.json();if(token!==generation)return;if(!r.ok||d.ok!==true||d.court!==selected||!Array.isArray(d.rows)||!d.fetchedAt)throw Error('Invalid board');board=d;state='ready'}
 catch(e){if(token!==generation)return;state='error';board=null}finally{if(token===generation){refresh.disabled=false;render()}}
}
tabs.forEach(btn=>btn.addEventListener('click',()=>{if(court===btn.dataset.court)return;court=btn.dataset.court;tabs.forEach(b=>b.setAttribute('aria-pressed',String(b===btn)));$('court-sc-links').hidden=court!=='sc';$('court-delhi-links').hidden=court!=='delhi';search.value='';load(true)}));
search.addEventListener('input',render);called.addEventListener('change',render);refresh.addEventListener('click',()=>load(true));auto.addEventListener('change',()=>{if(auto.checked)load()});
document.getElementById('ui-language')?.addEventListener('click',render);
document.addEventListener('visibilitychange',()=>{if(!document.hidden&&auto.checked)load()});
setInterval(()=>{if(auto.checked&&!document.hidden)load()},60000);load(true);
})();
"""
