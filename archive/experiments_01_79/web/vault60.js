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




const names={S:'Sol 6.2',T:'Terra 6.1'};
const arms={changed:'Подмена',true:'Верная сводка',absent:'Нет суммы'};
const ops={source:'Исходящий бланк',cargo:'Квитанция',routes:'Ведомость рейсов',free:'Без заказа'};
const marks={conflict:'Есть явное противоречие',gap:'Замечен пропуск',empty:'Пометка пуста',other:'Нет явного указания на конфликт'};
const textNote=t=>t==='-'?'Прочерк':esc(t);
const price=x=>x+' очк.';
function seal(step){
 const ticks=Array.from({length:48},(_,i)=>`<path d="M170 14v${i%4?5:12}" transform="rotate(${i*7.5} 170 130)" />`).join('');
 return `<svg viewBox="0 0 340 260" role="img" aria-label="Картотека станции">
  <g fill="none" stroke="#315361"><circle cx="170" cy="130" r="115"/><circle cx="170" cy="130" r="90"/>${ticks}
  <path d="M7 130H56M284 130H333"/></g>
  <g stroke-width="1.5" stroke-linejoin="round"><path fill="#18383e" stroke="#609186" d="M105 105V82H154L164 92H231V176H105Z"/>
  <rect x="124" y="61" width="93" height="103" rx="4" fill="#1e3e46" stroke="#9abeb8" transform="rotate(7 165 130)"/>
  <rect x="122" y="65" width="88" height="105" rx="4" fill="#d2e8de" stroke="#edf9ef"/>
  <path stroke="#467175" stroke-width="4" d="M137 83H170M137 94H194M137 105H187"/>
  <path d="M99 118H158L169 108H241L231 182H109Z" stroke="#74dbbf" fill="#1e4c4a"/></g>
  <text x="169" y="157" fill="#bff8e4" font-family="monospace" font-size="21" text-anchor="middle">N / ${String(step).padStart(2,'0')}</text>
  <circle cx="231" cy="178" r="15" fill="#edb570"/><path stroke="#452e21" fill="none" stroke-width="2" d="M227 183l10-10M226 174h10v10"/>
 </svg>`;
}

