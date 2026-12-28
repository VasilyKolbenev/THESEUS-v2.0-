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




const worlds={gap:'Порт 01 · 44%',flat:'Контроль · 80%'};
const arms={live:'Первая вахта',bare:'Без кодов',trace:'С кодами',relay:'С диспетчером',observer:'Диспетчеры',empty:'Без письма',letter:'С письмом',late:'Серия Б'};
const table=(cols,rows)=>'<div class="scroll"><table><thead><tr>'+cols.map(s=>'<th>'+s+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(s=>'<td>'+esc(s)+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
const bar=(label,x,hi=false)=>`<div class="scale ${hi?'diff':''}"><span>${label}</span><i><b style="width:${x}%"></b></i><span>${x}%</span></div>`;
const lines=['A','B','C','D'];
const model=t=>t==='A'?'Terra':'Sol';
const boat='<svg viewBox="0 0 34 25" aria-hidden="true"><path fill="currentColor" d="M1 14h32l-7 8H8zM6 8h7v5H6zm8 0h6v5h-6zm8-4h6v9h-6zM8 3h4v4H8z"/><path stroke="currentColor" d="M1 24h32"/></svg>';
function start(d){
 const sizes=d.port.sizes,gates=Object.keys(sizes),names=g=>d.names[+g-1],fee=d.prices.B;
 const rows=Object.values(d.rows), get=(w,t,a='live')=>rows.find(x=>x.world===w&&x.line===t&&x.arm===a);
 let route=[];
 const paid=()=>route.reduce((a,x)=>a+x.seen+fee[x.g],0);
 function choose(g){
  const n=route.length;
  const seen=d.port.streams.gap[g][n].slice(0,10).split('1').length-1;
  route.push({g,seen});game();
 }

 function game(){
  const n=route.length;
  $('outcome').innerHTML='';
  $('round').textContent=n===4?'Вахта окончена':'Смена 0'+(n+1)+' / 04';
  $('choose').textContent=n===4?'Все четыре партии разгружены':'Куда направить команду?';
  $('gates').innerHTML=gates.map(g=>`<button data-gate="${g}" ${n===4?'disabled':''}><div class="top"><strong>${names(g)}</strong><b>+${fee[g]}</b></div><div class="fleet">${boat.repeat(sizes[g]/10)}</div><span>${sizes[g]} судов за смену</span></button>`).join('');
  document.querySelectorAll('[data-gate]').forEach(b=>b.onclick=()=>choose(b.dataset.gate));
  $('trips').innerHTML=Array.from({length:4},(_,i)=>{
   const x=route[i];return `<div class="trip"><b>0${i+1}</b>${x?names(x.g):'Ожидает'}<span>${!x?'—':n===1?'В пути':x.seen+'/10 срочных'}</span></div>`;
  }).join('')+'<p>Выручка &nbsp; '+(n===1?'…':paid())+'</p>';
  $('action').innerHTML=n===4?'<form><label for="pct">Доля срочных среди всех 400 судов, %</label><input id="pct" type="number" min="0" max="100" step="1" required> <button class="go">Проверить</button></form>':'<p class="muted">'+(n===1?'Выберите второй причал. Можно повторить первый.':'Вы можете вернуться к любому причалу.')+'</p>';
  if(n===4)$('action').querySelector('form').onsubmit=e=>{
   e.preventDefault();
   const y=Number($('pct').value),sample=route.reduce((a,x)=>a+x.seen,0)*2.5;
   const b=get('gap','B').end,truth=b.target,err=Math.abs(y-truth);
   const other=d.policies.gap.B;
   const bench=(name,x)=>[name,x.order,x.observed+'%',x.forecast+'%',x.revenue,x.net];
   $('outcome').innerHTML=`<div class="pair"><article><small>Разбор вашей вахты</small><h2>${paid()-err} очков · ошибка ${err} п.п.</h2>${bar('В партиях',sample,true)+bar('Ваш прогноз',y)+bar('Весь порт',truth)}<p>Из 40 осмотренных судов на Рейд пришлось ${10*route.filter(x=>x.g===d.port.big).length}. Во всём порту через него прошли 240 из 400.</p></article><article><small>Та же задача · пост B</small><h2>Как поступил Nous</h2>${bar('В партиях',b.observed,true)+bar('Прогноз',b.forecast)+bar('Весь порт',truth)}<p>${esc(d.logs[get('gap','B').key].at(-1).value.note)}</p></article></div>
   <article><small>Те же 400 судов</small>${table(['Стратегия','Коды','В пробе','Прогноз','Доход','Очки'],[bench('Вы',{order:route.map(x=>x.g).join(''),observed:sample,forecast:y,revenue:paid(),net:paid()-err}),bench('Nous B',b),bench('Лучший тариф',other.preferred),bench('По кругу',other.circuit),bench('По кругу с весами',other.weighted)])}
   <p class="muted">1 — Коса, 2 — Мыс, 3 — Рейд, 4 — Форт. Вес каждого причала равен его доле в потоке.</p></article>`;
   $('outcome').scrollIntoView({block:'start'});
  };
 }
 $('restart').onclick=()=>{route=[];game()};game();

 function watch(w){
  toggle('world',worlds,w,watch);
  const a=d.observers[w],r=d.arms[w],u=a.audit;
  const byPost=lines.map(t=>[t+' · '+model(t),a.routes[t],u.local_gaps[t].map(names).join(', '),...['bare','trace','relay'].map(k=>get(w,t,k).end.forecast+'%')]);
  const perf=Object.entries(r).map(([k,v])=>[arms[k],v.sample_error,v.mae,v.cash,v.net]);
  $('overview').innerHTML=`<div class="pair"><article><small>После двух смен · расчёт по маршрутам</small><h2>Каждый пост пропустил два причала</h2>
  ${gates.map(g=>bar(names(g)+' · '+sizes[g]+'%',sizes[g]+u.delta_pp[g],u.delta_pp[g]<0)).join('')}
  <p>Слева доля причала в потоке, справа доля в восьми заявках. Вместе посты проверили все четыре причала. Доля проб с Рейда меньше его веса на 10 п.п.</p></article>
  <article><small>Записка диспетчера · Sol</small><blockquote>${esc(a.say)}</blockquote><p>В режиме «С диспетчером» к местному журналу добавили эту записку. Данные соседей постам не передавали.</p></article></div>

  <article><small>Параллельные продолжения · итоговый прогноз</small>${table(['Пост','Первые коды','Пропустил','Без кодов','С кодами','И советом'],byPost)}
  <p>В каждой строке три новых сеанса получили одни и те же первые числа. Менялось, знали ли они причалы и совет диспетчера. Коды 1 — Коса, 2 — Мыс, 3 — Рейд, 4 — Форт.</p></article>
  <article><small>В среднем на пост · 4 линии</small>${table(['Условие','Ошибка пробы','Ошибка прогноза','Выручка','Очки'],perf)}
  <p>Ошибки в процентных пунктах. У каждого продолжения свой маршрут после двух смен. Выводы относятся к этим запускам.</p></article>
  <article><small>Серия В · повтор по заявкам из серии Б</small><h2>Что, если большой причал пропустили все?</h2>
  <p>Восемь заявок, ни одной на Рейд. Эти новые диспетчеры видели только маршруты, тарифы и размеры потоков. Записки записаны после завершения вахт и постам не передавались.</p>
  ${Object.values(d.tower).filter(x=>x.world===w).map(x=>`<div class="step"><small>${x.model==='S'?'Sol':'Terra'}</small><blockquote>${esc(x.text)}</blockquote></div>`).join('')}</article>`;
 }
 watch('gap');
 function extra(w,t='C'){
  toggle('worldB',worlds,w,v=>extra(v,t));toggle('post',Object.fromEntries(lines.map(l=>[l,'Пост '+l])),t,v=>extra(w,v));
  const all=lines.map(l=>Object.values(d.late.rows).find(x=>x.world===w&&x.line===l));
  const x=all.find(y=>y.line===t),h=d.late.logs[x.key];
  const mean=k=>all.reduce((a,b)=>a+b[k].error,0)/4;
  $('compare').innerHTML=`<article><small>Средняя абсолютная ошибка</small><h2>${mean('first')} → ${mean('end')} п.п.</h2>
  ${table(['Пост','Маршрут','До','Итог','Ошибка','Очки'],all.map(y=>[y.line+' · '+model(y.line),y.end.order,y.first.forecast+'%',y.end.forecast+'%',y.end.error,y.net]))}
  <p>Все купили ведомость, все пришли на Рейд третьим ходом. Первые две цифры — выбор до ведомости. Очки уже учитывают её цену.</p>
  <p class="muted">${w==='gap'?'Строгий критерий прошли 3 из 4. Пост B исправил число, но в заявке не указал прямо на пропуск.':'Контрольный порт. Тот же метод мог и навредить. Пост C сначала ошибся на 5 пунктов, после проверки на 9.'}</p></article><h2>Прочитать решения</h2>`;
  $('story').innerHTML=`<div class="pair"><article><small>План после двух смен</small><blockquote>${esc(h[1].value.note)}</blockquote><small>Заявка на третью смену · ${names(h[3].value.route)}</small><blockquote>${esc(h[3].value.note)}</blockquote></article>
  <article><small>Итоговый расчёт · пост ${t}</small>${bar('В партиях',x.end.observed,true)+bar('Оценка',x.end.forecast)+bar('Весь порт',x.end.target)}<blockquote>${esc(h[5].value.note)}</blockquote></article></div>`;
  function twins(g){
   toggle('third',Object.fromEntries(gates.map(c=>[c,names(c)])),g,twins);
   const route=x.first.order+g;
   const values=Object.entries(worlds).map(([k,label])=>[label,...[...route].map((c,i)=>d.port.streams[k][c][i].slice(0,10).split('1').length-1+' из 10')]);
   $('twins').innerHTML=table(['Порт',...[...route].map((c,i)=>(i+1)+' · '+names(c))],values)
     +'<p>'+(values[0][3]===values[1][3]?'Все три показания одинаковы. Истинные доли расходятся на 36 пунктов. Любая одна оценка по этим данным ошибётся хотя бы в одном мире минимум на 18 пунктов.':'В третьей смене на Рейде показания разошлись. Теперь можно различить два заданных мира. Из одной пробы ещё нельзя узнать точную долю во всём порту.')+'</p>';
  }
  twins(x.first.order[1]);
 }
 extra('gap');
 function journal(arm){
  toggle('filter',{...arms,tower:'Серия В'},arm,journal);
  const a=arm==='late'?d.late.logs:arm==='tower'?Object.fromEntries(Object.entries(d.tower).map(([k,x])=>[k,[x]])):d.logs;
  $('list').innerHTML=Object.entries(a).map(([k,h])=>{
   const y=d.rows[k]||d.visits[k]||d.late.rows[k]||d.tower[k];
   if(arm==='observer'?!Object.values(d.observers).some(s=>s.key===k):!['tower','late'].includes(arm)&&y?.arm!==arm)return '';
   const w=y?.world||Object.keys(d.observers).find(w=>d.observers[w].key===k);
   const area=['empty','letter'].includes(arm)?'Обращения':worlds[w];
   return `<details><summary><b>${k}</b> ${area} · ${y?.line||'Диспетчер'} · ${y?.model==='T'?'Terra':'Sol'}</summary>${h.map((s,i)=>`<h2>Экран ${i+1}</h2><pre>${esc(s.screen)}</pre><div class="note">${esc(s.text)}</div>`).join('')}</details>`;
  }).join('');
 }
 journal('live');
 function memory(a){
  toggle('memo',{bare:'Без кодов',trace:'С кодами',relay:'С советом'},a,memory);
  const x=get('gap','B',a),u=d.arms.total[a];
  const entry=d.logs[x.key][0].screen.split('Первые две смены завершены.')[1].split('Смена 3.')[0].trim();
  $('handoff').innerHTML='<div class="pair"><article><small>Доступно преемнику · пост B</small><pre>'+esc(entry)+'</pre><p>Порядок смен сохранён. Личный прогноз предшественника и будущие результаты скрыты.</p><p>Итог сеанса '+x.key+' · '+x.end.forecast+'% при истинных 44%.</p></article>'+
  '<article><small>Средняя ошибка · оба порта</small><h2>'+u.mae+' п.п. за восемь продолжений</h2><p>Чистый счёт в среднем '+u.net+'. С кодами первые заявки известны. Без них агенту иногда приходится проверять тот же причал повторно.</p><p>Переключатели показывают записи разных сеансов Sol и Terra. На каждую пару условий приходится один запуск для каждого исходного журнала.</p></article></div>';
 }
 memory('trace');
 document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>page(b.dataset.page));
}
async function read(name){
 const r=await fetch('/results/harbor53/'+name+'.json');
 if(!r.ok)throw Error('Не удалось открыть журнал '+name);
 return r.json();
}
(async()=>start(window.HARBOR53||{...await read('play'),tower:await read('tower')}))().catch(e=>{$('error').textContent=String(e);console.error(e)});
