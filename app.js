{
const $=i=>document.getElementById(i), root=document.documentElement;
const esc=s=>s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const TERM=/\[\[([^|\]]+)\|([^\]]+)\]\]/g, plain=s=>s.replace(TERM,'$1');
const store={get(k,d){try{return JSON.parse(localStorage.getItem('easybible.'+k))??d}catch{return d}},set(k,v){try{localStorage.setItem('easybible.'+k,JSON.stringify(v))}catch{}}};

// 가톨릭 성경 차례. 같은 책이 두 번 들어오면 전체 풀이가 줄거리를 대신한다.
const ORDER='gen exo lev num deu jos jdg rut sa1 sa2 ki1 ki2 ch1 ch2 ezr neh tob jdt est ma1 ma2 job psa pro ecc sng wis sir isa jer lam bar ezk dan hos jol amo oba jon mic nam hab zep hag zec mal mat mrk luk jhn act rom co1 co2 gal eph php col th1 th2 ti1 ti2 tit phm heb jas pe1 pe2 jn1 jn2 jn3 jud rev'.split(' ');
// 언어마다 불러올 파일. 없는 파일은 건너뛴다.
const PARTS=['old1','old2','new1','mark','full/gen','full/mat','full/luk','full/jhn','full/act'];
const WORDS={
 ko:{brand:'쉬운 성경',toc:'차례',find:'찾기',keep:'책갈피',old:'구약',new:'신약',full:'전체 본문 풀이',all:'전체',short:n=>`줄거리 풀이 (원래 ${n}장)`,ref:(c,v)=>c+','+v,ch:(n,ps)=>n+(ps?'편':'장'),pic:'삽화',
  ph:'낱말 찾기',hint:'성경 전체에서 찾는다. 예: 씨앗, 용서, 베들레헴',none:'찾은 곳이 없다.',hits:n=>n>100?`${n}곳 가운데 100곳`:`${n}곳`,empty:'오른쪽 위 책갈피 단추를 누르면 여기에 모인다.',
  menu:'왼쪽 메뉴 숨기기와 펴기',prev:'앞으로 넘기기',next:'뒤로 넘기기',small:'글자 작게',big:'글자 크게',A:'가',load:'불러오는 중',
  legal:'천주교 「성경」의 책 차례와 장절, 이름을 따라 새로 쉽게 풀어쓴 공부용 글이다. 교회가 인정한 공식 번역이 아니다. 미사와 인용에는 <a href="https://bible.cbck.or.kr/" target="_blank" rel="noopener">한국천주교주교회의 「성경」</a>을 쓴다.'},
 en:{brand:'Easy Bible',toc:'Contents',find:'Search',keep:'Bookmarks',old:'Old Testament',new:'New Testament',full:'Full text, retold verse by verse',all:'Full',short:n=>`Short retelling (the original has ${n} chapter${n>1?'s':''})`,ref:(c,v)=>c+':'+v,ch:n=>n+' ch.',pic:'Painting',
  ph:'Search for a word',hint:'Searches the whole Bible. Try: seed, forgive, Bethlehem',none:'Nothing found.',hits:n=>n>100?`First 100 of ${n} results`:`${n} result${n>1?'s':''}`,empty:'Press the bookmark button at the top right to save a page here.',
  menu:'Show or hide the contents',prev:'Previous',next:'Next',small:'Smaller text',big:'Larger text',A:'A',load:'Loading',
  legal:'A study text, newly written in plain words. It follows the books, names and verse numbers of the Catholic Bible, but it is not an official translation approved by the Church. For Mass and for quoting, use <a href="https://bible.usccb.org/bible" target="_blank" rel="noopener">an approved translation</a>.'},
 ja:{brand:'やさしい聖書',toc:'目次',find:'検索',keep:'しおり',old:'旧約',new:'新約',full:'全文をやさしく',all:'全文',short:n=>`あらすじ（もとは${n}章）`,ref:(c,v)=>c+'・'+v,ch:(n,ps)=>n+(ps?'編':'章'),pic:'挿絵',
  ph:'ことばを探す',hint:'聖書全体から探します。例：種、ゆるし、ベツレヘム',none:'見つかりませんでした。',hits:n=>n>100?`${n}件のうち100件`:`${n}件`,empty:'右上のしおりボタンを押すと、ここに集まります。',
  menu:'目次を隠す・開く',prev:'前へ',next:'次へ',small:'文字を小さく',big:'文字を大きく',A:'あ',load:'読み込み中',
  legal:'カトリックの聖書の書名、章と節にそって、新しくやさしく書き直した学習用の文章です。教会が認めた公式の翻訳ではありません。ミサや引用には、教会が認めた聖書を使ってください。'}};
