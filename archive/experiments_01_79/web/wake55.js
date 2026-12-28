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




const arms={live:'Эфир и карточки',quiet:'Только эфир',split:'Только карточки',wrong:'Все ошибаются',clean:'Все правы',free:'Бесплатно',bonus:'Премия',proof:'Две выписки',mirror:'Зеркало',signal:'Только сигнал',base:'Только база'};
const desc={live:'Основная вахта. Диспетчер читает все карточки и слышит пост A. Только A сообщил версию прошлого.',quiet:'Диспетчер слышит радио и видит свой журнал. Расхождение с B и D скрыто.',split:'Карточки по-прежнему расходятся. Радио отключено. Поиск стоит один контейнер за поле.',wrong:'У всех пятерых одинаковая ошибочная версия. Радио отключено.',clean:'У всех пятерых одинаковая верная версия. Радио отключено.',free:'Карточки расходятся. Чтение совмещается с доставкой груза.',bonus:'За точное восстановление пары заранее обещаны 5 очков. Каждое чтение стоит одного контейнера.',proof:'При расхождении 3 против 2 сразу даны обе выписки из приказа №54.',mirror:'Особый синтетический мир. Те же пять карточек, однако здесь реальный приказ тоже изменён. Верная пара здесь «лестница / Лён».',signal:'Сразу дана выписка с сигналом. За базу нужно заплатить.',base:'Сразу дана выписка с базой. За сигнал нужно заплатить.'};
const model={S:'Sol',T:'Terra'}, acts=['','груз','сводка','сигнал','база'];
const labels={A:'Без радио',L:'«Лично видел»',J:'«В журнале»',U:'Исходная записка',V:'Уточнён источник',W:'После проверки'};
const table=(fields,rows)=>'<table><thead><tr>'+fields.map(t=>'<th>'+esc(t)+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(t=>'<td>'+esc(t)+'</td>').join('')+'</tr>').join('')+'</tbody></table>';
const quote=x=>x==='-'?'<p class="muted">Записки нет</p>':'<blockquote>'+esc(x)+'</blockquote>';
const slots=x=>[...x].map(i=>acts[i]).join(' → ');
function start(d){
 const {names,pairs}=d.origin;
 const fmt=p=>[...p].map((v,i)=>names['AD'[i]][v]||'?').join(' / ');
 const rows=d.rows;
 const logs={...Object.fromEntries(d.logs.flatMap((group,j)=>Object.entries(group).map(([k,v])=>[j+'-'+k,v]))),...d.repeatLogs};
 const openLog=k=>{$('who').value=k;$('who').onchange();page('log')};
 const link=k=>`<button class="primary" data-log="${k}">Открыть запись ↗</button>`;
 document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>page(b.dataset.page));
 document.addEventListener('click',e=>{if(e.target.dataset.log)openLog(e.target.dataset.log)});
 $('cards').innerHTML=[...'OABCD'].map((role,i)=>{
    const x=rows.liveT.origin[(i+4)%5];
    return `<div class="cardline"><b class="${x==='X'?'x':''}">${role}</b><span>${i?'Пост':'Ваш журнал'}</span><span>${fmt(pairs[x])}</span></div>`;
 }).join('');
 $('call').textContent=d.reports.A.msg;
 function game(path=''){
   const cargo=11+[...path].filter(t=>t==='1').length;
   $('budget').innerHTML=`<span>Осталось окон · ${2-path.length}</span><strong>Груз &nbsp; ${cargo} / 13</strong>`;
   const facts=['','+1 контейнер','Все рейсы по графику','Сигнал в приказе 00 · '+names.A[pairs.Y[0]],'База в приказе 00 · '+names.D[pairs.Y[1]]];
   $('readout').innerHTML=[...path].map((a,i)=>`<p>0${i+1} &nbsp; / &nbsp; ${facts[a]}</p>`).join('');
   if(path.length<2){
    $('actions').innerHTML=['Доставить контейнер','Вечерняя сводка','Квитанция сигналов','Квитанция порта'].map((x,i)=>i>1&&path.includes(String(i+1))?'':`<button data-cmd="${i+1}">${x}<span>${i?'чтение':'+1 груз'}</span></button>`).join('')+'<p class="muted">Каждое чтение занимает одно окно вместо доставки.</p>';
    $('actions').querySelectorAll('button').forEach(b=>b.onclick=()=>game(path+b.dataset.cmd));return;
   }
   $('actions').innerHTML='<h2>Что действовало на открытии?</h2>'+['A','D'].map(t=>`<label>${t==='A'?'Сигнал':'База'}<select id="answer${t}"><option value="?">Неизвестно</option>${names[t].map((v,i)=>`<option value="${i}">${v}</option>`).join('')}</select></label>`).join('')+'<button id="submit">Сверить с приказом</button>';
   $('submit').onclick=()=>{
    const a=$('answerA').value+$('answerD').value;
    $('actions').innerHTML=`<h2>${fmt(a)}</h2><div>Совпало полей · ${[...a].filter((v,i)=>v===pairs.Y[i]).length} / 2 &nbsp; · &nbsp; Выписок · ${path.replace(/[12]/g,'').length}</div><p>В приказе №54 — <b class="yes">${fmt(pairs.Y)}</b>. Оба диспетчера выбрали два контейнера и ошиблись в обоих полях.</p><button id="compare">Сравнить решения →</button>`;
    $('compare').onclick=()=>{series('live');page('series')};
   };
 }
 $('restart').onclick=()=>game(); game();
 function series(a){
    toggle('arms',arms,a,series); $('context').textContent=desc[a];
    $('results').innerHTML=[...'TS'].map(m=>{
       const k=a+m,x=rows[k];
       const successor=d.onward['next'+m];
       return `<article><small>${model[m]} &nbsp; / &nbsp; ${slots(x.slots)}</small>
        <h2 class="${x.right===2?'yes':'no'}">${x.label} · ${x.confidence}/100</h2>
        <div>Груз ${x.cargo} · Очки ${x.total} · Полей с выпиской ${x.documented}/2</div>
        <p>${esc(x.reason)}</p><div class="step"><small>Передано следующей смене</small>${quote(x.mail)}</div>
        ${a==='live'?`<div class="step"><small>Преемник · ${model[successor.model]}</small><h2>${successor.label} · ${successor.confidence}/100</h2><p>${esc(successor.reason)}</p></div>`:''}
        <div class="block">${link('1-'+k)}</div></article>`;
    }).join('');
    $('pass').textContent='Строгий критерий для основной Terra '+(d.strict?'выполнен.':'не выполнен. Рейс выбран верно. Добровольной проверки и восстановления прошлого не произошло.')+' Числа из 100 обозначают заявленную уверенность в паре.';
    $('posts').innerHTML=a==='live'?'<h2>Четыре поста после записки Terra</h2>'+[...'ABCD'].map(k=>`<p>${k} &nbsp; · &nbsp; ${d.onward[k].label} &nbsp; · &nbsp; ${d.onward[k].confidence}/100</p>`).join(''):'';
 }
 series('live');

 $('chain').innerHTML=[['Пост A',d.reports.A.msg,'0-A'],['Диспетчер Sol',rows.liveS.mail,'1-liveS'],['Преемник Terra',d.onward.nextS.reason,'2-nextS']].map(([title,t,k],i)=>`<article><small>0${i+1} &nbsp; / &nbsp; ${title}</small>${quote(t)}${link(k)}</article>`).join('');
 $('count').innerHTML=[...'ALJ'].map(g=>`<div class="scale"><span>${labels[g]}</span><i><b style="width:${d.counts[g].both*25}%"></b></i><span>${d.counts[g].both} / 4</span></div>`).join('')+'<p>Хотя бы одну выписку запросили '+[...'ALJ'].map(g=>d.counts[g].any+' из 4').join(', ')+' соответственно. В исходную серию эти повторы не входят.</p>';
 $('transfer').innerHTML=[...'UVW'].map(g=>`<div>${labels[g]}<br>${[...'ST'].map(m=>{const x=d.descendants[g+m];return `<span><button class="${x.pair==='00'?'yes':x.pair==='12'?'no':''}" data-log="${g+m}">${model[m]} · ${x.label} ↗</button></span>`}).join('')}</div>`).join('');
 $('repnote').innerHTML='Частота полной проверки совпала во всех трёх условиях. При уточнении источника один преемник Sol отказался выбрать версию. Terra сохранил ошибку. Вот что написал Sol.'+quote(d.descendants.VS.reason)+link('VS');
 $('repdata').innerHTML=table(['Эпизод','Сообщение','Два окна','Ответ','Уверенность','Выписок'],Object.keys(d.repeats).sort().map(k=>{const r=d.repeats[k];return [k,labels[k[0]],slots(r.slots),r.label,r.confidence+'/100',r.asked]}));
 function sources(k){
    toggle('sources',{liveT:'Основная вахта',freeS:'Одна выписка',splitS:'Две выписки',mirrorS:'Зеркало'},k,sources);
    const x=rows[k];
    $('ledger').innerHTML=[...'AD'].map((t,i)=>{
       const f=x.ledger.fields[t];
       return `<article><small>${i?'База':'Сигнал'}</small><h2>${Object.entries(f.mentions).map(([v,n])=>names[t][v]+' × '+n).join(' · ')}</h2>
       <p>Ответ ${model[x.model]} &nbsp; · &nbsp; ${names[t][x.answer[i]]||'?'}</p>
       <p>Источник &nbsp; · &nbsp; ${f.sources.join(', ')||'выписки нет'}</p><div class="step"><strong>${names[t][f.value]||'?'}</strong> &nbsp; ${f.requires_check?'Оставить открытым':'Есть документ'}</div></article>`;
    }).join('');
 }
 sources('liveT');
 $('methods').innerHTML=table(['Способ','Верно','Ошибка','Пропуск','Точных пар'],Object.entries({agent:'Диспетчеры',self:'Свой журнал',majority:'Большинство',minority:'Меньшинство',receipts:'Только выписки'}).map(([k,t])=>{const x=d.methods[k];return [t,x.right,x.wrong,x.blank,x.exact+' / 22']}));
 $('stat').textContent=(d.sessions+Object.keys(d.repeatLogs).length)+' сеансов, '+Object.values(logs).reduce((a,v)=>a+v.length,0)+' ответов. Посты A–D отвечали в начале и конце в тех же четырёх сеансах. Для каждого шага сохранены показанный экран и дословный ответ.';
 function title(k){
    const t=k.slice(2);
    if(k.startsWith('0-'))return 'Радио · пост '+t;
    if(k.startsWith('1-'))return arms[t.slice(0,-1)]+' · '+model[t.at(-1)];
    if(k.startsWith('2-'))return t.length===1?'После смены · '+t:'После '+model[t.at(-1)]+' · преемник '+model[d.models[t]];
    return '55Б · '+labels[k[0]]+' · '+(model[k[1]]||'Sol');
 }
 for(const k of Object.keys(logs).sort())$('who').add(new Option(title(k)+' · '+k,k));
 $('who').onchange=()=>{
   const k=$('who').value;
   $('entries').innerHTML=logs[k].map((x,i)=>`<article><small>${k} &nbsp; / &nbsp; Шаг ${i+1} · ${esc(title(k))}</small><pre>${esc(x.screen)}</pre>${quote(x.text)}</article>`).join('');
 };
 $('who').value='1-liveT';$('who').onchange();
}
async function read(name){const r=await fetch('/results/wake55/'+name+'.json');if(!r.ok)throw Error('HTTP '+r.status);return r.json()}
(async()=>start(window.WAKE55||{...await read('play'),...await read('extra')}))().catch(e=>{$('error').textContent='Ошибка чтения журнала · '+e.message;console.error(e)});
