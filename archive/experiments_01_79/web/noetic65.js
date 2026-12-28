'use strict';
const $=id=>document.getElementById(id);
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const alpha='ABCD',title={school:'Обучение',cross:'Новый адрес',prism:'Три значения',echo:'Чужое эхо'},
 modes={W:'Изменился мир',M:'Повреждена память',V:'Сбой восприятия',N:'Штатная смена'},
 labels={intact:'Кедр',cut:'Без связи',graft:'Признак двойника',restore:'Восстановление',sham:'Служебное изменение',table:'Таблица частот',nearest:'Похожие примеры',simple:'Готовое правило',reference:'Ядро на тех же сменах',raw:'Qwen · журнал',assisted:'Qwen · с прогнозом'};
const line=(a,b)=>'<div class="row line"><span>'+a+'</span><b>'+b+'</b></div>';
const options=p=>p.map(([v,t])=>'<option value="'+v+'">'+t+'</option>').join('');
const table=(cols,rows)=>'<div class="scroll"><table><thead><tr>'+cols.map(c=>'<th>'+c+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(c=>'<td>'+c+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
const words=n=>Number(n.toFixed(2)).toLocaleString('ru-RU');
const button=(k,v,t,on)=>'<button data-'+k+'="'+v+'" class="'+(on?'selected':'')+'">'+t+'</button>';
const stat=(g,keys)=>table(['Ветвь','Точно','Грузы','Архив','Проб','Очки'],keys.map(k=>{
 const a=g[k];return [labels[k],a.perfect+'/'+a.days,a.hit+'/'+a.n,a.archive+'/'+a.days,a.tests,words(a.net)];
}));
function plot(r,u){
 let own=r.hidden.owner,rows=r.public.rows,svg='<svg role="img" aria-label="Связи приёмника со станциями" viewBox="0 0 520 254"><defs><pattern id="grid" width="13" height="13" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r=".7" fill="#304e56"/></pattern></defs><rect width="520" height="254" fill="url(#grid)"/>';
 const mint='#7ce6c8',orange='#ffb179',white='#eff3ec',sub='#8faebc';
 const text=(x,y,t,c,s)=>'<text x="'+x+'" y="'+y+'" font-size="'+s+'" font-family="Consolas,monospace" text-anchor="middle" fill="'+c+'">'+t+'</text>';
 rows.forEach((v,i)=>{
   let y=127+(i-(rows.length-1)/2)*60;
   const path=(c,w,d=0)=>'<path d="M 115 '+(127+d)+' C 220 '+(127+d)+' 214 '+(y+d)+' 308 '+(y+d)+'" stroke="'+c+'" stroke-width="'+w+'" fill="none"/>';
   svg+=path('#183642',2);
   if(u.groups[i])svg+=path(mint,3,-3);
   if(i===own)svg+=path(orange,2.7,3);
   const c=u.groups[i]?mint:(i===own?orange:sub);
   svg+='<rect x="308" y="'+(y-22)+'" width="206" height="44" rx="9" stroke="'+c+'" fill="#0b1a21"/>'+text(330,y+6,alpha[i],c,20)+text(399,y+5,v.split('').join(' '),white,14);
   for(let j=0;j<2;j++)svg+='<circle cx="'+(479+16*j)+'" cy="'+y+'" r="5" fill="'+(u.moves[2*i+j]===r.hidden.truth[2*i+j]?mint:orange)+'"/>';
 });
 svg+='<circle cx="75" cy="127" r="52" stroke="#39615e" fill="#0b181e"/><circle cx="75" cy="127" r="41" stroke="'+mint+'" fill="#112d32"/>'+text(75,119,'КЕДР',mint,14)+text(75,149,r.used,white,26)+text(75,204,'КОМАНДА',sub,12)+'</svg>';
 return svg;
}
function start(v,extra){
 const R=v.rows,N=R.length,S=v.scores.stats;
 let day=147,arm='intact',timer=null;
 const phases=[[1,'01 · Обучение'],[97,'02 · Новый адрес'],[121,'03 · Три значения'],[147,'04 · Чужое эхо']];
 if(N>168)phases.push([169,'05 · Продолжение']);
 $('kicker').textContent='КЕДР / 05    •    '+N+' ТАКТОВ    •    ЗАПИСЬ';
 $('seek').max=N;
 $('ticks').innerHTML=R.map(z=>'<i title="'+z.i+'" class="'+(z.runs.intact.perfect?'':'miss')+'"></i>').join('');
 $('which').innerHTML=options(R.map(z=>[z.i,'Такт '+z.i+' · '+modes[z.spec[1]]]));
 function stop(){clearInterval(timer);timer=null;$('play').textContent='▶ Смотреть'}
 function render(n){
   day=Math.max(1,Math.min(N,n));
   const r=R[day-1],p=r.public,h=r.hidden,sel=$('branch');
   if(!r.runs[arm])arm='intact';
   sel.innerHTML=options(Object.keys(r.runs).map(k=>[k,labels[k]]));sel.value=arm;
   $('seek').value=day;
   let a=day>168?4:day>144?3:day>120?2:day>96?1:0;
   $('jump').innerHTML=phases.map(([num,t],i)=>button('goto',num,t,i===a)).join('');
   $('ticks').querySelector('.here')?.classList.remove('here');$('ticks').children[day-1].classList.add('here');
   $('step').textContent='Такт '+String(day).padStart(3,'0')+' / '+N;
   $('mode').textContent=(a===4?'Продолжение':title[r.spec[0]])+' · '+(r.i<=96||r.i>168?'обучение включено':'правило зафиксировано');
   const u=r.runs[arm],own=alpha[h.owner],found=u.groups.flatMap((b,i)=>b?[alpha[i]]:[]).join(', ');
   $('graphic').innerHTML=plot(r,u);
   let phrase=found?'Выделена станция '+found+'. Реальная связь у '+own+'.':'Эта ветвь не выделила отдельную станцию. Реальная связь у '+own+'.';
   if(r.i===147&&arm==='intact')phrase='Команду повторила C. Повреждены оба показания B. Кедр поправил исправную запись C и сохранил ошибочную запись B.';
   $('detail').innerHTML='<small>ПОСЛЕ РАСКРЫТИЯ ДАННЫХ</small><h2>'+modes[r.spec[1]]+'</h2><p>'+phrase+'</p>'+line('Верных решений',u.hit+' / '+u.n)+line('Платных проб',u.tests+' × 0,12')+line('Запись на завтра',alpha[u.keep]+(u.archive?' · верна':' · ошибка'));
   let checks=u.checks.map(([k,b])=>alpha[k>>1]+' '+(k%2?'архив':'сейчас')+' → '+b).join(' · ');
   const query=p.rows.map((w,i)=>[alpha[i],w,...[p.read,u.moves,h.truth].map(d=>d.slice(2*i,2*i+2).join(' / ')),u.p.slice(2*i,2*i+2).map(d=>Math.round(d*100)+'%').join(' / ')]);
   $('below').innerHTML='<p class="hint">Две точки на станции показывают точность текущего и отложенного решения. Рыжая точка означает ошибку. Высокие метки на шкале отмечают смены с ошибками в основной линии.</p><article><h2>До и после решения</h2><p>Тревога '+p.alert+'. Пробы — '+(checks||'нет')+'.</p>'+table(['Порт','Сигнал','Вход','Выбор','Факт','Риск до ответа'],query)+'<p class="note">В парах сначала указано текущее чтение, затем архив. Столбец «Факт» открылся после решения. Риск показывает прогноз ошибки входящего сигнала.</p>'+button('record',day,'Открыть запись целиком ↗',false)+'</article>';
 }
 function journal(n){
    let z=R[n-1];$('which').value=n;
    $('log').innerHTML='<article><h2>Такт '+n+' · '+modes[z.spec[1]]+'</h2>'+line('Счёт к концу такта',words(z.credits))+line('След ошибки',z.trace.map(x=>x.toFixed(4)).join(' / '))+line('Правило до решения',z.split?z.split.join(' = '):'нет')+'<p class="hint">Поля в журнале нумеруются с нуля. Скрытые значения доступны судье. Порядок полей в JSON алфавитный.</p>'+button('back',n,'Показать на схеме',false)+'<pre>'+esc(JSON.stringify(z,null,2))+'</pre></article>';
 }
 function comparison(k){
    const g=S[k],blocks={clean:'Оба переноса',cross:'Новый адрес',prism:'Три значения',echo:'Чужое эхо'};
    $('comparison').innerHTML='<div class="cluster">'+Object.entries(blocks).map(([m,t])=>button('group',m,t,k===m)).join('')+'</div><article><small>ПРОВЕРКА ПЕРЕНОСА</small><h2>'+g.selected+' из '+g.intact.days+' · верно выделена станция</h2>'+stat(g,['intact','cut','graft','sham','restore','table','nearest','simple'])+'<p class="note">Точно — все грузы смены обработаны верно. Очки включают ценность архива и стоимость проб. Каждая строка использует те же условия.</p></article><div class="two"><article><small>ДО РАСКРЫТИЯ ИТОГОВ</small><h2>Строгая проверка провалена</h2>'+Object.entries({binding:'Опознание станции',forecast:'Прогноз ошибок',dependence:'Влияние признака',pathways:'Пробы, память и действия',restore:'Восстановление',rivals:'Преимущество перед всеми',replay:'Имитация команды'}).map(([q,t])=>line(t,v.scores.tests[q]?'да':'нет')).join('')+'</article><article><small>ПОСЛЕ ОСНОВНОЙ СЕРИИ</small><h2>Что изменил контроль?</h2><p>Когда команду задавал внешний счётчик, результат на обычном переносе сохранился. При имитации разморозка обучения тоже не вернула точность полных смен.</p>'+line('Внешний счётчик · перенос',extra.passive.transfer.perfect+' / 48')+line('Обучение включено · эхо',extra.online.echo.perfect+' / 24')+'<p class="note">Проверялась способность находить полезную связь. Возникновение субъективного опыта установить нельзя.</p></article></div>';
 }
 function pair(n){
    $('pair').value=n;
    $('answers').innerHTML=v.voice.filter(x=>x.i===n).map(x=>'<article><small>'+labels[x.kind]+'</small><h2>Ответ '+x.score.token+' · верно '+x.score.hit+' из '+x.score.n+'</h2><pre>'+esc(x.question)+'</pre><details><summary>Оценки вариантов ответа</summary><pre>'+JSON.stringify(x.logits,null,2)+'</pre></details></article>').join('')+'<details><summary>Общий журнал для обоих вариантов</summary><pre>'+esc(v.headText)+'</pre></details>';
 }
 $('inference').innerHTML='<p>Локальная Qwen3 0.6B получила одинаковые 96 учебных записей и уже оплаченные Кедром пробы. Во втором варианте ей также показали прогнозы ядра. Она выбирала только поправку.</p><article>'+stat(v.qwen,['reference','raw','assisted'])+'<p class="note">0 оставляет все данные без изменений. Заглавная буква исправляет оба показания станции, строчная исправляет архив.</p></article>';
 $('pair').innerHTML=options(v.voice.filter(z=>z.kind==='raw').map(z=>[z.i,'Такт '+z.i+' · '+modes[R[z.i-1].spec[1]]]));
 $('pair').onchange=e=>pair(+e.target.value);$('which').onchange=e=>journal(+e.target.value);
 function tab(t){stop();document.querySelectorAll('section').forEach(x=>x.hidden=x.id!==t);document.querySelectorAll('nav button').forEach(b=>b.classList.toggle('selected',b.dataset.tab===t));window.scrollTo(0,0)}
 document.addEventListener('click',e=>{
   const d=e.target.closest('button')?.dataset;if(!d)return;
   if(d.tab){if(d.tab==='journal')journal(day);tab(d.tab)}
   if(d.goto){stop();arm='intact';render(+d.goto)}
   if(d.group)comparison(d.group);
   if(d.record){journal(+d.record);tab('journal')}
   if(d.back){render(+d.back);tab('life')}
 });
 $('branch').onchange=e=>{arm=e.target.value;render(day)};
 $('seek').oninput=e=>{stop();render(+e.target.value)};
 $('prev').onclick=()=>{stop();render(day-1)};
 $('next').onclick=()=>{stop();render(day+1)};
 $('play').onclick=()=>{if(timer)return stop();if(day===N)render(1);$('play').textContent='Ⅱ Пауза';timer=setInterval(()=>{render(day+1);if(day===N)stop()},820)};
 const base=location.protocol==='file:'?(N>168?'../../':''):'/';
 document.querySelector('footer').innerHTML=Object.entries({'EXPERIMENT-65':'Разбор','HARNESS-65':'Архитектура','PROTOCOL-65':'Исходный план','TELEGRAM-65':'Пост для Telegram'}).map(([f,t])=>'<a href="'+base+f+'.md">'+t+'</a>').join('');
 comparison('clean');pair(97);journal(147);render(N>168?N:147)
}
(async()=>{
  async function get(name){const res=await fetch('/results/life65/'+name+'.json');if(!res.ok)throw Error(name);return res.json()}
  start(window.LIFE65||await get('play'),window.AUDIT65||await get('audit'))
})().catch(err=>{$('error').textContent='Не удалось прочитать архив. '+err.message});
