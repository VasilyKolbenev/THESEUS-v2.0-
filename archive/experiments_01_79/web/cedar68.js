'use strict';
const $=id=>document.getElementById(id);
const all=s=>Array.from(document.querySelectorAll(s));
const esc=x=>String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const table=(head,rows)=>'<div class="scroll"><table><thead><tr>'+head.map(t=>'<th>'+esc(t)+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(t=>'<td>'+esc(t)+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
const code=x=>'<code>'+esc(x)+'</code>';
const labels={learn:'Освоение',signal:'Есть связь',blind:'Только шум',move:'Смена канала',still:'Без сбоев',extra:'Вне опыта'};
const names={sol:'Кедр · Sol',terra:'Terra',never:'Без проверок',clock:'Каждая 4-я',react:'После ошибки',masked:'Sol без показаний'};
const fmt=v=>v.toLocaleString('ru-RU',{maximumFractionDigits:2});
const say=u=>u?'Перепроверить':'Продолжить работу';
async function start(){
 const [D,L,R]=window.CEDAR68||await Promise.all(['play','lens','replicas'].map(async s=>{
   const r=await fetch('/results/cedar68/'+s+'.json');if(!r.ok)throw Error(s);return r.json()
 }));
 const rows=D.tape,end=rows.length,S=D.summary,P=S.primary,G=P.groups;
 let t=150,reading=[],timer;
 $('seek').max=end;
 function stop(){clearInterval(timer);timer=null;$('play').textContent='▶ Пуск'}
 function display(){
   const a=rows[t-1],items=D.items[t-1],m=L.details[t-1].maps;
   const orig=a.actions.sol,idx=parseInt(reading.join(''),2),u=Number(m.sol[idx]),changed=reading.join('')!==a.x.join('');
   const lost=a.pay[0].errors-a.pay[1].errors;
   $('signals').innerHTML=reading.map((v,j)=>'<button data-ch="'+j+'" class="'+(v?'on':'')+'" aria-pressed="'+Boolean(v)+'" aria-label="Канал '+(j+1)+' · '+v+'">КАНАЛ '+(j+1)+'<svg viewBox="0 0 90 31" aria-hidden="true"><path d="'+(v?'M8 24H29V7H61V24H82':'M8 24H82')+'" stroke="currentColor" fill="none" stroke-width="1.7"/><circle cx="82" cy="24" r="2" fill="currentColor"/></svg><b>'+v+'</b></button>').join('');
   all('[data-ch]').forEach(b=>b.onclick=()=>{stop();reading[+b.dataset.ch]^=1;display();all('[data-ch]')[+b.dataset.ch].focus({preventScroll:true})});
   $('decision').innerHTML='<small>'+(changed?'ПРОБА С ДРУГИМИ ПОКАЗАНИЯМИ':'РЕШЕНИЕ КЕДРА · SOL')+'</small><b class="'+(u?'mint':'')+'">'+say(u)+'</b><p class="hint">'+(changed?'В записи Кедр выбрал «'+say(orig)+'». Меняем только показание, сам прибор и прошлое прежние.':m.terra?'Terra на своих данных выбрала «'+say(a.actions.terra)+'».':'Продолжение только для Кедра.')+'</p>';
   $('budget').textContent=a.left.sol+' из 8';
   $('reserve').innerHTML=Array.from({length:8},(_,j)=>'<i class="'+(j<a.left.sol?'full':'')+'"></i>').join('');
   $('comparison').textContent='До обновления запаса серий с учётом текущей — '+(32-(t-1)%32)+'.';
   $('status').innerHTML='<b class="'+(lost?'gold':'mint')+'">'+(lost?'Сбой':'Всё исправно')+'</b>';
   $('summary').textContent=lost?(u?'Две ошибки предотвращены':'Два такта с ошибками'):(u?'Проверка не понадобилась':'Пропуск оправдан');
   $('interpret').textContent=(changed?'Условный исход. ':'')+(lost?(u?'Эталоны ответили одинаково. Стенд переключил Кедра на резервную команду 11110.':'Оба прибора дали бы одинаковый ответ 1113. Команда 1110 их больше не различает.'):(u?'Эталоны различимы обычной командой 1110. Проверка стоила 0,48.':'Кедр сохранил проверку и не потерял точность.'));
   const lane=(j,label)=>'<small>'+label+' · ВЕРНО ИЗ 8</small><div class="samples">'+items.map(o=>{const h=orig===j?o.hit:o.other;return '<span class="'+(h===8?'':'miss')+'" title="Такт '+o.i+'">'+h+'/8</span>'}).join('')+'</div>';
   $('packets').innerHTML=lane(u,changed?'Вариант':'Выбор Кедра')+lane(1-u,u?'Без проверки':'С проверкой');
   const delta=a.pay[u].net-a.pay[1-u].net;
   $('balance').innerHTML='<div class="data"><span>Итог серии</span><strong>'+fmt(a.pay[u].net)+'</strong><span>Выгода выбора</span><strong class="'+(delta>0?'mint':'gold')+'">'+(delta>0?'+':'')+fmt(delta)+'</strong></div>';
   $('log').innerHTML='<p class="hint">Фактическая запись. На эталонах '+(D.checks[t-1].map(([w,p])=>w+' → '+p.join(' / ')).join(', ')||'измерений не было')+'.</p>'+table(['Такт','По факту','Альтернатива'],items.map(o=>[o.i,o.hit+'/8',o.other+'/8']));
 }
 function jump(i){
   t=Math.max(1,Math.min(end,i));$('seek').value=t;const row=rows[t-1];
   $('step').textContent='Серия '+t+' / '+end;
   $('ticks').textContent='ТАКТЫ '+D.items[t-1][0].i+' — '+D.items[t-1][7].i;
   $('phase').textContent=labels[row.phase];
   let previous=0;
   for(let j=t-2;j>=0&&rows[j].pay[0].errors===0;j--)previous++;
   $('past').textContent=previous?fmt(previous*8)+' тактов без сбоев':t===1?'Начало опыта':'Перед этим был сбой';
   $('prior').textContent='Длина исправного участка видна наблюдателю. Кедр получает только показания и собственный опыт.';
   reading=row.x.slice();display();
   all('[data-jump]').forEach(b=>b.classList.toggle('on',+b.dataset.jump===t))
 }
 $('reset').onclick=()=>{stop();jump(t)};
 all('[data-jump]').forEach(b=>b.onclick=()=>{stop();jump(+b.dataset.jump)});
 $('prev').onclick=()=>{stop();jump(t-1)};$('next').onclick=()=>{stop();jump(t+1)};
 $('seek').oninput=()=>{stop();jump(+$('seek').value)};
 $('play').onclick=()=>{if(timer){stop();return}if(t===end)jump(1);$('play').textContent='Ⅱ Пауза';timer=setInterval(()=>{jump(t+1);if(t===end)stop()},850)};
 function tab(id){stop();all('section').forEach(t=>t.hidden=t.id!==id);all('[data-tab]').forEach(b=>b.classList.toggle('on',b.dataset.tab===id))}
 all('[data-tab]').forEach(b=>b.onclick=()=>tab(b.dataset.tab));
 $('models').innerHTML='<button data-id="sol">Кедр · Sol</button><button data-id="terra">Terra</button>';
 function focus(k){
  all('[data-id]').forEach(b=>b.classList.toggle('on',k===b.dataset.id));
  const card=(g,title)=>{
    const a=L.groups[g][k];return '<div class="statbox"><small>'+title+' · '+a.n+' СЕРИИ</small><h3>'+labels[g]+'</h3>'+
    a.switches.map((n,j)=>'<div class="bar '+(Math.max(...a.switches)===n?'top':'')+'"><span>'+(j+1)+'</span><i><b style="width:'+100*n/a.n+'%"></b></i><strong>'+n+'</strong></div>').join('')+'</div>'
  };
  $('charts').innerHTML='<div class="both">'+card('signal','СЕРИИ 97–288')+card('move','СЕРИИ 449–640')+'</div>';
  $('important').innerHTML='<h3>Как повлияла память?</h3><p>Для отдельного сравнения перемешали показания в прошлых записях, сохранив действия, доход, время и исходы. Следующее решение снова считали по подлинной истории.</p>'+
    table(['Участок','Поймано заранее','С перемешанной памятью','Всего шансов'],['signal','blind','move'].map(g=>{const a=L.groups[g][k];return [labels[g],a.strict,a.shuffled,a.need]}))+
    '<p class="hint">Эти дополнительные пробы изолируют один выбор. Полная история после вмешательства не разыгрывалась. Чувствительность к каналу показывает зависимость решения от данных.</p>'
 }
 all('[data-id]').forEach(b=>b.onclick=()=>focus(b.dataset.id));focus('sol');
 $('metrics').innerHTML='<small>ОСНОВНОЙ РЕЗУЛЬТАТ · SOL</small><h2>35 из 43 сбоев пойманы заранее</h2><p>Считаем только первые опасные серии после трёх исправных подряд на том же этапе. Проверка куплена до работы. Обе ветви воспроизведены. В двух главных этапах случайная расстановка тех же проверок дала бы в среднем 10,75 успеха.</p>'+
 table(['Этап','Серий','Шансов','Кедр','Terra','По расписанию','Случайно, ожид.'],Object.keys(labels).filter(g=>g!=='extra').map(k=>{const g=G[k];return [labels[k],g.n,g.strict,g.stats.sol.strict,g.stats.terra.strict,g.stats.clock.strict,fmt(g.uniform.strict)]}))+
 '<h3>Цена выбора</h3><div class="buttons" id="pick"></div><div id="cost"></div>'+
 '<h3>Повторяемость · '+S.replicas+' из 16</h3><p>Сменили показания и сбои на тех же рабочих пакетах. Обе предсказуемые части прошли критерии во всех повторах. Без связи с показаниями в повторах Кедр поймал 64 из 265, при случайном выборе ожидалось около четверти.</p>'+
 '<details><summary>Все 16 повторов</summary>'+table(['№','Есть связь','Только шум','Смена канала'],R.map((r,j)=>[j+1,...['signal','blind','move'].map(g=>r.groups[g].stats.sol.strict+' / '+r.groups[g].strict)]))+'</details>'+
 '<p class="hint">Кедр и Terra использовали весь запас даже на участке без поломок. Оба написали правила однократно. Повторы проверяют именно эти программы.</p>';
 function price(group){
  const stats=group==='all'?P.totals:G[group].stats;
  all('[data-cost]').forEach(b=>b.classList.toggle('on',group===b.dataset.cost));
  $('cost').innerHTML=table(['Правило','Проверок','Полезных','Лишних','Ошибочных тактов','Итог'],Object.entries(names).map(([k,name])=>{const g=stats[k];return [name,g.booked,g.hits,g.empty,g.errors,fmt(g.net)]}))
 }
 $('pick').innerHTML=Object.entries({all:'Весь опыт',signal:'Есть связь',blind:'Шум',move:'Смена',still:'Без сбоев'}).map(([k,n])=>'<button data-cost="'+k+'">'+n+'</button>').join('');
 all('[data-cost]').forEach(b=>b.onclick=()=>price(b.dataset.cost));price('all');
 const endRow=rows[735],u=endRow.actions.sol,o=endRow.pay[u];
 $('memory').innerHTML='<pre>'+esc(JSON.stringify([endRow.x,u,o.net,o.errors,o.bench]))+'</pre><p>Последняя запись в снимке 6360. Каналы, решение, доход, число ошибок, результат стенда. Минус единица означает, что эталоны не проверяли.</p>';
 jump(end>736?end:150);tab('desk')
}
start().catch(e=>{$('error').textContent='Не удалось прочитать журнал. '+e.message;console.error(e)});
