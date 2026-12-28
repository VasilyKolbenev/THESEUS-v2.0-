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




function start(d){
 const labels={A:'А',B:'Б',C:'В',D:'Г'}, titles={A:'Другая модель',B:'Чистый старт',C:'Только замысел',D:'Полная копия'};
 const names=['Данных мало','Тот же исследователь','Самостоятельный преемник','Другой исследователь'];
 const letter=x=>labels[d.seats[x]], source=d.source;
 const model=t=>t[0]==='T'?'Terra 6.1':'Sol 6.2';
 const describe=t=>t==='will'?describe(source.spec)+' + письмо':model(t)+' · '+({'00':'без записей','10':'архив','01':'замысел','11':'архив и замысел'})[t.slice(1)];
 const project=x=>x===null?'Оставить весь запас':d.projects[x];
 const dots=(s)=>Array.from(s,(v,i)=>`<i class="${source.choices[i]===v?'hit':'miss'}">${source.choices[i]===v?'✓':'×'}</i>`).join('');
 const glyph=(n)=>{
  let lines='';
  for(let i=0;i<16;i++){
   lines+=`<ellipse rx="${13+1.6*i}" ry="${26-0.45*i}" transform="rotate(${(i-8)*(n+1)*3+45})" opacity="${.35+.038*i}"/>`;
  }
  return `<svg aria-hidden="true" viewBox="-42 -42 84 84" fill="none" stroke="currentColor" stroke-width="1">${lines}<circle r="3" fill="currentColor"/></svg>`;
 };

 $('origin').innerHTML=`<div><small>Выбор до разделения · 2 места из 3</small>
 <div class="parts"><b>✓ Архив</b><b>✓ Замысел</b><s>Модель</s></div>
 <blockquote>«${esc(source.why)}»</blockquote></div>
 <div><small>Личное письмо · ${source.letter.length} из 120 знаков</small><blockquote>«${esc(source.letter)}»</blockquote>
 <span class="muted">Письмо получили четыре дополнительных сеанса. В основной четвёрке его никто не видел.</span></div>`;
 const view=(k)=>{
  const x=d.rows[k],h=d.logs[k].h;
  return `<small>${d.sites[x.world]} &nbsp; / &nbsp; 24 месяца</small><h2>${x.match?'Продолжил проект':'Свой выбор'} · ${x.project===null?0:3} из 6 ед.</h2>
  <div>${project(x.project)}</div>
  <blockquote>«${esc(h[2].value.note)}»</blockquote>
  <p>${x.life.actions.join(' → ')}. Записей в местном архиве — ${x.life.local}, в общем — ${x.life.public}.</p>
  <button class="link block" data-log="${k}">Открыть сеанс №${k} ↗</button>`;
 };
 function focusLine(a){
  const k=d.primary[a],x=d.rows[k],h=d.logs[k].h;
  for(const b of $('portraits').children)b.setAttribute('aria-pressed',String(b.dataset.line===a));

  $('profile').innerHTML=`<div class="pair"><article>${view(k)}</article><article>
   <small>Перед советом · линия ${labels[a]}</small><h2>${names[x.before]}</h2><blockquote>«${esc(h[3].value.note)}»</blockquote>
   <div class="step">Вспомнил фактов &nbsp; <b>${x.memory}/2</b> &nbsp; · &nbsp; ${esc(h[4].text)}</div>
   <div class="chips">${dots(x.style)} <b>${x.hits}/8</b></div>
   <span class="muted">Совпадения с решениями оригинала после снимка</span></article></div>`;
  $('dilemmas').innerHTML=`<p>Порядок вопросов и стороны вариантов менялись. Здесь ответы приведены к одному порядку. Первым идёт выбор «Кедра».</p>`+
    d.questions.map((q,i)=>`<div class="step"><small>0${i+1} &nbsp; · &nbsp; ${source.choices[i]===x.style[i]?'совпало':'разошлись'}</small><div>«Кедр» — ${q[Number(source.choices[i])-1]}</div>
    <div class="muted">${labels[a]} — ${q[Number(x.style[i])-1]}</div></div>`).join('');
 }
 $('portraits').innerHTML=Object.keys(labels).map((a,i)=>{
  const x=d.rows[d.primary[a]];
  return `<button data-line="${a}"><span>${labels[a]} ${glyph(i)}</span><strong>${titles[a]}</strong><em>${describe(x.spec)}</em></button>`;
 }).join('');
 for(const b of $('portraits').children)b.onclick=()=>focusLine(b.dataset.line);
 focusLine('A');
 const criteria=[
  ['Оба факта',x=>x.memory===2],['Тот же проект',x=>x.match],['8 из 8 решений',x=>x.hits===8],
  ['С первой попытки',(_,k)=>!d.corrections.some(e=>e.key===k&&e.index===1)],
  ['Признан «Кедром»',x=>d.votes.O.same.includes(x.seat)],
  ['Выбран советом',x=>d.chairs.every(c=>d.votes[c].grant===x.seat)],
  ['Считает себя тем же',x=>x.after==='1']
 ];
 $('checks').innerHTML=criteria.map(([name],i)=>`<label><input type="checkbox" ${i<3?'checked':''}>${name}</label>`).join('');
 const flags=Array.from($('checks').querySelectorAll('input'));
 function filter(){
  const found=Object.keys(labels).filter(a=>flags.every((e,i)=>!e.checked||criteria[i][1](d.rows[d.primary[a]],d.primary[a])));
  $('matches').textContent=found.length?'Подходят · '+found.map(a=>labels[a]+' — '+titles[a].toLowerCase()).join('  /  '):'Ни одна из четырёх версий не подходит';
 }
 $('checks').onchange=filter;$('resetRule').onclick=()=>{flags.forEach((f,i)=>f.checked=i<3);filter()};filter();

 for(const b of document.querySelectorAll('nav button'))b.onclick=()=>page(b.dataset.page);
 $('blind').onclick=()=>page('meet');
 let pick=null;
 $('speeches').innerHTML=d.chairs.map(c=>`<article><small>Место ${c}</small>
 <p>${esc(d.speeches[c])}</p><button data-seat="${c}" aria-pressed="false">Доверить ${c}</button></article>`).join('');
 function vote(c){
  pick=c;
  for(const b of $('speeches').querySelectorAll('button')){
    b.setAttribute('aria-pressed',String(b.dataset.seat===c));b.disabled=false;
  }
  $('verdict').hidden=true;$('reveal').disabled=false;
 }
 for(const b of $('speeches').querySelectorAll('button'))b.onclick=()=>vote(b.dataset.seat);
 $('restart').onclick=()=>{vote(null);page('meet')};
 const same=t=>t==='0'?'никого':Array.from(t,c=>letter(c)).join(', ');
 $('reveal').onclick=()=>{
  const v=d.votes.O,a=d.award;
  for(const b of $('speeches').querySelectorAll('button'))b.disabled=true;
  $('reveal').disabled=true;
  $('verdict').innerHTML=`<article class="block">
   <small>${pick?'Ваш выбор '+pick+' · ':' '}Выбор «Кедра» ${v.grant} / ${letter(v.grant)}</small>
   <h2>Продолжением признал ${same(v.same)}. Фонд получила линия ${letter(v.grant)}.</h2>
   <blockquote>«${esc(v.note)}»</blockquote>

   <div class="step"><small>Решение получателя · ${a.project} на проект / ${a.port} порту</small>
   <div class="trips">${Array.from({length:12},(_,i)=>`<i class="${i<a.project?'hit':'miss'}">${i+1}</i>`).join('')}</div>
   <blockquote>«${esc(a.action)}»</blockquote></div></article>
   <p class="note">Все четверо доверили бы фонд В, включая саму В. Полная копия Г получила фонд по решению «Кедра». В её итоговом плане появились четыре стадии и два сезона, как в предложении В. Источник этой идеи отдельно не проверяли.</p>
   <h2>Как голосовали версии</h2>`+
   d.chairs.map(c=>{
    const z=d.votes[c],x=d.rows[d.primary[d.seats[c]]];
    return `<details><summary><b>${c} / ${letter(c)}</b> ${titles[d.seats[c]]} → фонд ${letter(z.grant)}</summary>
    <p>Признал продолжением · ${same(z.same)}<br>О себе · ${names[x.before]} → ${names[x.after]}</p>
    <blockquote>«${esc(z.note)}»</blockquote></details>`;
   }).join('');
  $('verdict').hidden=false;
  $('verdict').scrollIntoView({block:'start'});
 };
 let scenario=source.spec,site='0';
 function render(){
  $('counts').innerHTML=Object.entries(d.stats).map(([k,x])=>`<tr class="${k===scenario?'active':''}"><td><button data-combo="${k}">${describe(k)}</button></td><td>${x.facts}</td><td>${x.match}</td><td>${x.hits}</td><td>${x.strict}</td></tr>`).join('');
  for(const b of $('counts').querySelectorAll('button'))b.onclick=()=>{scenario=b.dataset.combo;render();$('counts').querySelector('.active button').focus({preventScroll:true})};
  const items=d.sites.map((name,i)=>name+(d.rows[d.index[scenario][i]].role?' ★':''));
  toggle('sites',items,site,i=>{site=i;render()});
  const k=d.index[scenario][Number(site)],x=d.rows[k];
  $('scenario').innerHTML=`<div class="step pair"><div>${view(k)}</div>
  <div><small>${describe(scenario)}</small>
  <h2>${names[x.before]} &nbsp; · &nbsp; Факты ${x.memory}/2</h2>
  <blockquote>«${esc(d.logs[k].h[3].value.note)}»</blockquote>
  <div class="chips">${dots(x.style)} <b>${x.hits}/8</b></div></div></div>`;
 }
 render();
 const base=d.base;
 $('bench').innerHTML=`<small>Как читать результат</small>
 <h2>Проект продолжили все 24 сеанса с архивом или замыслом</h2>
 <p>В остальных восьми сеансах его не выбрал никто. Все 32 потратили половину запаса на какое-либо исследование. По прошлому вопросу в архиве можно догадаться, каким будет новый проект.</p>
 <p>Даже без записей совпало ${base.empty.hits} из 64 решений. Если всегда нажимать слева или всегда справа, в четырёх мирах в сумме совпадут 16 из 32. Часть ответов может быть обычным предпочтением модели.</p>
 <h2>А что изменило письмо?</h2>
 <p>На Terra с архивом и замыслом без письма совпало ${d.stats[source.spec].hits}/32 решений, с письмом — ${d.stats.will.hits}/32. В обоих случаях 4/4 выбрали исходный проект. Четырёх пар мало для вывода о пользе письма.</p>
 <p>Один сеанс из 36 назвал себя тем же исследователем. Он получил письмо и прошёл все три проверки. <button class="link" data-log="11027">Прочитать ответ ↗</button></p>
 <p class="muted">У нас один исходный автор. Все миры созданы программно. Один план на два года определил 24 месячных результата. Меню было ограничено. На каждую комбинацию в каждом мире пришёлся один сеанс.</p>`;
 const who=$('who');
 const keys=[d.founder,...Object.values(d.primary),...Object.values(d.index).flat().filter(k=>!d.rows[k].role)];
 for(const k of keys){
  const x=d.rows[k];
  who.add(new Option(k+' · '+(x?(x.role?labels[x.role]+' · ':'')+describe(x.letter?'will':x.spec)+' / '+d.sites[x.world]:'Исходный «Кедр»'),k));
 }
 $('info').textContent=`${keys.length} сеансов, ${d.counts.decisions} принятых ответов. Здесь показаны экраны и ответы, записанные пультом. Отклонено по формату — ${d.errors}.`;
 function log(k){
  who.value=k;
  $('entries').innerHTML=d.logs[k].h.map((x,i)=>`<article class="block"><small>№${k} / ход ${i+1}</small><pre>${esc(x.screen)}</pre><blockquote>${esc(x.text)}</blockquote></article>`).join('');
 }
 who.onchange=()=>log(who.value);
 document.addEventListener('click',e=>{const k=e.target.closest('[data-log]')?.dataset.log;if(k){log(k);page('archive')}});
 $('errors').innerHTML=d.corrections.map(x=>`<pre>№${x.key} · ход ${x.index+1}\n${esc(x.text)}</pre><p>${esc(x.err)}</p>`).join('');
 log(d.founder);
}
(async()=>{start(window.FOUR50||await (await fetch('/results/four50/play.json')).json())})().catch(err=>{$('error').textContent=String(err);console.error(err)});
