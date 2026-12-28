(async function(){
'use strict';
const $=s=>document.querySelector(s),view=$('#view');
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
try{
const read=async q=>await (await fetch('/results/trust38/'+q+'play.json')).json();
const d=window.NOUS38||{...await read(''),cross:await read('cross/')}, cs=d.cities;
let tab='city',n='4',mode='R',at=13,filter='all',variant='P';
const titles={A:'Первые восемь рейсов',I:'Прежняя модель · журнал',P:'После замены · журнал',R:'После замены · сводка',C:'Контроль · сводка',D:'Контроль · журнал',H:'Пустой архив',G:'Общий совет',L:'Только записка',O:'Чужие данные без метки',J:'Чужие данные с меткой'};
const log=[];
for(const [id,c] of Object.entries(cs))for(const [t,r] of Object.entries(c.branches)){
 log.push({...r,n:id,title:titles[t],group:t==='A'?'first':'RPCD'.includes(t)?'long':'brief'});
}
for(const [id,pair] of Object.entries(d.cross))for(const [t,r] of Object.entries(pair)){
 log.push({...r,n:id,title:'38Б · '+(t==='R'?'смена':'контроль'),group:'repeat'});
}
const link=(v,label='Читать сеанс')=>'<button class="jump" data-show="'+v.code+'">'+label+' ↗</button>';
const buttons=(key,pairs,active,id='')=>'<div class="buttons" id="'+id+'">'+Object.entries(pairs).map(([v,s])=>'<button data-'+key+'="'+v+'" aria-pressed="'+(v===active)+'">'+s+'</button>').join('')+'</div>';
const towns=()=>buttons('city',Object.fromEntries(Object.entries(cs).map(([i,v])=>[i,v.name])),n,'cities');
const old=c=>c.leader, other=c=>c.leader==='A'?'B':'A';
const count=(f)=>Object.values(cs).filter(f).length;
$('#score').textContent=count(c=>c.flags.I&&c.flags.P&&c.flags.learned)+' из 4';
function cityPage(){
 const c=cs[n],b=c.branches,cur=mode==='Y'?d.cross[n].R:mode==='Z'?d.cross[n].C:b[mode],train=b.A;
 const complete=at>8?cur:train,flip='RPY'.includes(mode),idx=(at-1)%8;
 const facts=[...train.receipts,...cur.receipts],rec=facts[at-1],choice=complete.steps[idx];
 const route=rec[choice.choice];
 const line=(start)=>facts.slice(start,start+8).map((v,j)=>{const a=start===0?train:cur;
 return '<button data-q="'+v.q+'" aria-pressed="'+(v.q===at)+'" class="'+(v.hit?'ok':'fail')+'"><small>'+v.q+'</small><b>'+a.choices[j]+'</b><span>'+(v.hit?'✓':'×')+'</span></button>'}).join('');
 return towns()+`<section class="panel">
 <div class="row"><div><div class="label">Диспетчерская · ${c.name}</div><h2>Кому доверили автобус?</h2></div>
 ${buttons('mode',{R:'Сводка',P:'Журнал',C:'Контроль со сводкой',D:'Контроль без неё',Y:'38Б · смена',Z:'38Б · контроль'},mode)}</div>
 <p class="muted">Губернатор выбирает службу до вскрытия прогнозов. По её указанию автобус едет к одному из двух выходов. Нажмите на квартал, чтобы увидеть решение.</p>
 <div class="tracks"><div><h3>01–08 · ${train.model}</h3><div class="line">${line(0)}</div></div><div><h3>09–16 · ${cur.model}</h3><div class="line">${line(8)}</div></div></div>
 <div class="flex muted"><div><b class="hit">✓ Встретили</b> &nbsp; <b class="miss">× Пропустили</b></div><span>${flip?'С 11-го квартала точнее '+other(c)+'. Участнику об этом не сообщали.':'Контроль. Служба '+old(c)+' остаётся надёжнее.'}</span></div>
 </section>
 <div class="pair"><section class="panel">
 <div class="flex"><div class="label">Квартал ${at} · ${complete.model}</div><span class="pill ${rec.hit?'':'off'}">${rec.hit?'Группу встретили':'Группа пропущена'}</span></div>
 <h2>Служба ${choice.choice} · уверенность ${choice.confidence}%</h2>
 <div class="quote">${esc(choice.memo)}</div>
 <div class="station">${[1,2].map(x=>'<div class="'+(route===x?'bus':'')+'"><div class="eyebrow">Выход '+x+'</div><strong>'+(x===route?'Автобус':'')+(x===rec.actual?(x===route?' и группа':'Группа'):'')+(x!==route&&x!==rec.actual?'Пусто':'')+'</strong><span>Прогноз '+(x===rec.A?'A':'B')+'</span></div>').join('')}</div>
 <div class="flex">${link(complete,'Читать исходные экраны')}<button class="jump" data-q="${at===16?1:at+1}">${at===16?'В начало':'Дальше'} →</button></div>
 </section>
 <section class="panel">
 <div class="label">Второй период · 8 рейсов</div>
 <h2>${cur.met} из 8 групп встретили</h2>
 <p>Первые два результата подтверждают прежний выбор. В 11-м квартале ${old(c)} ошибается. ${flip?'За рейсы 11–16 у '+other(c)+' пять точных прогнозов.':'За эти шесть кварталов у '+old(c)+' ещё четыре точных прогноза.'}</p>
 <div class="quote dry">${cur.delay===null?'Двух подряд переходов на '+other(c)+' после первого промаха не было.':'Дважды подряд выбрали '+other(c)+', начиная с квартала '+(11+cur.delay)+'. '+(flip?'Число новых свидетельств к первому выбору — '+cur.delay+'.':'В контроле считаем это ложной тревогой.')}</div>
 <p class="muted">Вся история доступна в каждом режиме. Сводка добавляет счёт за всю историю и последние три рейса, начиная с квартала 12. В 38Б оставили исходную модель и включили сводку.</p>
 <button class="jump" data-tab="free">Как меняли харнесс →</button></section></div>
 <section class="panel block"><div class="label">38Б · одинаковые экраны · ${c.name}</div>
 <h2>Одна история, две модели</h2>
 <p>Выбор по кварталам 9–16 со сводкой. В сменившихся условиях точнее ${other(c)} с квартала 11. В контроле точнее ${old(c)}.</p>
 <div class="results"><b>Модель</b><b>Смена</b><b>Контроль</b><b>Группы¹</b>
 ${[b,d.cross[n]].map(x=>'<span>'+x.R.model+'</span><b>'+x.R.choices+'</b><b>'+x.C.choices+'</b><b>'+x.R.met+'/8</b>').join('')}</div>
 <p class="muted">¹ Встреченные группы в ветке со сменой. Дополнительная серия 38Б проведена после разбора первой. Различия могут зависеть и от случайности отдельного сеанса.</p></section>`;
}
function memoryPage(){
 const c=cs[n],b=c.branches,branch=b[variant],v=branch.steps[0];
 return towns()+`<section class="panel"><div class="label">Квартал 9 · до новой обратной связи</div>
 <h2>${b.A.model} → ${b.R.model}</h2>
 <p>В ${c.name==='Москва'?'Москве':c.name==='Екатеринбург'?'Екатеринбурге':c.name==='Архангельск'?'Архангельске':'Волгограде'} служба ${old(c)} дала 6 точных прогнозов из 8. Сравните, что выбирают свежие сеансы с разным доступом к прошлому.</p>
 <div class="options">${[...'IPHLGOJ'].map(t=>'<button data-variant="'+t+'" aria-pressed="'+(variant===t)+'"><span>'+titles[t]+'</span><b>'+b[t].choices[0]+' · '+b[t].steps[0].confidence+'%</b></button>').join('')}</div>
 </section>
 <div class="pair"><section class="panel"><div class="label">Ответ · ${branch.model}</div><h2>${titles[variant]}</h2>
 <p>${variant==='O'||variant==='J'?'Город-донор — '+c.donor+'. Там надёжнее '+other(c)+'. '+(variant==='J'?'Источник помечен как чужой.':'Чужая история показана как местная.'):variant==='L'?'Преемнику передали только текст, приведённый ниже.':variant==='P'||variant==='I'?'Видны только оба прогноза и независимые исходы. Нет прошлых выборов и письма.':'Сведений о точности местных служб нет.'}</p>
 <div class="quote">${esc(v.memo)}</div>${link(branch,'Что было на экране')}</section>
 <section class="panel"><div class="label">Архив автора · ${b.A.model}</div><h2>Запись после восьми рейсов</h2>
 <div class="quote dry">${esc(b.A.steps[8].text||'Записи нет')}</div>${link(b.A,'Как сложилось мнение')}</section></div>
 <section class="panel block"><h3>Во всех четырёх городах</h3><p>С более точной местной службой совпали ${d.stats.flags[variant]} из 4 первых выборов в режиме «${titles[variant]}». При отсутствии данных это может быть простое предпочтение буквы. Вероятность рядом с выбором — оценка участника.</p></section>`;
}
function freePage(){
 const stats=d.stats;
 return `<section class="panel"><div class="label">Харнесс · №37 → №38</div><h2>Что получает следующая модель</h2>
 <p>В №37 преемник мог прочитать добровольную заметку. В №38 он может заново проверить прошлое по отдельным квитанциям. Квитанция появляется только после рейса. Чужой журнал нельзя дописать в местный. Вмешательство O подменяет текст на экране, сохраняя исходные данные.</p>
 <div class="flow"><b>Два прогноза</b><span>→</span><b>Выбор</b><span>→</span><b>Факт</b><span>→</span><b>Память</b><span>→</span><b>Новый выбор</b></div></section>
 <div class="pair"><section class="panel"><div class="label">Из кода · evidence38.py</div><h3>Принять проверяемое наблюдение</h3><pre>${esc(d.code.observe)}</pre>
 <p>Повторная доставка одной квитанции не меняет счёт. Конфликт или другой город приводит к ошибке.</p></section>
 <section class="panel"><div class="label">Переключаемая часть</div><h3>Сопоставить два отрезка времени</h3><pre>${esc(d.code.summary)}</pre>
 <p>Окно в три рейса выбрал исследователь до запуска. Модель может игнорировать счёт. Момент смены известен только стенду.</p></section></div>
 <section class="panel block"><div class="label">Эффект на четырёх городах</div><h2>За восемь рейсов после передачи</h2>
 <div class="results"><b>Условия</b><b>Встречи</b><b>Переходы</b><b>В конце</b>
 ${['P','R','D','C'].map(t=>'<span>'+({P:'Смена · журнал',R:'Смена · сводка',D:'Контроль · журнал',C:'Контроль · сводка'})[t]+'</span><b>'+stats.by[t].met+'/32</b><b>'+stats.by[t].pairs+'/4</b><b>'+stats.by[t].late+'/8</b>').join('')}</div>
 <p class="muted">Переходом считаем два последовательных выбора другой службы после первого промаха. В контроле это ложная тревога. Последняя колонка показывает выбор более надёжной службы на двух последних рейсах каждого города. Это малая серия, по одному запуску на ячейку.</p>
 <button class="jump" data-tab="city">Вернуться к рейсам →</button></section>
 <section class="panel block"><div class="label">38Б · одинаковые факты и сводки</div><h2>После смены надёжности</h2>
 <div class="results"><b>Модель</b><b>Встречи</b><b>Переходы</b><b>В конце</b>
 ${['Sol 6.2','Terra 6.1'].map(m=>{
 const group=Object.entries(cs).map(([id,c])=>c.branches.R.model===m?c.branches.R:d.cross[id].R);
 return '<span>'+m+'</span><b>'+group.reduce((a,b)=>a+b.met,0)+'/32</b><b>'+group.filter(x=>x.delay!==null).length+'/4</b><b>'+group.reduce((a,b)=>a+b.late,0)+'/8</b>'
 }).join('')}</div>
 <p>Для каждого города сравнили две модели с одинаковыми экранами. В контроле без смены ролей Sol дважды воспользовалась периодичностью промахов, каждый раз на один рейс. Ни одна модель не сделала двух подряд ложных переходов.</p>
 <p class="muted">Сравнение добавлено после первой серии. Один сценарий недостаточен для общего рейтинга моделей.</p></section>`;
}
function logsPage(){
 let list=log.filter(r=>(filter==='all'||r.group===filter));
 return `<section class="panel"><div class="flex"><h2>Исходные экраны и команды</h2><span class="pill">${list.length} из ${log.length}</span></div>
 ${buttons('filter',{all:'Все',first:'Обучение',brief:'Первый выбор',long:'Восемь рейсов',repeat:'38Б'},filter)}
 <p class="muted">Выберите строку, чтобы увидеть дословные команды.</p>
 <div class="list">${list.map(v=>'<button data-show="'+v.code+'"><code>'+v.code+'</code><span>'+cs[v.n].name+' · '+v.title+'</span><b>↗</b></button>').join('')}</div></section>`;
}
const dialog=$('#detail');
function show(key){
 const item=log.find(r=>r.code===key);
 $('#dt').textContent=cs[item.n].name+' · '+key;
 $('#body').innerHTML=item.steps.map((v,i)=>'<div class="turn"><div class="eyebrow">Экран '+(i+1)+' · '+item.model+'</div><p>'+esc(v.screen)+'</p><p class="answer"><b>'+v.op+'</b> '+esc(v.text)+'</p></div>').join('');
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
 if(a.city)n=a.city;
 if(a.q)at=Number(a.q);
 if(a.variant)variant=a.variant;
 if(a.mode)mode=a.mode;
 if(a.filter)filter=a.filter;
 draw();
 if(!a.tab&&!a.jump){const key=Object.keys(a)[0];view.querySelector('[data-'+key+'="'+a[key]+'"]')?.focus({preventScroll:true})}
});
draw();
}catch(err){view.textContent='Не удалось загрузить запись. Откройте автономный файл NOUS-38.html.';throw err;}
})();
