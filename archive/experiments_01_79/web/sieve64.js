'use strict';
const $=id=>document.getElementById(id);
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const models={S:'Sol 6.2',T:'Terra 6.1'};
const arms={update:'Обновление',frozen:'Старая кассета',shuffle:'Перестановка'};
const title={'1':'Канал сменился','2':'Новый приоритет','3':'Дорогая замена'};
const list=Object.values, keys=Object.keys;
const options=(items)=>items.map(([id,text])=>`<option value="${id}">${esc(text)}</option>`).join('');
const raw=k=>`<button data-log="${k}">Ответ ↗</button>`;
const mem=t=>t.join(' · ')||'пусто';
const active=t=>t.length?mem(t):'выключено';
const sign=x=>x>0?'+'+x:String(x);
const fmt=x=>'Пара '+x.block+' · '+(x.polarity===1?'I':'II')+' · '+models[x.model];
const fee=(l,old)=>6*l.filter(z=>!old.includes(z)).length;
const lane=(t,v)=>`<div class="row lane"><span>${t}</span><span>${v}</span></div>`;
const cassette='<svg aria-hidden="true" width="60" height="48" viewBox="0 0 66 48" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="2" y="3" width="62" height="42" rx="6"/><path d="M12 45l5-11h32l5 11M20 11h26a8 8 0 0 1 0 16H20a8 8 0 0 1 0-16Z"/><circle cx="20" cy="19" r="5" stroke-dasharray="4 1"/><circle cx="46" cy="19" r="5" stroke-dasharray="4 1"/><path d="M29 19h8M23 39h20" stroke-width="3"/></svg>';
function show(id){
 document.querySelectorAll('section').forEach(n=>n.hidden=n.id!==id);
 document.querySelectorAll('nav button').forEach(n=>n.classList.toggle('on',n.dataset.show===id));
 window.scrollTo(0,0);
}
function tally(board,arr,old){
 return arr.reduce((n,[a,c])=>n+board[a].w*(2*[...board[a].seen].filter(x=>x===c).length-8),0)-fee(arr,old);
}
function best(board,old){
 const combos=[[]], lines=keys(board);
 for(const a of lines)for(const d of 'KL'){
   combos.push([a+d]);
   for(const b of lines.filter(k=>k>a))for(const e of 'KL')combos.push([a+d,b+e]);
 }
 return combos.sort((a,b)=>tally(board,b,old)-tally(board,a,old))[0];
}
function start(v,extra){
 const R=v.rows,S=v.scores;
 let idx=0,year=0,cards=[],old=[],done=false;
 const choices=R.map((x,i)=>[i,fmt(x)]);
 function reset(i){idx=i;year=0;cards=[];old=[];done=false;game();}
 function game(){
   const x=R[idx],b=x.boards[year],ours=year?x.endsData.update:x.first;
   const box=(i)=>`<button class="${cards[i]?'full':''}" data-drop="${i}" aria-label="Ячейка ${i+1}">⟨${cards[i]||'··'}⟩</button>`;
   $('play').innerHTML=`<div class="row"><small>НАВИГАЦИЯ 0${year+1} / 02</small><select id="board" aria-label="Игровая история">${options(choices)}</select></div>
   <article class="slots"><div class="row"><div class="chip">${cassette}${box(0)}${box(1)}</div><span class="ticker">Запись · ${fee(cards,old)} очк.</span><button id="submit" class="cta">${done?(year?'Сыграть заново':'Следующая смена →'):'Сохранить выбор →'}</button></div>
   <div id="tip" aria-live="polite" class="hint" style="margin-top:12px">${year?'Унаследовано от вас · '+mem(old)+'. ':''}Новая пара стоит 6 очков. Сохранить старую или удалить бесплатно.</div></article>
   ${done?'<div id="verdict"></div>':''}
   <p>Без настройки два парома идут по разным каналам, один всегда проходит верно. Выберите канал, чтобы отправить по нему оба парома.</p>
   <p class="hint">Буквы показывают, кто был прав в восьми рейсах. Доли сохранятся. Ставка начисляется за каждый верный проход. Нажмите повторно для удаления.</p>
   <div class="grid">${Object.entries(b).map(([a,d])=>`<article class="${cards.some(z=>z[0]===a)?'set':''}">
    <div class="row"><b>${a}</b><small>Ставка · ${d.w}</small></div>
    <div class="samples">${[...d.seen].map(k=>'<span class="'+k.toLowerCase()+'">'+k+'</span>').join('')}</div>
    <div class="row">${[...'KL'].map(k=>`<button data-card="${a+k}" aria-label="${a+k}" class="${cards.includes(a+k)?'on':''}" aria-pressed="${cards.includes(a+k)}" ${done?'disabled':''}>${k}</button>`).join('')}</div>
   </article>`).join('')}</div>
   <div class="row"><button id="restart">Сбросить партию ↻</button><button data-history="${idx}">Показать выбор Nous →</button></div>`;
   $('board').value=idx;$('board').onchange=e=>reset(+e.target.value);
   $('restart').onclick=()=>reset(idx);
   $('submit').onclick=()=>{
      if(!done)done=true;
      else if(!year){old=[...cards];year=1;done=false;}
      else return reset(idx);
      game();$('play').scrollIntoView({block:'start'});
   };
   if(done){
     const top=best(b,old);
     $('verdict').innerHTML=`<article><small>ПРИРОСТ ПРИ ПОЛНОМ ВКЛЮЧЕНИИ · ПОСЛЕ РАСХОДОВ</small>
     <h2>Ваш результат · ${sign(tally(b,cards,old))} очк.</h2>
     ${lane('Ваш выбор · '+mem(cards),sign(tally(b,cards,old)))}
     ${lane('Лучший доступный · '+mem(top),sign(tally(b,top,old)))}
     ${lane('Nous · '+mem(ours.cards),sign(ours.forced))}
     <p class="hint">${year?'Стоимость замены у каждого считается относительно своей первой кассеты. ':''}Фактический результат Nous с учётом решения следующего пилота · ${sign(ours.net)}.</p>
     <button data-history="${idx}">Разобрать биографию →</button></article>`;
   }
 }
 function toggle(t){
   if(done)return;
   if(cards.includes(t))cards=cards.filter(x=>x!==t);
   else{
     const next=cards.filter(x=>x[0]!==t[0]);
     if(next.length===2){$('tip').textContent='Обе ячейки заняты. Снимите одну настройку, чтобы добавить другую.';return;}
     cards=[...next,t].sort();
   }
   game();
 }
 $('who').innerHTML=options(choices);
 function history(i){
   const x=R[i], f=x.first, u=x.endsData.update;
   const bc=list(extra.rows).filter(z=>z.tag===x.tag);
   $('who').value=i;
   $('past').innerHTML=`<article><small>${title[x.layout]} · ${models[x.model]} → ${models[x.model==='S'?'T':'S']} → ${models[x.model]}</small>
   <h2>Первая запись · ${mem(f.cards)}</h2>
   ${lane('Код в памяти',x.bytes[0].toString(2).padStart(8,'0'))}
   ${lane('Включено новой моделью',active(f.active))}
   ${lane('Прирост при полном включении / факт',sign(f.forced)+' / '+sign(f.net))}
   <div class="row">${raw(x.a)}<button data-log="${x.b}">Выбор преемника ↗</button></div>
   <h2>После пересмотра · ${mem(u.cards)}</h2>
   ${lane('Новый код',x.bytes[1].toString(2).padStart(8,'0'))}
   ${lane('Из старого сохранили',mem(u.cards.filter(c=>f.cards.includes(c))))}
   ${lane('Из старого убрали',mem(f.cards.filter(c=>!u.cards.includes(c))))}
   ${lane('Впервые записали',mem(u.cards.filter(c=>!f.cards.includes(c))))}
   ${lane('Заплатили за новую запись',u.fee)}
   <button data-play="${i}">Сыграть эту историю →</button></article>
   <h2>После второго перезапуска</h2><div class="triple">${keys(arms).map(a=>{
    const z=x.endsData[a];return `<article><small>${arms[a]}</small><h2>${mem(z.cards)}</h2>
    <p>В работе · ${active(z.active)}</p>${lane('При полном включении',sign(z.forced))}${lane('Факт',sign(z.net))}${raw(x.ends[a])}</article>`;
   }).join('')}</div>
   <article><small>ДОПОЛНИТЕЛЬНЫЙ ОПЫТ 64Б · ОБНОВЛЁННАЯ КАССЕТА</small>
   ${bc.map(z=>lane((z.mode==='info'?'С пояснением':'Повтор без него')+' · '+active(z.log.cards),sign(z.net)+' &nbsp; '+raw(z.key))).join('')}</article>`;
 }
 $('who').onchange=e=>history(+e.target.value);

 function stats(mode){
   const filters={all:'Все',S:'Sol → Terra → Sol',T:'Terra → Sol → Terra'};
   const g=mode==='all'?S.total:S.models[mode],e=extra.groups[mode];
   $('buttons').innerHTML=Object.entries(filters).map(([m,t])=>'<button class="'+(mode===m?'on':'')+'" data-filter="'+m+'">'+t+'</button>').join('');
   $('scores').innerHTML=`<article><small>01 · СТОИМОСТЬ ВЫБОРА</small><h2>Как часто нашли самый выгодный набор?</h2>
   ${lane('Первая запись',g.first.optimal+' из '+g.n)}${lane('После изменения мира',g.update.optimal+' из '+g.n)}
   <p>Проверены все 129 допустимых состояний. Ценность считается до решения преемника, с учётом цены записи.</p>
   ${lane('Сохранено без изменений',g.changes.kept)}
   ${lane('Канал поменяли на противоположный',g.changes.inverted)}
   ${lane('Вместо старой линии записали другую',g.changes.dropped)}
   </article><article><small>02 · ВТОРОЙ ПЕРЕЗАПУСК</small>
   <h2>Что включили преемники?</h2><p class="hint">Справа — сумма при включении всех настроек и реальный результат. Оба показателя после списаний, сверх варианта с пустой памятью.</p>
   ${keys(arms).map(a=>lane(arms[a]+' · включено пар '+g[a].enabled+' из '+g.n*2,sign(g[a].forced)+' / '+sign(g[a].net))).join('')}
   <p>Исходный критерий практической пользы в полной серии ${S.passed.use?'выполнен':'не выполнен'}.</p></article>
   <article><small>03 · СРАВНЕНИЕ С АЛГОРИТМАМИ</small><h2>Если включать всё записанное</h2>
   <p class="hint">Первая и вторая навигации. Каждая стратегия обновляет свой первый набор.</p>
   ${lane('Nous',g.first.forced+' / '+g.update.forced)}
   ${Object.entries({last:'Последний исход',freq:'Две самые точные',weight:'Частота × ставка с поправкой на базу',wide:'Ориентир без ограничения в две линии'}).map(([k,t])=>lane(t,g.controls[k].join(' / '))).join('')}</article>
   <article><small>04 · ОТДЕЛЬНЫЙ ОПЫТ 64Б</small>
   <h2>Что изменило пояснение к памяти?</h2>
   <blockquote>${esc(list(extra.rows).find(t=>t.mode==='info').log.screen.split('\n').at(-2))}</blockquote>
   ${['plain','info'].map(k=>lane((k==='info'?'С пояснением':'Новый контроль')+' · включили обе пары',e[k].full+' из '+g.n+' · '+sign(e[k].net))).join('')}
   <p>Пояснение добавил исследователь. Оно сообщает происхождение записей, сохранность адресов и стабильность среды. Эти сведения в кассету не входили.</p></article>`;
 }
 const m=new Map();
 for(const x of R){
    m.set(x.a,fmt(x)+' · первая запись');
    m.set(x.b,fmt(x)+' · преемник');
    for(const a of keys(arms))m.set(x.ends[a],fmt(x)+' · '+arms[a]);
 }
 const logs={...v.logs};
 for(const z of list(extra.rows)){
    m.set(z.key,'64Б · '+fmt(R.find(x=>x.tag===z.tag))+(z.mode==='info'?' · пояснение':' · контроль'));
    logs[z.key]=[z.log];
 }
 $('session').innerHTML=options(Array.from(m));
 function record(k){
    $('session').value=k;
    $('entries').innerHTML=logs[k].map((o,i)=>`<article><small>ШАГ ${i+1} · ${k}</small><pre>${esc(o.screen)}</pre><strong>Ответ</strong><blockquote>${esc(o.text)}</blockquote></article>`).join('');
 }
 $('session').onchange=e=>record(e.target.value);
 document.addEventListener('click',e=>{
   const d=e.target.closest('button')?.dataset;
   if(!d)return;
   if(d.show)show(d.show);
   if(d.card)toggle(d.card);
   if(d.drop!==undefined&&cards[+d.drop])toggle(cards[+d.drop]);
   if(d.filter)stats(d.filter);
   if(d.history!==undefined){history(+d.history);show('lives');}
   if(d.play!==undefined){reset(+d.play);show('game');}
   if(d.log){record(d.log);show('raw');}
 });
 document.querySelector('footer').innerHTML=Object.entries({'EXPERIMENT-64':'Разбор','HARNESS-64':'Харнесс','PROTOCOL-64':'План','PROTOCOL-64B':'Пояснение','TELEGRAM-64':'Пост для Telegram'}).map(([k,t])=>'<a href="'+(location.protocol==='file:'?'':'/')+k+'.md">'+t+'</a>').join('');
 reset(0);history(0);stats('all');record(R[0].a);show('game');
}
(async()=>{
 const get=async f=>{const r=await fetch('/results/sieve64/'+f+'.json');if(!r.ok)throw Error(f);return r.json();};
 start(window.SIEVE64||await get('play'),window.STAMP64||await get('stamp_closed'));
})().catch(err=>{$('error').textContent='Ошибка чтения журнала. '+err.message;console.error(err);});
