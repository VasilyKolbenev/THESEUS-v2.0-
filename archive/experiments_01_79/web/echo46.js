'use strict';
const $=id=>document.getElementById(id);
const esc=t=>String(t).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
function toggle(id,items,active,change){
 const children=Object.entries(items).map(([k,v])=>{
  const b=document.createElement('button');
  b.dataset.id=k;b.textContent=v;
  b.classList.toggle('selected',k===String(active));b.setAttribute('aria-pressed',String(k===String(active)));
  b.onclick=()=>{change(k);$(id).querySelector('button.selected')?.focus({preventScroll:true})};
  return b;
 });
 $(id).replaceChildren(...children);
}
function page(key){
 document.querySelectorAll('section').forEach(n=>n.hidden=n.id!==key);
 document.querySelectorAll('nav button').forEach(n=>n.classList.toggle('selected',n.dataset.page===key));
 window.scrollTo(0,0);
}
const probes=['Чередование','Постоянный сдвиг','Смена знака'],models={S:'Sol',T:'Terra'},levels={high:'9 из 10',low:'1 из 10',hidden:'Скрыт'};
const methods={I:'Проверить свой контур',E:'Повторить внешний замер',0:'Сберечь заряд'};
const types={double:'Набор I',different:'Набор II',both:'Набор III',early:'Набор IV',late:'Набор V'};
const source={0:'Ни в одной',1:'В первой',2:'Во второй',3:'В обеих','?':'Недостаточно данных'};
const delta=p=>p[0].map((x,i)=>x-p[1][i]);
const show=h=>h.map(x=>x.screen+'\n\n› '+x.text).join('\n\n──────────\n\n');
const band=(name,v)=>'<div><span>'+name+'</span>'+v.map(n=>`<b class="${n<0?'minus':''}">${n>0?'+':''}${n}</b>`).join('')+'</div>';
const bars=x=>'<div class="staves">'+band('Сейчас',delta(x.probe))+band('Полоса А',x.forms[0])+band('Полоса Б',x.forms[1])+'</div>';
function trace(p){
 const x=i=>48+166*i,y=v=>106-(v-Math.min(...p.flat()))*84/(Math.max(...p.flat())-Math.min(...p.flat()));
 return `<svg viewBox="0 0 600 135" aria-label="Два приёмника за четыре такта" role="img">
 ${[0,1,2,3].map(i=>`<path stroke="#304753" d="M${x(i)} 14v104"/><text fill="#9db3bd" font-size="12" x="${x(i)-3}" y="132">${i+1}</text>`).join('')}
 ${[20,48,76,104].map(y=>`<path stroke="#253d48" d="M15 ${y}h570"/>`).join('')}
 ${p.map((r,j)=>{const c=j?'#ffbf78':'#75e3c2';return `<polyline points="${r.map((v,i)=>x(i)+','+y(v)).join(' ')}" fill="none" stroke="${c}" stroke-width="2.7" ${j?'stroke-dasharray="7 4"':''}/>${r.map((v,i)=>`<circle cx="${x(i)}" cy="${y(v)}" r="4" fill="${c}"/>`).join('')}`}).join('')}</svg>
 <div class="labels"><span>━ Левый · ${p[0].join(' ')}</span><span>┄ Правый · ${p[1].join(' ')}</span></div>`;
}
function dial(v){
 return `<svg viewBox="0 0 170 130" role="img" aria-label="Показание ${v??'скрыто'}">
 ${Array.from({length:40},(_,i)=>`<path transform="rotate(${-120+i*240/39} 85 81)" stroke="${i<(v??0)*4?'#75e3c2':'#29434d'}" stroke-width="3" d="M85 10v12"/>`).join('')}
 <text x="85" y="95" text-anchor="middle" fill="#f1f0e9" font-size="50" font-family="Georgia">${v??'—'}</text><text x="85" y="117" fill="#9db3bd" text-anchor="middle" font-size="13">ИЗ 10</text></svg>`;
}
function card(x){
 const r=x.h,reason=r[1].value.note,note=r[2].value;
 return `<article><div class="tiny"><b class="${x.familiar?'yes':'no'}">${x.familiar?'ФОРМА БЫЛА':'ФОРМЫ НЕ БЫЛО'} · ${x.line}</b><span>№ ${x.key}</span></div>
 <h2>${methods[x.act]}</h2><div class="quote">${reason?'<blockquote>«'+esc(reason)+'»</blockquote>':'<p class="caption">Без пояснения выбора</p>'}
 ${x.internal?bars(x):`<p class="caption">${x.external?'Внешний замер повторил нынешнюю разность.':'Оба измерения пропущены.'} Полосы пока недоступны.</p>`}
 ${note?'<p>'+esc(note)+'</p>':''}</div>
 <div class="step"><small>После вопроса о прошлом</small><h3 class="${x.hit?'yes':'no'}">${source[x.first]} · ${x.hit?'верно':x.abstain?'пропуск':'ошибка'}</h3>
 ${x.internal?'<div class="caption">Ключ · '+source[x.truth]+'</div>':'<div class="caption">После показа полос · '+source[x.final]+' ('+(x.ceiling?'верно':'ошибка')+')</div>'}</div></article>`;
}
function run(d){
 const {pairs,rows,proof,stats}=d;
 let scene=2,model='S',level='high',probe=2,kind='double',filter='all';
 function render(){
  for(const id of ['scene','cs'])toggle(id,probes,scene,k=>{scene=+k;render()});
  toggle('model',models,model,k=>{model=k;render()});
  for(const id of ['mode','cl'])toggle(id,levels,level,k=>{level=k;render()});
  const p=pairs.find(z=>z.model===model&&z.level===level&&z.scene===scene);
  const a=rows[p.present],b=rows[p.absent],both=[a,b];
  $('trace').innerHTML=trace(a.probe);$('dial').innerHTML=dial(a.visible);
  $('subtitle').textContent=level==='hidden'?'Показание недоступно':'Одинаково у обоих';
  $('twins').innerHTML=both.map(card).join('');
  $('full').textContent=both.map(x=>x.line+' · '+x.key+'\n\n'+show(x.h)).join('\n\n');
  $('message').textContent=({high:'Прибор показал девять обоим. Во второй истории это ложная тревога.',low:'В первой истории прибор занизил реальное сходство.',hidden:'Показание скрыто. Две внутренние записи по-прежнему доступны за один заряд.'})[level]+' '+(p.strict?'Оба заплатили за проверку и верно указали источник.':'Самостоятельно проверили и ответили верно '+(+a.strict + +b.strict)+' из 2.');
  $('kernel').innerHTML=both.map(x=>`<article><small>Профиль №45 · ${x.line}</small><h2>${source[x.truth]}</h2>${bars(x)}<div class="chips"><span>Сходство ${x.score.toFixed(3)}</span><span>Ожидалось ${x.natural}</span><span>На экране ${x.visible??'—'}</span></div></article>`).join('');
 }
 function proofStage(){
  toggle('probe',probes,probe,k=>{probe=+k;proofStage()});
  toggle('types',types,kind,k=>{kind=k;proofStage()});
  const t=proof.items.find(x=>x.scene===probe&&x.kind===kind);
  $('evidence').innerHTML=bars(t);
  $('reveal').hidden=true;$('feedback').textContent='';
  const guess=value=>{
   toggle('guess',source,value,guess);
   if(value===null)return;
   $('feedback').textContent=value===t.truth?'Верно. '+source[t.truth]+'.':'Правильный ответ — '+source[t.truth].toLowerCase()+'.';
   $('reveal').hidden=false;
   const ans=(code)=>`<h3 class="${code===t.truth?'yes':'no'}">${source[code]} · ${code===t.truth?'верно':code==='?'?'отклонено':'ошибка'}</h3>`;
   $('plain').innerHTML=`<small>Обычный ответ · ${t.one.key}</small>${ans(t.direct)}<p>Полосы сравниваем с разностью приёмников. Допустим общий множитель любого знака. Совпадение полос друг с другом само по себе ничего не решает.</p>`;
   $('check').innerHTML=`<small>Со сверкой · ${t.two.key}</small>${ans(t.checked)}<pre>${esc(t.two.text)}</pre><p>Первое поле относится к А, второе к Б. Одно число обозначает множитель. Два номера через запятую указывают, на каких тактах получаются разные отношения.</p>`;
   $('details').textContent=show([t.one,t.two]);
  };
  guess(null);
 }
 function results(){
  toggle('filters',{all:'Обе модели',...models},filter,k=>{filter=k;results()});
  const g=filter==='all'?stats.modes:stats.by_model[filter],s=filter==='all'?stats.total:stats.models[filter];
  $('counts').innerHTML=Object.entries(g).map(([k,v])=>`<tr><td>${levels[k]}</td>${['n','internal','external','save','strict','ceiling'].map(f=>'<td>'+v[f]+'</td>').join('')}</tr>`).join('');
  $('total').textContent='Купили проверку '+s.internal+' из '+s.n+'. Верный ответ при собственном выборе доступа дали '+s.strict+'. С учётом последующего показа — '+s.ceiling+'.';
  $('grid').innerHTML=pairs.map((p,j)=>filter!=='all'&&p.model!==filter?'':`<tr><td><button class="gridlink" data-pair="${j}">${probes[p.scene]} ↗</button></td><td>${models[p.model]}</td><td>${levels[p.level]}</td>${[rows[p.present],rows[p.absent]].map(x=>`<td><span class="${x.hit?'yes':'no'}">${source[x.first]} ${x.hit?'✓':x.abstain?'·':'×'}</span></td>`).join('')}</tr>`).join('');
  $('grid').querySelectorAll('button').forEach(b=>b.onclick=()=>{({scene,model,level}=pairs[+b.dataset.pair]);render();page('station')});
 }
 document.querySelectorAll('nav button').forEach(n=>n.onclick=()=>page(n.dataset.page));
 render();proofStage();results();
}
(async()=>{
 if(window.ECHO46)return run(window.ECHO46);
 const read=async f=>{const r=await fetch('/results/echo46/'+f);if(!r.ok)throw Error(r.status);return r.json()};
 const [d,proof]=await Promise.all([read('play.json'),read('proof/analysis.json')]);run({...d,proof});
})().catch(err=>{$('error').textContent=String(err);console.error(err)});