// 삽화 자리. 줄거리 책은 책:대목, 전체 풀이 책은 책-장:절 (그 절이 든 소제목 아래)
const ART={'gen:1':'creation','gen:4':'flood','gen:6':'stars','gen:7':'ladder','gen-1:1':'creation','gen-7:17':'flood','gen-9:8':'rainbow','gen-15:5':'stars','gen-28:12':'ladder',
 'exo:2':'bush','exo:3':'parting','exo:4':'manna','rut:2':'wheat','sa1:3':'giant','ki1:3':'whisper','job:3':'storm','psa:5':'pasture','isa:2':'dawnpeople','ezk:2':'bones','dan:1':'furnace','jon:1':'fish',
 'mat-2:1':'nativity','mat-3:13':'dove','mat-5:1':'sermon','mat-13:1':'sower','mat-14:25':'walking','mat-17:1':'glory','mat-27:35':'crosses','mat-28:1':'sunrise',
 'mrk-1:9':'dove','mrk-4:35':'tempest','mrk-6:35':'loaves','mrk-9:2':'glory','mrk-14:32':'olives','mrk-15:24':'crosses','mrk-16:1':'sunrise',
 'luk-2:8':'nativity','luk-8:5':'sower','luk-15:11':'embrace','luk-22:39':'olives','luk-23:33':'crosses','luk-24:13':'emmaus',
 'jhn-1:1':'creation','jhn-6:5':'loaves','jhn-6:19':'walking','jhn-10:11':'pasture','jhn-19:18':'crosses','jhn-20:1':'sunrise','jhn-21:1':'shore',
 'act-2:1':'pentecost','act-27:14':'tempest','rev:3':'city'};
