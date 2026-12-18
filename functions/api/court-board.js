// Public official display boards only. No credentials, account access or private court systems.
// Read-only, no historical case store. Cache briefly to reduce load on the official sites.
const SOURCES = {
  sc: 'https://cdb.sci.gov.in/',
  delhi: 'https://delhihighcourt.nic.in/app/physical-display-board'
};
const TTL = 45;
function plain(value, max = 300) {
  const entity = {nbsp:' ',amp:'&',lt:'<',gt:'>',quot:'"',apos:"'",ndash:'–',mdash:'—'};
  return String(value ?? '').replace(/<[^>]*>/g,' ')
    .replace(/&(#x[0-9a-f]+|#\d+|[a-z]+);/gi,(all,key)=>{
      if(key[0]==='#'){
        const n=key[1].toLowerCase()==='x'?parseInt(key.slice(2),16):parseInt(key.slice(1),10);
        return n>0&&n<=0x10ffff&&!(n>=0xd800&&n<=0xdfff)?String.fromCodePoint(n):'';
      }
      return entity[key.toLowerCase()] ?? all;
    }).replace(/[\u0000-\u001f\u007f]/g,' ').replace(/\s+/g,' ').trim().slice(0,max);
}
function indiaDate(now=new Date()){
  const p=Object.fromEntries(new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Kolkata',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(now).map(x=>[x.type,x.value]));
  return p.year+'-'+p.month+'-'+p.day;
}
export function parseSC(html, expectedDate=indiaDate()){
  // The official HTML publishes a JSON object in an inline script. Never execute it.
  const match=html.match(/\bvar\s+data\s*=\s*(\{[\s\S]*?\})\s*;\s*<\/script>/i);
  if(!match)throw Error('Unexpected Supreme Court board format');
  const data=JSON.parse(match[1]);
  if(!Array.isArray(data.listedItemDetails)||!/^\d{4}-\d{2}-\d{2}$/.test(data.todayB||''))throw Error('Invalid Supreme Court board');
  if(data.todayB!==expectedDate)throw Error('Supreme Court board is not dated today');
  const rows=data.listedItemDetails.slice(0,250).map(x=>{
    const item=plain(x.item_no,50),reg=plain(x.registration_number_display,100);
    const inactive=/not in session/i.test(reg)||/^\*$/i.test(item);
    const exhausted=/^(?:x|board exhausted)$/i.test(item)||/board (?:is )?exhausted/i.test(reg);
    const parties=[plain(x.petitioner_name),plain(x.respondent_name)].filter(Boolean);
    return {court:plain(x.court_no??x.court_name,50),item,judge:'',
      caseNo:item&&!inactive&&!exhausted?reg:'',title:item&&!inactive&&!exhausted?parties.join(' v. '):'',
      status:inactive?'not-session':exhausted?'exhausted':item?'reported':'not-reported',
      sourceStatus:plain(x.item_status,60),note:plain(x.court_message,650)};
  }).filter(x=>x.court);
  return {rows, sourceDate:data.todayB,sourceTime:plain(data.now,80), partial:data.listedItemDetails.length>250};
}
export function parseDelhi(data){
  if(!Array.isArray(data.data)||!Number.isFinite(Number(data.recordsTotal)))throw Error('Unexpected Delhi High Court board format');
  const rows=data.data.slice(0,200).map(x=>{
    const item=plain(x.item,50),inactive=item==='*',exhausted=item.toUpperCase()==='X';
    return {court:plain(x.disp_court_no||x.court_no||x.court,50),item,judge:plain(x.judge_name,400),
      caseNo:item&&!inactive&&!exhausted?plain(x.case_no,100):'',title:item&&!inactive&&!exhausted?plain(x.party_name,600):'',
      status:inactive?'not-session':exhausted?'exhausted':item?'reported':'not-reported',sourceStatus:'',note:''};
  }).filter(x=>x.court);
  return {rows,sourceDate:null,sourceTime:null,partial:Number(data.recordsTotal)>data.data.length||data.data.length>200};
}
function delhiUrl(){
  const u=new URL(SOURCES.delhi);const p=u.searchParams;
  for(const [k,v] of Object.entries({draw:'1',start:'0',length:'100','search[value]':'','search[regex]':'false','order[0][column]':'0','order[0][dir]':'asc'}))p.set(k,v);
  ['court','item','judge_name','case_no','party_name','vc_link'].forEach((c,i)=>{
    for(const [k,v] of Object.entries({data:c,name:c,searchable:'true',orderable:'true'}))p.set('columns['+i+']['+k+']',v);
    p.set('columns['+i+'][search][value]','');p.set('columns['+i+'][search][regex]','false');
  });
  return u.toString();
}
function response(data,status=200,ttl=0){
  return new Response(JSON.stringify(data),{status,headers:{'Content-Type':'application/json; charset=utf-8','Cache-Control':ttl?'public, max-age='+ttl:'no-store','X-Content-Type-Options':'nosniff','X-Robots-Tag':'noindex, noarchive'}});
}
async function boundedText(r){
  if(!r.ok)throw Error('Source returned an error');
  if(Number(r.headers.get('Content-Length'))>500000)throw Error('Source response too large');
  if(!r.body)throw Error('Missing source body');
  const reader=r.body.getReader(),decoder=new TextDecoder();let result='',count=0;
  try{while(true){const {done,value}=await reader.read();if(done)break;count+=value.byteLength;if(count>500000){await reader.cancel();throw Error('Source response too large');}result+=decoder.decode(value,{stream:true});}return result+decoder.decode();}
  finally{reader.releaseLock();}
}
export async function onRequestGet(context){
  const requestUrl=new URL(context.request.url),court=requestUrl.searchParams.get('court');
  if(!Object.hasOwn(SOURCES,court))return response({ok:false,error:'Unsupported court'},400);
  // Normalize cache key; arbitrary query parameters cannot create extra cache entries.
  const key=new Request(requestUrl.origin+'/api/court-board?court='+court);
  let cache;try{cache=caches.default;const hit=await cache.match(key);if(hit)return hit;}catch{}
  const controller=new AbortController();const timer=setTimeout(()=>controller.abort(),18000);
  let stage='source-fetch';
  try{
    const headers={Accept:court==='sc'?'text/html':'application/json','User-Agent':'ExamHeadlines360-public-court-board'};
    if(court==='delhi')headers['X-Requested-With']='XMLHttpRequest';
    const r=await fetch(court==='sc'?SOURCES.sc:delhiUrl(),{headers,signal:controller.signal,redirect:'error'});
    if(!r.ok)return response({ok:false,court,source:SOURCES[court],reason:'source-http-'+r.status,error:'Official board unavailable. Use the official link.'},503);
    stage='source-read';const raw=await boundedText(r);stage='source-format';const board=court==='sc'?parseSC(raw):parseDelhi(JSON.parse(raw));
    const result=response({ok:true,court,source:SOURCES[court],fetchedAt:new Date().toISOString(),...board},200,TTL);
    if(cache)context.waitUntil(cache.put(key,result.clone()).catch(()=>{}));
    return result;
  }catch(e){const reason=controller.signal.aborted?'source-timeout':(/not dated today/.test(String(e?.message))?'source-old-date':stage);return response({ok:false,court,source:SOURCES[court],reason,error:'Official board unavailable or not current. Use the official link.'},503);}
  finally{clearTimeout(timer);}
}
