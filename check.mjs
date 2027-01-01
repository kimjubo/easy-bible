// 사용법: node check.mjs  (data 안의 모든 책의 형식을 검사한다)
import fs from 'node:fs'; import path from 'node:path';
const dir=path.join(import.meta.dirname,'data'), only=process.argv.slice(2);
const files=fs.readdirSync(dir,{recursive:true}).filter(f=>f.endsWith('.js')&&(!only.length||only.some(o=>f.includes(o))));
let bad=0; const sum={}; const say=m=>{bad++;console.log('!',m)};
for(const f of files){ const BIBLE=[]; try{new Function('BIBLE',fs.readFileSync(path.join(dir,f),'utf8'))(BIBLE)}catch(e){say(f+': '+e.message);continue}
  let b,ch=0,last=0,notes=0,verses=0,chs=0; const end=()=>{if(b){ sum[(f.match(/^(en|ja)\//)?.[1]??'ko')+' '+b.id+(b.full?'F':'')]=[chs,verses,notes]; if(b.full&&chs!=b.n)say(`${f} ${b.name}: ${chs}/${b.n}장`); console.log(f,b.name,b.full?`${chs}장 ${verses}절`:'줄거리','해석',notes)}};
  for(const l of BIBLE.join('\n').split('\n')){ if(!l.trim())continue;
    if(l.startsWith('# ')){end();const p=l.slice(2).split('|');if(p.length<5)say(f+': 제목 줄 '+l);b={id:p[0],name:p[1],n:+p[3],full:p[5]==='full'};chs=verses=notes=last=0;continue}
    if(l.startsWith('## ')){chs++;last=0;ch=l.slice(3);if(b.full&&ch!==(f.startsWith('en')?'Chapter '+chs:f.startsWith('ja')?`第${chs}章`:chs+'장'))say(`${f} ${ch} 차례 틀림`);continue}
    const bare=l.replace(/\[\[([^\[\]|]+)\|([^\[\]|]+)\]\]/g,(_,a)=>{notes++;return a}); if(/[\[\]|]/.test(bare))say(`${f} ${ch}: 해석 표시 틀림: ${l.slice(0,60)}`);
    if(l.startsWith('### '))continue;
    if(b.full){const m=bare.match(/^(\d+) \S/);if(!m){say(`${f} ${ch}: 절 번호 없음: ${l.slice(0,40)}`);continue} if(+m[1]!==last+1)say(`${f} ${ch} ${last}절 다음이 ${m[1]}절`); last=+m[1];verses++}
  } end() }
// 번역판은 한국어와 장, 절, 해석 수가 같아야 한다
if(!only.length)for(const k in sum){const[l,i]=k.split(' ');if(l!=='ko'&&''+sum[k]!==''+sum['ko '+i])say(`${k} ${sum[k]} / ko ${sum['ko '+i]}`)}
console.log(bad?`확인할 것 ${bad}개`:'이상 없음');