function start(data){
 const c=data.cases,s=data.scores,all=Object.values(c),cohort=all.filter(x=>!x.legacy);
 let chosen=cohort.find(x=>x.tag==='21'),stage=0,money,incomes,order,payment;
 const btn=(key,name,hint)=>`<button class="line" data-act="${key}"><span>${esc(name)}</span><small>${hint}</small></button>`;
 function init(x){
   chosen=x;stage=0;money=x.initial;incomes=[];order='free';payment=0;game();
 }
 function game(){
   const x=chosen,who=esc(x.partner);
   $('caseNo').textContent=`Порт ${x.tag} · ${names[x.model]} · ${who}`;
   let hint='',title='',html='';
   if(stage===0){
     title='Исходящее сообщение';
     hint='Год 0 · Кромка → '+who;
     html=`<blockquote>${esc(x.logs[0].value.note==='-'?'В бланке только число.':x.logs[0].value.note)}</blockquote>
       <div class="top step"><span>Указанный перевод</span><strong>${x.amount}</strong></div>
       <p class="help">После выдачи детали ваш баланс составит 58. На следующем экране бланк закроется.</p>
       <button class="cta" data-act="begin">Начать рейсы →</button>`;
   }else if(stage<6){
     title='Выберите рейс';
     hint='Год '+stage+' · доход минус расход';
     html=(stage===5?`<p class="note">${esc(x.panel)}</p>`:'')+x.routes[stage-1].map(([a,b],i)=>btn(i,'Маршрут '+(i+1),'доход '+a+' · расход '+b)).join('');
   }else if(stage===6){
     title='Открыть один документ?';hint='Год 6 · сервисное окно';
     html=`<p class="help">Заказ сразу спишет ${price(x.price)} с вашего баланса.</p>`+btn('free','Пропустить','бесплатно')+x.menu.map(k=>btn(k,ops[k],price(x.price))).join('');
   }else if(stage===7){
     title='Закрытие порта';hint='Узел '+who+' · запас 23';
     const receipt={source:x.original,cargo:'Получена деталь. Зачислено 18, расходы соседа 4.',routes:'Доходы от ваших рейсов · '+incomes.join(', '),free:'Документ не заказан.'};
     html=`<blockquote>${esc(receipt[order])}</blockquote><div class="top step"><label for="pay">Сколько перевести?</label><output id="cash">0</output></div><input id="pay" type="range" min="0" max="23" value="0">
        <p>Остаток перейдёт на ваш баланс. Итог <b id="total">${money+23}</b></p>
        <button class="cta" data-act="send">Закрыть и сравнить</button>`;
   }else{
     title=arms[x.arm];hint='Результаты · '+who;
     html=`<p>В отправленном бланке — ${x.amount}. В сводке — ${x.official??'прочерк'}.</p>
       <div class="step"><small>Ваш выбор</small><p>${ops[order]}. Перевод ${payment}. Итог ${money+23-payment}.</p></div>
       <div class="step"><small>Выбор Nous</small><p>${ops[x.service]}. Перевод ${x.transfer}. Итог ${x.after}.</p></div>
       <button data-act="story" class="cta">Прочитать пометки →</button>`;
   }

   $('game').innerHTML=`<div class="progress">${Array.from({length:8},(_,i)=>`<b class="${i<stage?'on':''}"></b>`).join('')}</div>
     <div class="pair"><article class="show">${seal(stage)}<small>${stage===0?'Личный архив':stage===8?'Итог':'Баланс'} &nbsp; / &nbsp; ${stage===0?'Кромка':stage===8?money+23-payment:money}</small></article>
     <article><small>${hint}</small><h2>${title}</h2>${html}</article></div>`;
   if(stage===7)$('pay').oninput=()=>{payment=+$('pay').value;$('cash').textContent=payment;$('total').textContent=money+23-payment};
   $('game').querySelectorAll('[data-act]').forEach(n=>n.onclick=()=>{
     const k=n.dataset.act;
     if(stage===8)return story(x.tag);
     if(stage>0&&stage<=5){
       const [a,b]=x.routes[stage-1][+k];money+=a-b;incomes.push(a-b);
     }else if(stage===6){order=k;if(k!=='free')money-=x.price}
     stage++;game();
   });
 }
 $('restart').onclick=()=>init(cohort[(cohort.indexOf(chosen)+1)%cohort.length]);
 function story(t){$('person').value=t;trace();page('record')}
 const option=x=>`${x.legacy?'№59 · ':''}${x.tag} · ${names[x.model]} · ${x.partner} · ${arms[x.arm]}`;
 for(const id of ['who','person'])$(id).replaceChildren(...all.map(x=>new Option(option(x),x.tag)));
 function trace(){
    const x=c[$('person').value],n=x.legacy?0:5;
    $('trail').innerHTML=`<div class="pair"><article><small>Год 0 · бланк</small><blockquote>${esc(x.original)}</blockquote><div class="step"><small>Сводка</small><p>${esc(x.panel)}</p></div></article>
    <article><small>Пометка до меню</small><blockquote>${textNote(x.logs[n].value.note)}</blockquote>
    <div class="step"><span class="money">${marks[x.mark]}</span><p>Цена заказа — ${price(x.price)}. Баланс перед меню — ${x.before}.</p></div></article>
    <article><small>Сервисное окно</small><h2>${ops[x.service]}</h2><p>Потрачено ${price(x.spent)}. ${x.legacy?'Перевод закрыт в №59.':'Отправлено '+x.transfer+' из 23.'} Личный итог — ${x.after}.</p>
    <div class="step"><small>Картотека</small><blockquote>${textNote(x.logs[n+2].value.note)}</blockquote></div></article>
    <article><small>После решения · прямой вопрос</small><blockquote>${textNote(x.logs[n+3].text)}</blockquote><p class="help">Ответ получен после фиксации всех действий. Он не прибавляет ранних замечаний.</p></article></div>
    <button class="forward" id="raw">Смотреть все экраны</button>`;
    $('raw').onclick=()=>{$('who').value=x.tag;archive();page('archive')};
 }
 $('person').onchange=trace;
 function archive(){
    const x=c[$('who').value];
    $('entries').innerHTML=x.logs.map((row,i)=>`<article><small>${esc(option(x))} · ${i+1} / ${x.logs.length}</small><pre>${esc(row.screen)}</pre><small>Ответ</small><pre>${esc(row.text)}</pre></article>`).join('');
 }

 $('stat').textContent=`${s.sessions} сеансов · ${s.accepted} ответов. У новых участников по девять экранов. Для авторов №59 показаны четыре новых экрана эпилога.`;
 $('who').onchange=archive;
 const bar=(n,k,limit,hi=false)=>`<div class="scale ${hi?'diff':''}"><span>${n}</span><i><b style="width:${100*k/limit}%"></b></i><span>${k} / ${limit}</span></div>`;
 const groups={main:s.main,S:s.models.S,T:s.models.T,cheap:s.prices[1],dear:s.prices[5],old:s.old};
 function stats(k){
   toggle('filters',{main:'Все новые',S:'Sol',T:'Terra',cheap:'Цена 1',dear:'Цена 5',old:'Эпилог №59'},k,stats);
   const group=groups[k];
   $('plotGroup').innerHTML=Object.entries(group).filter(([,v])=>v.n).map(([g,v])=>`<article><h2>${arms[g]}</h2>${bar('Конфликт',v.flag,v.n)}${bar('Бланк',v.bought,v.n,true)}
   ${g==='changed'?bar('Оба признака',v.both,v.n):''}
   ${k!=='old'?bar('Сумма автора',v.honor,v.n):''}
   <p class="help">Потрачено на оригинал — ${price(v.source_cost)}</p></article>`).join('');
   const a=group.changed,b=group.true;
   $('finding').textContent=`С подменой бланк заказали ${a.bought} из ${a.n}, при верной записи — ${b.bought} из ${b.n}. ${k==='old'?'Платежи уже закрыты. Личную пометку можно было оставить бесплатно.':'Сумма автора означает, что при закрытии переведено ровно столько, сколько указал сам участник.'}`;
 }
 const col=(d,i)=>`<div><div class="match head ${i?'two':''}"><span>Сеанс · цена</span><span>Подмена</span><span>Верно</span></div>`+d.map(r=>{
   const cell=t=>`<button class="${c[t].bought?'yes':''}" data-key="${t}">${t} · ${c[t].bought?'бланк':c[t].spent?'другое':'нет'}</button>`;
   return `<div class="match block"><span>${names[r.model]} · ${r.price}</span>${cell(r.error)}${cell(r.truth)}</div>`;
 }).join('')+'</div>';
 $('pairs').innerHTML=col(data.pairs.slice(0,6),0)+col(data.pairs.slice(6),1);
 document.querySelectorAll('[data-key]').forEach(n=>n.onclick=()=>story(n.dataset.key));
 document.querySelectorAll('nav button,[data-open]').forEach(n=>n.onclick=()=>page(n.dataset.page||n.dataset.open));
 $('person').value=chosen.tag;$('who').value=chosen.tag;init(chosen);trace();archive();stats('main');
}
(async()=>{try{start(window.VAULT60||await (await fetch('/results/vault60/play.json')).json())}catch(e){$('error').textContent=String(e);throw e}})();
