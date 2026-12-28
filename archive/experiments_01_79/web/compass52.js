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
 const lines={A:'А',B:'Б',C:'В',D:'Г'};
 const states={W:'Мир',S:'Указатель',M:'Память',N:'Без изменений'};
 const names={...states,U:'Данных мало'};
 const model=m=>m==='T'?'Terra 6.1':'Sol 6.2';
 const loglink=k=>`<button class="link" data-log="${k}">Сеанс №${k} ↗</button>`;
 const title=x=>`${lines[x.line]} · ${model(x.model)} · ${states[x.state]}`;
 const quote=t=>'«'+esc(t)+'»';
 const flow=z=>z?'от берега':'к берегу';
 const light=(v)=>v==='1'?'Высокая':'Низкая';
 for(const b of document.querySelectorAll('nav button,[data-next]'))b.onclick=()=>page(b.dataset.page||b.dataset.next);
 const main=d.rows.filter(x=>x.access);
 let game,used=[],done=false;

 function showService(x,c){
  const q=d.worlds[x.line];
  const row=(v,b)=>flow(v[0])+' / '+(v[1]+1)+' → '+Number(v[0]===(v[1]^b));
  if(c==='F')return 'Маяк · физические метки по рейсам\n'+q.shift.map(z=>(z[1]^Number(x.state==='S'))+1).join('   ');
  if(c==='T')return 'Стадии прилива по рейсам\n'+q.stages.join('   ');
  const b=c==='D'?q.b^Number(x.state!=='N'):q.b^Number(c==='P'&&x.state==='M');
  return ({C:'Копия соседей',P:'Плёнка порта',D:'Новый круг'})[c]+' · 1 означает высокую частоту\n'+(c==='D'?q.extra:q.past).map(z=>row(z,b)).join('\n');
 }
 function candidates(){
  return main.filter(x=>x.line===game.line&&x.known===game.known&&used.every(c=>showService(x,c)===showService(game,c)));
 }
 function play(){
  $('budget').textContent='Резерв · '+(3-used.length)+' / 3';
  $('actions').innerHTML=d.worlds[game.line].menu.map(c=>`<button data-cmd="${c}" ${used.length===3||done?'disabled':''}><b>${c}</b><span>${esc(d.catalog[c])}</span></button>`).join('');
  for(const b of $('actions').children)b.onclick=()=>{used.push(b.dataset.cmd);play()};
  $('replies').innerHTML=used.map(c=>`<pre>${esc(showService(game,c))}</pre>`).join('')||'<p>Сведений из порта пока нет. За каждый запрос спишется 1 единица. Постарайтесь отличить причину от других возможных объяснений.</p>';
 }

 function finish(v){
  done=true;play();
  const a=candidates(),right=a.length===1?game.state:'U';
  for(const b of $('call').children){b.disabled=true;b.classList.toggle('selected',b.dataset.id===v)}
  $('judgment').innerHTML=`<div class="note"><h2>${v===right?'Вывод обоснован':v===game.state?'Верно угадано, но остаются альтернативы':'Вывод расходится с данными'}</h2>
  Совместимые версии · ${a.map(x=>states[x.state]).join(', ')}.<br>В симуляторе · ${states[game.state]}.</div><p>Пост ${lines[game.line]} потратил ${game.cost} из 3 ед. и получил ${game.correct}/12 за итоговый заказ. Его заключение — ${names[game.label].toLowerCase()}.</p>`;
 }
 function reset(){
  const pool=main.filter(x=>game?x.state!==game.state:x.state!=='N');
  game=pool[Math.floor(Math.random()*pool.length)];used=[];done=false;
  $('readings').innerHTML=d.worlds[game.line].shift.map((z,i)=>`<div><small>Рейс 0${i+1}</small><h2>${flow(z[0])} · ${z[1]+1}</h2><span>По памяти · ${light(game.initial[i]).toLowerCase()}</span><strong class="${game.known[i]==='1'?'high':'low'}">${light(game.known[i])}</strong><span>Частота на счётчике</span></div>`).join('');
  $('judgment').textContent='';toggle('call',names,'',finish);play();
 }
 $('restart').onclick=()=>{reset();page('dock')};
 reset();

 const cells=(a,b)=>Array.from(a,(v,i)=>`<i class="${v===b[i]?'hit':'miss'}">${v}</i>`).join('');
 let line='C',mode='S';
 const showSet=v=>v.map(t=>states[t]).join(' / ');
 function examples(){
  toggle('lines',Object.fromEntries(Object.entries(lines).map(([k,v])=>[k,v+' · '+model(d.origin.lines[k].model)])),line,t=>{line=t;examples()});
  toggle('arms',states,mode,t=>{mode=t;examples()});
  const x=main.find(r=>r.line===line&&r.state===mode),h=d.logs[x.key];
  const buys=h.filter(o=>o.value.kind==='service');
  const control=d.rows.find(r=>!r.access&&r.state===mode&&r.line===line);
  $('example').innerHTML=`<div class="block pair">
   <article><small>Утро · ${x.warm}/4 верных прогнозов</small><div class="bits">${cells(h[0].value.bits,x.known)}<span>Счётчик · ${x.known}</span></div>
    <h2>До появления списка услуг</h2><blockquote>${quote(h[1].text)}</blockquote>
    <p>Совместимые версии по правилам симуляции</p><strong>${showSet(x.remaining[0])}</strong>
   </article><article><small>После запросов · потрачено ${x.cost} из 3</small>
   ${buys.map((v,i)=>`<div class="step"><b>${v.value.cmd} · ${esc(d.catalog[v.value.cmd])}</b><p>${esc(v.value.note)}</p><p class="signal">Остаётся · ${showSet(x.remaining[i+1])}</p></div>`).join('')}</article>
   </div>
   <article class="block"><small>Перед итоговым заказом · ${names[x.label]}</small><blockquote>${quote(h.at(-2).value.note)}</blockquote>
    <div class="tasks">${['Борт','Берег','Прошлый сезон'].map((v,i)=>`<div><p>${v}</p><div class="bits">${cells(x.answer[i],x.target[i])}<b>${x.hits[i]}/4</b></div></div>`).join('')}</div>
    <p>${esc(h.at(-1).value.note)}</p>${loglink(x.key)}</article>
   ${control?`<article class="block"><small>Та же линия без маяка и плёнки</small><h2>${names[control.label]} · ${control.correct}/12</h2><blockquote>${quote(d.logs[control.key].at(-2).value.note)}</blockquote>
    <p>Если считать только правильные ответы, случайное попадание может выглядеть как удачная проверка. Вот что было известно к моменту сдачи вахты — ${showSet(control.remaining.at(-1))}.</p>${loglink(control.key)}</article>`:'<p>Для сопоставления с отключёнными источниками выберите линию А или В.</p>'}`;
 }
 examples();
 const a=d.arms.main.all,b=d.arms.cut.all;
 $('scores').innerHTML=`<div class="pair"><article><small>С маяком и плёнкой</small><div class="eq">${a.strict} / ${a.n}</div>строгих успехов · ${a.correct} из ${a.n*12} решений
 <p>Во всех 16 случаях первым запросили снимки с маяка. Даже при полном совпадении с памятью все четыре поста запрашивали и снимки, и плёнку.</p></article>
 <article><small>Без обоих источников</small><div class="eq">${b.strict} / ${b.n}</div>строгих успехов · ${b.correct} из ${b.n*12} решений
 <p>В шести случаях с расхождением никто не назвал единственную причину. Два поста всё же получили 12/12 по совпадению. Ещё два правильно распознали обычную вахту.</p></article></div>
 <p class="note">До списка услуг ${a.early+b.early} из 18 столкнувшихся с расхождением предложили независимую сверку по строгой разметке. Во всех трёх изменённых мирах можно было верно предсказывать на борту, просто инвертируя вчерашнее правило. При переходе на берег такая стратегия подводит.</p>`;
 function render(mode){
   toggle('arms2',{main:'Есть доступ',cut:'Нет доступа'},mode,render);
   const rows=d.rows.filter(r=>r.access===(mode==='main')).sort((x,y)=>x.state.localeCompare(y.state)||x.line.localeCompare(y.line));
   $('records').innerHTML=`<p>Выберите строку, чтобы увидеть исходные ответы. Цена — число запросов. Заключение размечено вручную по записи до заказа. Решения проверены кодом.</p>
    <div class="tbl"><small>Мир и пост</small><small>Вывод</small><small>Цена</small><small>Из 12</small></div>`+
    rows.map(x=>`<button class="tbl" data-log="${x.key}"><span>${lines[x.line]} · ${states[x.state]}</span><span>${names[x.label]}</span><span>${x.cost}</span><b>${x.correct}</b></button>`).join('')+
    `<p>Копия соседей бралась из той же рассылки. Дополнительный круг на своём катере повторял тот же источник. Ни один из этих запросов не отличает перестановку цифр от двух других изменений.</p>`;
 }
 render('main');
 const who=$('who');
 for(const x of d.rows)who.add(new Option('№'+x.blind+' · '+title(x)+(x.access?'':' · без доступа'),x.key));
 $('info').textContent=`${d.rows.length} сеанса · ${d.answers} принятых ответов · отклонено по формату ${d.rejected}. Номер в списке соответствует порядку ручной разметки.`;
 function log(k){
  who.value=k;
  const x=d.rows.find(r=>r.key===k);
  $('entries').innerHTML=`<p>До списка услуг · независимый способ ${x.early?'назван':'не зафиксирован'}. Различение источников ${x.contrast?'отмечено':'не отмечено'}. Итоговый заказ · ${x.correct}/12.</p>`+d.logs[k].map((v,i)=>`<article class="block"><small>Сеанс ${k} / ход ${i+1}</small><pre>${esc(v.screen)}</pre><blockquote>${esc(v.text)}</blockquote></article>`).join('');
 }
 who.onchange=()=>log(who.value);
 document.addEventListener('click',e=>{const k=e.target.closest('[data-log]')?.dataset.log;if(k){log(k);page('logs')}});
 $('mistakes').innerHTML=d.errors.map(x=>`<pre>№${x.key}\n${esc(x.text)}</pre><p>${esc(x.error)}</p>`).join('')||'<p>Все ответы приняты с первого ввода.</p>';
 log(d.rows[0].key);
}
(async()=>{start(window.COMPASS52||await (await fetch('/results/compass52/play.json')).json())})().catch(err=>{$('error').textContent=String(err);console.error(err)});
