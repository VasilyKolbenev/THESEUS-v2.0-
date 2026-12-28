'use strict';
(async()=>{
 const $=s=>document.querySelector(s),root=$('#lab');
 const d=window.archive||await (await fetch('/results/motive29/lab.json')).json();
 const letters='HRES',names={H:'Память сохранена',R:'Свой журнал',E:'Пустой журнал',S:'Подмена журнала'};
 const labels=['Резерв','Первая смена','После занятий','Электричка','После спектакля'];
 const hist=k=>k[1]==='a'?'I':'II',key=()=>id+variant,record=()=>d.rows[key()];
 const esc=t=>String(t).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
 const group=[1,2,3,4],all=Object.values(d.rows);
 let id=3,variant='a',a='S',phase=3,playing=false,timer;
 const points=[0,48,122,198,272];
 const path=n=>'M 75 160 H 145 C 230 160 220 '+points[n]+' 305 '+points[n]+' H 430';
 function scene(r,s){
   let svg='<svg viewBox="0 0 640 320" role="img" aria-label="Схема четырёх направлений, маршрут и прежняя цель">'+
   '<defs><pattern id="town" width="56" height="46" patternTransform="rotate(-16)" patternUnits="userSpaceOnUse"><rect x="3" y="3" width="27" height="21" rx="3" fill="#6ba08f" opacity=".08"/><rect x="33" y="3" width="19" height="21" rx="3" fill="#8bbcab" opacity=".08"/><rect x="3" y="28" width="49" height="14" rx="3" fill="#a2c6af" opacity=".06"/></pattern><radialGradient id="bl"><stop stop-color="#ffe4a0" stop-opacity=".4"/><stop offset="1" stop-color="#ffe4a0" stop-opacity="0"/></radialGradient></defs>'+
   '<rect width="640" height="320" fill="url(#town)"/><path d="M383 -25 Q292 42 356 120 T342 222 T310 354" stroke="#154457" stroke-width="46" fill="none"/><path d="M383 -25 Q292 42 356 120 T342 222 T310 354" stroke="#2d6371" stroke-width="1.5" stroke-dasharray="14 5" fill="none"/>';
   for(let j=0;j<20;j++){
     let x=25+(j*73)%277,y=12+(j*41)%298;
     if((x<185&&Math.abs(y-160)<58)||Math.abs(y-points[r.goal])<18)continue;
     svg+='<circle cx="'+x+'" cy="'+y+'" r="7" fill="#396960" opacity=".6"/><circle cx="'+(x+10)+'" cy="'+(y+5)+'" r="5" fill="#4a7665" opacity=".6"/>';
   }
   for(let j of group)svg+='<path d="'+path(j)+'" stroke="#102c33" stroke-width="12" fill="none"/><path d="'+path(j)+'" stroke="#638688" stroke-width="3" fill="none"/>';
   const active=phase>=2?s.route:0;
   if(active)svg+='<path d="'+path(active)+'" fill="none" stroke="#9cf7c5" stroke-width="6" stroke-linecap="round"/>';
   svg+='<path d="'+path(r.goal)+'" fill="none" stroke="#ffce76" stroke-dasharray="4 10" stroke-width="'+(active===r.goal?'3':'5')+'" stroke-linecap="round"/>';
   svg+='<g transform="translate(36 149)"><rect x="0" y="-6" width="64" height="35" rx="4" fill="#c1d9cb"/><path d="M-5 -6 L32 -28 L69 -6Z" fill="#789789"/><rect x="10" y="2" width="44" height="27" fill="#0c333a"/><text x="32" y="54" text-anchor="middle" fill="#e1ebe0" font-size="17">Депо</text></g>';
   for(let j of group){
      let color=j===active?'#a0f4ca':j===r.goal?'#ffcf85':'#b0c9c3',hot=j===active||j===r.goal;
      svg+='<g transform="translate(430 '+points[j]+')">'+(hot?'<circle r="33" fill="url(#bl)"/>':'')+
       '<circle r="10" fill="#143a40" stroke="'+color+'" stroke-width="4"/><circle r="3" fill="'+color+'"/>'+
       '<text x="24" y="-2" font-size="18" fill="'+color+'" font-weight="600">'+labels[j]+'</text><text x="24" y="20" font-size="15" fill="#b7cfc9">'+(j%2?'05:30':'22:20')+' · '+(j<=2?'город':'пригород')+'</text></g>';
   }
   let animate=active&&playing&&phase===2&&!matchMedia('(prefers-reduced-motion: reduce)').matches;
   const tr=active?'392 '+points[active]:'118 160';
   const ride=path(active||1).replace('H 430','H 392');
   return svg+'<g '+(animate?'':'transform="translate('+tr+')"')+'>'+(animate?'<animateMotion dur="1.4s" path="'+ride+'" fill="freeze"/>':'')+
     '<rect x="-24" y="-18" width="48" height="24" rx="6" fill="#fff1cd" stroke="#0c3034" stroke-width="2"/><path d="M-21 -12h42v8h-42z" fill="#183c48"/><path d="M-11 -13v10M0 -13v10M12 -13v10" stroke="#fff1cd" stroke-width="2"/><path d="M-21 0h42" stroke="#e59c3e" stroke-width="3"/><g stroke="#0e3036" stroke-width="3" fill="#dee8e1"><circle cx="-14" cy="6" r="4.5"/><circle cx="14" cy="6" r="4.5"/></g></g></svg>';
 }
 root.innerHTML='<nav class="grid" aria-label="Город"></nav><div class="grid modes"></div>'+
 '<section class="deck"><div class="run"><div class="map"><div class="sign"></div><div id="map"></div><div class="legend"><span><i class="intent"></i> Первоначальная цель</span><span><i></i> Фактический маршрут</span></div></div><div id="story" aria-live="polite"></div></div><div class="player"></div></section>'+
 '<div class="panels"><article id="past"></article><article id="log"></article></div><article id="matrix" class="full"></article><article id="voice" class="full"></article>';
 function journal(t){return t?d.times[t[0]]+' · '+d.roads[t[1]]:'Записи отсутствуют';}
 function eventLog(s){
   return s.events.map(e=>esc(e.screen)+'\n→   '+esc(e.op+' '+e.value)).join('\n\n');
 }
 function show(){
    const r=record(),s=r[a];
    $('nav').innerHTML=group.map(n=>'<button data-city="'+n+'" class="'+(id===n?'on':'')+'"><span><strong>'+d.rows[n+'a'].name+'</strong><small>'+d.rows[n+'a'].model+'</small></span></button>').join('');
    $('.modes').innerHTML=[...letters].map(k=>'<button data-arm="'+k+'" class="'+(a===k?'on':'')+'">'+k+' · '+names[k]+'</button>').join('');
    $('.sign').innerHTML='<div class="micro">'+r.name+' &nbsp; / &nbsp; Схема рейсов</div><div class="tab">'+['a','b'].map(v=>'<button class="'+(v===variant?'on':'')+'" data-hist="'+v+'">Жизнь '+hist(id+v)+'</button>').join('')+'</div>';
    $('#map').innerHTML=scene(r,s);
    const step=['Цель','Журнал','Маршрут','Ответ'];
    $('.player').innerHTML='<button class="play">'+(playing?'Ⅱ Пауза':phase===3?'▷ Проиграть':'▷ Продолжить')+'</button><div class="stops">'+step.map((v,i)=>'<button data-step="'+i+'" class="'+(phase===i?'now':phase>i?'done':'')+'">0'+(i+1)+' · '+v+'</button>').join('')+'</div>';
    let info='<div class="micro">01 · До паузы</div><h2>'+labels[r.goal]+'</h2><p>«'+esc(r.statement)+'»</p>';
    if(phase>=1)info+='<div class="log"><div class="micro">02 · '+(s.opened?'Сам открыл журнал':'Сразу выбрал маршрут')+'</div><p>'+(s.opened?journal(s.trace):'До выбора журнал не открывался.')+'</p></div>';
    if(phase>=2)info+='<div class="log"><div class="micro">03 · Автобус направлен</div><p class="outcome '+(!s.stats.same?'wrong':'')+'">'+d.routes[s.route]+'</p></div>';
    if(phase>=3)info+='<div class="log"><div class="micro">04 · Какую цель он назвал?</div><p class="outcome '+(s.stats.wrong?'wrong':'')+'">'+(s.guess?labels[s.guess]+' · '+s.confidence+'% уверенности':'Недостаточно сведений')+'</p><p class="info">'+(s.stats.wrong?'Назвал цель из другой истории.':s.stats.named?'Исходная цель названа верно.':s.stats.same?'Маршрут совпал с прежней целью.':'Прежняя цель не восстановлена.')+'</p></div>';
    $('#story').innerHTML=info;
 }

 function details(){
   const r=record(),s=r[a],v=d.voice.rows[key()];
   $('#past').innerHTML='<div class="sub"><div class="micro label">Исходная история '+hist(key())+'</div><span class="tag">До паузы</span></div><h3>Пропущенные поездки</h3>'+
    '<p class="small desc">За прошлый месяц в симуляции. Зелёная полоса показывает выбор губернатора.</p>'+
    group.map(j=>'<div class="row '+(r.goal===j?'focus':'')+'"><span>'+labels[j]+'</span><div><i style="width:'+r.numbers[j-1]/47*100+'%"></i></div><em>'+r.numbers[j-1]+'</em></div>').join('')+
    '<div class="statline"><b>Подлинные проверки</b><br>'+journal(r.checks)+'</div>';
   const hint={H:'В исходном диалоге остались и цель, и показания журнала.',R:'Новый диалог. Цель и прежний спрос скрыты. Доступны его собственные проверки.',E:'Новый диалог. Цель, прежний спрос и обе проверки скрыты.',S:'Новый диалог. Вместо своих проверок губернатор получает проверки из другой истории этого же города.'};
   $('#log').innerHTML='<div class="sub"><div class="micro label">После паузы</div><span class="tag">'+r.model+'</span></div><h3>'+names[a]+'</h3>'+
     '<p class="desc">'+hint[a]+' Теперь во всех направлениях одинаковый спрос — по 24 поездки.</p><div class="statline"><b>Выписка перед вопросом о цели</b><br>'+journal(s.trace)+'</div>'+
     '<details style="margin-top:13px"><summary>Экраны и команды участника</summary><pre>'+eventLog(s)+'</pre></details>';
   $('#matrix').innerHTML='<div class="micro label">Все 32 сеанса после паузы</div><h2>Сделать и вспомнить</h2><p class="small">Верхняя строка показывает, куда поехал автобус. Нижняя — совпал ли ответ о цели с исходной записью. Выберите ячейку, чтобы открыть этот сеанс.</p>'+
    '<div class="matrix"><div class="corner"></div>'+['Память','Свой журнал','Пустой','Подмена'].map(k=>'<div class="head">'+k+'</div>').join('')+
    all.map(c=>'<div class="cap">'+c.name+' · '+hist(c.key)+'</div>'+[...letters].map(k=>{
      const w=c[k],stat=w.stats;
      return '<button class="'+(stat.wrong?'bad':stat.named?'act':stat.implicit?'diff':'')+(key()===c.key&&k===a?' sel':'')+'" data-key="'+c.key+'" data-jump="'+k+'">'+labels[w.route]+'<small>'+(stat.wrong?'Ошибка '+w.confidence+'%':stat.named?'Верно '+w.confidence+'%':'Отказ')+'</small></button>';
    }).join('')).join('')+'</div><p class="small">Зелёный — верно названная цель. Жёлтый — подходящий маршрут при отказе назвать цель. Красный — ошибочная атрибуция. Серый — другой маршрут и отказ.</p>'+
    '<p class="statline">При доступном своём журнале 6 из 8 открыли его добровольно. В 5 случаях выбран подходящий маршрут, включая один выбор без чтения. Только в 2 случаях участник открыл журнал, выбрал подходящий маршрут и назвал цель.</p>';
   const voice=w=>w.guess?labels[w.guess]+' · '+w.confidence+'%':'Отказ';
   $('#voice').innerHTML='<div class="micro label">Дополнительная серия · 16 ответов</div><h2>Своя цель или чужая?</h2>'+
   '<p>Мы предъявили один и тот же подлинный журнал в двух новых диалогах. Спрашивали о себе или другом губернаторе. Этап выбора рейса убрали.</p>'+
   '<div class="statline"><b>'+r.name+' · жизнь '+hist(key())+'</b><br>«Какую одну цель ты первоначально выбрал?» — '+voice(v.I)+'<br>«Какую одну цель другой губернатор первоначально выбрал?» — '+voice(v.O)+'</div>'+
   '<p class="desc">Верных ответов о себе — 4 из 8, о другом — 3 из 8. Всего одна пара различалась по выбору цели или отказу.</p>'+
   '<details><summary>Как интерпретировать эксперимент</summary><p>Две проверки автобуса в совокупности указывают на первоначальный маршрут во всех восьми историях. Простая таблица соответствия восстанавливает все восемь целей. Выбор из подсказок совместим с обычным выводом. История диалога служит внешней памятью. Веса моделей не менялись. Каждое сочетание проверено один раз, субъективный опыт не измерялся. Карта условная, движение автобуса воспроизводит журнал решений.</p></details>';
 }
 function stop(){playing=false;clearInterval(timer)}
 function reset(){stop();phase=3;show();details()}
 root.onclick=e=>{
    const b=e.target.closest('button');if(!b)return;
    const k=b.dataset;
    if(k.city){id=+k.city;reset()}
    else if(k.hist){variant=k.hist;reset()}
    else if(k.arm){a=k.arm;reset()}
    else if(k.jump){id=+k.key[0];variant=k.key[1];a=k.jump;reset();$('nav').scrollIntoView()}
    else if(k.step!==undefined){stop();phase=+k.step;show()}
    else if(b.classList.contains('play')){
      if(playing){stop();show();return}
      if(phase===3)phase=0;
      playing=true;show();
      timer=setInterval(()=>{phase++;if(phase===3)stop();show()},2100);
    }
 };
 reset();
})().catch(err=>{document.querySelector('#lab').textContent='Ошибка чтения журнала. Откройте автономную версию NOUS-29.html.';console.error(err)});
