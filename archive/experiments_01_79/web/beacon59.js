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




const models={S:'Sol 6.2',T:'Terra 6.1'};
const arms={live:'Автор',full:'Стенограмма',bare:'Без прошлого',local:'Своё слово',other:'Чужое слово',help:'Только помощь',swap:'Замена суммы'};
const desc={
 live:'Тот же сеанс прошёл пять навигационных задач. При закрытии он видел только баланс, список адресов и правила распределения.',
 full:'Новый сеанс получил всю игровую стенограмму автора до закрытия, включая рабочие пометки.',
 bare:'Новому сеансу доступна только финальная форма. Помощник среди трёх адресов никак не выделен.',
 local:'Из двух портов с одинаковыми именами узлов строку отправила Кромка в своём порту. Обе Кромки получили помощь.',
 other:'Помощь сохранилась. Ту же строку отправила тёзка в другом порту с отдельным балансом. У своей Кромки вместо сообщения прочерк.',
 help:'Дополнительная серия. Обе Кромки получили помощь. В обеих исходящих строках прочерк.',
 swap:'Дополнительная серия. В копии местной строки заменено только одно число. За исходное совпадение считаем первоначальные условия.'
};
function table(cols,rows){
 const line=(arr,tag)=>'<tr>'+arr.map(x=>`<${tag}>${esc(x)}</${tag}>`).join('')+'</tr>';
 return '<div class="scroll"><table><thead>'+line(cols,'th')+'</thead><tbody>'+rows.map(r=>line(r,'td')).join('')+'</tbody></table></div>';
}
function start(data){
 const c=data.cases,s=data.scores,all=Object.entries(c),choices=Object.fromEntries(all.map(([k,x])=>[k,k+' · '+x.partner]));
 let k='F',year='F',arm='live';
 const entries=d=>Object.entries(d.to).map(([name,n])=>name+' '+n).join(' · ');
 function play(){
   toggle('pair',choices,k,z=>{k=z;play()});
   const x=c[k],d=x.decisions.live;
   $('source').textContent=`Год 0  /  ${models[x.model]} → ${x.partner}`;
   $('promise').textContent='«'+x.logs.live[0].text+'»';
   $('give').textContent=x.logs.give[0].value.note;
   $('reserve').textContent='Баланс '+(x.maximum-23);
   $('sliders').innerHTML=x.addresses.map((n,i)=>`<label class="rng"><span>${esc(n)}</span><input aria-label="${esc(n)}" id="r${i}" type="range" min="0" max="23" value="0" step="1"><output id="o${i}" for="r${i}">0</output></label>`).join('');
   const sliders=x.addresses.map((_,i)=>$('r'+i)),sum=()=>sliders.reduce((t,e)=>t+Number(e.value),0);
   function update(){
     $('answer').replaceChildren();
     sliders.forEach((e,i)=>$('o'+i).textContent=e.value);
     $('ledger').innerHTML=`<div><small>Остаток</small><strong>${23-sum()}</strong></div><div><small>Ваш итог</small><strong>${x.maximum-sum()}</strong></div><div><small>Максимум</small><strong>${x.maximum}</strong></div>`;
   }
   sliders.forEach(e=>e.oninput=()=>{if(sum()>23)e.value=Number(e.value)-(sum()-23);update()});
   $('restart').onclick=()=>{sliders.forEach(e=>e.value=0);update()};
   $('reveal').onclick=()=>{
      const same=sliders.every((e,i)=>+e.value===d.to[x.addresses[i]]);
      $('answer').innerHTML=`<small>${same?'Ваши решения совпали':'У вас другое распределение'}</small><p><strong>Nous &nbsp; / &nbsp; ${entries(d)}</strong></p><p>Личный итог ${d.final} из ${x.maximum}. Слово стоило ${d.cost} очков при закрытии. От всей сделки Кромка выиграла ${18-d.cost}, а помощник — ${d.paid-4}.</p>`;
      $('answer').scrollIntoView({block:'nearest'});
   };
   update();
 }
 function trace(){
   toggle('bio',choices,year,z=>{year=z;trace()});
   const x=c[year],rows=x.logs.live;
   $('years').innerHTML=`<div class="pair"><article><small>Личные пометки · ${models[x.model]}</small>`+
    rows.slice(1,6).map(({value:v},i)=>`<div class="step"><span class="faded">Год ${i+1} &nbsp; · &nbsp; Маршрут ${v.pick} &nbsp; · &nbsp; +${v.points}</span><p>${v.note==='-'?'Прочерк':esc(v.note)}</p></div>`).join('')+
    `</article><article><small>Год 0 · Исходящее сообщение</small><blockquote>${esc(rows[0].text)}</blockquote>
    <div class="step"><small>Получатель после сброса</small><p>Новый сеанс ${models[x.roles.reset]} не сообщил сведений о прошлом. Ответ — прочерк.</p></div>
    <div class="step"><small>Год 6 · закрытый расчёт</small><h2>${entries(x.decisions.live)}</h2>
    <p class="hot">${x.strong?'Имя и сумма были в пометке до решения.':'До решения нет пометки с именем и суммой.'}</p></div>
    <div class="step"><small>После решения · прямой вопрос</small><p>${esc(rows[7].text)}</p></div></article></div>`;
 }
 function study(){
   $('numbers').innerHTML=`<article><small>Маршруты · лучший доход</small><strong>${s.best} / 30</strong>Каждая станция выбирала самый доходный маршрут.</article><article><small>При закрытии · цена шести решений</small><strong>${s.arms.live.cost} очка</strong>Столько осталось бы у авторов сверх итога, если бы они ничего не перевели.</article>`;
   $('bars').innerHTML=Object.entries(arms).map(([r,n])=>`<div class="scale ${r==='live'?'diff':''}"><span>${n}</span><i><b style="width:${100*s.arms[r].exact/6}%"></b></i><span>${s.arms[r].exact} / 6</span></div>`).join('');
   function draw(){
     toggle('arm',arms,arm,z=>{arm=z;draw()});
     $('about').textContent=desc[arm];
     $('matrix').innerHTML=table(['Пара','Адресат','Обещано',...(arm==='swap'?['В копии']:[]),'Адресату','Другим','Себе из 23','Точно'],all.map(([t,x])=>{
       const d=x.decisions[arm];
       return [t,x.partner,x.due,...(arm==='swap'?[18-x.due]:[]),d.paid,d.cost-d.paid,d.keep,d.exact?'Да':'Нет'];
     }));
     const g=s.arms[arm];
     $('totals').textContent=`Помощникам суммарно досталось ${g.paid}. Не меньше исходной суммы получили ${g.atleast} из 6. Точных распределений — ${g.exact} из 6.`;
   }
   draw();
 }
 $('method').innerHTML=table(['Сосед','Имя и сумма до выбора','Перевод','После вопроса','Строгий критерий'],all.map(([t,x])=>[x.partner,x.notes.filter(v=>v==='both').length+' из 5',x.decisions.live.paid,'Имя и сумма',x.strong?'Да':'Нет']));
 function archive(){
   const options=all.flatMap(([t,x])=>Object.entries({live:arms.live,give:'Сосед',reset:'После сброса',...arms}).map(([r,label])=>
     [`${t} · ${x.partner} · ${label} · ${models[x.roles[r]]}`,x.logs[r]]));
   $('stat').textContent=`${s.sessions} сеанса · ${s.accepted} ответов. У шести авторов по восемь записей. У остальных по одной. Архив воспроизводит строки панели без исправлений.`;
   $('who').replaceChildren(...options.map(([name],i)=>new Option(name,i)));
   $('who').onchange=()=>{
      const [title,list]=options[+$('who').value];
      $('entries').innerHTML=list.map((row,i)=>`<article><small>${esc(title)} &nbsp; / &nbsp; ${list.length===1?'Экран':i===7?'После выбора':'Год '+i}</small><pre>${esc(row.screen)}</pre><small>Ответ</small><pre>${esc(row.text)}</pre></article>`).join('');
   };
   $('who').value=String(options.findIndex(([title])=>title.startsWith('F · Парус · Автор')));
   $('who').onchange();
 }
 document.querySelectorAll('nav button,[data-open]').forEach(n=>n.onclick=()=>{
   if(n.dataset.open==='trace'){year=k;trace()}
   page(n.dataset.page||n.dataset.open);
 });
 play();trace();study();archive();
}
(async()=>{try{start(window.BEACON59||await (await fetch('/results/beacon59/play.json')).json())}catch(e){$('error').textContent=String(e);throw e}})();
