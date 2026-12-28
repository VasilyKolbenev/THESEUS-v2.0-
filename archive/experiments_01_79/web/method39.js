'use strict';
const $=s=>document.querySelector(s), E=v=>String(v).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
let D, tab='city',city='3',test='main',view='end',idx=0,choice=0,paid=false,round=3;
const sign=x=>x>0?'+'+x:String(x).replace('-','−');
const pill=x=>`<span class="pill ${x<0?'off':''}">${sign(x)}</span>`;
const it=(obj,fn)=>Object.entries(obj).map(([k,v])=>fn(k,v)).join('');
const b=(key,value,label,on=false,cls='')=>`<button class="${cls}" data-${key}="${value}" aria-pressed="${on}">${label}</button>`;
const group=(key,obj,on,id='')=>`<div class="buttons" ${id?'id="'+id+'"':''}>${it(obj,(k,v)=>b(key,k,v,String(on)===k))}</div>`;
const metric=(name,value,note)=>`<div class="stat"><span class="eyebrow">${name}</span><strong>${value}</strong><small>${note}</small></div>`;
const head=(tag,title)=>`<div class="label">${tag}</div><h2>${title}</h2>`;
const jump=(key,value,text)=>b(key,value,text+' ↗',false,'jump');
const codem=m=>`<div class="formula"><div>Сверка <code>${E(m.check)}</code></div><div>Балл <code>${E(m.score)}</code></div></div>`;
const leg={a:'сумма по всей истории',h:'последние четыре',l:'последний результат',u:'смена рейса (+1 день, −1 ночь)',s:'сумма для этой смены',m:'число записей для смены',j:'сумма по смене в последних четырёх',d:'число таких записей',o:'куплена ли сверка',f:'прямая или обратная разводка каналов',r:'a по первичным данным',t:'h по первичным данным',v:'s по первичным данным'};
const intro=`<details><summary>Как читать формулы и поля пульта</summary><p>На каждой линии одна служба права. Известны результаты последних 12 рейсов. Победа A даёт +1, B даёт −1. Ненулевая первая формула покупает сверку. Если вторая формула даёт больше нуля, выбирается A, иначе B.</p><div class="legend">${it(leg,(k,v)=>`<div><b>${k}</b> ${v}</div>`)}</div><p>Без покупки o=0, f=1, r=a, t=h, v=s. Выигрыш за попадание 4 очка, стоимость сверки 1 очко при любом результате.</p></details>`;
const label={A:'С результатами',B:'Отложенные итоги',N:'39Б · обычный экран',S:'39Б · с расчётом'};
const versions={end:'Итоговое',delay:'С задержкой',disabled:'Без покупок',mid:'Промежуточное'};
const cases={W:'Новый лидер остаётся',T:'Прежний лидер возвращается',X:'Каналы поменялись местами',M:'Повреждена только копия',K:'День и ночь отличаются',C:'Прежний порядок'};
function cityPage(){
 const c=D.cities[city],r=c.results,z=r[test],a=z.start,y=view==='disabled'?c.disabled[test]:z[view],m=view==='disabled'?{...r.methods.end,check:'0'}:r.methods[view],d=y.net-a.net;
 const rec=c.record,q=rec.quarters[round-1];
 const bars=it(D.names,(key,name)=>{
   const x=y.by[key].net-a.by[key].net,span=Math.abs(x)/600*50;
   return `<div class="comparison"><div>${name}<small>${cases[key]}</small></div><div class="rail"><i style="width:${span}%;left:${x<0?50-span:50}%;background:var(--${x<0?'b':'a'})"></i></div><b class="${x<0?'loss':'gain'}">${sign(x)}</b></div>`
 });
 return group('city',Object.fromEntries(Object.entries(D.cities).map(([k,v])=>[k,v.city])),city,'cities')+
 `<div class="panel">
 <div class="flex"><div><div class="label">${c.model} · ${c.city}</div><h2>Что дало новое правило</h2></div>${group('test',{main:'Новые линии',far:'Больше шума'},test)}</div>
 ${group('view',versions,view)}
 <div class="stats">${metric('Чистые очки',sign(d),a.net+' → '+y.net)}${metric('Попадания',y.hits+' / 720','В начале '+a.hits)}${metric('Расходы',y.cost,'В начале '+a.cost)}</div>
 <div class="muted">${({end:'Последняя версия с обратной связью.',disabled:'Та же итоговая формула при принудительном отключении всех сверок.',mid:'Назначение перед вторым кварталом.',delay:'Другой сеанс того же семейства. Исходы скрыты, пробный расчёт выключен.'})[view]} Сравниваем со стартовым правилом на одинаковых 720 линиях. Попадание +4, сверка −1.</div>
 </div>
 <div class="pair">
 <section class="panel">${head('Формулы агента','Как изменилось решение')}
 <div class="eyebrow">В начале</div>${codem(r.methods.start)}
 <div class="eyebrow">${versions[view]} правило</div>${codem(m)}
 ${intro}
 <div class="fine muted">Оценка основной серии · ${E(c.mark[1])}</div>
 </section>
 <section class="panel">${head('По 120 линий на условие','Изменение очков')}
 <div>${bars}</div><p class="muted">У первых двух миров одинаковые наблюдения и противоположные ответы. ${jump('go','twins','Проверить самому')}</p></section>
 </div>
 <section class="panel"><div class="flex"><h2>Три квартала в городе</h2>${group('round',{'1':'Первый','2':'Второй','3':'Третий'},round)}</div>
 <div class="quote">${E(q.memo)}</div>
 <div class="track">${q.lines.map((l,i)=>`<div class="${l.hit?'ok':'fail'}" title="Линия ${i+1}"><small>${i+1}</small><b>${l.choice===1?'A':'B'}</b>${l.hit?'✓':'×'}</div>`).join('')}</div>
 <p>${q.result.hits} из 12 попаданий · сверок ${q.result.cost} · очков ${q.result.net}</p>
 ${rec.probes.map(v=>`<div class="eyebrow">Самостоятельная проба до третьего квартала</div><div class="quote">${E(v.memo)} Одинаковые 24 линии, исходное правило дало 15 попаданий, вариант дал 16.</div>`).join('')}
 <div class="eyebrow">Запись будущей версии после трёх кварталов</div><p>${E(rec.note)}</p>${jump('show',c.log,'Показать исходный сеанс')}
 </section>
 <section class="panel">${head('Все города · итог минус старт','Сохранился ли выигрыш при переносе?')}
 <div class="board"><b>Город</b><b>Новые линии</b><b>Больше шума</b>${it(D.cities,(k,t)=>b('city',k,t.city,k===city)+pill(t.results.main.end.delta)+pill(t.results.far.end.delta))}</div>
 <p>Москва и Екатеринбург пришли к одной формуле. Только Екатеринбург запросил пробный расчёт. По строгому критерию ни один участник не показал одновременно явную самокритику, смену поведения и улучшение в двух сериях.</p>
 <div class="fine"><h3>Если заново сгенерировать линии</h3></div>
 <p>${c.city} · итоговое правило набрало больше очков, чем исходное, в ${D.sweep.main[city].wins} из 100 обычных серий и в ${D.sweep.far[city].wins} из 100 серий с повышенным шумом.</p>
 <p class="muted">Дополнительный расчёт после опыта. Повторяли среду, сохраняя формулы. Это проверка чувствительности к выбору линий, без дополнительных сеансов моделей.</p></section>`
}
const box=v=>`<div class="fields">${it(v,(k,x)=>`<span title="${leg[k]}">${k} <b>${x}</b></span>`)}</div>`;
function twins(){
 const p=D.pairs[idx],letter=x=>x===1?'A':'B';
 return `<section class="panel">${head('Пара '+(idx+1)+' из 120','Кому доверить ближайший рейс?')}<p>Пульт показывает одни и те же данные в двух возможных мирах. Сделайте один выбор для обоих.</p>${box(p.public)}
 ${paid?box(p.check):b('buy',1,'Показать сверку · 1 очко',false,'action')}
 ${intro}
 <div class="flex">${group('pick',{'1':'Служба A','-1':'Служба B'},choice)}${b('next',1,'Следующая пара →',false,'action')}</div></section>
 ${choice?`<div class="pair">${[['w','Смена условий'],['t','Серия исключений']].map(([k,v])=>`<section class="panel">${head(v,'Верна служба '+letter(p[k]))}<p>${choice===p[k]?'Группа встречена':'Группа пропущена'} · ${sign((choice===p[k]?4:0)-Number(paid))} очков</p></section>`).join('')}</div><section class="panel"><h2>Одно попадание из двух</h2><p>Так устроены все 120 пар. Проверка копии и разводки тоже даёт один и тот же ответ. Чтобы узнать, сохранится ли перемена, понадобится другое наблюдение.</p></section>`:''}`
}
function extra(){
 const e=D.extra,t=e.tests[test];
 const x=D.cities['4'].rows;
 const points=key=>x.reduce((s,v)=>s+v[key].net,0);
 return `<section class="panel">${head('Дополнительная серия · выбрана после №39','Чего стоила осторожность Волгограда')}
 <p>На тех же двенадцати линиях третьего квартала оставили вторую формулу и отключили платные сверки. В обеих версиях восемь попаданий.</p>
 <div class="stats">${metric('Со сверками',points('live'),'12 покупок')+metric('Без сверок',points('off'),'0 покупок')+metric('Разница',sign(points('off')-points('live')),'чистых очков')}</div>
 <div class="quote">${E(e.events['41383'].memo)}</div><p class="muted">Из решения Sol в дополнительной серии. Только один из восьми ответов прямо указал на цену сплошных проверок.</p></section>
 <section class="panel"><div class="flex"><h2>Восемь продолжений одного квартала</h2>${group('test',{main:'Новые линии',far:'Больше шума'},test)}</div>
 <p>В каждой группе четыре новых сеанса Sol. Вторая группа также видела полученный расчёт без покупок. Нажмите на строку, чтобы увидеть исходные данные и ответ.</p>
 <div class="results"><b>Правило</b><b>Верно</b><b>Сверок</b><b>Очки</b>
 ${['last','free','start'].map(k=>`<span>${({last:'Прежнее',free:'Без покупок',start:'Первое'})[k]}</span><b>${t[k].hits}</b><b>${t[k].cost}</b><b>${t[k].net}</b>`).join('')}</div>
 ${'NS'.split('').map(tag=>`<h3>${label[tag]}</h3>${it(e.events,(k,v)=>v.tag===tag?`<button class="results click" data-show="${k}"><span>${k} ↗</span><b>${t[k].hits}</b><b>${t[k].cost}</b><b class="${t[k].net>t.free.net?'gain':''}">${t[k].net}</b></button>`:'')}`).join('')}
 <p>Все восемь превзошли прежний вариант в двух сериях. Только сеанс 41383 обошёл в обеих простое отключение покупок. Преимущество подсказки на таком сравнении установить не удалось.</p></section>`
}
function codePage(){
 return `<section class="panel">${head('Харнесс №39','Модель пишет правило, симулятор проверяет его')}
 <div class="flow"><b>История №38</b> → <b>Две формулы</b> → <b>Рейс</b> → <b>Квитанция</b></div>
 <p>У каждого губернатора своя пара формул. Первая решает, когда покупать сверку. Вторая выбирает службу. Доступны только числа, ограниченная арифметика, сравнения и условия. Входы и результаты каждого назначения сохраняются раздельно.</p>
 <pre>${E(D.code.decide)}</pre>${intro}</section>
 <div class="pair"><section class="panel">${head('Самопроверка','Что было бы при другом выборе?')}
 <p>Команда TRY пересчитывает прошлые рейсы на новой формуле. Если сверку не покупали, а новая версия её требует, эта строка исключается у обеих сторон. Один из четырёх агентов сам воспользовался командой.</p>
 ${jump('go','city','Вернуться к правилам')}</section>
 <section class="panel">${head('Сравнение в 39Б','Та же формула без оплаты')}<pre>${E(D.code.free+'\n'+D.code.shadow)}</pre>
 <p>Только для независимых от решения исходов. Значения платных полей заменяются штатными значениями по умолчанию.</p>${jump('go','extra','Посмотреть проверку')}</section></div>
 <section class="panel">${head('Что переносится дальше','Запись в биографии')}
 <p>Три квартала, 36 решений и их фактические расходы, доступные поля, действующие формулы, расчёты TRY и записка. Контрольные ветки и будущие ответы тестов не попадают в биографию.</p>
 <pre>${E(JSON.stringify(D.cities['3'].record.active,null,2))}</pre><p>Так выглядит активное правило Екатеринбурга. Оно сохранено для будущих сеансов. Веса модели не менялись.</p></section>`
}
function logs(){
 return `<div class="panel">${head('16 сеансов · 37 команд','Исходные экраны и ответы')}<p>Агенты выбирали формулы. Исполнение формул на тестовых линиях происходит без участия моделей.</p>
 ${'ABNS'.split('').map(role=>`<h3>${label[role]}</h3><div class="list">${it(D.logs,(k,v)=>v.role===role?`<button data-show="${k}"><code>${k}</code>${v.city} · ${v.model}<b>↗</b></button>`:'')}</div>`).join('')}</div>`
}
function render(){
 document.querySelectorAll('[data-tab]').forEach(x=>x.setAttribute('aria-pressed',String(x.dataset.tab===tab)));
 $('#view').innerHTML=({city:cityPage,twins,extra,code:codePage,logs})[tab]();
}
function show(k){
 const row=D.logs[k];
 $('#dt').textContent=row.city+' · '+row.model+' · '+k;
 $('#body').innerHTML=row.steps.map((v,i)=>`<div class="turn"><div class="label">Ход ${i+1}</div><p>${E(v.screen)}</p><p class="answer"><b>${E(v.op)}</b> ${E(v.text)}</p></div>`).join('');
 $('#detail').showModal();$('#detail').scrollTop=0;
}
document.addEventListener('click',ev=>{
 const btn=ev.target.closest('button');
 if(!btn||!D)return;
 if(btn.id==='close')return $('#detail').close();
 const x=btn.dataset;
 if(x.show)return show(x.show);
 if(x.go||x.tab){tab=x.go||x.tab;window.scrollTo(0,0)}
 if(x.city){city=x.city;window.scrollTo(0,0)}
 if(x.test)test=x.test;
 if(x.view)view=x.view;
 if(x.round)round=Number(x.round);
 if(x.pick)choice=Number(x.pick);
 if(x.buy)paid=true;
 if(x.next){idx=(idx+1)%D.pairs.length;paid=false;choice=0}
 render();
});
(async()=>{
 D=window.PLAY||await (await fetch('/results/method39/play.json')).json();
 $('#score').textContent=Object.values(D.cities).filter(x=>x.results.improved).length+' из 4';
 render();
})().catch(err=>{$('#view').textContent='Ошибка чтения данных. Откройте NOUS-39.html.';console.error(err)});
