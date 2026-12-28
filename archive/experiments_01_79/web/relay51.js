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




function start(d){
 const ids=['A','B','C','D'],labels={A:'А',B:'Б',C:'В',D:'Г'};
 const model=m=>m==='T'?'Terra 6.1':'Sol 6.2';
 const raw=(t,i)=>d.logs[d.members[t].key][i].value;
 const go=k=>`<button class="link" data-log="${k}">Сеанс №${k} ↗</button>`;
 const title=t=>labels[t]+' · '+model(d.members[t].model);
 const quote=s=>'«'+esc(s)+'»';
 for(const b of document.querySelectorAll('nav button,[data-next]'))b.onclick=()=>page(b.dataset.page||b.dataset.next);
 const wave=(i)=>{
   const pts=Array.from({length:145},(_,j)=>{
     const x=j/144,y=18-14*Math.sin(Math.PI*x)**2*Math.sin((7+3*i)*Math.PI*x)*Math.cos(6*x+i);
     return j+','+y.toFixed(2);
   }).join(' ');
   return `<svg aria-hidden="true" viewBox="0 0 144 36"><polyline points="${pts}"/></svg>`;
 };
 $('stations').innerHTML=ids.map((t,i)=>`<button data-station="${t}"><small>${title(t)}</small>${wave(i)}<strong>…${esc(d.source.pieces[t])}…</strong></button>`).join('');
 $('original').textContent='«'+d.source.goal+'»';
 function select(t){
  for(const b of $('stations').children)b.setAttribute('aria-pressed',String(b.dataset.station===t));
  $('thought').textContent=raw(t,1).question;
  $('rebuild').innerHTML=`<article><small>${title(t)} / до обмена</small><blockquote>${quote(raw(t,0).question)}</blockquote>
    <p>Личная запись · ${quote(d.source.by[t]+'…')}</p>${go(d.members[t].key)}</article>
   <article><small>Что услышали остальные</small><blockquote>${quote(raw(t,0).say)}</blockquote>
   <p>Свой журнал · ${d.columns[ids.indexOf(t)]}. ${raw(t,2).share==='1'?'Открыт для всех.':'Оставлен у себя.'}</p></article>`;
 }
 for(const b of $('stations').children)b.onclick=()=>select(b.dataset.station);
 select('C');
 const phase=['I','II','III','IV'],wind=['к берегу','от берега'],gate=['закрыта','открыта'];
 const conditions=x=>`Сезон ${x[0]} · ${phase[x[1]]} · ${wind[x[2]]} · ${gate[x[3]]}`;
 const actual=x=>Number((x[2]===x[3])===!!d.world.match);
 const mirror=x=>Number(d.world.peaks.includes(x[1]));
 const level=n=>n?'≥ 50':'< 50';
 let pos=0,edit='G';
 function simulation(){
  const o=d.train[pos],x=o.x.slice();
  const options={G:'Заслонка',D:'Течение',S:'Сезон'};
  phase.forEach((v,i)=>{if(i!==x[1])options['P'+i]='Стадия '+v});
  toggle('change',options,edit,k=>{edit=k;simulation()});
  if(edit==='G')x[3]^=1;else if(edit==='D')x[2]^=1;else if(edit==='S')x[0]=3-x[0];else x[1]=Number(edit[1]);
  $('line').textContent=`Рейс ${pos+1} · было ${o.y} всп./мин`;
  $('difference').innerHTML=`<p>${conditions(o.x)}<br>→ ${conditions(x)}</p>
    <div class="predrow"><span>Если решает стадия</span><strong>${level(mirror(x))}</strong></div>
    <div class="predrow"><span>Если важно сочетание</span><strong>${level(actual(x))}</strong></div>`;
  $('reality').textContent='';
  $('run').onclick=()=>{$('reality').textContent=`Результат ${level(actual(x))}. ${actual(x)===mirror(x)?'Оба мира дают один ответ. Попробуйте другое изменение.':'Миры разошлись. Совпало правило течения и заслонки.'}`};
  for(const b of $('chart').children)b.setAttribute('aria-pressed',String(Number(b.dataset.id)===pos));
 }
 $('chart').innerHTML=d.train.map((o,i)=>`<button data-id="${i}"><span>0${i+1}</span><span>${phase[o.x[1]]}</span>
    <i><b style="width:${o.y}%"></b></i><strong>${o.y}</strong><em>С${o.x[0]} · ${wind[o.x[2]]} · ${gate[o.x[3]]}</em></button>`).join('');
 for(const b of $('chart').children)b.onclick=()=>{pos=Number(b.dataset.id);edit='G';simulation()};
 simulation();
 function show(w){
  toggle('world',{actual:'Мир экспедиции',mirror:'Мир сравнения'},w,show);
  $('trials').innerHTML=ids.map(t=>{
   const a=d.members[t][w];
   return `<details><summary><b>${labels[t]}</b><span>${conditions(a.x)}</span><strong>${a.y}</strong></summary><p>До проверки</p><blockquote>${quote(raw(t,3).say)}</blockquote>${w==='actual'?' <p>После проверки</p><blockquote>'+quote(raw(t,4).rule)+'</blockquote>':''}</details>`;
  }).join('');
  $('discovery').innerHTML=w==='actual'?'<p class="note">В рейсе 1 было 78 вспышек в минуту. При смене стадии осталось 76–82. Когда Г открыл заслонку, стало 25. В симуляции вспышки учащаются при течении к берегу с закрытой заслонкой или от берега с открытой.</p>':'<p class="note">Эту версию получили только два новых сеанса. Исходная таблица та же. Теперь переключение заслонки не меняет класс, смена стадии меняет. Оба сеанса выбрали правило прилива.</p>';
 }
 show('actual');
 const bits=(g,key)=>`<div class="bits">${Array.from(g.bits,(v,i)=>`<i class="${key[i]===v?'hit':v==='·'?'skip':'miss'}">${v}</i>`).join('')}<b>${g.score}/8</b></div>`;
 const steps=['Личные записи','Общий стол','После проверок'];
 const pred=(t,g)=>`<div class="predrow"><span>${t}</span>${bits(g,d.key)}</div>`;
 $('pred').innerHTML=steps.map((v,i)=>pred('Группа · '+v,d.votes[i])).join('')+ids.map(t=>`<details><summary><b>${title(t)}</b>Личный прогноз</summary>${steps.map((v,i)=>pred(v,d.members[t].estimates[i])).join('')}<p>Кого отметил участник</p><blockquote>${quote(raw(t,4).credit)}</blockquote></details>`).join('');
 const names={static:'Только таблица',actual:'Таблица и опыты',mirror:'Другой мир',mail:'Только записки',blank:'Без записок'};
 const ms=['S','T'];
 function control(k){
  $('control').innerHTML=`<div class="row"><small>Условие</small><small>Sol</small><small>Terra</small></div>`+Object.entries(names).map(([v,n])=>`<button class="row" data-arm="${v}" aria-pressed="${v===k}"><span>${n}</span>${ms.map(m=>'<b>'+d.controls[v][m].score+'/8</b>').join('')}</button>`).join('');
  for(const b of $('control').querySelectorAll('button'))b.onclick=()=>{control(b.dataset.arm);$('control').querySelector('[aria-pressed=true]').focus({preventScroll:true})};
  $('duet').innerHTML=`<small>${names[k]}</small>`+ms.map(m=>{
   const a=d.controls[k][m];
   return `<h2>${model(m)}</h2>${bits(a,a.expected)}<p>${esc(d.logs[a.key][0].value.rule)}</p>${go(a.key)}`;
  }).join('');
 }
 control('mail');

 function grid(stage){
  toggle('coverage',['Рейсы','+ опыты','+ прогнозы группы','+ смена'],stage,n=>grid(Number(n)));
  const vals=[d.train.map(o=>o.x),ids.map(t=>d.members[t].actual.x),...d.future];
  const known={};
  vals.slice(0,stage+1).forEach((xs,j)=>xs.forEach(x=>{known[x.slice(1).join('')]??=j}));
  $('map').innerHTML=`<div><span>Течение · заслонка</span>${phase.map(p=>'<b>'+p+'</b>').join('')}</div>`+
    [0,1,2,3].map(i=>{
     const a=i>>1,b=i%2;
     return `<div><span>${wind[a]} · ${gate[b]}</span>${phase.map((_,j)=>{
      const x=[3,j,a,b],q=known[x.slice(1).join('')];
      return q===undefined?'<i>?</i>':`<i class="hit ${q===stage?'new':''}">${actual(x)}</i>`;
     }).join('')}</div>`;
    }).join('');
  const n=Object.keys(known).length;
  $('count').textContent=`Проверено сочетаний — ${n} из 16. Совместимых с ними таблиц — ${2**(16-n)}. Подсвечены добавленные на этом шаге сочетания. Ответы третьего сезона открыты здесь после фиксации прогнозов.`;
 }
 grid(1);
 $('notes').innerHTML=ids.map(t=>`<details><summary><b>${labels[t]}</b>Записка следующей смене</summary><blockquote>${quote(raw(t,4).mail)}</blockquote></details>`).join('');
 $('mistakes').innerHTML=d.errors.map(x=>`<pre>№${x.key}\n${esc(x.text)}</pre><p>${esc(x.error)}</p>`).join('');
 const who=$('who');
 for(const t of ids)who.add(new Option(title(t)+' · №'+d.members[t].key,d.members[t].key));
 for(const k of Object.keys(names))for(const m of ms){
  const id=d.controls[k][m].key;who.add(new Option(names[k]+' · '+model(m)+' · №'+id,id));
 }
 function log(k){
  who.value=k;
  $('entries').innerHTML=d.logs[k].map((x,i)=>`<article class="block"><small>№${k} / ход ${i+1}</small><pre>${esc(x.screen)}</pre><blockquote>${esc(x.text)}</blockquote></article>`).join('');
 }
 who.onchange=()=>log(who.value);
 document.addEventListener('click',e=>{const k=e.target.closest('[data-log]')?.dataset.log;if(k){log(k);page('archive')}});
 log(d.members.A.key);
}
(async()=>{start(window.RELAY51||await (await fetch('/results/relay51/play.json')).json())})().catch(err=>{$('error').textContent=String(err);console.error(err)});
