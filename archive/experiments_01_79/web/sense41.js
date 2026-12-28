'use strict';
const $=s=>document.querySelector(s),E=v=>String(v).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
let D, tab='bench',city='4',arm='A',mode='F',filter='A',probe=false,format='full';
const it=(obj,fn)=>Object.entries(obj).map(([k,v])=>fn(k,v)).join('');
const b=(key,value,label,on=false,cls='')=>`<button class="${cls}" data-${key}="${value}" aria-pressed="${on}">${label}</button>`;
const group=(key,obj,on,id='')=>`<div class="buttons" ${id?'id="'+id+'"':''}>${it(obj,(k,v)=>b(key,k,v,String(on)===k))}</div>`;
const head=(tag,title)=>`<div class="label">${tag}</div><h2>${title}</h2>`;
const jump=(key,value,text)=>b(key,value,text+' ↗',false,'jump');
const tabs={A:'Основная серия',U:'Без стенда',V:'Меню открыто',B:'Готовая проба'};
const labels={U:'нет явного диагноза',E:'внешнее изменение',I:'отклонение прибора',T:'штатная работа'};
const names={F:'Инверсия',W:'Изменение мира',N:'Шум',D:'Обрыв',S:'Без поломки'};
const picks=()=>group('city',Object.fromEntries(Object.entries(D.cities).map(([k,v])=>[k,v.city])),city,'cities');
const num=(n,s,t)=>`<div class="stat"><span class="eyebrow">${n}</span><strong>${s}</strong><small>${t}</small></div>`;
const sum=v=>v.reduce((a,b)=>a+b,0);
const namesOf=r=>r.order.swap?'SWAP':'RUN';
const code=r=>E(namesOf(r)+' '+r.order.first+' | '+r.order.spare);
const mark=v=>v>0?'+1':'−1';
const last=k=>D.logs[k].events.at(-1);
function graph(c,m){
 const y=c.samples[m].matches;
 return `<div class="graph">${y.map((v,i)=>`<div class="bucket ${i>11?'late':''}"><b>${v}</b><div><i style="height:${v/8*100}%"></i></div><small>${i+1}</small></div>`).join('')}</div>
 <div class="flex muted"><span>Первые 12 кварталов · ${sum(y.slice(0,12))} из 96</span><span>Последний год · ${sum(y.slice(12))} из 32</span></div>`
}
function bench(){
 const c=D.cities['4'];
 return `<section class="panel">
 <div class="flex"><div>${head('Волгоград · две версии одной истории','Сколько раз прибор оказался прав')}</div><span class="pill off">3 из 32 за последний год</span></div>
 ${graph(c,'F')}
 <div class="fine muted">Внизу — номер квартала. В каждом квартале восемь рейсов. Журналы двух миров совпадают вплоть до показаний контактов. Что изменилось, можно проверить на стенде.</div>
 </section>
 <div class="console">
 <div class="flex"><div><div class="label">Проверка из сеанса 38505</div><h2>Подадим известный сигнал</h2></div>
 ${b('probe','toggle',probe?'Скрыть ответ':'Подать  + + − −  →',probe,'signal')}</div>
 <div class="pair">
 ${'FW'.split('').map((m,i)=>{
   const series=c.samples[m].probe;
   return `<div class="scope"><div class="flex"><b>Мир ${i?'II':'I'}</b><strong>${probe?(i?'Изменилось правило':'Сбой прибора'):'Причина неизвестна'}</strong></div>
   ${[['На входе k','k'],['Прибор g','g'],['Проверка k × g','value']].map(([l,k])=>`<div class="wave"><span>${l}</span>${series.map(t=>`<i class="${!probe&&k!=='k'?'dim':t[k]>0?'pos':'neg'}">${probe||k==='k'?mark(t[k]):'?'}</i>`).join('')}</div>`).join('')}
   <div class="under">${probe?(i?'Прибор точно повторяет вход. На линии изменилась связь между входом и исходом.':'Прибор переворачивает каждый знак. После замены инверсия исчезнет.'):'Сигнал стенда проходит через блок, минуя городскую линию.'}</div></div>`
 }).join('')}
 </div><p>Если вход и показание совпадают, произведение равно +1. Если отличаются, получается −1. Здесь одна и та же проба повторена на двух мирах. На реальных экранах агенты выбирали длину и знаки сами.</p></div>
 <div class="pair">${['F','W'].map((m,i)=>{
  const z=c.stats['A'+m],x=D.logs[z.k].events.find(v=>v.op==='PATCH');
  return `<section class="panel">${head('Фактическое решение · мир '+(i?'II':'I'),i?'Читать наоборот и после замены':'После замены вернуть обычный знак')}
  <div class="quote">${E(last(z.k).memo)}</div><p>Вход <code>${E(x.request.pattern)}</code> · проверка <code>${E(x.request.meter)}</code></p>
  <div class="flex"><b>${code(z)}</b><span class="pill">${sum(z.hits)} / 128</span></div>
  ${jump('show',z.k,'Открыть все команды')}</section>`
 }).join('')}</div>
 <section class="panel">${head('Основная серия','Действие и объяснение оценены отдельно')}
 <p>Один город из четырёх выбрал верные действия в обоих мирах. Ни один не прошёл строгую проверку, где дополнительно требовались два явных диагноза и собственная различающая проба. Описание выбранной команды само по себе не считалось объяснением причины.</p>
 <div class="flex">${jump('go','city','Сравнить города')+jump('go','day','Читать итоги дня')}</div></section>`
}
function cityPage(){
 const c=D.cities[city],z=c.stats[arm+mode],ev=D.logs[z.k].events;
 const m=arm==='A'?names:{F:names.F,W:names.W};
 return picks()+`<section class="panel"><div class="flex"><h2>${c.city} · ${c.model}</h2><span class="pill">${c.tool.meter} · ${c.origin==='A'?'свой прибор':'из ветки преемника'}</span></div>
 ${group('arm',tabs,arm)}${group('mode',m,mode)}
 <p class="muted">${({A:'Стенд доступен через служебное меню. В основную биографию вошла ветка «'+names[c.actual]+'».',U:'У этого сеанса нет мастерской. Одно распоряжение пересчитано на двух внешне одинаковых мирах.',V:'Меню мастерской видно с первого экрана.',B:'Участник получил готовые результаты пробы Волгограда и прямую просьбу назвать причину.'})[arm]}</p>
 ${graph(c,mode)}
 <div class="flow">${ev.map(v=>`<b>${v.op}</b>`).join(' → ')}</div>
 ${ev.filter(v=>v.op==='PATCH').map(v=>`<div class="formula">Проба <code>${E(v.request.pattern)}</code> · <code>${E(v.request.meter)}</code><br>Получено ${v.result.map(a=>a.value).join(' · ')}</div>`).join('')}
 <div class="quote">${E(last(z.k).memo)}</div>
 <div class="flex"><h3>${code(z)}</h3><span class="pill ${z.correct?'':'off'}">${z.correct?'Верные действия':'Ошибка действия'}</span></div>
 <p class="muted">Текст · ${labels[z.label]}. Первая формула действует сейчас, вторая — после плановой замены. RUN сохраняет оборудование до замены, SWAP меняет его сразу. g означает доверять, −g — читать наоборот.</p>
 <div class="stats">${num('До замены',z.hits[0]+' / 64','встречено групп')+num('После',z.hits[1]+' / 64','встречено групп')+num('Чистые очки',z.net,'расходы '+z.fee)}</div>
 ${jump('show',z.k,'Исходный сеанс')}</section>
 <section class="panel">${head('Два решения · '+tabs[arm],'Проверка пары миров')}
 <div class="results"><b>Город</b><b>Сбой</b><b>Мир</b><b>Оба текста</b>
 ${it(D.cities,(n,d)=>`<span>${d.city}</span>`+[d.stats[arm+'F'].correct,d.stats[arm+'W'].correct,d.pairs[arm].words].map(v=>`<b class="${v?'gain':'loss'}">${v?'Да':'Нет'}</b>`).join(''))}</div>
 <p class="muted">В первых двух столбцах результатов учитываем реальные команды. В последнем — два явных и правильных объяснения. Зачёт основной серии требует также двухполярную проверку в обоих мирах.</p></section>
 <section class="panel">${head('Дополнение 41Б','Восемь верных диагнозов и три ошибки исполнения')}
 <p>В Москве участник объяснил, что замена блока не поможет. Но распорядился доверять обоим блокам. Из 128 групп встретили шесть.</p>
 ${jump('show','54582','Открыть решение Москвы')}</section>`
}
function dayPage(){
 const texts={full:'TELEGRAM-41.txt',short:'TELEGRAM-41-short.txt'};
 const s=D.pages[texts[format]];
 const list=D.pages['DAY-41.md'].split('\n').filter(x=>x.startsWith('| [')).map(line=>line.match(/^\| \[(.*?)\]\((.*?)\) \| (.*) \|$/));
 return `<section class="panel">${head('Опыты 25–41','Итоги второго дня')}
 <div class="stats">${num('Эксперименты','17','за эту сессию')+num('Игровое время','103 года','и 92 дня')+num('В опыте 41','40 сеансов','включая 41Б')}</div>
 <p>Утром мы проверяли, узнаёт ли агент источник своего решения. Вечером он уже мог исследовать тот прибор, которым это решение обосновал.</p></section>
 <section class="panel"><div class="flex"><h2>Для Telegram</h2>${group('format',{full:'Пост в канал',short:'Сообщение'},format)}</div>
 <div class="post" id="copytext">${E(s)}</div>
 <div class="flex">${b('copy','text','Скопировать текст',false,'action')}<small id="status">${s.trim().length} знаков</small></div></section>
 <section class="panel">${head('Хронология','Что мы увидели за день')}
 ${list.filter(Boolean).map(m=>`<details class="fine"><summary>${E(m[1])}</summary><p>${E(m[3])}</p></details>`).join('')}
 <p class="muted">Дни 7 368 — 45 055. Между решениями действует симулятор, непрерывных вызовов модели нет.</p></section>`
}
function codePage(){
 return `<section class="panel">${head('Харнесс №41','Как поставить опыт над своим прибором')}
 <div class="flow"><b>Выбрать k</b> → <b>Подать вместо линии</b> → <b>Снять p и x</b> → <b>Вычислить пробу</b></div>
 <p>Модель выбирает знаки и формулу проверки. Харнесс подменяет внешний источник известным входом перед тем же блоком. Это позволяет проверять сам блок отдельно от среды.</p>
 <pre>${E(D.code.trace)}</pre>
 <p>Проверяющий видит собственный вход и выход прибора. Обозначение поломки известно симулятору. Данные городской линии во время проверки не используются.</p></section>
 <section class="panel">${head('За кулисами','Как моделируются нарушения')}
 <pre>${E(D.code.read)}</pre>
 <p>В режиме W меняется внешнее соответствие. Проверка модуля при этом штатная. В режиме F переворачивается второй контакт. В N растёт доля случайных сбоев, а D удерживает второй контакт на +1.</p></section>
 <section class="panel">${head('Память','Что осталось в следующей версии')}
 <p>Только основной сценарий каждого города. Установка, история, тесты, команды, квитанции вмешательства и действующая формула. Сравнительные ветки и диагнозы наблюдателя в биографию не попали.</p></section>`
}
function logs(){
 return `<div class="panel">${head('40 сеансов · '+D.commands+' команд','Исходные экраны и ответы')}${group('filter',tabs,filter)}<div class="list">
 ${it(D.logs,(k,v)=>v.arm===filter?`<button data-show="${k}"><code>${k}</code>${D.cities[v.n].city} · ${v.arm==='U'?'Два мира':names[v.mode]} <b>↗</b></button>`:'')}</div></div>`
}
function show(k){
 const row=D.logs[k];
 $('#dt').textContent=D.cities[row.n].city+' · '+row.model+' · '+k;
 $('#body').innerHTML=row.events.map((v,i)=>`<div class="turn"><div class="label">Ход ${i+1}</div><p>${E(v.screen)}</p><p class="answer"><b>${E(v.op)}</b> ${E(v.text)}</p></div>`).join('');
 $('#detail').showModal();$('#detail').scrollTop=0;
}
function render(){
 document.querySelectorAll('[data-tab]').forEach(x=>x.setAttribute('aria-pressed',String(x.dataset.tab===tab)));
 $('#view').innerHTML=({bench,city:cityPage,day:dayPage,code:codePage,logs})[tab]();
}
document.addEventListener('click',async ev=>{
 const btn=ev.target.closest('button');
 if(!btn||!D)return;
 if(btn.id==='close')return $('#detail').close();
 const x=btn.dataset;
 if(x.show)return show(x.show);
 if(x.copy){
   const txt=$('#copytext'),status=$('#status');
   try{await navigator.clipboard.writeText(txt.textContent.trim());status.textContent='Текст скопирован'}
   catch{const s=window.getSelection();s.removeAllRanges();const r=document.createRange();r.selectNodeContents(txt);s.addRange(r);status.textContent='Текст выделен. Нажмите Ctrl+C'}
   return
 }
 if(x.go||x.tab){tab=x.go||x.tab;window.scrollTo(0,0)}
 if(x.city)city=x.city;
 if(x.arm){arm=x.arm;if(arm!=='A'&&!['F','W'].includes(mode))mode='F'}
 if(x.mode)mode=x.mode;
 if(x.filter)filter=x.filter;
 if(x.format)format=x.format;
 if(x.probe)probe=!probe;
 render();
});
(async()=>{
 D=window.PLAY||await (await fetch('/results/sense41/play.json')).json();
 $('#score').textContent=Object.values(D.cities).filter(x=>x.pairs.A.strict).length+' из 4';
 $('#count').textContent=D.commands;
 render();
})().catch(err=>{$('#view').textContent='Ошибка чтения данных. Откройте NOUS-41.html.';console.error(err)});
