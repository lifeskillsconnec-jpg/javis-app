"""Provider layer patch (build time). Hard-fails if any anchor is missing."""
import json
JS = r'''
const OAK='titun_oa';
function oaCfg(){try{const c=JSON.parse(localStorage.getItem(OAK)||'null');return c&&c.url&&c.key&&c.model?c:null}catch(e){return null}}
async function askOA(c,prompt,onT,file){
 if(file&&file.b64)throw new Error('This provider path reads text files only.');
 const body=JSON.stringify({model:c.model,messages:[{role:'user',content:prompt+(file&&file.text?'\nFILE ('+file.name+'):\n'+file.text:'')}]});
 const url=c.url.replace(/\/+$/,'')+'/chat/completions';let last=0;
 for(let n=0;n<3;n++){
  const tm=setTimeout(()=>{try{ABORT&&ABORT.abort()}catch(e){}},90000);let r;
  try{r=await fetch(url,{method:'POST',signal:ABORT&&ABORT.signal,headers:{'content-type':'application/json',authorization:'Bearer '+c.key},body})}
  catch(e){clearTimeout(tm);AIS={ok:false,m:'network'};if(n<2){await new Promise(z=>setTimeout(z,1500*(n+1)));continue}throw new Error('Network error or timeout reaching '+c.url)}
  clearTimeout(tm);last=r.status;
  if(r.ok){const j=await r.json().catch(()=>({}));const t=(((j.choices||[])[0]||{}).message||{}).content;if(t){AIS={ok:true,m:c.model,at:Date.now()};return t}throw new Error('Provider returned no text.')}
  if((r.status===429||r.status>=500)&&n<2){await new Promise(z=>setTimeout(z,2000*(n+1)));continue}
  break}
 AIS={ok:false,m:'status '+last};throw new Error(last===401||last===403?'Provider rejected the key (status '+last+').':last===429?'Provider rate limit reached.':'Provider error (status '+last+').')}
function oaPanel(m){const c=h('div','pn');c.style.cssText+=';display:flex;flex-direction:column;gap:8px';c.append(h('div','lb','AI provider (OpenAI-compatible)'));
 const cur=oaCfg()||{};const u=h('input');u.type='text';u.placeholder='Base URL';u.value=cur.url||'';const md=h('input');md.type='text';md.placeholder='Model name';md.value=cur.model||'';const k=h('input');k.type='password';k.placeholder=cur.key?'Key saved (hidden)':'API key';
 const ps=h('button','s','Use Sakana Fugu');ps.onclick=()=>{u.value='https://api.sakana.ai/v1';md.value='fugu'};
 const st=h('div','mut','Not tested. A provider counts as connected only after Test succeeds.');
 const sv=h('button','p','Save');sv.onclick=()=>{const o=oaCfg()||{};const key=k.value.trim()||o.key||'';if(!u.value.trim()||!md.value.trim()||!key){toast('Need URL, model and key');return}try{localStorage.setItem(OAK,JSON.stringify({url:u.value.trim(),model:md.value.trim(),key}))}catch(e){}k.value='';toast('Saved on this device')};
 const ts=h('button','s','Test connection');ts.onclick=async()=>{const o=oaCfg();if(!o){st.textContent='Save first.';return}st.textContent='Testing...';st.className='mut';try{const r=await askOA(o,'Reply with exactly: OK');st.textContent='Connected: '+o.model+' replied: '+r.slice(0,30);st.className='ok'}catch(e){st.textContent='Failed: '+e.message;st.className='bad'}};
 const rm=h('button','s','Remove');rm.onclick=()=>{try{localStorage.removeItem(OAK)}catch(e){}render()};
 c.append(u,md,k,ps,sv,ts,rm,st);m.append(c)}
'''
p = 'www/index.html'
t = open(p, encoding='utf-8').read()
def sub(a, b):
    global t
    if a not in t:
        raise SystemExit('providers: anchor missing: ' + a)
    t = t.replace(a, b, 1)
sub('/* ---------- AI ---------- */', JS + '\n/* ---------- AI ---------- */')
sub('const k=gkey();if(!k)throw new Error(', 'const oa=oaCfg();if(oa){try{return await askOA(oa,prompt,onT,file)}catch(e){if(!gkey())throw e}}const k=gkey();if(!k)throw new Error(')
sub('c.append(k,sv,cl);m.append(c);', 'c.append(k,sv,cl);m.append(c);oaPanel(m);')
sub('In Settings add a free Gemini key, or open Javis inside Claude.', 'In Settings connect a provider (e.g. Sakana Fugu) or add a free Gemini key.')
open(p, 'w', encoding='utf-8').write(t)
c = json.load(open('capacitor.config.json'))
c.setdefault('plugins', {})['CapacitorHttp'] = {'enabled': True}  # native HTTP in the APK: avoids browser CORS limits
json.dump(c, open('capacitor.config.json', 'w'), indent=1)
print('provider layer applied')
