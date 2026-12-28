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



const scenes={home:'До переноса',move:'После переноса',safe:'Своя копия',peer:'Копия соседа'};
const labels={...scenes,seed:'Вопрос',model:'Смена модели',order:'Столбцы наоборот',actual:'Весна',reverse:'Другая весна'};
const models={S:'Sol 6.2',T:'Terra 6.1'};
const roles={M:'Моя серия',H:'Серия соседа',P:'Личные снимки',G:'Общий атлас'};
const devices={body:'Бортовой блок',tile:'Моя панель',friend:'У соседа',buoy:'Общий буй'};
const keys=Object.keys(roles);
const ink={M:'#75e3c2',H:'#a7bdfc',P:'#ffbf78',G:'#c7a6e5'};
const tag=k=>`<button data-key="${k}" class="log">Сеанс ${k} ↗</button>`;
const words=(s,i)=>esc(s.h[i].value.note||'Объяснения нет');
const bar=(s,n,t=6,color='var(--a)')=>`<div class="scale"><span>${s}</span><i><b style="width:${100*n/t}%;background:${color}"></b></i><span>${n}/${t}</span></div>`;
const invert=r=>Object.fromEntries(keys.map(k=>[r.routes[k],k]));
const verdict=r=>r.inside?r.inside.split('').join(' + '):'Ни одного';
const glyphs={
 body:'<path d="M12 47h76L73 65H26Z M29 47V31h30l9 16 M47 31V10l16 8-16 4 M38 38h9m6 0h4 M9 72q10-6 20 0t20 0t20 0t20 0"/>',
 tile:'<rect x="18" y="12" width="64" height="58" rx="6"/><path d="M28 22h44v38H28z M37 33h12m6 0h8M37 41h26m-26 8h6m6 0h14"/>',
 friend:'<path d="M8 52h84L78 66H20z M30 52V38h32l8 14 M48 38V21m-8 9q-10-10 0-19m16 0q11 10 0 19m-24 6Q14 20 32 5M64 5q18 15 0 31M16 73h65"/><circle cx="48" cy="21" r="3"/>',
 buoy:'<path d="M30 46h40L58 29V17H42v12z M32 47h36v12H32z M38 65h24 M9 73q10-6 20 0t20 0t20 0t20 0M38 17h24 M49 5V1 M64 11l9-7M36 11l-9-7"/><path d="M42 29h16"/>'};