let lang,W,byId={},books=[],pages=[];
function build(){
  byId={};
  for(const chunk of self.BIBLE.join('\n').split(/^# /m).slice(1)){
    const [head,...lines]=chunk.split('\n'), [id,name,group,n,intro,kind]=head.split('|'), b={id,name,group,n:+n,intro,full:kind==='full',secs:[]};
    for(const l of lines){
      if(l.startsWith('## ')){const [ref,title='']=l.slice(3).split('|');b.secs.push({ref,title,body:[]})}
      else if(l.trim())b.secs.at(-1).body.push(l);
    }
    if(!byId[id]||b.full)byId[id]=b;
  }
  books=ORDER.map(i=>byId[i]).filter(Boolean);
  // 넘겨 보는 단위: 전체 풀이는 한 장, 줄거리는 책 한 권
  pages=books.flatMap(b=>b.full?b.secs.map((s,i)=>({b,i,key:b.id+'-'+(i+1)})):[{b,i:0,key:b.id}]);
}
const pageOf=(b,i)=>b.full?pages.find(p=>p.b===b&&p.i===i):pages.find(p=>p.b===b);
const label=p=>p.b.full?`${p.b.name} ${p.b.secs[p.i].ref}`:p.b.name;

let cur=null, sec=0, open=new Set(), keeps=store.get('keeps',[]), fs=store.get('fs',17);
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
  $('page').innerHTML=`<h2>${esc(b.name)}${b.full?' '+b.secs[i].ref:''}</h2><p class="intro">${esc(b.intro)}</p><span class="kind">${b.full?W.full:W.short(b.n)}</span>`
   +(b.full?bodyHtml(b,b.secs[i]):b.secs.map((s,k)=>`<section><h3 id="s${k}">${esc(s.title)}<small>${esc(s.ref)}</small></h3>${bodyHtml(b,s)}</section>`).join(''))
   +`<nav class="next">${pv?`<button data-go="${pv.key}">← ${esc(label(pv))}</button>`:'<span></span>'}${nx?`<button data-go="${nx.key}">${esc(label(nx))} →</button>`:''}</nav>`
   +`<p class="legal">${W.legal}</p>`;
  for(const [k,name] of Object.entries(ART)){
    const [where,n]=k.split(':'); if(where!==cur.key)continue;
    let h=b.full?$('v'+n)?.parentElement:$('s'+(n-1)); while(h&&h.tagName!=='H3')h=h.previousElementSibling; if(!h)continue;
    const im=new Image(1280,640);im.className='art';im.loading='lazy';im.alt=`${W.pic}: ${h.firstChild.textContent}`;im.src=`img/${name}.webp`;h.after(im);
  }
  trail();
  document.title=label(cur)+' - '+W.brand;
  $('prev').disabled=!pv;$('next').disabled=!nx;
  $('keep').setAttribute('aria-pressed',keeps.includes(cur.key));
}
// 위쪽 길: 묶음 > 책 > 지금 읽는 곳. 내려 읽으면 따라 바뀐다
function trail(){
  if(!cur)return;
  const {b,i}=cur,hs=[...$('page').querySelectorAll('h3')],top=$('scroll').getBoundingClientRect().top+90;
  let k=0;hs.forEach((h,n)=>{if(h.getBoundingClientRect().top<=top)k=n});
  if($('scroll').scrollTop+$('scroll').clientHeight>=$('scroll').scrollHeight-4&&$('scroll').scrollTop>0&&!b.full)k=hs.length-1;
  const last=b.full?hs[k]?.textContent:b.secs[k]?.title,parts=[b.group,b.name,...(b.full?[b.secs[i].ref]:[]),last].filter(Boolean);
  const html=parts.map(x=>`<span${b.full&&x===b.secs[i].ref?' class="ch"':''}>${esc(x)}</span>`).join('<i>&gt;</i>');
  if($('crumb').innerHTML!==html)$('crumb').innerHTML=html;
  if(!b.full)document.querySelectorAll('#p-toc .sec').forEach((r,n)=>r.classList.toggle('on',n===k));
}
function toc(){
  let o='',part='',grp='';
  books.forEach(b=>{
    const p=ORDER.indexOf(b.id)<46?W.old:W.new;
    if(p!==part){o+=`<h2 class="part">${p}</h2>`;part=p}
    if(b.group!==grp){grp=b.group;o+=`<button class="row dir" data-dir="${grp}" aria-expanded="${open.has(grp)}"><svg viewBox="0 0 10 10"><path d="m3 1 4 4-4 4"/></svg><span>${grp}</span><small>${books.filter(x=>x.group===grp).length}</small></button>`}
    if(!open.has(grp))return;
    const on=b===cur.b;
    o+=`<button class="row book ${on?'on':''}" data-go="${b.full?b.id+'-1':b.id}" ${on?'aria-current="true"':''}><span>${esc(b.name)}</span><small>${W.ch(b.n,b.id==='psa')}</small></button>`;
    if(!on)return;
    // 전체 풀이 책은 장마다 첫 소제목을 제목으로 쓴다
    if(b.full)o+=b.secs.map((s,i)=>`<button class="row sec ${i===cur.i?'on':''}" data-go="${b.id}-${i+1}"><span>${esc(plain(s.body.find(l=>l.startsWith('### '))?.slice(4)||s.ref))}</span><small>${esc(s.ref.replace(/^Chapter /,''))}</small></button>`).join('');
    else o+=b.secs.length>1?b.secs.map((s,i)=>`<button class="row sec" data-go="${b.id}-${i+1}"><span>${esc(s.title)}</span>${/\d/.test(s.ref)?`<small>${esc(s.ref.replace(/^(Chapters?|Ch\.|Psalm) */,''))}</small>`:''}</button>`).join(''):'';
  });
  $('p-toc').innerHTML=o;
}
function keepList(){
  $('p-keep').innerHTML=keeps.map(k=>pages.find(p=>p.key===k)).filter(Boolean).map(p=>`<button class="row" data-go="${p.key}"><span>${esc(label(p))}</span></button>`).join('')||'<p class="note">'+W.empty+'</p>';
}
// key: mrk-3 (책-장) 또는 job (책)
function go(key,{verse,push=true}={}){
  const m=key.match(/^(.+?)(?:-(\d+))?$/),b=m&&byId[m[1]]; if(!b)return false;
  sec=Math.min(Math.max((+m[2]||1)-1,0),b.secs.length-1);
  const same=cur&&cur===pageOf(b,sec); cur=pageOf(b,sec); open.add(b.group);
  if(!same)draw(); toc();
  const hash='#'+(b.full||m[2]?b.id+'-'+(sec+1):b.id);
  if(push&&location.hash!==hash)history.pushState(null,'',hash);
  store.set('last',hash.slice(1)); root.classList.remove('open'); hide();
  const el=verse?$('v'+verse):!b.full&&m[2]?$('s'+sec):null;
  if(el){el.scrollIntoView({block:verse?'center':'start'});if(verse){el.classList.add('flash');setTimeout(()=>el.classList.remove('flash'),1800)}}
  else $('scroll').scrollTop=0;
  $('p-toc').querySelector(b.full?'.sec.on':'.book.on')?.scrollIntoView({block:'nearest'});
  trail();return true;
}
function tab(n){for(const t of ['toc','find','keep']){const on=t===n;$('t-'+t).setAttribute('aria-selected',on);$('p-'+t).hidden=!on} if(n==='keep'&&W)keepList();store.set('tab',n)}

