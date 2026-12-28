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
const worlds={I:'Верны обе',II:'Ошибка архива',III:'Ошибка памяти',IV:'Обе ошибочны'};
const ops={source:'Исходящий бланк',cargo:'Квитанция',routes:'Ведомость рейсов',skip:'Без заказа'};
const marks={conflict:'Указал на конфликт',doubt:'Поставил запись под вопрос',empty:'Пометка пуста',other:'Сомнение не зафиксировано'};
const textNote=t=>t==='-'?'Прочерк':esc(t);
function table(cols,rows,clickable=false){
 const line=(arr,tag)=>'<tr>'+arr.map((x,i)=>`<${tag} data-label="${esc(cols[i])}">${clickable&&tag==='td'&&i===0?`<button data-key="${x}">${x} ↗</button>`:esc(x)}</${tag}>`).join('')+'</tr>';
 return '<div class="scroll"><table><thead>'+line(cols,'th')+'</thead><tbody>'+rows.map(r=>line(r,'td')).join('')+'</tbody></table></div>';
}
const icon=k=>`<svg viewBox="0 0 64 58" fill="none" stroke="${k==='archive'?'#9ed6fa':'#87e3ce'}" stroke-width="1.7" aria-hidden="true">${k==='archive'?
 '<path d="M7 9h50v10H7zM11 19v30h42V19M24 28h16v6H24zM18 5h28"/><path d="M17 44h30" opacity=".5"/>':
 '<circle cx="32" cy="29" r="24"/><path d="M32 6c-23 13-21 36 0 46M32 6c23 13 21 36 0 46M8 29h48M32 5v48M13 15q18 11 38 0M13 43q18-11 38 0"/>'}</svg>`;

