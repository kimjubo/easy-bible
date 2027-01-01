{
const $=i=>document.getElementById(i), root=document.documentElement;
const esc=s=>s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const TERM=/\[\[([^|\]]+)\|([^\]]+)\]\]/g, plain=s=>s.replace(TERM,'$1');
const store={get(k,d){try{return JSON.parse(localStorage.getItem('easybible.'+k))??d}catch{return d}},set(k,v){try{localStorage.setItem('easybible.'+k,JSON.stringify(v))}catch{}}};

// 가톨릭 성경 차례. 같은 책이 두 번 들어오면 전체 풀이가 줄거리를 대신한다.
const ORDER='gen exo lev num deu jos jdg rut sa1 sa2 ki1 ki2 ch1 ch2 ezr neh tob jdt est ma1 ma2 job psa pro ecc sng wis sir isa jer lam bar ezk dan hos jol amo oba jon mic nam hab zep hag zec mal mat mrk luk jhn act rom co1 co2 gal eph php col th1 th2 ti1 ti2 tit phm heb jas pe1 pe2 jn1 jn2 jn3 jud rev'.split(' ');
const byId={};
for(const chunk of BIBLE.join('\n').split(/^# /m).slice(1)){
  const [head,...lines]=chunk.split('\n'), [id,name,group,n,intro,kind]=head.split('|'), b={id,name,group,n:+n,intro,full:kind==='full',secs:[]};
  for(const l of lines){
    if(l.startsWith('## ')){const [ref,title='']=l.slice(3).split('|');b.secs.push({ref,title,body:[]})}
    else if(l.trim())b.secs.at(-1).body.push(l);
  }
  if(!byId[id]||b.full)byId[id]=b;
}
const books=ORDER.map(i=>byId[i]).filter(Boolean);
// 넘겨 보는 단위: 전체 풀이는 한 장, 줄거리는 책 한 권
const pages=books.flatMap(b=>b.full?b.secs.map((s,i)=>({b,i,key:b.id+'-'+(i+1)})):[{b,i:0,key:b.id}]);
const pageOf=(b,i)=>b.full?pages.find(p=>p.b===b&&p.i===i):pages.find(p=>p.b===b);
const label=p=>p.b.full?`${p.b.name} ${p.b.secs[p.i].ref}`:p.b.name;

let cur=pages[0], sec=0, open=new Set(), keeps=store.get('keeps',[]), fs=store.get('fs',17);
const terms=s=>{let o='',at=0;for(const m of s.matchAll(TERM)){o+=esc(s.slice(at,m.index))+`<span class="t" role="button" tabindex="0" aria-expanded="false" data-n="${esc(m[2])}">${esc(m[1])}</span>`;at=m.index+m[0].length}return o+esc(s.slice(at))};

function bodyHtml(b,s){
  if(!b.full)return s.body.map(l=>`<p>${terms(l)}</p>`).join('');
  let o='',p=false;const shut=()=>{if(p)o+='</p>';p=false};
  for(const l of s.body){
    if(l.startsWith('### ')){shut();o+=`<h3>${terms(l.slice(4))}</h3>`;continue}
    const m=l.match(/^(\d+) (.*)$/);
    if(!p){o+='<p>';p=true}
    o+=`<span class="v" id="v${m[1]}"><sup>${m[1]}</sup>${terms(m[2])}</span> `;
  }
  shut();return o;
}
function draw(){
  const {b,i}=cur,at=pages.indexOf(cur),pv=pages[at-1],nx=pages[at+1];
  hide();
  $('page').innerHTML=`<h2>${esc(b.name)}${b.full?' '+b.secs[i].ref:''}</h2><p class="intro">${esc(b.intro)}</p><span class="kind">${b.full?'전체 본문 풀이':`줄거리 풀이 (원래 ${b.n}장)`}</span>`
   +(b.full?bodyHtml(b,b.secs[i]):b.secs.map((s,k)=>`<section><h3 id="s${k}">${esc(s.title)}<small>${esc(s.ref)}</small></h3>${bodyHtml(b,s)}</section>`).join(''))
   +`<nav class="next">${pv?`<button data-go="${pv.key}">← ${esc(label(pv))}</button>`:'<span></span>'}${nx?`<button data-go="${nx.key}">${esc(label(nx))} →</button>`:''}</nav>`
   +`<p class="legal">천주교 「성경」의 책 차례와 장절, 이름을 따라 새로 쉽게 풀어쓴 공부용 글이다. 교회가 인정한 공식 번역이 아니다. 미사와 인용에는 <a href="https://bible.cbck.or.kr/" target="_blank" rel="noopener">한국천주교주교회의 「성경」</a>을 쓴다.</p>`;
  $('crumb').textContent=`${b.group} / ${label(cur)}`;
  document.title=label(cur)+' - 쉬운 성경';
  $('prev').disabled=!pv;$('next').disabled=!nx;
  $('keep').setAttribute('aria-pressed',keeps.includes(cur.key));
}
function toc(){
  let o='',part='',grp='';
  books.forEach((b,k)=>{
    const p=k<46?'구약':'신약';
    if(p!==part){o+=`<h2 class="part">${p}</h2>`;part=p}
    if(b.group!==grp){grp=b.group;o+=`<button class="row dir" data-dir="${grp}" aria-expanded="${open.has(grp)}"><svg viewBox="0 0 10 10"><path d="m3 1 4 4-4 4"/></svg><span>${grp}</span><small>${books.filter(x=>x.group===grp).length}</small></button>`}
    if(!open.has(grp))return;
    const on=b===cur.b;
    o+=`<button class="row book ${on?'on':''}" data-go="${b.full?b.id+'-1':b.id}" ${on?'aria-current="true"':''}><span>${esc(b.name)}</span>${b.full?'<small>전체</small>':''}</button>`;
    if(!on)return;
    o+=b.full?`<div class="nums">${b.secs.map((s,i)=>`<button class="${i===cur.i?'on':''}" data-go="${b.id}-${i+1}" aria-label="${s.ref}">${i+1}</button>`).join('')}</div>`
      :b.secs.length>1?b.secs.map((s,i)=>`<button class="row sec" data-go="${b.id}-${i+1}"><span>${esc(s.title)}</span></button>`).join(''):'';
  });
  $('p-toc').innerHTML=o;
}
function keepList(){
  $('p-keep').innerHTML=keeps.map(k=>pages.find(p=>p.key===k)).filter(Boolean).map(p=>`<button class="row" data-go="${p.key}"><span>${esc(label(p))}</span></button>`).join('')||'<p class="note">오른쪽 위 책갈피 단추를 누르면 여기에 모인다.</p>';
}
// key: mrk-3 (책-장) 또는 job (책)
function go(key,{verse,push=true}={}){
  const m=key.match(/^(.+?)(?:-(\d+))?$/),b=m&&byId[m[1]]; if(!b)return false;
  sec=Math.min(Math.max((+m[2]||1)-1,0),b.secs.length-1);
  const same=cur===pageOf(b,sec)&&$('page').firstChild; cur=pageOf(b,sec); open.add(b.group);
  if(!same)draw(); toc();
  const hash='#'+(b.full||m[2]?b.id+'-'+(sec+1):b.id);
  if(push&&location.hash!==hash)history.pushState(null,'',hash);
  store.set('last',hash.slice(1)); root.classList.remove('open'); hide();
  const el=verse?$('v'+verse):!b.full&&m[2]?$('s'+sec):null;
  if(el){el.scrollIntoView({block:verse?'center':'start'});if(verse){el.classList.add('flash');setTimeout(()=>el.classList.remove('flash'),1800)}}
  else $('scroll').scrollTop=0;
  $('p-toc').querySelector('.book.on')?.scrollIntoView({block:'nearest'});
  return true;
}
function tab(n){for(const t of ['toc','find','keep']){const on=t===n;$('t-'+t).setAttribute('aria-selected',on);$('p-'+t).hidden=!on} if(n==='keep')keepList();store.set('tab',n)}

let index;
function find(){
  const q=$('q').value.trim(); if(!q){$('hits').innerHTML='<p class="note">성경 전체에서 찾는다. 예: 씨앗, 용서, 베들레헴</p>';return}
  index??=books.flatMap(b=>b.secs.flatMap((s,i)=>s.body.filter(l=>!l.startsWith('### ')).map(l=>{const m=b.full&&l.match(/^(\d+) (.*)$/);return{b,i,s,v:m?m[1]:0,t:plain(m?m[2]:l)}})));
  const all=index.filter(x=>x.t.includes(q)||(!x.v&&(x.s.title.includes(q)||x.b.name.includes(q))));
  $('hits').innerHTML=`<p class="note">${all.length?all.length+'곳'+(all.length>100?' 가운데 100곳':''):'찾은 곳이 없다.'}</p>`+all.slice(0,100).map(({b,i,s,v,t})=>{
    const a=t.indexOf(q),from=Math.max(0,a-18),cut=t.slice(from,from+70);
    return `<button class="hit" data-go="${b.id}-${i+1}" data-v="${v||''}"><b>${esc(b.name)} ${v?`${i+1},${v}`:esc(s.ref)}</b>${from?'…':''}${esc(cut).replaceAll(esc(q),x=>`<mark>${x}</mark>`)}${from+70<t.length?'…':''}</button>`}).join('');
}

// 말풍선
let held=null;
function hide(){if(held)held.setAttribute('aria-expanded','false');held=null;$('bub').hidden=true}
function show(t,x){
  if(held===t)return hide(); hide(); held=t; t.setAttribute('aria-expanded','true');
  const u=$('bub'),sc=$('scroll'),box=sc.getBoundingClientRect(),rs=[...t.getClientRects()],r=rs.find(r=>x>=r.left&&x<=r.right)||rs[0];
  const h=document.createElement('b');h.textContent=t.textContent;u.replaceChildren(h,t.dataset.n);u.hidden=false;
  const mid=r.left+r.width/2-box.left,w=u.offsetWidth,left=Math.min(Math.max(mid-w/2,12),sc.clientWidth-w-12),up=r.top-box.top>u.offsetHeight+16;
  u.className=up?'up':'down';u.style.left=left+'px';u.style.setProperty('--tail',Math.min(Math.max(mid-left,18),w-18)+'px');
  u.style.top=sc.scrollTop+(up?r.top-box.top-u.offsetHeight-12:r.bottom-box.top+12)+'px';
  if(!up)u.scrollIntoView({block:'nearest'});
}
document.addEventListener('click',e=>{
  const t=e.target.closest('.t'); if(t)return show(t,e.clientX);
  if(!e.target.closest('#bub'))hide();
  const g=e.target.closest('[data-go]'); if(g)return go(g.dataset.go,{verse:g.dataset.v});
  const d=e.target.closest('[data-dir]'); if(d){const k=d.dataset.dir;open.has(k)?open.delete(k):open.add(k);toc();$('p-toc').querySelector(`[data-dir="${k}"]`).focus()}
});
document.addEventListener('keydown',e=>{
  if(e.key==='Escape'){if(held){const t=held;hide();t.focus()}else root.classList.remove('open');return}
  const t=e.target.closest?.('.t'); if(t&&(e.key==='Enter'||e.key===' ')){e.preventDefault();show(t,-1);return}
  if(e.target.tagName==='INPUT'||e.target.closest?.('[role=tablist]')||e.altKey||e.ctrlKey||e.metaKey)return;
  if(e.key==='ArrowLeft')turn(-1); if(e.key==='ArrowRight')turn(1);
});
const turn=d=>{const p=pages[pages.indexOf(cur)+d];if(p)go(p.key)};
$('prev').onclick=()=>turn(-1);$('next').onclick=()=>turn(1);
$('menu').onclick=()=>root.classList.add('open');$('veil').onclick=()=>root.classList.remove('open');
for(const t of ['toc','find','keep'])$('t-'+t).onclick=()=>{tab(t);if(t==='find')$('q').focus()};
$('q').oninput=find;
const size=n=>{fs=Math.min(Math.max(n,14),26);root.style.setProperty('--fs',fs+'px');store.set('fs',fs);hide()};
$('small').onclick=()=>size(fs-1);$('big').onclick=()=>size(fs+1);
$('keep').onclick=()=>{keeps=keeps.includes(cur.key)?keeps.filter(k=>k!==cur.key):[...keeps,cur.key];store.set('keeps',keeps);$('keep').setAttribute('aria-pressed',keeps.includes(cur.key));keepList()};
addEventListener('resize',hide);
const fromHash=()=>go(location.hash.slice(1),{push:false});
addEventListener('popstate',fromHash);addEventListener('hashchange',fromHash);
size(fs);find();tab(store.get('tab','toc'));
if(!(location.hash&&fromHash()))go(store.get('last','gen'),{push:false})||go('gen',{push:false});
window.claude?.hot?.snapshot?.(()=>({q:$('q').value}));
window.claude?.hot?.ready?.(d=>{if(d?.q){$('q').value=d.q;find()}});
}