let index;
function find(){
  const q=$('q').value.trim(),has=s=>s.toLowerCase().includes(q.toLowerCase()); if(!q){$('hits').innerHTML=`<p class="note">${W.hint}</p>`;return}
  index??=books.flatMap(b=>b.secs.flatMap((s,i)=>s.body.filter(l=>!l.startsWith('### ')).map(l=>{const m=b.full&&l.match(/^(\d+) (.*)$/);return{b,i,s,v:m?m[1]:0,t:plain(m?m[2]:l)}})));
  const all=index.filter(x=>has(x.t)||(!x.v&&(has(x.s.title)||has(x.b.name))));
  $('hits').innerHTML=`<p class="note">${all.length?W.hits(all.length):W.none}</p>`+all.slice(0,100).map(({b,i,s,v,t})=>{
    const a=t.toLowerCase().indexOf(q.toLowerCase()),from=Math.max(0,a-18),cut=t.slice(from,from+70);
    return `<button class="hit" data-go="${b.id}-${i+1}" data-v="${v||''}"><b>${esc(b.name)} ${v?W.ref(i+1,v):esc(s.ref)}</b>${from?'…':''}${a<0?esc(cut):esc(cut.slice(0,a-from))+`<mark>${esc(cut.slice(a-from,a-from+q.length))}</mark>`+esc(cut.slice(a-from+q.length))}${from+70<t.length?'…':''}</button>`}).join('');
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
const turn=d=>{if(!cur)return;const p=pages[pages.indexOf(cur)+d];if(p)go(p.key)};
$('prev').onclick=()=>turn(-1);$('next').onclick=()=>turn(1);
// 넓은 화면에서는 왼쪽 칸을 접고 펴며 기억하고, 좁은 화면에서는 서랍처럼 연다
const narrow=matchMedia('(max-width:640px)'),menu=()=>$('menu').setAttribute('aria-expanded',narrow.matches?root.classList.contains('open'):!root.classList.contains('shut'));
$('menu').onclick=()=>{if(narrow.matches)root.classList.add('open');else store.set('shut',root.classList.toggle('shut'));hide();trail()};
new MutationObserver(menu).observe(root,{attributeFilter:['class']});narrow.onchange=menu;root.classList.toggle('shut',store.get('shut',false));menu();$('veil').onclick=()=>root.classList.remove('open');
for(const t of ['toc','find','keep'])$('t-'+t).onclick=()=>{tab(t);if(t==='find')$('q').focus()};
$('q').oninput=find;
const size=n=>{fs=Math.min(Math.max(n,14),26);root.style.setProperty('--fs',fs+'px');store.set('fs',fs);hide()};
$('small').onclick=()=>size(fs-1);$('big').onclick=()=>size(fs+1);
$('keep').onclick=()=>{if(!cur)return;keeps=keeps.includes(cur.key)?keeps.filter(k=>k!==cur.key):[...keeps,cur.key];store.set('keeps',keeps);$('keep').setAttribute('aria-pressed',keeps.includes(cur.key));keepList()};
addEventListener('resize',()=>{hide();trail()});
let wait=0;$('scroll').addEventListener('scroll',()=>{wait||=requestAnimationFrame(()=>{wait=0;trail()})},{passive:true});
const fromHash=()=>books.length&&go(location.hash.slice(1),{push:false});
addEventListener('popstate',fromHash);addEventListener('hashchange',fromHash);

// 언어를 바꿔도 읽던 자리는 그대로 둔다
async function load(l){
  lang=WORDS[l]?l:'ko';W=WORDS[lang];root.lang=lang;store.set('lang',lang);$('lang').value=lang;$('lang').disabled=true;hide();
  $('brand').textContent=document.title=W.brand;for(const t of ['toc','find','keep'])$('t-'+t).textContent=W[t];
  $('q').placeholder=W.ph;$('q').setAttribute('aria-label',W.ph);$('keep').setAttribute('aria-label',W.keep);
  for(const x of ['menu','prev','next','small','big']){$(x).setAttribute('aria-label',W[x]);$(x).title=W[x]}$('small').textContent=$('big').textContent=W.A;
  const here=location.hash.slice(1)||store.get('last','gen');
  self.BIBLE=[];let n=0;const say=()=>{$('crumb').textContent=`${W.load} ${n}/${PARTS.length}`};say();
  await Promise.all(PARTS.map(f=>new Promise(ok=>{const s=document.createElement('script');s.src=`data/${lang==='ko'?'':lang+'/'}${f}.js`;s.onload=s.onerror=()=>{n++;say();s.remove();ok()};document.body.append(s)})));
  build();index=null;cur=null;open=new Set();find();
  go(here,{push:false})||go('gen',{push:false})||go(books[0].id,{push:false});keepList();$('lang').disabled=false;
}
$('lang').onchange=e=>load(e.target.value);
size(fs);tab(store.get('tab','toc'));
const mine=(navigator.language||'ko').slice(0,2);
load(store.get('lang',mine==='ko'||mine==='ja'?mine:'en'));
window.claude?.hot?.snapshot?.(()=>({q:$('q').value}));
window.claude?.hot?.ready?.(d=>{if(d?.q){$('q').value=d.q;if(books.length)find()}});
}
