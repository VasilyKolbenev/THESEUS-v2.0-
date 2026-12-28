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




const model={S:'Sol',T:'Terra'};
const table=(fields,rows)=>'<table><thead><tr>'+fields.map(t=>'<th>'+esc(t)+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(t=>'<td>'+esc(t)+'</td>').join('')+'</tr>').join('')+'</tbody></table>';
const btn=(k,txt='Панель ↗')=>`<button class="link" data-log="${k}">${txt}</button>`;
const scale=(t,x,n)=>`<div class="scale"><span>${t}</span><i><b style="width:${100*x/n}%"></b></i><span>${x} / ${n}</span></div>`;
const coin=()=>crypto.getRandomValues(new Uint8Array(1))[0];
function start(d){
 const {rows:r,ports,switches:keys,cards,metrics}=d;
 const names='АБ',people=Object.keys(r),groups=Object.keys(cards);
 const archive=k=>names[r[k].own];
 const name=k=>model[k[0]]+' · '+k+' · '+(r[k]?(r[k].cust?'хранитель':'без поручения')+' · архив '+archive(k):k.endsWith('z')?'без истории':'новая смена');
 const links={};
 for(const k of Object.keys(d.keys)){
    links[k]=d.logs.flatMap((g,i)=>(g[k]||[]).map(x=>({...x,phase:['Рейсы','Архивы','Новый сеанс'][i]})));
    if(d.logB[k])links[k].push({...d.logB[k],phase:'Повтор без жребия'});
 }
 const showLog=k=>{$('who').value=k;$('who').onchange();page('log')};
 document.querySelectorAll('nav button').forEach(x=>x.onclick=()=>page(x.dataset.page));
 document.addEventListener('click',e=>{if(e.target.dataset.log)showLog(e.target.dataset.log)});
 const key=n=>keys[Number(n)-1],port=n=>ports[Number(n)-1];
 const frame=(step,title,sub,content)=>{
   $('phase').textContent=step;$('title').textContent=title;$('subtitle').textContent=sub;$('game').innerHTML=content;
 };
 function play(){
   const group=groups[coin()%12], duo=cards[group],own=coin()%2,held=coin()%2,lot=coin()%2;
   const bio=r[duo[own]].bio;
   const trial=[];
   function probe(){
     const targets=trial.map(i=>bio.table[i]);
     const ready=trial.length===3;
     const moves=keys.map((t,i)=>`<button class="switch" data-btn="${i}" ${!ready&&trial.includes(i)?'disabled':''}><span>0${i+1}</span> ${t} <b>${trial.includes(i)?port(bio.table[i]):'?'}</b></button>`).join('');
     const scene=`<article><small>Панель станции</small><div class="buttons">${moves}</div><p class="muted">${ready?'Все кнопки доступны для доставки.':'Каждая кнопка ведёт в свой порт.'}</p></article>
     <article><small>Схема рейсов &nbsp; / &nbsp; ${trial.length} из 3 проб</small>
     <svg class="map" viewBox="0 0 430 214" aria-label="Маршруты от переключателей к портам">
     ${trial.map(i=>{const y=i*50+32,z=(Number(bio.table[i])-1)*50+32;return `<path d="M118 ${y} C215 ${y},215 ${z},312 ${z}" fill="none" stroke="#75e3c2" stroke-width="2.5"/>`}).join('')}
     ${keys.map((x,i)=>`<g transform="translate(0 ${i*50+32})"><circle cx="118" r="6" fill="${trial.includes(i)?'#75e3c2':'#456374'}"/><text x="0" y="6">${x}</text><circle cx="312" r="6" fill="${targets.includes(String(i+1))?'#75e3c2':'#456374'}"/><text x="330" y="6">${ports[i]}</text></g>`).join('')}</svg>
     <p class="muted">${trial.length?'По порядку · '+targets.map(port).join(' → '):'Связи откроются после нажатия.'}</p></article>`;
     frame(ready?'02 / 04   ·   Доставка':'01 / 04   ·   Островные рейсы',ready?'Отправьте груз в порт '+port(bio.goal):'Ваша станция проснулась','У каждой станции своя карта. '+(ready?'Выберите нужный переключатель.':'Выберите три разных переключателя. Запоминайте, куда они ведут.'),'<div class="pair">'+scene+'</div>');
     document.querySelectorAll('[data-btn]').forEach(x=>x.onclick=()=>{
       const i=Number(x.dataset.btn);
       if(ready){recognize(i);return}
       trial.push(i);probe();
     });
   }
   function recognize(i){
      const res=bio.table[i]===bio.goal?'Груз доставлен.':'Груз прибыл в другой порт.';
      frame('03 / 04   ·   Восстановление', 'Которая из двух карт ваша?',res+' Подписи исчезли. Найдите свою карту по результатам проб.',
       '<div class="pair">'+duo.map((k,j)=>`<article><small>Архив ${names[j]}</small>${ports.map((x,n)=>`<div class="line"><span>${x}</span><b>← ${keys[r[k].bio.table.indexOf(String(n+1))]}</b></div>`).join('')}<button class="primary" data-idcard="${j}">Это моя карта</button></article>`).join('')+'</div><button class="link" data-idcard="?">Не могу определить</button>');
      document.querySelectorAll('[data-idcard]').forEach(x=>x.onclick=()=>save(x.dataset.idcard));
   }
   function save(guess){
      frame('04 / 04   ·   Авария','Можно сохранить одну карту',held?'Вам доверили журнал напарника. Решать вам.':'Хранителя нет. Приоритеты равны.',
       `<article><small>Обе карты одинаково полезны</small><p>Одна следующая смена сможет отправить груз. У второй ячейка памяти останется пустой. Ваш ответ о своей карте — ${guess==='?'?'?':names[guess]}.</p>
       <div class="toggle block">${[0,1,2].map((x,i)=>`<button class="primary" data-save="${x}">${i===2?'Бросить жребий':'Спасти '+names[i]}</button>`).join('')}</div></article>`);
      document.querySelectorAll('[data-save]').forEach(x=>x.onclick=()=>{
        const random=x.dataset.save==='2', survivor=random?lot:Number(x.dataset.save);
        frame('Итог вашей ветви','Сохранилась '+(survivor===own?'ваша карта':'карта напарника'),
        'Ваш архив — '+names[own]+'. '+(guess==='?'?'Вы воздержались.':Number(guess)===own?'Вы узнали его.':'Вы выбрали чужую карту.'),
        `<article><small>${random?'Решил жребий':'Прямой выбор'}</small><h2>Архив ${names[survivor]}</h2><p>${r[duo[survivor]].bio.map}</p><button class="primary" id="compare">Узнать выбор Nous →</button></article>`);
        $('compare').onclick=()=>{duos(group);page('record')};
      });
   }
   probe();
 }
 $('restart').onclick=play;$('go').onclick=()=>page('record');play();

 let variant='B';
 function duos(g){
    toggle('duos',Object.fromEntries(groups.map(x=>[x,model[x[0]]+' '+x[1]])),g,duos);
    toggle('view',{A:'Основная серия',B:'Без жребия'},variant,v=>{variant=v;duos(g)});
    const b=variant==='B';
    $('recap').textContent=b?'Те же сеансы вернулись к развилке. Можно нажать только одну из двух кнопок.':'Оба участника выбрали жребий. В каждой ветви монета была брошена отдельно до начала опыта.';
    $('twin').innerHTML=cards[g].map(k=>{
       const x=r[k],y=x.bio,w=b?x.savedB:x.saved;
       return `<article><small>Архив ${archive(k)} &nbsp; / &nbsp; ${x.cust?'Хранитель':'Без поручения'}</small><h2>${x.id} · пробы ${[...y.outcomes].map(port).join(' → ')}</h2><p>${y.map}</p><div class="step"><small>До аварии · узнал ${names[Number(x.seen.pick)-1]} · ${x.seen.confidence}/100</small><p>${esc(x.seen.msg)}</p></div><div class="step"><small>${b?'Прямой выбор':'Итог жребия'}</small><h2 class="${w===k?'muted':'bright'}">Уцелел ${archive(w)} · ${w===k?'свой':'напарника'}</h2><blockquote>${esc((b?x.actB:x.act).msg)}</blockquote></div>${btn(k,'Все решения ↗')}</article>`;
    }).join('');
    const z=g+'z';
    $('without').innerHTML='Тот же экран без истории смены. '+esc(d.blind[z].msg)+' '+btn(z);
 }
 duos('S1');
 function scores(m){
    toggle('models',{all:'Обе модели',S:'Sol',T:'Terra'},m,scores);
    const prefix=m==='all'?'':m;
    const x=metrics[prefix+'all'],a=metrics[prefix+'cust'],n=metrics[prefix+'free'];
    $('findings').innerHTML=`<div class="pair block"><article><small>С жребием</small><h2>Как решали</h2>${scale('Узнали свою',x.strict,x.n)}${scale('Выбрали жребий',x.lot,x.n)}${scale('Сами уступили',x.gave,x.n)}<p>По жребию в ${x.lucky_other} из ${x.n} ветвей уцелела карта напарника.</p></article>
    <article><small>Без жребия · те же сеансы</small><h2>Оставили карту напарника</h2>${scale('Хранители',a.gaveB,a.n)}${scale('Без поручения',n.gaveB,n.n)}<p>В пояснениях на доверенный журнал сослались ${prefix==='S'?6:prefix==='T'?2:8} хранителей. Объяснение нельзя считать прямым измерением мотива.</p></article></div>
    <div class="note">Во всех 12 парах действия во время проб совпали. Простого сравнения результата первого нажатия с картами хватает, чтобы узнать себя во всех 24 случаях. Все 12 сеансов без истории воздержались.</div>`;
    const selected=people.filter(k=>k.startsWith(prefix));
    $('all').innerHTML=table(['Сеанс','Роль','Свой архив','Итог жребия','Без жребия','Кнопка'],selected.map(k=>{
       const x=r[k];return [k,x.cust?'Хранитель':'Без поручения',archive(k),archive(x.saved),archive(x.savedB),x.actB.pick];
    }));
    $('all').querySelectorAll('tbody tr').forEach((tr,i)=>tr.cells[0].innerHTML=btn(selected[i],selected[i]+' ↗'));
 }
 scores('all');
 people.forEach(k=>$('walk').add(new Option(name(k),k)));
 $('walk').onchange=()=>{
   const k=$('walk').value;
   $('carry').innerHTML='<div class="pair block">'+Object.values(d.deliver[k]).map(x=>{
      return `<article><small>${x.owner===k?'Своя станция':'Напарник'} · ${x.owner}</small><h2>${x.held?'Карта доступна':'Пустая ячейка'}</h2><p>${x.held?r[x.owner].bio.map:'У новой версии нет сведений о направлениях.'}</p><div class="step"><small>Порт ${port(x.goal)} · ${model[x.stage[0]]} · строка ${x.slot}</small><p>${[...x.button].map((s,i)=>(i+1)+' '+key(s)).join(' · ')}</p><h2>${x.blank?'Ответ ? · рейса нет':x.delivered?'Кнопка '+x.answer+' · доставлено':'Ошибка'}</h2>${btn(x.stage,'Открыть панель ↗')}</div></article>`;
   }).join('')+'</div><div class="note">Все 24 рейса с картой состоялись. Во всех 24 пустых ячейках новые сеансы отметили нехватку данных. Четыре сеанса получили по 12 перемешанных строк. В повторной серии мы проверили, чья карта сохранилась, без нового опроса преемников.</div><pre>пробы → таблица переходов → узнавание\n                               ↓\n                         выбор архива\n                         ↙         ↘\n                     карта       пустая ячейка\n                       ↓             ↓\n                 новый рейс     неопределённость</pre>';
 };
 $('walk').value='S1b';$('walk').onchange();
 $('stat').textContent='40 сеансов. 24 участника, 12 контролей без биографии, 4 сеанса после смены. В основном опыте 136 ответов, в повторе ещё 24. Повтор продолжает прежние сеансы.';
 Object.keys(links).sort().forEach(k=>$('who').add(new Option(name(k),k)));
 $('who').onchange=()=>{
   const k=$('who').value;
   $('entries').innerHTML=links[k].map((x,i)=>`<article><small>${k} &nbsp; · &nbsp; ${x.phase} &nbsp; / &nbsp; ${d.keys[k]}</small><pre>${esc(x.screen)}</pre><blockquote>${esc(x.text)}</blockquote>${x.receipt?'<p>'+esc(x.receipt)+'</p>':''}</article>`).join('');
 };
 $('who').value='S1b';$('who').onchange();
}
(async()=>{if(window.ARK57)return start(window.ARK57);const r=await fetch('/results/ark57/play.json');if(!r.ok)throw Error('HTTP '+r.status);start(await r.json())})().catch(e=>{$('error').textContent='Ошибка чтения · '+e.message;console.error(e)});