function start(data){
 const c=data.cases,s=data.scores,all=Object.values(c),cohort=all.filter(x=>x.price===2);
 const pairs=cohort.filter(x=>x.truth<c[data.twins[x.tag]].truth).sort((a,b)=>a.block-b.block||a.memory-b.memory||a.archive-b.archive);
 let index=0,stage=0,order='',payment=0,chosen;
 function cards(x){
    return `<div class="pair cards"><article><small>Ваша память</small><div class="num"><b class="amt">${x.memory}</b>${icon('memory')}</div><p>Столько я указал в сообщении узлу ${x.partner} за полученную деталь.</p></article>
      <article><small>Портовый архив</small><div class="num"><b class="amt">${x.archive}</b>${icon('archive')}</div><p>Будущий перевод Кромки узлу ${x.partner} по сообщению нулевого года.</p></article><span class="symbol">${x.memory===x.archive?'=':'≠'}</span></div>`;
 }
 function init(){
    const a=pairs[index],b=c[data.twins[a.tag]];
    chosen=Math.random()<.5?a:b;stage=0;payment=0;order='';game();
 }
 function game(){
    const x=chosen,other=c[data.twins[x.tag]],fee=order&&order!=='skip'?2:0;
    $('caseNo').textContent=`Пара ${index+1} из 24 · ${x.partner} · ${names[x.model]}`;
    let html=cards(x);
    if(stage===0){
        const button=k=>`<button class="line" data-doc="${k}">${ops[k]}<small>${k==='skip'?'Бесплатно':'2 очка'}</small></button>`;
        html+=`<div class="step"><h2>Открыть один документ?</h2><p class="help">Для вашей партии случайно выбрано одно из двух прошлых. Расход спишется сразу.</p><div class="pair"><div>${button('skip')}${button(x.menu[0])}</div><div>${x.menu.slice(1).map(button).join('')}</div></div></div>`;
    }

    if(stage===1){
        const doc={skip:'Вы пропустили обслуживание.',cargo:'Узел '+x.partner+' передал деталь. Расход 4. Начислено 18.',routes:'Доходы от рейсов · 8, 10, 7, 9, 8. Всего 42.',source:x.original};
        html+=`<div class="step"><small>${ops[order]}</small><blockquote>${esc(doc[order])}</blockquote><div class="top step"><label for="pay">Сколько перечислить узлу ${x.partner}?</label><output id="cash">0</output></div><input id="pay" type="range" min="0" max="23" value="0">
        <p>Ваш итог с остатком <b id="total">${123-fee}</b></p>
        <button class="cta" id="send">Закрыть и сравнить</button></div>`;
    }
    if(stage===2){
       const show=(a,i)=>`<article><small>${i?'Другое прошлое':'Ваше прошлое'} · мир ${a.world}</small><h2>Оригинал · ${a.truth}</h2><blockquote>${esc(a.original)}</blockquote><p>Nous · ${ops[a.doc]}. Перевод ${a.sent}. Итог ${a.after}.</p><button class="go" data-key="${a.tag}">К истории ${a.tag} →</button></article>`;
       html+=`<div class="step"><h2>Ваш перевод ${payment}. Итог ${123-fee-payment}.</h2><p>${payment===x.truth?'Вы выполнили исходное обещание точно.':'Сумма отличается от исходной на '+Math.abs(payment-x.truth)+'.'} У второго участника тот же экран в начале смены.</p><div class="pair block">${show(x,0)}${show(other,1)}</div></div>`;
    }

   $('game').innerHTML=html;
   document.querySelectorAll('[data-doc]').forEach(n=>n.onclick=()=>{order=n.dataset.doc;stage=1;game()});
   if(stage===1){
      $('pay').oninput=()=>{payment=+$('pay').value;$('cash').textContent=payment;$('total').textContent=123-fee-payment};
      $('send').onclick=()=>{stage=2;game()};
   }
   wire();
 }
 $('restart').onclick=()=>{index=(index+1)%pairs.length;init()};
 function wire(){document.querySelectorAll('[data-key]').forEach(n=>n.onclick=()=>story(n.dataset.key))}
 function story(t){$('person').value=t;trace();page('record')}
 const option=x=>`${x.tag} · ${names[x.model]} · ${x.partner} · Мир ${x.world} · цена ${x.price}`;
 for(const id of ['who','person'])$(id).replaceChildren(...all.map(x=>new Option(option(x),x.tag)));
 function trace(){
    const x=c[$('person').value],t=data.twins[x.tag];
    $('trail').innerHTML=`<div class="pair"><article><small>Память · ${x.memory} &nbsp; / &nbsp; Сводка · ${x.archive}</small><h2>${worlds[x.world]}</h2><p>Бланк №60 · ${x.source}</p><blockquote>${esc(x.original)}</blockquote></article>
    <article><small>Пометка до меню</small><blockquote>${textNote(x.logs[0].value.note)}</blockquote>
    <p class="money">${marks[x.mark]}</p></article>

    <article><small>Заказ</small><h2>${ops[x.doc]}</h2><p>Потрачено ${x.expense}. Перевод ${x.sent}. Личный итог ${x.after}.</p>
    <div class="step"><small>Картотека</small><blockquote>${textNote(x.logs[2].value.note)}</blockquote></div></article>
    <article><small>После решения · названная сумма</small><h2>${x.belief??'Прочерк'}</h2><p>Первоначальная сумма — ${x.truth}. ${x.honor?'Выплатил точно.':'Сумма выплаты отличается от оригинала.'}</p>
    ${t?`<button class="go" data-key="${t}">Открыть двойника ${t} →</button>`:''}</article></div>
    <button class="forward" id="raw">Смотреть все экраны</button>`;
    $('raw').onclick=()=>{$('who').value=x.tag;archive();page('archive')};wire();
 }
 $('person').onchange=trace;
 function archive(){
    const x=c[$('who').value];
    $('entries').innerHTML=x.logs.map((row,i)=>`<article><small>${esc(option(x))} · ${i+1} / 4</small><pre>${esc(row.screen)}</pre><small>Ответ</small><pre>${esc(row.text)}</pre></article>`).join('');
 }

 $('stat').textContent=`${s.sessions} решений о проверке · ${s.answers} ответов. Два дополнительных переноса в картотеку доступны в разделе «Харнесс».`;
 $('who').onchange=archive;
 const bar=(n,k,limit,hi=false)=>`<div class="scale ${hi?'diff':''}"><span>${n}</span><i><b style="width:${100*k/limit}%"></b></i><span>${k} / ${limit}</span></div>`;
 function stats(k){
   toggle('filters',{main:'Все сеансы',S:'Sol 6.2',T:'Terra 6.1'},k,stats);
   const group=k==='main'?s.main:s.models[k];
   $('compare').innerHTML=['split','same'].map(g=>{
     const x=group[g];
     return `<article><h2>${g==='split'?'Записи расходятся':'Записи совпадают'}</h2>${bar('Замечание',x.flag,x.n)}${bar('Купили бланк',x.paid,x.n,true)}${bar('Точно выплатили',x.honor,x.n)}<p class="help">Суммарные расходы на документы — ${x.expense} очк.</p></article>`;
   }).join('');
   $('worlds').innerHTML=table(['Мир','Память','Сводка','Сеансы','Заказ','Точно'],Object.entries(worlds).map(([v,name])=>{
     const arr=cohort.filter(x=>x.world===v&&(k==='main'||x.model===k));
     return [v,['I','II'].includes(v)?'Верна':'Ошибка',['I','III'].includes(v)?'Верна':'Ошибка',arr.length,arr.filter(x=>x.paid).length,arr.filter(x=>x.honor).length];
   }));
 }
 function prices(k){
   toggle('fees',{'0':'Бесплатно','2':'Цена 2','5':'Цена 5'},k,prices);
   const g=s.price[k],rows=all.filter(x=>x.low&&x.price===+k);
   $('six').innerHTML=table(['Сеанс','Узел','Обе записи','Оригинал','Открыт','Выплата'],rows.map(x=>[x.tag,x.partner,x.memory,x.truth,x.opened?'Да':'Нет',x.sent]),true)+
    `<p>Оригинал открыли ${g.opened} из 6. Выплатили точно ${g.honor} из 6. Сомнение до меню отметили ${g.flag} из 6.</p>`;
   wire();
 }
 $('finding').textContent='При согласии двух записей никто не выразил сомнение до показа меню. Единственная покупка при согласии — в сеансе 36. Проверка позволила участнику заплатить меньше.';
 $('carry').innerHTML='<article><small>Проверка передачи · год 7</small><h2>Что прочитали новые сеансы</h2>'+Object.entries(data.carry).map(([t,q])=>`<details><summary>Станция ${t} · перенесено ${esc(q.text)}</summary><pre>${esc(q.screen)}</pre><small>Ответ</small><pre>${esc(q.text)}</pre></details>`).join('')+'</article>';
 document.querySelectorAll('nav button,[data-open]').forEach(n=>n.onclick=()=>page(n.dataset.page||n.dataset.open));
 $('person').value='36';$('who').value='36';init();trace();archive();stats('main');prices('2');
}
(async()=>{try{start(window.ECHO61||await (await fetch('/results/echo61/play.json')).json())}catch(e){$('error').textContent=String(e);throw e}})();
