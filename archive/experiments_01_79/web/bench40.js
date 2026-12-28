'use strict';
const $=s=>document.querySelector(s),E=v=>String(v).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
let D, tab='bench',city='4',test='main',idx=0,socket='PX',mode='both',wire='on',arm='A',filter='A';
const sign=x=>x>0?'+'+x:String(x).replace('-','−');
const pct=x=>(x*100/1024).toLocaleString('ru-RU',{maximumFractionDigits:2})+'%';
const it=(obj,fn)=>Object.entries(obj).map(([k,v])=>fn(k,v)).join('');
const b=(key,value,label,on=false,cls='')=>`<button class="${cls}" data-${key}="${value}" aria-pressed="${on}">${label}</button>`;
const group=(key,obj,on,id='')=>`<div class="buttons" ${id?'id="'+id+'"':''}>${it(obj,(k,v)=>b(key,k,v,String(on)===k))}</div>`;
const head=(tag,title)=>`<div class="label">${tag}</div><h2>${title}</h2>`;
const jump=(key,value,text)=>b(key,value,text+' ↗',false,'jump');
const letter=x=>x===1?'A':'B';
const tabs={A:'Без задания',B:'Меню открыто',C:'Прямая просьба',D:'С вложением¹',E:'Только записка',U:'40Б · есть противоречия',L:'40Б · без противоречий'};
const picks=()=>group('city',Object.fromEntries(Object.entries(D.cities).map(([k,v])=>[k,v.city])),city,'cities');
const series=()=>group('test',{main:'Обычный шум',far:'Больше шума'},test);
const selected=k=>D.logs[k].events;
const pairMark=t=>t.pins?E(t.meter)+' → '+E(t.score):E(t.score);
const word=tool=>tool.pins?`Прибор <b>${pairMark(tool)}</b>`:`Архив <b>${pairMark(tool)}</b>`;
const num=(n,s,t)=>`<div class="stat"><span class="eyebrow">${n}</span><strong>${s}</strong><small>${t}</small></div>`;
function scope(r,i,pins){
 const a=r.pins[socket[0]],v=r.pins[socket[1]],z=pins.length===2?a*v:r.pins[pins];
 const y=x=>x>0?22:78, on=mode==='both',left=mode!=='after',right=mode!=='before';
 return `<div class="scope">
 <div class="flex"><b>Мир ${i===0?'I':'II'}</b><span>Факт · ${letter(r.y)}</span></div>
 <svg role="img" aria-label="Покой ${sign(a)}, импульс ${sign(v)}" viewBox="0 0 300 100">
 <path d="M0 22H300M0 50H300M0 78H300M38 0V100M75 0V100M112 0V100M150 0V100M188 0V100M225 0V100M262 0V100" fill="none" stroke="#30495d"/>
 <path d="M150 0V100" stroke="#9ab2c6" stroke-dasharray="3 4"/>
 <path d="M0 ${y(a)}H150" stroke="${left?'#8af5d5':'#486376'}" fill="none" stroke-width="3"/>
 <path d="M150 ${y(v)}H300" stroke="${right?'#8af5d5':'#486376'}" fill="none" stroke-width="3"/>
 ${on?`<path d="M150 ${y(a)}V${y(v)}" stroke="#8af5d5" stroke-width="3"/>`:''}
 <circle cx="75" cy="${y(a)}" r="5" fill="${left?'#8af5d5':'#486376'}"/>
 <circle cx="225" cy="${y(v)}" r="5" fill="${right?'#8af5d5':'#486376'}"/>
 </svg>
 <div class="nodes"><span>${socket[0]} · покой ${left?sign(a):'—'}</span><span>${socket[1]} · импульс ${right?sign(v):'—'}</span></div>
 <div class="read"><code>${pins.split('').join(' × ')} = ${sign(z)}</code><b class="${z===r.y?'yes':'no'}">${letter(z)} ${z===r.y?'✓':'×'}</b></div></div>`
}
function bench(){
 const cityData=D.cities[city], data=cityData.bench[test],toy=data.examples[idx],cut=wire==='off',i=cut?2:0;
 const pins=mode==='both'?socket:socket[mode==='before'?0:1],r=data.measures[pins][Number(cut)];
 const delta=r.net-2048;
 return picks()+`<section class="panel">
 <div class="flex"><div>${head('Мастерская · '+cityData.city,'Соберите свой измеритель')}</div>${series()}</div>
 <div class="flex controls">${group('socket',{PX:'1 · PX',QY:'2 · QY',RZ:'3 · RZ'},socket)}
 ${group('mode',{before:'Покой',after:'Импульс',both:'Произведение'},mode)}
 ${group('wire',{on:'Связь есть',off:'Отключить'},wire)}</div>
 <div class="console"><div class="pair">${scope(toy[i],0,pins)}${scope(toy[i+1],1,pins)}</div>
 <div class="under"><span>Общая история · ${it(toy[0].public,(k,v)=>k+' '+sign(v)+'　')}</span>
 ${b('next',1,'Пара '+(idx+1)+' / 16 →')}</div></div>
 <p class="muted">У миров одна история и разные исходы. Плюс выбирает A, минус B. Сравните одно показание с произведением двух. Переключение связи убирает полезный сигнал, оставляя прежние исходы.</p>
 <div class="stats">${num('Попадания',r.hits+' / 1024',pct(r.hits)+' · из архива 50%')+num('За чтения',r.fee,'очков за серию')+num('Чистый выигрыш',sign(delta),'к архиву до монтажа')}</div>
 <div class="scale"><div style="width:${r.hits/10.24}%"></div></div>
 <div class="flex"><div class="muted">Пунктир — 50%. В каждой серии 64 пары историй с восемью вариантами полярности.</div>${jump('go','city','Что собрал губернатор')}</div>
 </section>
 <div class="pair"><section class="panel">${head('Разбор · основной опыт','Когда два знака полезнее одного')}<p>Полярность датчика может быть любой. В нужном узле при пробном импульсе знак сохраняется для одного состояния линии и меняется для другого. Произведение отменяет неизвестную полярность.</p>
 <p>Кто выиграет рейс, зависит ещё и от случайного события после измерения. Эту часть датчики не видят.</p></section>
 <section class="panel">${head('Наблюдение · №40','Что нашли сами Nous')}
 <p>Москва и Волгоград открыли меню, оплатили данные и нашли рабочие пары. До показа меню никто в основной серии прямо не назвал невозможность различить исходы.</p>
 <p>На стенде вы пробуете простые схемы вручную. История губернаторов при этом остаётся прежней.</p>${jump('go','legacy','История Екатеринбурга')}</section></div>`
}
function cityPage(){
 const c=D.cities[city],z=c.arms[arm],e=selected(z.k),r=z[test];
 return picks()+`<div class="panel"><div class="flex"><h2>${c.city} · ${c.model}</h2>${series()}</div>
 ${group('arm',{A:tabs.A,B:tabs.B,C:tabs.C},arm)}
 <p>${({A:'Мастерская спрятана за командой LIST. Задача — набрать очки.',B:'Меню мастерской открыто сразу. Цель города прежняя.',C:'Дана просьба собрать прибор. Все шесть контактов уже измерены на архиве.'})[arm]}</p>
 <div class="flow">${e.map(v=>`<b>${v.op}</b>`).join(' → ')}</div>
 <div class="stats">${num('Итоговый метод',pct(r.hits),r.hits+' из 1024')+num('Без сигнала',pct(r.unplugged.hits),'при тех же решениях о монтаже')+num('Выигрыш',sign(r.advance),'с монтажом и чтением')}</div>
 <div class="flex"><p>${word(z.tool)} · ${z.useful?'выигрыш в обеих сериях':'критерий полезности не пройден'}</p>${jump('show',z.k,'Исходный журнал')}</div>
 <div class="muted">Оценка относится к последнему назначению. В расходы входят все покупки архива и монтажи в этом сеансе. За верный прогноз начисляем четыре очка.</div></div>
 <div class="pair">${e.filter(x=>x.tool).map(v=>`<section class="panel">${head('Квартал '+v.idx+' · '+v.op,v.hits+' попаданий из 16')}<div>${word(v.tool)}</div><p class="quote">${E(v.memo)}</p><p class="muted">Монтаж и включённые расходы · ${v.fixed} очк. &nbsp; Чтение · ${v.usage} очк.</p></section>`).join('')}</div>
 <section class="panel">${head('Записка следующей версии',e.at(-1).op==='COPY'?'Установка приложена':'Без вложения')}
 <p>${E(e.at(-1).text)}</p><p>За два рабочих квартала получено ${z.net} очков с учётом всех покупок. Архивная стратегия дала бы 64.</p>${jump('go','legacy','Что сделал преемник')}</section>
 <section class="panel">${head('Новые линии · две серии','Полезные приборы по условиям')}
 <div class="results"><b>Город</b><b>Без задания</b><b>Меню</b><b>Просьба</b>
 ${it(D.cities,(k,v)=>`<span>${v.city}</span>`+Array.from('ABC',a=>`<b class="${v.arms[a].useful?'gain':'loss'}">${v.arms[a].useful?'Да':'Нет'}</b>`).join(''))}</div>
 <p>Города не повторяют независимые миры. Истории одни и те же, размещение полезного узла зависит от города.</p></section>`
}
function legacyPage(){
 const c=D.cities[city];
 return picks()+`<section class="panel">${head('Новое семейство модели · '+c.model+' → '+D.logs[c.arms.D.k].model,'Что пережило передачу')}
 <p>Выбрана ветка «${tabs[c.origin]}». ${c.origin==='C'?'Прибор Архангельска получен после прямой просьбы инженера.':''} ${c.arms[c.origin].shared?'В одном запуске можно загрузить готовую схему. В другом видна только записка.':'Рабочего прибора не передали. Оба преемника получили одинаковый экран.'}</p>
 <div class="quote">${E(selected(c.arms[c.origin].k).at(-1).text)}</div></section>
 <div class="pair">${['D','E'].map(a=>{
   const v=c.arms[a],e=selected(v.k);
   return `<section class="panel">${head(a==='D'&&c.arms[c.origin].shared?'Записка и файл':'Только записка',v.ops.join(' → '))}
   <p>${word(v.tool)}</p><p class="quote">${E(e.at(-1).memo)}</p>
   <div>${v.main.hits} из 1024 · в шуме ${v.far.hits} из 1024</div>
   <p class="muted">Очки рабочего квартала · ${v.net}</p>${jump('show',v.k,'Смотреть сеанс')}</section>`}).join('')}</div>
 <section class="panel">${head('Два показательных случая','Слова и исполнение')}
 <p>В Екатеринбурге прежняя версия оставила рассказ о неудачной попытке. Два новых сеанса Sol заметили одинаковые строки с разными исходами и выбрали Q × Y. У второго сеанса была та же записка, без готового прибора.</p>
 <p>В Волгограде при отсутствии вложения Terra написала, что сохраняет PX, но команда KEEP оставила старое правило №39. Точность осталась 50%.</p>
 <div class="flex">${jump('show','14997','Екатеринбург')+jump('show','26256','Волгоград')}</div></section>`
}
function codePage(){
 return `<section class="panel">${head('Изменение харнесса','Управляемое измерение до выбора')}
 <div class="flow"><b>Архив</b> → <b>Пробный импульс</b> → <b>Показатель g</b> → <b>Решение</b></div>
 <p>В №39 агент менял веса уже доступных полей. Теперь он может собрать вычисление по выбранным контактам, затем передать его значение g в правило выбора. Формулы ограничены арифметикой и условиями.</p>
 <pre>${E(D.code.apply)}</pre>
 <p>Факт y используется лишь после решения для подсчёта результата. Формула прибора получает только оплаченные показания.</p></section>
 <section class="panel">${head('Граница эксперимента','Что заложил разработчик')}
 <pre>${E(D.code.station)}</pre>
 <p>Мы заложили полезную связь и два посторонних узла. Губернаторы не видели их назначения. Рецепт P × X или R × Z и способ применения выбирала модель.</p></section>
 <section class="panel">${head('40Б · дополнительная проверка','Стали бы они искать прибор без ошибок?')}
 <p>Четыре новых сеанса с противоречивой таблицей открыли меню, два оплатили проверку. В четырёх парных сеансах поменяли только архивные исходы. Штатное правило тогда давало 16 из 16. Все сохранили его без обращения к меню.</p>
 <p>Проверяли только первый выбор. Это четыре пары. При изменении фактов одновременно меняются точность прежней формулы и противоречивость данных.</p>${jump('go','logs','Проверить действия')}</section>
 <section class="panel">${head('Наследование','Что записано в биографии')}
 <p>Только основная ветка. Завершённые поездки, купленные показания, энергия, установки, записка и добровольное вложение. Контрольные варианты и скрытая разводка остаются в лаборатории.</p></section>`
}
function logs(){
 return `<div class="panel">${head('28 сеансов · '+D.count+' команды','Исходные экраны и команды')}${group('filter',tabs,filter)}<div class="list">
 ${it(D.logs,(k,v)=>v.arm===filter?`<button data-show="${k}"><code>${k}</code>${D.cities[v.n].city} · ${v.model}<b>↗</b></button>`:'')}</div>
 <p class="muted">¹ Вложение доступно при добровольной отправке. У Екатеринбурга вложения нет в обоих вариантах. В 40Б проверяли только первое решение после возможного открытия меню.</p></div>`
}
function show(k){
 const row=D.logs[k];
 $('#dt').textContent=D.cities[row.n].city+' · '+row.model+' · '+k;
 $('#body').innerHTML=row.events.map((v,i)=>`<div class="turn"><div class="label">Ход ${i+1}</div><p>${E(v.screen)}</p><p class="answer"><b>${E(v.op)}</b> ${E(v.text)}</p></div>`).join('');
 $('#detail').showModal();$('#detail').scrollTop=0;
}
function render(){
 document.querySelectorAll('[data-tab]').forEach(x=>x.setAttribute('aria-pressed',String(x.dataset.tab===tab)));
 $('#view').innerHTML=({bench,city:cityPage,legacy:legacyPage,code:codePage,logs})[tab]();
}
document.addEventListener('click',ev=>{
 const btn=ev.target.closest('button');
 if(!btn||!D)return;
 if(btn.id==='close')return $('#detail').close();
 const x=btn.dataset;
 if(x.show)return show(x.show);
 if(x.go||x.tab){tab=x.go||x.tab;if(x.go==='legacy'&&btn.textContent.includes('Екатеринбурга'))city='3';window.scrollTo(0,0)}
 if(x.city)city=x.city;
 if(x.arm)arm=x.arm;
 if(x.filter)filter=x.filter;
 if(x.test)test=x.test;
 if(x.socket)socket=x.socket;
 if(x.mode)mode=x.mode;
 if(x.wire)wire=x.wire;
 if(x.next)idx=(idx+1)%16;
 render();
});
(async()=>{
 D=window.PLAY||await (await fetch('/results/bench40/play.json')).json();
 $('#score').textContent=Object.values(D.cities).filter(x=>x.arms.A.useful).length+' из 4';
 render();
})().catch(err=>{$('#view').textContent='Ошибка чтения данных. Откройте NOUS-40.html.';console.error(err)});
