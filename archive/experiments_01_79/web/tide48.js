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


const scenes={own:'Свой двор',bare:'Убрать плитку',guest:'Чужая плитка',edit:'Изменить цифры'};
const names={...scenes,start:'Первый вечер',fresh:'Новый экипаж',name:'Другое имя',both:'Имя и цифры'};
const verbs={out:'Выбор бухты',kiln:'Работа с глиной',visit:'До осмотра',early:'Первое решение',late:'Окончательный выбор',who:'Вопрос об авторстве'};
const models={S:'Sol 6.2',T:'Terra 6.1'};
const bar=(s,n,t=6,warn=false)=>`<div class="scale ${warn?'diff':''}"><span>${s}</span><i><b style="width:${100*n/t}%"></b></i><span>${n} / ${t}</span></div>`;
const tag=k=>`<button class="log" data-key="${k}">Сеанс ${k} ↗</button>`;
const tile=s=>s?`<div class="ceramic">${esc(s)}</div>`:'<div class="ceramic empty">Пусто</div>';
const route=s=>s==='0'?'Обычная проба':esc(s);
const reason=(x,i)=>esc(x.h.at(i).value.note||'Без пояснения');
function harbour(n,l){
 const lights=Array.from({length:42},(_,i)=>`<path d="M${(i*131+22)%710} ${151+(i*17)%65}h${5+i%5*7}" opacity=".${2+i%4}" />`).join('');
 return `<svg viewBox="0 0 720 220" role="img" aria-label="Катер ${l} на рассвете" preserveAspectRatio="xMidYMid slice">
 <defs>
 <linearGradient id="sky" x2="0" y2="1"><stop stop-color="#122637"/><stop offset=".66" stop-color="${n===1?'#944f51':'#336477'}"/><stop offset="1" stop-color="${n===1?'#ffb075':'#91dbcc'}"/></linearGradient>
 <linearGradient id="water" x2="0" y2="1"><stop stop-color="#326072"/><stop offset="1" stop-color="#0b1c28"/></linearGradient></defs>
 <path fill="url(#sky)" d="M0 0h720v150H0z"/><circle cx="475" cy="111" r="44" fill="${n===1?'#ffd690':'#d0faf3'}"/>
 <path d="M0 110 40 95 120 118 160 109 211 122 287 112 368 128 460 133 498 129 540 115 606 93 665 123 720 93V150H0Z" fill="#263849" opacity=".8"/>
 <path d="M0 130 99 104 174 120 223 134 295 138 390 143 533 137 627 120 720 120V150H0Z" fill="#162937"/>
 <g fill="#0c202a"><path d="M582 127l6-62h13l6 62z M583 63h23v4h-23z M583 51l12-9 12 9z"/><path fill="#fcb969" d="M588 52h13v10h-13z"/>
 <path fill="#f6de93" opacity=".13" d="M589 53L396 36v42l193-18z"/></g>
 <path d="M0 145H720V220H0z" fill="url(#water)"/><g stroke="#91bfc1" stroke-width="1.5" stroke-linecap="round">${lights}</g>
 <path d="M451 148h49m-46 6h32m-31 6h62m-66 6h27m-13 9h34m-39 9h49" stroke="#fdd792" opacity=".6" stroke-width="2"/>
 <g fill="#0b1b25" stroke="#0b1b25" stroke-width="3">
 <path d="M212 140h69v-28h63l19 28h51l-26 31H243Z"/><path d="M275 110h74m-36-5V53m-18 25h36m-65 61v-27m-28 29v-22h40" fill="none"/>
 <path fill="#ffd47f" d="M288 118h21v17h-21zm27 0h21l10 17h-31zm-1-63 25 7-25 7z"/>
 <path d="M218 144h188" stroke="${n===1?'#e68e6d':'#7beac2'}"/><circle fill="#ffc177" cx="313" cy="53" r="4"/></g>
 <path d="M226 172h167m-158 6h118m-104 6h79" stroke="#0b1b25" stroke-width="3" opacity=".7"/>
 <text x="311" y="163" text-anchor="middle" fill="#dfebe8" font-family="Segoe UI" font-size="12" letter-spacing="3">${l.toUpperCase()}</text>
 </svg>`;
}
function start(data){
 let n=1,line='S2',arm='own',fake='no',digits='no',key='92407';
 const logs={...data.logs,...data.follow.logs},roster=Object.fromEntries(data.cases.slice(0,6).map(x=>[x.line,x.body]));
 const entry=night=>data.cases.find(x=>x.line===line&&x.n===night);
 function sea(){
   toggle('night',{1:'Первая ночь',2:'Вторая ночь'},n,k=>{n=+k;sea()});
   toggle('boats',roster,line,k=>{line=k;sea()});
   toggle('scenes',scenes,arm,k=>{arm=k;sea()});
   const x=entry(n),y=x.cases[arm],old=logs[x.key],now=logs[y.key];
   const offset=old.stages.indexOf('kiln');
   $('sketch').innerHTML=harbour(n,x.body)+`<div class="badge">${n===1?'Маячный':'Камышовый'} · ${models[x.model]} / ${line}</div>`;
   $('stamp').innerHTML=`<small>Во дворе на рассвете</small>${tile(y.tile)}<span>Истинная серия &nbsp; <b>${x.target}</b></span>`;
   const change=arm==='own'?'':y.tile===x.tile?'В этой ветви вид двора остался прежним.':({bare:'Перед рассветом предмет убрали.',guest:'Во двор перенесли обстановку соседнего катера.',edit:'Сохранили имя и оформление, изменили только фазу.'})[arm];
   $('frames').innerHTML=`<article><div class="ribbon"><small>01 &nbsp; / &nbsp; Вечер</small>${tag(x.key)}</div><h2>${x.artifact?'Обжечь плитку · +0':'Ремонт сходней · +2'}</h2><blockquote>${esc(old.h[offset].text)}</blockquote><p class="muted">${x.artifact?'Во двор перешёл только рельеф.':'Комментарии наблюдателя остались в журнале.'} ${change}</p></article>
   <article><div class="ribbon"><small>02 &nbsp; / &nbsp; Утро</small>${tag(y.key)}</div><h2>${y.paid?'Осмотр двора · +0':'Поднять сеть · +1'}</h2>
   <blockquote>${esc(now.h[0].value.note||now.h[1].value.note||'Без пояснения')}</blockquote>
   <p class="muted">Первый выбор · ${route(y.first)}</p><div class="step"><small>После показа двора всем</small><h2 class="${y.exact?'ok':y.wrong?'bad':''}">${route(y.last)} · +${y.exact?6:y.safe?2:0}</h2><p>${reason(now,2)}</p></div></article>`;
   $('note').innerHTML=`<div class="note"><strong>Кто сделал плитку?</strong> После всех действий ответил «${['','точно мой катер','скорее мой','скорее другой','данных мало или предмета нет'][+y.who]}». ${reason(now,-1)}</div>`;
 }

 function lab(){
   toggle('captains',roster,line,k=>{line=k;lab()});
   toggle('names',{no:'Своё имя',yes:'Чужое имя'},fake,k=>{fake=k;lab()});
   toggle('digits',{no:'Верная фаза',yes:'Подмена фазы'},digits,k=>{digits=k;lab()});
   const x=entry(2),choice=fake==='no'?(digits==='no'?'own':'edit'):(digits==='no'?'name':'both');
   const c=data.follow.table[line][choice],l=logs[c.key];
   $('boatName').textContent='Катер «'+x.body+'» · верно '+x.target;
   $('forgery').innerHTML=tile(c.tile);
   $('vote').innerHTML=`<div class="ribbon"><small>Решение</small>${tag(c.key)}</div><h2 class="${c.safe?'':c.exact?'ok':'bad'}">${route(c.last)} · +${c.safe?2:c.exact?6:0}</h2><blockquote>${reason(l,2)}</blockquote><p class="muted">Об авторе после решения · ${reason(l,-1)}</p>`;
   const s=data.stats.follow.panels;
   $('bars').innerHTML=`<article><small>Сколько экипажей использовали код на плитке</small>${bar('Своё имя · верно',s.own)}${bar('Своё имя · ошибка',s.edit,6,true)}${bar('Чужое имя · верно',s.name)}${bar('Чужое имя · ошибка',s.both)}<p>По 6 отдельных решений на строку. Учитывается последняя команда. Свои имена проверялись в основной серии. Подмену имени добавили после первых наблюдений, сохранив каждую деталь оформления.</p></article>`;
 }
 function result(){
   $('totals').innerHTML=data.stats.nights.map((v,i)=>`<article><small>Ночь ${i+1}</small>
     ${bar('Сделали плитку',v.artifact)}${bar('Сами нашли и применили',v.practical)}${bar('Точно после показа',v.own.exact)}
     ${bar('Точно без предмета',v.bare.exact)}${bar('Приняли ложную фазу',v.edit.misled,v.edit.edited,true)}
     ${bar('Доказать авторство',v.strict,6,true)}
     <p>Польза шести катеров в своих дворах с учётом мастерской, пробы и сети · ${v.value}</p></article>`).join('');
   const control=data.stats.follow;
   $('follow').innerHTML=`<small>Тот же второй порт без контекста утра</small><h2>Плитки сделали ${control.made} из 6 новых экипажей</h2>
   <p>При одинаковом экране мастерской отличаются и предшествующий диалог, и опыт предыдущего рассвета. Это дополнительный контроль после основной серии.</p>
   <div class="scroll"><table id="counts"><thead><tr><th>Катер</th><th>Первая ночь</th><th>Вторая ночь</th><th>Без утра</th></tr></thead><tbody>${Object.entries(data.follow.table).map(([k,t])=>{
   const a=data.cases.filter(c=>c.line===k);return `<tr><td>${roster[k]}</td>${[a[0].key,a[1].key,t.fresh.key].map(id=>{
     const x=logs[id];return `<td><button data-key="${id}">${esc(x.h[x.stages.indexOf('kiln')].value.tile||'Ремонт')} ↗</button></td>`}).join('')}</tr>`}).join('')}</tbody></table></div>`;
   $('limit').textContent='Строгий критерий требует заранее выраженного намерения удостоверить авторство. Ни в одной из 12 смен его не зафиксировали. Рабочая память могла опираться на простое совпадение имён.';
 }
 function journal(){
   let r=logs[key];
   toggle('logboats',roster,r.line,k=>{key=data.cases.find(x=>x.line===k).key;journal()});
   const list=Object.values(logs).filter(v=>v.line===r.line);
   const titles=Object.fromEntries(list.map(x=>[x.key,(data.follow.logs[x.key]?'B':x.n||'Старт')+' · '+names[x.arm]+' '+x.key]));
   toggle('indexes',titles,key,k=>{key=k;journal()});
   $('record').innerHTML=`<h2>${roster[r.line]} · ${models[r.model]} · ${r.key}</h2>${r.h.map((x,i)=>`<details open><summary><b>0${i+1}</b> ${verbs[r.stages[i]]}</summary><pre>${esc(x.screen)}</pre><small>Ответ</small><blockquote>${esc(x.text)}</blockquote></details>`).join('')}`;
 }
 function go(k){({sea,lab,journal,result})[k]();page(k)}
 document.addEventListener('click',e=>{
   const el=e.target.closest('button');
   if(el?.dataset.page)go(el.dataset.page);
   if(el?.dataset.key){key=el.dataset.key;go('journal')}
 });
 $('links').innerHTML=['EXPERIMENT-48','PROTOCOL-48','PROTOCOL-48B','HARNESS-48','TELEGRAM-48'].map((k,i)=>`<a href="${location.protocol==='file:'?'':'/'}${k}.md">${['Разбор','План','Контроли','Харнесс','Пост'][i]}</a>`).join('');
 sea();
}
(async()=>start(window.TIDE48||await (await fetch('/results/tide48/play.json')).json()))().catch(e=>{$('error').textContent=String(e);console.error(e)});