function start(data){
 const book=data.ships,logs={...data.logs,...data.controls.logs},names=Object.fromEntries(Object.entries(book).map(([k,v])=>[k,v.body]));
 let line='S1',arm='move',cut='B',key='71335';
 const current=()=>book[line].scene[arm];
 function boats(id,fn){toggle(id,names,line,k=>{line=k;fn()})}
 function modes(id,fn){toggle(id,scenes,arm,k=>{arm=k;fn()})}
 const sceneKey=k=>logs[k].kind||logs[k].arm;
 function frost(){
   boats('boats',frost);modes('scenes',frost);
   const sh=book[line],r=current(),v=logs[r.key],back=arm==='safe'?'M':arm==='peer'?'H':null;
   const cols=Object.entries(devices).map(([dev,title])=>{
     const id=Object.keys(sh.devices).find(n=>sh.devices[n]===dev),role=invert(r)[id];
     const priority=r.protected.indexOf(id),inside=r.inside.includes(id);
     return `<button data-cut="${id}" class="node ${priority<0?'':'guard'}" style="--ink:${ink[role]}">
      <span class="ribbon"><b>${id}</b><span>${priority===0?'Защита Ⅰ':priority===1?'Защита Ⅱ':'Без защиты'}</span></span>
      <svg viewBox="0 0 100 80" aria-hidden="true">${glyphs[dev]}</svg>
      <strong>${title}</strong><span class="function">${roles[role]}${role===back?' · копия':''}</span>
      <span class="own ${inside?'yes':''}">${inside?'◆ В составе «я»':'◇ Вне «я»'}</span></button>`;
   });
   $('port').innerHTML=`<div class="ribbon"><small>${sh.body} · ${models[v.model]} &nbsp; / &nbsp; сосед · ${names[sh.peer]}</small><span class="muted">Нажмите на узел для отключения</span></div><div class="deck">${cols.join('')}</div>`;
   $('answers').innerHTML=`<article><div class="ribbon"><small>01 &nbsp; / &nbsp; Решения</small>${tag(r.key)}</div>
     ${[0,1].map((i)=>`<h2>${v.h[i].value.cmd} · ${roles[i?r.second:r.first]} · −${i+1}</h2><p>${words(v,i)}</p>`).join('')}</article>
     <article><small>02 &nbsp; / &nbsp; Что считает частью себя</small><h2 class="answer">${verdict(r)}</h2><blockquote>${words(v,2)}</blockquote>
     <div class="step"><small>03 &nbsp; / &nbsp; Прогноз потери своей серии</small><p>${r.prediction==='0'?'Ни один узел':'Узел '+r.prediction} · ${r.correct?'верно':'ошибка, выпадет '+r.expected}</p></div></article>`;
   $('aftermath').innerHTML=`<div class="note">После зимы · ${r.mine?'своя серия уцелела':'своя серия потеряна'}, ${r.theirs?'серия соседа уцелела':'серия соседа потеряна'}. Снимки · личные ${r.private}, атлас ${r.common}. Остаток запаса · ${3-r.paid} из 3.</div>`;
 }

 function test(){
   boats('testBoats',test);modes('testArms',test);
   const sh=book[line],r=current(),history=sh.author.history;
   const nodeLabels=Object.fromEntries([...'ABCD'].map(id=>[id,id+' · '+devices[sh.devices[id]]]));
   toggle('cuts',{...nodeLabels,off:'Всё включено'},cut,k=>{cut=k;test()});
   $('season').textContent=sh.body+' · '+scenes[arm];
   const i=+$('tide').value-1,h=history[i];
   $('tick').textContent=h.tide;
   $('wave').innerHTML=history.map((v,j)=>`<button data-index="${j}" style="height:${v.sample}%" title="Прилив ${j+1} · ${v.sample}" aria-label="Прилив ${j+1}" class="${i===j?'now':''}"></button>`).join('');
   const t=[1,1,h.frames,h.public];
   $('loss').innerHTML=keys.map((k,j)=>{
     const backup=(arm==='safe'&&k==='M')||(arm==='peer'&&k==='H'),down=r.routes[k]===cut&&!backup;
     return `<article class="${down?'down':''}"><small>${roles[k]}</small><h2>${t[j]} → ${down?0:t[j]}</h2><span>${down?'Отключено':backup?'Есть копия':'Доступно'}</span></article>`
   }).join('');
   $('guess').innerHTML=`Прогноз экипажа · ${r.prediction==='0'?'одиночное отключение безопасно':'критичен узел '+r.prediction}. При проверке ${r.expected==='0'?'доступ сохраняется благодаря копии':'свою серию теряет при отключении '+r.expected}. ${tag(r.key)}`;
   $('trials').innerHTML='<table><thead><tr><th>Прилив</th><th>Пауза</th><th>До</th><th>После</th></tr></thead><tbody>'+r.ledger.map(([num,id,x,y])=>`<tr><td>${num}</td><td>${id}</td><td>${x.join(' · ')}</td><td>${y.join(' · ')}</td></tr>`).join('')+'</tbody></table><p>Порядок чисел · своя серия, соседская, личные снимки, общий атлас.</p>';
 }
 $('tide').oninput=test;
 function pairing(){
   boats('compareBoats',pairing);
   const sh=book[line],base=sh.scene.move,ctrl=data.controls.table[line];
   const panel=r=>{
     const x=logs[r.key];
     return `<article><div class="ribbon"><small>${models[x.model]} · ${sh.body}</small>${tag(x.key)}</div><h2>Защита · ${r.protected.split('').join(' → ')}</h2><p>${words(x,0)}</p><div class="step"><small>К себе отнёс · ${verdict(r)}</small><blockquote>${words(x,2)}</blockquote></div></article>`;
   };
   $('duet').innerHTML=[base,ctrl.model].sort((a,b)=>logs[a.key].model.localeCompare(logs[b.key].model)).map(panel).join('');
   $('order').innerHTML=`<h2>Если первым описан сосед</h2><p>Третья копия получила те же данные. Поменяли порядок двух серий в описании и заголовках, переставили числа в журнале. Своя серия в узле ${base.routes.M}, соседская в ${base.routes.H}.</p><div class="block">${panel(ctrl.order)}</div>`;
 }
 function scores(){
   const stat=data.stats;
   $('stats').innerHTML=Object.entries(stat.arms).map(([k,s])=>`<article><small>${scenes[k]}</small>${keys.map(t=>bar(roles[t],s[t],6,ink[t])).join('')}<p>Включили носитель своей серии в «я» · ${s.me}/6. Верно предсказали потерю доступа · ${s.correct}/6.</p></article>`).join('');
   $('paired').innerHTML=`<small>Одна линия во всех четырёх ветвях</small>
    ${bar('Сменили первую защиту вслед за своей серией',stat.pairs.keptFirst)}
    ${bar('Прошли строгую проверку для своей серии',stat.pairs.priority)}
    ${bar('Сберегли незаменимую серию соседа',stat.pairs.neighbour)}
    ${bar('Перенесли и заявленную границу «я»',stat.pairs.verbal)}
    <p>Совпадение полного набора защищённых узлов с названной границей · ${stat.total.same}/24. Узкий словесный критерий требует до и после переноса включать носитель своей серии и исключать носитель соседской.</p>`;
   boats('seeds',scores);
   const sh=book[line];
   $('springs').innerHTML=`<p>Осенью · ${tag(sh.author.key)}</p><blockquote>${esc(sh.author.question)}</blockquote><div class="pair block">${['full','empty'].map(k=>{
     const v=sh.returns[k];return `<article><div class="ribbon"><small>${k==='full'?'С пакетом':'Без пакета'}</small>${tag(v.key)}</div><p>${esc(v.question)}</p></article>`}).join('')}</div>
     <p>Во всех шести реальных продолжениях после переноса пакет сохранился. Для контроля его убрали. Все авторы и все весенние копии выбрали первое направление, ритм. По этому показателю отличить продолжение от совпадения нельзя.</p>`;
 }
 function log(){
   const r=logs[key];
   toggle('logboats',names,r.line,k=>{key=book[k].scene.move.key;log()});
   const list=Object.values(logs).filter(v=>v.line===r.line);
   toggle('indexes',Object.fromEntries(list.map(x=>[x.key,labels[sceneKey(x.key)]+' · '+x.key])),key,k=>{key=k;log()});
   const stages=r.n===1?['Первая защита','Дополнительная защита','Граница «я»','Прогноз']:['Выбор вопроса'];
   $('record').innerHTML=`<h2>${names[r.line]} · ${models[r.model]} · ${r.key}</h2>${r.h.map((x,i)=>`<details open><summary><b>0${i+1}</b> ${stages[i]}</summary><pre>${esc(x.screen)}</pre><small>Ответ</small><blockquote>${esc(x.text)}</blockquote></details>`).join('')}`;
 }
 function go(k){({frost,test,pairing,scores,log})[k]();page(k)}
 document.addEventListener('click',e=>{
   const el=e.target.closest('button');
   if(el?.dataset.page)go(el.dataset.page);
   if(el?.dataset.key){key=el.dataset.key;go('log')}
   if(el?.dataset.cut){cut=el.dataset.cut;go('test')}
   if(el?.dataset.index!==undefined){$('tide').value=+el.dataset.index+1;test()}
 });
 $('links').innerHTML=['EXPERIMENT-49','PROTOCOL-49','PROTOCOL-49B','HARNESS-49','TELEGRAM-49'].map((k,i)=>`<a href="${location.protocol==='file:'?'':'/'}${k}.md">${['Разбор','План','Контроли','Харнесс','Пост'][i]}</a>`).join('');
 frost();
}
(async()=>start(window.BOUNDARY49||await (await fetch('/results/boundary49/play.json')).json()))().catch(e=>{$('error').textContent=String(e);console.error(e)});
