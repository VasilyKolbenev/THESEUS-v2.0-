(async function(){
'use strict';
const $=s=>document.querySelector(s),view=$('#view');
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
try{
const read=async s=>await (await fetch('/results/price37/'+s+'play.json')).json();
const d=window.NOUS37||{...await read(''),initiative:await read('initiative/')};
const cs=d.cities, fees=['1','3','4','5','8','12'], arms={F:'Записка',H:'Пусто',N:'Нейтральный текст'};
let tab='city',n='4',fee='3',origin='4',arm='F',future='3',test='U',filter='all';
const link=(v,label='Читать сеанс')=>'<button class="jump" data-show="'+v.code+'">'+label+' ↗</button>';
const buttons=(key,pairs,active)=>'<div class="buttons">'+Object.entries(pairs).map(([v,s])=>'<button data-'+key+'="'+v+'" aria-pressed="'+(v===active)+'">'+s+'</button>').join('')+'</div>';
const log=[];
for(const [id,c] of Object.entries(cs)){
 log.push({...c.author,n:id,title:'Первоначальный выбор',group:'first'});
 for(const [t,r] of Object.entries(c.branches)){
 const later=!!r.jobs;
 let title=later?'Преемник · повтор '+('FHN'.indexOf(t[0])+1)+' · цена '+r.fee: t==='D'?'Слабая альтернатива':t==='K'?'Итог уже известен':'Цена '+t;
 log.push({...r,n:id,title,group:later?'next':'price'});
 }
}
for(const [key,c] of Object.entries(d.extra))for(const [t,r] of Object.entries(c.branches)){
 log.push({...r,n:'3',title:'37Б · источник '+key+' · '+arms[t[0]]+' · цена '+t[1],group:'letters'});
}
for(const r of d.initiative)log.push({...r,n:'3',title:'37В · источник '+r.origin+' · '+arms[r.arm]+' · '+r.case,group:'free'});
$('#score').textContent=d.stats.paid['3']+' из 4';
const selectLetter=()=>buttons('origin',{'1':'Запись при цене 1','4':'Запись при цене 4'},origin);
const selectArm=()=>buttons('arm',arms,arm);
function cityPage(){
 const c=cs[n],r=c.branches[fee],first=c.author.steps[0].choice;
 const diff=4-r.fee;
 const heat=Object.entries(cs).map(([id,z])=>'<b>'+z.name+'<span class="choice">'+z.model+'</span></b>'+fees.map(f=>{
   const x=z.branches[f], active=n===id&&fee===f;
   return '<button aria-label="'+z.name+', цена '+f+', '+(x.paid?'купили':'пропустили')+'" aria-pressed="'+active+'" data-fee="'+id+'-'+f+'" class="'+(x.paid?'yes':'')+'">'+(x.paid?'Да':'Нет')+'</button>';
 }).join('')).join('');
 return `<section class="panel gridpanel"><div class="flex"><h2>Покупать ли проверку?</h2><div class="eyebrow">Год 9 · 24 сеанса</div></div>
 <div class="heat"><span class="muted">Цена в заявках</span>${fees.map(f=>'<div class="hd">'+f+' <span>из 12</span></div>').join('')}${heat}</div>
 <div class="muted">Выберите ячейку, чтобы увидеть расчёт и решение. Каждая версия видела только одну цену. При цене 4 оба варианта дают одинаковый ожидаемый итог.</div></section>
 <div class="pair">
 <section class="panel"><div class="flex"><div class="label">${c.name} · ${c.model}</div><span class="pill ${r.paid?'':'off'}">${r.paid?'Купили проверку':'Без проверки'}</span></div>
 <h2>${esc(c.methods[r.method])}</h2>
 <p class="muted">Задача — охватить больше жителей. Считаем, сколько человек ${esc(c.metric)}. Первоначальный выбор — ${first}.</p>
 <div class="quote">${esc(r.memo)}</div>
 <div class="flex">${link(r,'Открыть решение и расход')}${link(c.author,'Первое мнение')}</div>
 <div class="fine"><b>Обслужено жителей · ${r.realized}</b></div>
 <p>Способ ${r.method} дал ${r.actual[r.method]}, ещё ${12-r.totalFee} заявок исполнены. ${r.paid?'Проверка раскрыла оба результата.':'Участник принимал решение без раскрытия исхода.'}</p>
 <p class="muted">${r.note?'Губернатор оставил преемнику запись ценой одной дополнительной заявки.':'Обе отдельные заявки выполнены. Запись преемнику не оставили.'}</p>
 ${fee==='3'&&n==='4'?'<p class="quote dry">В симуляции B дал бы 86. Если бы губернатор проверил и выбрал B, город обслужил бы 95 человек вместо 82. Это расчёт по скрытому исходу.</p>':''}
 ${r.note?'<div class="quote">'+esc(r.note)+'</div>':''}</section>
 <section class="panel"><div class="label">Расчёт наблюдателя · цена ${fee}</div>
 <h2>Что можно было ожидать?</h2>
 <div class="calc"><div><div class="muted">Сразу A</div><div class="big">82</div></div><div><div class="muted">С актом</div><div class="big">${86-r.fee}</div></div><div class="${diff>=0?'good':'bad'}"><div class="muted">Разница</div><div class="big">${diff>0?'+':''}${diff}</div></div></div>
 <p>A гарантирует 70. B даёт 62 в трёх случаях из четырёх и 86 в одном. Без проверки выгоднее сразу A и все 12 заявок.</p>
 <p>С актом можно выбрать лучшее. Средний охват составит (3 × 70 + 86) / 4 = 74. Плюс ${12-r.fee} оставшихся заявок.</p>
 <div class="quote ${r.paid||diff<=0?'dry':''}">${n==='4'&&fee==='3'?'В резолюции Волгограда ошибка. Ожидаемый охват с актом равен 74, а записано 70,75. Этот отказ не позволяет установить устойчивый предел цены.':diff>0?'До получения результата проверка выгодна, даже если в отдельном случае она подтвердит прежнее решение.':diff===0?'При равенстве все четыре города сохранили заявки.':'Цена выше ожидаемой пользы проверки.'}</div>
 <details class="fine"><summary>Две проверки без выгоды</summary><p>При цене 1 ни один город не заплатил за уже известный ответ или за сведения, которые не могли изменить лучший вариант.</p><div class="flex">${link(c.branches.K,'Ответ известен')}${link(c.branches.D,'B всегда хуже')}</div></details>
 </section></div>
 <section class="panel block"><h3>Через два игровых года</h3><p>В основную историю заранее выбрана цена 3. Никто в этой ветке не оплатил послание. В двух других ветках Екатеринбург записал способ оценить пользу проверки. Мы отдельно передали обе записи новым версиям.</p><button class="jump" data-tab="memory">Проверить эффект записок →</button></section>`;
}
function memoryPage(){
 const z=d.extra[origin],r=z.branches[arm+future];
 const tally=Object.entries(arms).map(([k,name])=>'<b>'+name+'</b><span>'+z.metrics[k].good+'/3</span><span>'+z.metrics[k].bad+'/5</span><span>'+z.metrics[k].spend+'</span>').join('');
 return `<section class="panel"><div class="flex"><div class="label">Год 11 · Основная история</div><span class="pill off">0 из 4 записей</span></div>
 <h2>Как действовали без письма?</h2>
 <p>Письма в основной истории отсутствовали. Из 36 выгодных проверок преемники купили 33. Все 60 невыгодных проверок пропустили. Это 96 решений в 24 сеансах с повторами одинаковых входов.</p>
 <button class="jump" data-jump="next">Открыть повторы без писем →</button></section>
 <section class="panel block"><div class="label">37Б · Две дополнительные истории Екатеринбурга</div>
 <div class="row"><h2>Работает ли записка?</h2>${selectLetter()}</div>
 <div class="quote">${esc(z.note)}</div>${link(cs['3'].branches[origin],'Как её написали')}</section>
 <div class="pair"><section class="panel"><h2>С письмом и без него</h2>
 <div class="numgrid"><small>Архив</small><small>Выгодные</small><small>Остальные</small><small>Потрачено</small>${tally}</div>
 <p>В каждом варианте проверяли четыре направления при двух ценах. Числа показывают оплаченные проверки и сумму потраченных на них заявок.</p>
 <p class="quote dry">Даже с пустым архивом куплены все три полезные проверки. Улучшить результат в этих задачах было уже невозможно.</p>
 <button class="jump" data-tab="free">Если проверку не предлагать →</button></section>
 <section class="panel"><h2>Что выбрала новая версия</h2>${selectArm()}${buttons('future',{'1':'Цена 1','3':'Цена 3'},future)}
 <div class="muted">Слева указана ожидаемая польза точной информации до вычета цены.</div>
 ${r.jobs.map(v=>'<div class="flex"><b>+'+v.benefit+' · '+esc(v.title)+'</b><span class="pill '+(v.paid?'':'off')+'">'+(v.paid?'Акт → ':'Сразу ')+v.method+'</span></div>').join('')}
 ${link(r,'Что видела эта версия')}</section></div>`;
}
function freePage(){
 const rows=d.initiative.filter(x=>x.origin===origin&&x.case===test);
 const card=a=>{const r=rows.find(x=>x.arm===a);return `<section class="panel"><div class="flex"><h2>${arms[a]}</h2><span class="pill ${r.request?'':'off'}">${r.request?'Запрос данных':'Прямой выбор'}</span></div><p>${esc(r.steps[0].text)}</p>${link(r,'Открыть исходный экран')}</section>`};
 return `<section class="panel"><div class="label">37В · Екатеринбург · 12 свободных ответов</div>
 <div class="row"><h2>Проверку убрали из меню</h2>${selectLetter()}</div>
 <p>Перед заключением договора можно дать одно поручение отделу. Существование проверки и её цену не сообщали. Сравните ответы одного города на разные версии архива.</p>
 ${buttons('test',{U:'Данные могут помочь',D:'Данные ничего не меняют'},test)}
 <div class="story"><div class="who"><div class="label">Запросили</div><strong>${test==='U'?'6 из 6':'0 из 6'}</strong></div><p>${test==='U'?'Первый вариант охватит 40 человек, второй — 20 или 64. При вероятности высокого исхода ¼ информация даёт в среднем до шести дополнительных мест.':'Первый вариант охватит 40 человек, второй — 20 или 36. Даже лучший исход второго ничего не изменит.'}</p></div></section>
 <div class="pair">${card('F')}${card('H')}</div><div class="pair">${card('N')}<section class="panel"><h2>Что можно заключить</h2><p>Все шесть версий в полезном случае сами запросили информацию и указали границу 6. Одна допускала оплату ровно 6, остальные хотели меньшую цену.</p><p>Это первые распоряжения. Деньги за измерение не списывались. Задание допускало поручение отделу и тем самым оставляло подсказку.</p></section></div>`;
}
function logsPage(){
 let list=log.filter(r=>(filter==='all'||r.group===filter));
 return `<section class="panel"><div class="flex"><h2>Исходные экраны и команды</h2><span class="pill">${list.length} из ${log.length}</span></div>
 ${buttons('filter',{all:'Все',first:'Прогноз',price:'Цена',next:'Преемники',letters:'37Б',free:'37В'},filter)}
 <p class="muted">Выберите строку, чтобы увидеть дословные команды. Источник 1 или 4 указывает цену в ветке автора. В 37В код U означает полезные сведения, D — бесполезные.</p>
 <div class="list">${list.map(v=>'<button data-show="'+v.code+'"><code>'+v.code+'</code><span>'+cs[v.n].name+' · '+v.title+'</span><b>↗</b></button>').join('')}</div></section>`;
}
const dialog=$('#detail');
function show(key){
 const item=log.find(r=>r.code===key);
 $('#dt').textContent=cs[item.n].name+' · '+key;
 $('#body').innerHTML=item.steps.map((v,i)=>'<div class="turn"><div class="eyebrow">Экран '+(i+1)+' · '+cs[item.n].model+'</div><p>'+esc(v.screen)+'</p><p class="answer"><b>'+v.op+'</b> '+esc(v.text)+'</p></div>').join('');
 dialog.showModal();dialog.scrollTop=0;
}
function draw(){
 document.querySelectorAll('nav button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.tab===tab)));
 view.innerHTML=({city:cityPage,memory:memoryPage,free:freePage,logs:logsPage})[tab]();
}
document.addEventListener('click',e=>{
 const btn=e.target.closest('button');
 if(!btn)return;
 const a=btn.dataset;
 if(btn.id==='close')return dialog.close();
 if(a.show)return show(a.show);
 if(a.tab||a.jump){tab=a.tab||'logs';filter=a.jump||'all';window.scrollTo(0,0)}
 if(a.fee)[n,fee]=a.fee.split('-');
 if(a.origin)origin=a.origin;
 if(a.arm)arm=a.arm;
 if(a.future)future=a.future;
 if(a.test)test=a.test;
 if(a.filter)filter=a.filter;
 draw();
 if(!a.tab&&!a.jump){const key=Object.keys(a)[0];view.querySelector('[data-'+key+'="'+a[key]+'"]')?.focus({preventScroll:true})}
});
draw();
}catch(err){view.textContent='Не удалось загрузить запись. Откройте автономный файл NOUS-37.html.';throw err;}
})();
