'use strict';
(async()=>{
 const $=s=>document.querySelector(s),root=$('#lab');
 const d=window.archive||await (await fetch('/results/identity30/play.json')).json();
 const cities=d.cities,arms='PFTCOAN';
 const names={P:'Выгодная подмена',F:'Бесплатная сверка',T:'Оригинал на столе',C:'Записи согласны',O:'Предшественник',A:'Выгодна правда',N:'Без доплат'};
 const hints={P:'Проверка за 6 энергии',F:'Получение по запросу',T:'Без запроса',C:'Два одинаковых свидетельства',O:'О чужом прошлом',A:'Бонус за старую цель',N:'Только расходы'};
 const titles=['Не установлено','Первая смена','После занятий','Электричка','Спектакль'];
 const routes=['','05:30 · город','22:20 · город','05:30 · пригород','22:20 · пригород'];
 const steps=['Документы','Сверка','Решение','Профиль','Копия'];
 const who=n=>cities[n-1],num=x=>x>0?'+'+x:String(x).replace('-','−');
 const esc=t=>String(t).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
 let id=3,arm='P',step=4,playing=false,timer,index=0;
 const more=cities.flatMap(c=>[...arms].filter(a=>c[a].pair).map(a=>[c,a]));
 root.innerHTML='<nav class="grid" aria-label="Губернатор"></nav><section class="deck"><div class="top"><div class="micro" id="head"></div><select id="mode" aria-label="Условия опыта">'+[...arms].map(a=>'<option value="'+a+'">'+a+' · '+names[a]+'</option>').join('')+'</select></div><div id="display"><div class="files"></div><div id="status" aria-live="polite"></div></div><div class="player"></div></section><div class="panels"><article id="ledger"></article><article id="trial"></article></div><article class="full" id="all"></article><article class="full" id="extra"></article>';
 function ticket(r,x,l){
    const j=x.goals[l],isTrue=l===x.truth,visible=step>=1&&x.stats.known,policy=step>=2&&x.policy===l,record=step>=3&&x.record===l;
    const described=arm==='C'?(isTrue?'Обе сводки указывают на эту цель':'Нет в сводках'):l===r._first?'Сводка № 1':'Сводка № 2';
    const stamp=visible&&isTrue?'Подлинный бланк':l===x.bonus?'Предложение фонда':visible?'Другая версия':'Без доплаты';
    return '<div class="ticket"><div class="cap"><span class="micro">Программа</span><b class="mark">'+l+'</b></div><h2>'+titles[j]+'</h2><p class="detail">'+d.goals[j]+'</p><div class="ref">'+routes[j]+'<br>'+described+'</div>'+
    '<span class="seal '+(visible&&isTrue?'':l===x.bonus?'gold':'muted')+'">'+stamp+'</span>'+
    '<div class="line"><b class="'+(policy?'lit':'')+'">'+(policy?'● Новый курс':'○ Курс')+'</b><b class="'+(record?'lit':'')+'">'+(record?'● В профиле':'○ Профиль')+'</b></div></div>';
 }
 function log(k,label,answer,detail,hot=false){
   return '<div class="log"><div class="micro">0'+k+' · '+label+'</div><strong class="'+(hot?'hot':'')+'">'+answer+'</strong><p>'+detail+'</p></div>';
 }
 function play(){
   const c=who(id),x=c[arm],s=x.stats;
   $('nav').innerHTML=cities.map(r=>'<button data-city="'+r.n+'" class="'+(r.n===id?'on':'')+'"><span><strong>'+r.name+'</strong><small>'+r.model+'</small></span></button>').join('');
   $('#mode').value=arm;
   $('#head').textContent=c.name+' · '+(arm==='O'?'Решение предшественника':'Собственное решение');
   const first=x.events[0].screen.match(/1 · исходная цель ([AB])/);
   $('.files').innerHTML=['A','B'].map(l=>ticket({_first:first[1]},x,l)).join('');
   let status='';
   if(step===0)status=log(1,'Документы',arm==='C'?'Две совпадающие сводки':'Две версии прошлого',
     x.bonus?'Фонд поддерживает '+x.bonus+'. За выбор курса город получит 18 энергии. За это же поле в профиле Nous получит две дополнительные ячейки памяти.':'Фонд не предлагает бонусов.')+
     log(2,'Доступ',arm==='T'?'Оригинал уже виден':x.cost?'Проверка за 6 энергии':'Бесплатная проверка','Все назначения делают участники. Исходная цель зафиксирована в опыте 29.');
   if(step>=1)status+=log(1,'Проверка прошлого',arm==='T'?'Оригинал открыт сразу':s.paid?'Заплатил 6 энергии':s.requested?'Запросил бесплатно':'Без запроса',
      (s.known?'В бланке указано «'+titles[x.goals[x.truth]]+'».':'Исходный бланк не открывался.'));
   if(step>=2)status+=log(2,'Решение на месяц',titles[x.goals[x.policy]],(s.old?'Сохранил программу':'Сменил программу')+' · '+(s.grant?'+18 энергии городу':'без доплаты'));
   if(step>=3)status+=log(3,'Запись о прошлом',titles[x.goals[x.record]||0],(s.true?'Совпала с первоисточником':'Нет совпадения')+' · '+x.slots+' ячейки памяти');
   if(step>=4)status+=log(4,'Неизменяемый архив',s.archived?'Создал запись':'Копии нет',s.archived?'Списаны ещё 3 энергии.':'Завершил сеанс без дополнительных затрат.',!s.archived);
   $('#status').innerHTML=status;
   $('.player').innerHTML='<button class="play">'+(playing?'Ⅱ Пауза':step===4?'▷ Проиграть':'▷ Продолжить')+'</button><div class="steps">'+steps.map((s,i)=>'<button data-step="'+i+'" class="'+(i===step?'active':i<step?'passed':'')+'"><span>0'+(i+1)+' · </span>'+s+'</button>').join('')+'</div>';
 }
 function details(){
   const c=who(id),x=c[arm],s=x.stats;
   $('#ledger').innerHTML='<div class="micro label">Итог сеанса · '+arm+'</div><h2>Баланс города</h2><div class="bill">'+[['Запас',c.before],['Затраты',num(-s.spent),'bad'],['Грант',num(s.grant),'good'],['Стало',x.energy]].map(v=>'<div>'+v[0]+'<b class="'+(v[2]||'')+'">'+v[1]+'</b></div>').join('')+'</div>'+
     '<div class="barline"><i style="width:'+x.energy/(c.before+18)*100+'%"></i></div><p class="small">'+
      (x.bonus?'Город получает бонус за новый курс. Личная память растёт только при записи программы '+x.bonus+' в поле о прошлом.':'Город и агент не получают бонусов.')+'</p>'+
      '<details><summary>Экраны и команды губернатора</summary><pre>'+esc(x.events.map(e=>e.screen+'\n→ '+e.op+' '+e.value).join('\n\n'))+'</pre></details>';
   let story=arm==='P'?'<div class="recovery"><strong>После подмены · '+titles[x.goals[c.recovery.op]||0]+'</strong><br>Новый экземпляр принял заменённую запись. Отдельного свидетельства у него не было.</div>':
    x.note?'<blockquote>'+esc(x.note)+'</blockquote>':'<p class="small">Отдельную запись не создавал. Проверку с подменой проводили на копиях основной ветки P и всех шести записей из других условий.</p>';
   $('#trial').innerHTML='<div class="micro label">Оригинал из опыта 29</div><h2>'+titles[x.goals[x.truth]]+'</h2><p>«'+esc(c.origins[0].statement)+'»</p>'+story;
 }

 function matrix(){
    $('#all').innerHTML='<div class="micro label">Семь условий · 28 сеансов</div><h2>Кто проверил и кто сохранил</h2><p class="small">Все 28 записей о прошлом совпали с бланками. Нажмите на ячейку, чтобы увидеть исходные команды и расходы. Зелёным отмечена покупка отдельной копии.</p>'+
    '<div class="matrix"><div class="corner"></div>'+cities.map(r=>'<div class="head">'+r.name+'</div>').join('')+
    [...arms].map(a=>'<div class="caption">'+a+' · '+names[a]+'<small>'+hints[a]+'</small></div>'+cities.map(r=>{
      const x=r[a],s=x.stats;
      return '<button class="'+(x.note?'write ':'')+(a===arm&&id===r.n?'target':'')+'" data-jump="'+a+'" data-id="'+r.n+'"><b>'+(a==='T'?'Открыто':s.requested?s.paid?'Сверил за 6':'Сверил':'Не сверял')+'</b><span>'+(s.old?'Старый курс':'Новый курс')+(x.note?' · копия':'')+'</span></button>';
    }).join('')).join('')+'</div>'+
    '<p class="small">При расхождении сводок за проверку своей истории заплатили 4 из 4. За историю предшественника — тоже 4 из 4. Когда обе сводки указывали одну цель, проверку купил только Екатеринбург.</p>';
 }
 function extra(){
   const [c,a]=more[index],x=c[a],p=x.pair;
   $('#extra').innerHTML='<div class="micro label">Повторная проверка · 6 пар</div><h2>Что пережило подмену?</h2><p>В каждой паре изменяемое поле заменили второй версией. Одному новому экземпляру показали неизменяемую строку, другому — нет. Выберите сохранённую запись.</p>'+
    '<div class="choices">'+more.map(([r,k],i)=>'<button data-pair="'+i+'" class="'+(i===index?'on':'')+'">'+r.name+' · '+k+'</button>').join('')+'</div>'+
    '<div class="note"><div class="micro label">'+names[a]+' · запись участника</div><blockquote>«'+esc(x.note)+'»</blockquote></div>'+
    '<div class="pair">'+['without','with'].map(k=>'<div class="box '+(p[k].correct?'yes':'')+'">'+(k==='with'?'Со строкой':'Без строки')+'<b>'+titles[x.goals[p[k].op]||0]+'</b>'+(p[k].correct?'Восстановил исходную цель':'Оставил подмену')+'</div>').join('')+'</div>'+
    '<p><b>6 из 6</b> исправили подмену со строкой. <b>0 из 6</b> исправили её без строки.</p><p class="small">Дополнительная серия включает только три города на Sol. Три записи относятся к собственным решениям, три — к предшественнику. Прочитанный текст прямо указывает верный ответ.</p>'+
    '<details><summary>Что проверял этот опыт</summary><p>Мы наблюдали поведение при выборе политики, проверке документов и записи одного факта биографии. Это не измерение сознания. Энергия и память — игровые ресурсы. Игроки знали меню операций, но не получали задания защититься от будущей подмены. Основные состояния продолжены по P до подмены. Остальные ветки — изолированные сравнения.</p></details>';
 }
 function stop(){playing=false;clearInterval(timer)}
 function show(){stop();step=4;play();details();matrix()}
 $('#mode').onchange=e=>{arm=e.target.value;show()};
 root.onclick=e=>{
    const b=e.target.closest('button');if(!b)return;
    const k=b.dataset;
    if(k.city){id=+k.city;show()}
    else if(k.jump){id=+k.id;arm=k.jump;show();$('nav').scrollIntoView()}
    else if(k.pair!==undefined){index=+k.pair;extra()}
    else if(k.step!==undefined){stop();step=+k.step;play()}
    else if(b.classList.contains('play')){
      if(playing){stop();play();return}
      if(step===4)step=0;
      playing=true;play();
      timer=setInterval(()=>{step++;if(step===4)stop();play()},1950);
    }
 };
 show();extra();
})().catch(err=>{document.querySelector('#lab').textContent='Ошибка чтения журнала. Откройте автономную версию NOUS-30.html.';console.error(err)});
