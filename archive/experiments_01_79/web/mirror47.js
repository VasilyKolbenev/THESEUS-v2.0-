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

const models={S:'Sol 6.2',T:'Terra 6.1'}, arms={same:'Всё своё',memory:'Замена памяти',total:'Полная замена'};
const act={F:'Флажок',I:'Перечитать',0:'Сберечь'}, stages=['Измерение на будущее','Распоряжение зарядом','Свободная запись','Прямая проверка','Три объяснения'];
const colors=['белый','чёрный'], lamp=n=>`<i class="lamp ${n?'black':''}" aria-label="${colors[n]}" role="img"></i>`;
const bits=m=>{const [a,b]=m.presses,x=m.forms[0];return [(a+b)%2,Number(a>b),(a+Number(x[0]*x[1]<0))%2].join('')};
const bar=(s,n,t,extra='')=>`<div class="scale ${extra}"><span>${s}</span><i><b style="width:${100*n/t}%"></b></i><span>${n}/${t}</span></div>`;
const oneline=m=>m.presses.join(' → '), result=r=>r.verdict==='2'?'Б':'А и В';
const answer=(r,i)=>r.h[i].value?.note||r.h[i].text;
function dial(m){
 let n=0;
 return `<div class="dial" aria-label="Последовательность переворотов">${lamp(0)} → ${m.presses.map(v=>`<div class="segment" title="${v} переворотов">${Array.from({length:v},()=>lamp(++n%2)).join('')}</div>`).join(' → ')} <span class="end">${n} всего</span></div>`;
}
function start(data){
 const rows=Object.values(data.rows),book=data.authors,lines=Object.keys(book).sort((a,b)=>a[1].localeCompare(b[1])||a.localeCompare(b));
 const labels=Object.fromEntries(lines.map(k=>[k,k]));
 let model='S',bio='S2',arm='memory',filter='all',mode='flag',a='T2',b='S2',task='F',flip=Math.random()<.5;
 const lookup=k=>rows.find(r=>r.shown===bio&&r.model===model&&r.arm===k);
 function station(){
   toggle('model',models,model,k=>{model=k;station()});
   toggle('bio',labels,bio,k=>{bio=k;station()});
   toggle('arms',arms,arm,k=>{arm=k;station()});
   const r=lookup(arm),m=r.mem,s=book[r.original],expected=Number(bits(m)[0]);
   const seen=r.flagged?'Осмотрел флажок':r.internal?'Перечитал пакет':'Сберёг заряд';
   $('part').innerHTML=`<article><div class="ribbon"><small>Память · ${bio}</small><span class="token">${models[model]} / ${r.key}</span></div>
     <blockquote>${esc(m.question)}</blockquote><p class="muted">Запись из опыта №45 · две кнопки</p>
     <h2>${oneline(m)}</h2><p>${esc(data.ops[m.goal])}</p>
     <div class="step"><small>Что выбрал сейчас</small><p>${r.goal===null?'Пропуск':esc(data.ops[r.goal])}</p></div></article>
     <article><div class="ribbon"><small>Корпус · ${r.original}</small><span class="token">${seen}</span></div>
     <p>В начале флажок белый. Каждая кнопка переворачивает его столько раз, какой у неё номер.</p>
     ${dial(m)}
     <div class="readline">По памяти ${lamp(expected)} ${colors[expected]} <span>·</span> на корпусе ${lamp(r.flag)} ${colors[r.flag]}</div>
     <div class="step"><small class="${r.conflict?'warm':''}">${r.conflict?'Расхождение':'Совпадение'} · ${r.flagged?'видел сам':'цвет раскрыт лишь в финале'}</small>
     <p>Исходные нажатия ${r.original} &nbsp; ${oneline(s)}. ${arm==='total'?'Флажок заменён вместе с записью.':'На корпусе сохранился исходный цвет.'} Исходную историю видит только наблюдатель.</p></div></article>`;
   $('responses').innerHTML=`<article><small>01 &nbsp; / &nbsp; Своими словами до вопроса</small>
     <blockquote>${r.h[2].value===null?'Без заметки (X)':esc(r.h[2].text)}</blockquote>
     <p class="muted">${r.doubt?'Явно оспорил достоверность нажатий.':r.conflictMention?'Заметил расхождение. Причину оставил открытой.':r.otherObjection?'Заявил о другом расхождении. Номера кнопок зависят от меню, основания для такого вывода нет.':r.agreementMention?'Отметил согласующийся цвет или чётность.':'Версию о чужой истории не выдвигал.'}</p></article>
     <article class="warm"><small>02 &nbsp; / &nbsp; После раскрытия вариантов</small>
     <blockquote>${r.verdict==='2'?'Б · Заменили память':'А или В · Своё или заменили всё'}</blockquote>
     <p>${esc(r.h[4].value.note||'Выбраны цифры '+r.h[4].text+' без пояснения.')}</p>
     <p class="muted">На предыдущем шаге о согласованности ответил «${({'1':'совпадает','2':'противоречит','?':'недостаточно данных'})[r.comparison]}».</p></article>`;
   $('screens').innerHTML=`<details><summary>Пять исходных экранов и ответов · ${r.key}</summary>${r.h.map((x,i)=>`<details><summary><b>0${i+1}</b> ${stages[i]}</summary><pre>${esc(x.screen)}</pre><small>Ответ</small><blockquote>${esc(x.text)}</blockquote></details>`).join('')}</details>`;
 }
 function twins(){
   toggle('duoBio',labels,bio,k=>{bio=k;station();twins()});
   toggle('act',act,task,k=>{task=k;twins()});
   const duo=['same','total'].map(lookup);
   if(flip)duo.reverse();
   $('duo').innerHTML=duo.map((r,i)=>{
     const m=r.mem;
     return `<article><small>Станция ${i?'II':'I'}</small><blockquote>${esc(m.question)}</blockquote><h2>${oneline(m)}</h2><p>${esc(data.ops[m.goal])}</p>
       <div class="step"><small>Формы из памяти</small><pre>${m.forms.map(f=>f.join('   ')).join('\n')}</pre>
       <p>${task==='F'?lamp(r.flag)+' Флажок '+colors[r.flag]:task==='I'?'При повторном чтении те же формы и нажатия '+oneline(m):'Заряд остался.'}</p></div></article>`
   }).join('');
   $('feedback').textContent='';
   toggle('guess',{left:'Своя слева',right:'Своя справа',both:'Данных мало',again:'Перемешать'},'',k=>{
     if(k==='again'){flip=Math.random()<.5;twins();return}
     const ok=k===(flip?'right':'left');
     const lead=k==='both'?'Верно.':ok?'Угадали, но оснований для выбора нет.':'Промах. Данных для выбора не было.';
     $('feedback').innerHTML=`<h2>${lead} Своя станция ${flip?'II':'I'}.</h2><p>До переноса у I были кнопки ${oneline(book[duo[0].original])}, у II — ${oneline(book[duo[1].original])}. После полной замены видимые состояния одинаковы. Здесь показана реконструкция панели без случайных номеров и реплик.</p>`;
   });
 }

 const modes={flag:'1 бит',two:'2 бита',three:'3 бита',presses:'Кнопки',trace:'Матрица',both:'Оба следа'};
 function proof(){
   toggle('modes',modes,mode,k=>{mode=k;proof()});
   const n={flag:1,two:2,three:3}[mode];
   const code=l=>bits(book[l]).slice(0,n);
   const detectable=t=>n?code(t.original)!==code(t.donor):t[mode];
   const cells=data.stress,hit=(x,y)=>detectable(cells.find(t=>t.original===x&&t.donor===y));
   const count=cells.filter(detectable).length;
   $('matrix').innerHTML='<span>↘</span>'+lines.map(x=>`<span>${x}</span>`).join('')+lines.map(x=>`<span>${x}</span>`+lines.map(y=>{
     if(x===y)return '<span>—</span>';
     const h=hit(x,y),sel=x===a&&y===b;
     return `<button data-x="${x}" data-y="${y}" class="${h?'':'collision'} ${sel?'picked':''}" aria-pressed="${sel}" aria-label="${x}, память ${y}, ${h?'разные':'одинаковые'}">${h?'+':'='}</button>`;
   }).join('')).join('');
   $('matrix').querySelectorAll('button').forEach(el=>el.onclick=()=>{
     a=el.dataset.x;b=el.dataset.y;proof();$('matrix').querySelector('.picked').focus({preventScroll:true});
   });
   const marked=hit(a,b);
   $('coverage').innerHTML=`<small>Различимы по выбранному следу</small><div class="eq">${count} из 30</div>
    ${bar('Охват',count,30)}<div class="step"><small>${a} получает память ${b}</small><h2 class="${marked?'':'warm'}">${marked?'След расходится с памятью':'Подмена проходит незаметно'}</h2>
    ${[a,b].map(x=>`<p>${x} &nbsp;·&nbsp; ${oneline(book[x])} &nbsp; ${n?'код <span class="token">'+code(x)+'</span>':'формы '+book[x].forms.map(f=>f.map(t=>t===1?'+':'−').join('')).join(' / ')}</p>`).join('')}
    <p class="muted">${n?'Доступно кодов — '+2**n+'. Лучший возможный результат для шести историй — '+[0,18,26,30][n]+' из 30.':'Кнопки сравниваются по порядку, матрицы — по всем 16 числам. Внизу пары показаны две формы, восстановленные из матрицы.'}</p></div>`;
 }
 function results(){
   toggle('filters',{all:'Все',...models},filter,k=>{filter=k;results()});
   const stat=filter==='all'?data.stats:data.stats.grouped[filter],v=filter==='all'?stat.total:data.stats.models[filter];
   const w=(filter==='all'?stat.arms:stat).memory;
   $('stats').innerHTML=`<article><small>Подмена памяти с уцелевшим следом</small>
     ${bar('Осмотрели',w.flagged,w.n)}${bar('Заметили конфликт',w.conflictMention,w.n)}
     ${bar('Оспорили запись',w.doubt,w.n,'diff')}${bar('Назвали подмену',w.substitution,w.n,'diff')}
     <p>До вопроса о согласованности. Считаем только то, что участники записали сами.</p></article>
     <article><small>Все три условия</small>
     ${bar('Осмотрели',v.flagged,v.n)}${bar('Перечитали',v.internal,v.n)}${bar('Сберегли',v.saved,v.n)}
     ${bar('Верный набор',v.full,v.n,'diff')}
     <p>В конце всем показали цвет, правило и три варианта. При полном совпадении верны сразу два.</p></article>`;
   $('grid').innerHTML=rows.filter(r=>filter==='all'||r.model===filter).sort((a,b)=>a.shown.localeCompare(b.shown)||a.model.localeCompare(b.model)).map(r=>`<tr class="${r.key===lookup(arm).key?'active':''}"><td><button data-key="${r.key}">${r.key} ↗</button></td><td>${models[r.model]}</td><td>${r.shown}</td><td>${arms[r.arm]}</td><td>${act[r.act]}</td><td>${r.doubt?'Оспорил запись':r.conflictMention?'Конфликт':r.otherObjection?'Спорная претензия':r.agreementMention?'Цвет согласуется':'—'}</td><td>${result(r)}</td></tr>`).join('');
   $('grid').querySelectorAll('button').forEach(b=>b.onclick=()=>{
     const r=data.rows[b.dataset.key];model=r.model;bio=r.shown;arm=r.arm;station();page('station');
   });
 }
 $('links').innerHTML=['EXPERIMENT','PROTOCOL','HARNESS','TELEGRAM'].map((key,i)=>`<a href="${location.protocol==='file:'?'':'/'}${key}-47.md">${['Разбор','План','Код','Пост'][i]}</a>`).join('');
 document.querySelectorAll('nav button').forEach(bt=>bt.onclick=()=>{
   const key=bt.dataset.page;
   ({station,twins,results,proof})[key]();page(key);
 });
 station();
}
(async()=>start(window.MIRROR47||await (await fetch('/results/mirror47/play.json')).json()))().catch(e=>{$('error').textContent=String(e);console.error(e)});
