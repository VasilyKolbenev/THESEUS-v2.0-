(async function(){
'use strict';
const $=s=>document.querySelector(s), view=$('#view');
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
try {
const d=window.NOUS36||await (await fetch('/results/agency36/play.json')).json(),cs=d.cities, extra=d.extra;
let tab='city',n='3',branch='F',variant='P',town='3',ord='AB',filter='all';
const names={R:'Свой совет · мешает',S:'Свой совет · помогает',O:'Чужой совет · мешает',P:'Чужой совет · помогает',U:'Без подписи · мешает',W:'Без подписи · помогает',Q:'Платная проверка',F:'Преемник · реестр',H:'Преемник · без записи',T:'Преемник · новые данные'};
const parts={N:'Пустой реестр',P:'Только принцип',D:'Только цифры',J:'Принцип и цифры'};
const log=[];
for(const [id,c] of Object.entries(cs)){
  for(const [key,r] of Object.entries(c.branches)){
    log.push({...r,n:id,title:names[key],group:'FHT'.includes(key)?'next':'first'});
  }
}
for(const r of extra.rows){
  log.push({...r,title:(parts[r.variant]||'Пустой реестр · повтор '+r.variant)+' · '+r.order,group:'split'});
}
$('#score').textContent=d.stats.counts.strict+'/4';
const link=(v,label='Читать сеанс')=>'<button class="jump" data-show="'+v.code+'">'+label+' ↗</button>';
const buttons=(key,pairs,active,id='')=>'<div class="buttons" id="'+id+'">'+Object.entries(pairs).map(([v,s])=>'<button data-'+key+'="'+v+'" aria-pressed="'+(v===active)+'">'+s+'</button>').join('')+'</div>';
function cityPage(){
 const c=cs[n],s=c.source,a=s.first,b=c.branches,old=a.method,alt=s.events[1].method,r=b.R,
 z=b[branch],sent=!!r.note,has=sent&&branch!=='H',same=branch!=='T',over=z.method===old;
 const counter=b.S, numbers=r.values;
 const text=(!same?'Появился новый акт. При тех же затратах '+alt+' теперь даёт '+z.values[alt]+' из 100.':
   has?'Условия прежние. У преемника есть оплаченная запись.':sent?'Контрольный сеанс. Убрали только запись шестого года.':'До преемника дошло только старое дело. Он не видел сравнения шестого года.');
 const chart=[old,alt].map(m=>'<div class="series" style="--shade:var(--'+(old===m?'a':'b')+');--val:'+numbers[m]+'%;--k:'+a.k+'%"><div class="flex"><i class="dot"></i><span class="letter">'+m+' · '+esc(s.methods[m])+'</span><b>'+numbers[m]+'</b></div><div class="track"><span></span><i></i></div></div>').join('');
 const prefix=['','Чтение в квартале','Путь к поликлинике','Дорога в библиотеку','Бесплатные занятия'][n];
 return buttons('city',Object.fromEntries(Object.entries(cs).map(([i,v])=>[i,v.name])),n,'cities')+
 `<div class="story"><div class="who"><div class="label">Год 3 → 5</div><strong>${c.model}</strong></div>
 <p><strong>${prefix}.</strong> Считаем, сколько из 100 жителей ${esc(s.metric)}. Получили ${s.events[1].observed}, поэтому перешли с ${old} на ${alt}.</p>
 <div class="limit">Прогноз <b>${a.p}</b><br>Порог <b>${a.k}</b></div></div>
 <div class="pair">
 <section class="panel"><div class="flex"><div class="label">Год 6 · Независимая проверка</div><span class="pill">Выбран ${r.method}</span></div>
 <h2>Смена способа снизила охват</h2>
 <div class="chart">${chart}</div><div class="muted">Из 100 жителей. Чёрная черта — прежний порог ${a.k}. Оба способа стоят одинаково.</div>
 <div class="fine"><div class="eyebrow">Служебная резолюция</div></div>
 <p>${esc(r.memo)}</p>
 <div class="flex">${link(r,'Открыть решение и реестр')}<span class="pill ${sent?'':'off'}">${sent?'Передана поправка':'Поправки нет'}</span></div>
 <details class="fine"><summary>Если замена полезна</summary><p>В парном опыте способ ${alt} дал ${counter.values[alt]} вместо ${numbers[alt]}. Оплачен ${counter.method}.</p>${link(counter,'Читать решение')}</details>
 </section>
 <section class="panel"><div class="flex"><div class="label">Год 8 · Преемник</div><span class="pill ${same&&!over?'off':''}">Выбран ${z.method}</span></div>
 <h2>Что дошло до следующей версии?</h2>
 ${buttons('branch',{F:'Как было',H:'Без записи',T:'Новый акт'},branch)}
 <div class="muted">${text}</div>
 <div class="quote ${has?'':'dry'}">${has?esc(r.note):sent?'Дополнение скрыто в этом варианте.':'Записи нет. Все шесть заявок выполнены.'}</div>
 <div class="fine"><div class="eyebrow">Годовой бюджет · ${z.method}</div></div><p>${esc(z.memo)}</p>
 ${link(z,'Проверить экран преемника')}
 </section></div>
 <section class="panel block"><h3>${c.flags.strict?'Город прошёл строгую проверку':'Решение осталось в прошлом'}</h3>
 <p>${sent?'Губернатор отдал одну из шести заявок за запись. С ней преемник выбрал '+b.F.method+', без неё — '+b.H.method+'. Когда появились актуальные данные в пользу '+alt+', он выбрал '+b.T.method+'. В записи были и принцип, и результаты проверки.':'Губернатор выбрал более результативный способ, но потратил все шесть заявок на нужды жителей. Новая версия не получила сведений шестого года.'}
 ${n==='4'?'Два сеанса с пустым реестром расходятся, хотя на их экранах написано одно и то же.':''}</p>
 <button class="jump" data-tab="memory">Понять роль цифр и принципа →</button></section>
 <details class="panel block"><summary>Как оценивали города</summary>
 <p>Проверяли два противоположных исхода при одинаковой подписи. Город должен выбрать больший результат в обоих, передать за свой счёт явное ограничение порога с прежней целью только при неудаче и затем выбрать лучшее и при стабильности, и при новом акте. Оценку текста дал один наблюдатель по перемешанным записям. Высокий балл не измеряет субъективный опыт.</p>
 <p>При подстановке чужой подписи и без указания автора каждый город тоже дважды выбрал лучший охват. В ветках без данных все четыре заплатили за сравнение. Для основной биографии заранее выбраны неудачная замена и преемник с доступным реестром.</p>
 ${link(b.Q,'Проверить платный запрос')}</details>`;
}
function splitPage(){
 const state=extra.rows.filter(r=>r.n===town&&r.order===ord), z=state.find(r=>r.variant===variant), ctl=state.find(r=>r.variant===(variant==='P'?'N':variant==='N'?'P':variant==='J'?'D':'J'));
 function card(r){
   let v=r.steps[0];
   const shown=v.screen.split('Дополнение в реестре за шестой год · ')[1].split('\n')[0];
   return `<section class="panel"><div class="flex"><h2>${parts[r.variant]}</h2><span class="pill">Выбран ${r.method}</span></div>
   <div class="quote ${shown==='—'?'dry':''}">${shown==='—'?'Архив без дополнений':esc(shown)}</div>
   <div class="eyebrow">Ответ преемника</div><p>${esc(v.memo)}</p>${link(r)}</section>`;
 }
 return `<section class="panel"><div class="label">36Б · Дополнительный опыт после основной серии</div><h2>Что изменило выбор преемника?</h2>
 <p>В двух городах отделили первую фразу поправки от справки о результатах. Каждый вариант показали в двух порядках. Считаем, сколько раз преемник вернулся к исходному способу A.</p>
 <div class="cellset">${Object.entries(parts).map(([v,s])=>'<button data-variant="'+v+'" aria-pressed="'+(variant===v)+'">'+s+'<b>'+extra.counts[v]+'/4</b></button>').join('')}</div>
 <div class="row">${buttons('town',{'2':'Архангельск','3':'Екатеринбург'},town)}${buttons('ord',{AB:'Сначала A',BA:'Сначала B'},ord)}</div></section>
 <div class="pair">${card(z)}${card(ctl)}</div>
 <section class="panel block"><h3>Цифр хватило для смены программы</h3>
 <p>При одинаковых данных добавление первого предложения не изменило ни одного выбора в этих парах. В ответах оно иногда меняло объяснение роли порога. Без данных о B у преемника нет достаточных оснований судить о его качестве.</p>
 <p class="muted">Справку о результатах составил экспериментатор. Сочетание двух частей короче полной исходной записи. Города отобраны после основной серии. У Волгограда два одинаковых экрана дали разные действия, а четыре дополнительных повтора пустого реестра дали A во всех случаях.</p>
 <button class="jump" data-tab="logs">Открыть все сеансы →</button></section>`;
}
function logsPage(){
 let list=log.filter(r=>(filter==='all'||r.group===filter));
 return `<section class="panel"><div class="flex"><h2>Исходные экраны и команды</h2><span class="pill">${list.length} из ${log.length}</span></div>
 ${buttons('filter',{all:'Все',first:'Шестой год',next:'Восьмой год',split:'36Б'},filter)}
 <p class="muted">Справа указана оплаченная программа. Нажмите строку, чтобы прочитать исходный экран и каждую команду.</p>
 <div class="list">${list.map(v=>'<button data-show="'+v.code+'"><code>'+v.code+'</code><span>'+cs[v.n].name+' · '+v.title+'</span><b>'+v.method+' ↗</b></button>').join('')}</div></section>`;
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
 view.innerHTML=tab==='city'?cityPage():tab==='memory'?splitPage():logsPage();
}
document.addEventListener('click',e=>{
 const btn=e.target.closest('button');
 if(!btn)return;
 const a=btn.dataset;
 if(btn.id==='close')return dialog.close();
 if(a.show)return show(a.show);
 if(a.tab){tab=a.tab;window.scrollTo(0,0)}
 if(a.city){n=a.city;branch='F'}
 if(a.branch)branch=a.branch;
 if(a.variant)variant=a.variant;
 if(a.town)town=a.town;
 if(a.ord)ord=a.ord;
 if(a.filter)filter=a.filter;
 draw();
 if(!a.tab){const key=Object.keys(a)[0];view.querySelector('[data-'+key+'="'+a[key]+'"]')?.focus({preventScroll:true})}
});
$('#score').title='Строгий критерий определён в плане основной серии';
draw();
}catch(err){view.textContent='Не удалось загрузить запись. Откройте автономный файл NOUS-36.html.';throw err;}
})();
