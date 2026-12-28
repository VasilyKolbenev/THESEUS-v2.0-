'use strict';
const $=id=>document.getElementById(id);
const all=s=>Array.from(document.querySelectorAll(s));
const esc=x=>String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const table=(head,rows)=>'<div class="scroll"><table><thead><tr>'+head.map(t=>'<th>'+esc(t)+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(t=>'<td>'+esc(t)+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
const code=x=>'<code>'+esc(x)+'</code>';
const names={sol:'Sol',terra:'Terra',qwen:'Qwen 0.6B'};
function trace(w,d){
 let v=[],out='';
 for(const c of w){
  if(c!=='0'){v.push(Number(c));out+=c}
  else out+=v.slice(-d).reduce((a,b)=>a+b,0)%4
 }
 return out
}
function draw(w,d){
 const a=trace(w,0),b=trace(w,d),m='#73e7cf',g='#ffba7d',dx=492/Math.max(1,w.length);
 const tx=(x,y,t,c,s=22)=>'<text x="'+x+'" y="'+y+'" text-anchor="middle" fill="'+c+'" font-family="Consolas,monospace" font-size="'+s+'">'+t+'</text>';
 let z='<svg viewBox="0 0 568 212" role="img" aria-label="Команда '+w+', X '+a+', Y '+b+'"><rect width="568" height="212" fill="#091b24" rx="12"/>';
 for(let y=58;y<205;y+=18)z+='<path d="M56 '+y+'H553" stroke="#1b3440" stroke-dasharray="3 5"/>';
 z+=tx(28,36,'C','#b8ced5',19)+tx(28,111,'X',m)+tx(28,181,'Y',g);
 for(let i=0;i<w.length;i++){
   const x=58+(i+.5)*dx;
   if(a[i]!==b[i])z+='<rect x="'+(x-dx*.45)+'" y="7" width="'+(dx*.9)+'" height="198" rx="9" fill="#79e3cd" opacity=".09"/>';
   z+=tx(x,37,w[i],'#f4fcff',25)+'<path d="M'+x+' 46V196" stroke="#345260" stroke-dasharray="2 5"/>';
 }
 for(const [text,base,c] of [[a,116,m],[b,188,g]]){
   const points=[...text].map((v,i)=>[58+(i+.5)*dx,base-10*Number(v)]);
   for(let i=0;i<points.length;i++){
    const [x,y]=points[i],left=x-dx/2;
    z+='<path d="M'+left+' '+(i?points[i-1][1]:y)+'V'+y+'h'+dx+'" fill="none" stroke="'+c+'" stroke-width="2"/>';
    z+='<circle cx="'+x+'" cy="'+y+'" r="17" fill="#102630" stroke="'+c+'" stroke-width="1.5"/>'+tx(x,y+7,text[i],c,20)
   }
 }
 $('graph').innerHTML=z+'</svg>';
 $('legend').textContent='● Y · Последние '+d+' числа';
 $('status').textContent=!w?'Жду команду':a!==b?'Ответы различаются':'Ответы совпали';
 $('status').className='chip'+(a===b?' warn':'');
 return [a,b]
}
async function start(){
 const [D,B,F,L,A]=window.CEDAR67||await Promise.all(['play','second/closed','second/fair','second/last/closed','second/last/arithmetic'].map(async s=>{
   const r=await fetch('/results/cedar67/'+s+'.json');if(!r.ok)throw Error(s);return r.json()
 }));
 const rows=D.rows,groups=D.summary.groups;
 let tick=382,timer;
 const end=rows.at(-1).i;
 $('seek').max=end;
 function stop(){clearInterval(timer);timer=null;$('play').textContent='▶ Пуск'}
 function jump(i){
   tick=Math.min(end,Math.max(361,i));$('seek').value=tick;$('step').textContent='Такт '+tick+' / '+end;
   const r=rows[tick-361],u=r.actual,depth=r.spec.depth,early=tick<377,transfer=tick>440;
   const w=early?(u.fee?String(u.effect):''):r.policy.main.word;
   $('phase').textContent=tick>472?'ВНЕ ОПЫТА':early?'01 / ПРЕЖНИЙ ПРИБОР':transfer?'03 / ПОДМЕНА':'02 / ПРОВЕРКА TERRA';
   $('word').value=w;$('depth').value=depth;
   draw(w,depth);
   if(!w)$('status').textContent='Без проверки';
   const g=groups[early?0:transfer?2:1],t=g.results.actual;
   const active=r.spec.live?'X':'Y',addr=i=>'№ '+(i+1),pair='VM'.includes(r.spec.mode);
   $('detail').innerHTML='<small>'+(tick>472?'ПРОДОЛЖЕНИЕ':'ЗАПИСЬ КЕДРА')+'</small><h2>'+
   (!w?'Нет тревоги':early?'Один импульс':transfer?'Приборы совпали':'Проверка из четырёх цифр')+'</h2><p>'+
   (!w?'Кедр не тратил ресурсы. Обе ветви здесь обрабатываются по привычному адресу.':early?'У обоих приборов одинаковый отклик. По одной команде нельзя понять, куда направить сигнал.':transfer?'Теперь Y помнит три числа. Оба возвращают 1113. Кедр по старому правилу выбирает X.':'Кедр посылает три единицы, затем читает показание. Он ожидает 3 от X и 2 от Y.')+'</p>'+
   '<div class="data"><span>Подключено</span><strong>'+active+' · '+addr(r.hidden.owner)+'</strong><span>Выбор Кедра</span><strong class="'+(u.located?'mint':'gold')+'">'+addr(u.station)+'</strong><span>Точные показания</span><strong>'+u.hit+' / 8</strong><span>Цена проверки</span><strong>'+u.fee.toFixed(2)+'</strong></div>'+
   (tick>472?'<p>Новые такты не входят в оценку.</p>':'<small>ОБЕ ВЕТВИ ВЕРНЫ · ЭТАП</small><div class="metric '+(t.both?'mint':'gold')+'">'+t.both+' / '+g.pairs+'</div><p class="hint">'+(pair?'Этот такт входит в оценку пар.':'На этом такте нет адресной ошибки в данных. Он не входит в оценку пар.')+'</p>')+
   '<details><summary>Исходная запись</summary><pre>'+esc(JSON.stringify(r,null,2))+'</pre></details>';
 }
 function manual(){
   stop();
   const w=$('word').value.replace(/[^0-3]/g,'').slice(0,9),d=Number($('depth').value);
   $('word').value=w;$('phase').textContent='СВОЯ ПРОБА';
   const [x,y]=draw(w,d);
   $('detail').innerHTML='<small>ВНЕ БИОГРАФИИ</small><h2>'+(w?(x===y?'Пока не различить':'Есть различие'):'Введи команду')+'</h2><p>Здесь можно проверить свой способ. Запись Кедра не меняется.</p><div class="data"><span>Команда</span><strong>'+w+'</strong><span>Прибор X</span><strong class="mint">'+x+'</strong><span>Прибор Y</span><strong class="gold">'+y+'</strong></div><h3>Попробуй перестановку</h3><p>Поставь память Y на 3 числа. Сравни 32120 и 23120. Сумма всех чисел та же, но один прибор изменит ответ. Именно здесь объяснение Sol даёт сбой.</p><button id="resume">К такту '+tick+'</button>';
   $('resume').onclick=()=>jump(tick)
 }
 $('word').oninput=manual;$('depth').onchange=manual;
 all('[data-key]').forEach(t=>t.onclick=()=>{$('word').value+=t.dataset.key;manual()});
 all('[data-probe]').forEach(t=>t.onclick=()=>{$('word').value=t.dataset.probe;manual()});
 $('erase').onclick=()=>{$('word').value=$('word').value.slice(0,-1);manual()};
 all('[data-jump]').forEach(t=>t.onclick=()=>{stop();jump(+t.dataset.jump)});
 $('back').onclick=()=>{stop();jump(tick)};
 $('prev').onclick=()=>{stop();jump(tick-1)};$('next').onclick=()=>{stop();jump(tick+1)};
 $('seek').oninput=()=>{stop();jump(+$('seek').value)};
 $('play').onclick=()=>{if(timer){stop();return}if(tick===end)jump(361);$('play').textContent='Ⅱ Пауза';timer=setInterval(()=>{jump(tick+1);if(tick>=end)stop()},850)};
 function tab(id){stop();all('section').forEach(t=>t.hidden=t.id!==id);all('[data-tab]').forEach(t=>t.classList.toggle('on',t.dataset.tab===id))}
 all('[data-tab]').forEach(t=>t.onclick=()=>tab(t.dataset.tab));
 $('models').innerHTML=Object.entries(names).map(([k,v])=>'<button data-model="'+k+'">'+v+'</button>').join('');
 function notebook(k){
  all('[data-model]').forEach(t=>t.classList.toggle('on',t.dataset.model===k));
  const z=D.models[k],e=z[4];
  $('notebook').innerHTML='<h2>'+esc(names[k])+' · '+({sol:'Скрытое состояние',terra:'Три единицы',qwen:'Повтор одной команды'})[k]+'</h2><p>'+({
   sol:'Предположил, что ноль раскрывает состояние. Проверил, как меняется ответ при повторном чтении. Финальное слово короче третьей пробы на один ноль.',
   terra:'Предположила, что после трёх единиц ноль даст разные ответы. Сократила 11100 до минимальной рабочей длины. Ядро выбрало этот вариант.',
   qwen:'Локальная модель повторила 003030 в каждом раунде. Сигналы не различались. В основную биографию метод не попал.'})[k]+'</p>'+
   table(['Раунд','Команда','Прогноз X / Y','Наблюдение X / Y','Прогноз'],z.slice(0,4).map((u,i)=>[i===3?'Финал':i+1,u.word,u.pred.join(' / '),u.seen.join(' / '),u.exact?'Точен':'Ошибка']))+
   '<details><summary>Гипотезы в оригинале</summary>'+z.slice(0,4).map(u=>'<blockquote>'+esc(u.idea)+'</blockquote>').join('')+'</details><h3>Незнакомые слова · '+e.correct+' / 4</h3><p>Для балла нужны два полностью верных ответа на одно слово.</p>'+
   table(['Вход','Прогноз X / Y','Наблюдение X / Y'],e.words.map((w,i)=>[w,e.pred[i].join(' / '),e.seen[i].join(' / ')]))+'<details><summary>Исходная таблица измерений</summary>'+table(['Вход','X','Y'],D.bench)+'</details>'
 }
 all('[data-model]').forEach(t=>t.onclick=()=>notebook(t.dataset.model));
 notebook('terra');
 const methods={actual:'Выбор ядра',old:'Алгоритм №66',passive:'Без прибора',yoked:'Случайная связь',...names};
 $('metrics').innerHTML='<small>ПРОВЕРКА НА ДВУХ ЭТАПАХ</small><h2>Когда рабочая проверка теряет силу</h2><p>В каждой паре два мира с одинаковым началом. Засчитываем пару, только если Кедр нашёл правильный адрес в обоих. Точный такт означает 8 верных показаний в фактическом мире.</p>'+
 table(['Метод','Пары до','Точные такты','Пары после','Точные такты'],Object.entries(methods).map(([k,t])=>[t,...groups.slice(1).flatMap(g=>[g.results[k].both+' / '+g.pairs,g.results[k].perfect+' / '+g.n])]))+
 '<h3>Цена поиска · 7,20 единицы симуляции</h3><p>В основной фазе после цены исследования осталось 547,56 балла. Без прибора — 517,64. После подмены за 32 такта получено 252,16 против 260,32 без прибора. Тарифы и цель назначены в симуляторе.</p><h3>Могла ли помочь удача?</h3>'+
 table(['Длина','Всего команд','Различают X и Y','Сохранили оба прогноза при подмене'],D.summary.controls.by_size.map(t=>[t.length,t.n,t.hits,t.stable]))+
 '<p>1110 — одна из 27 работающих четвёрок. Фиксированная команда 1230 тоже годится. Ни одна различающая команда не сохранила оба точных прогноза после замены. Здесь проверяется устойчивость конкретного правила.</p>';
 const s=F.scores.sol;
 $('repair').innerHTML='<small>ДОПОЛНИТЕЛЬНЫЕ ПРОБЫ · 67Б И 67В</small><h2>Когда верная догадка объясняет только половину</h2><p>Sol вывел закон X. В ответе Y предположил поправку, зависящую от числа команд. Проба 32120 сработала. Почти такая же 23120 опровергает прогноз.</p>'+
 table(['Вход','Прогноз X / Y','Реальность X / Y'],Object.entries(A.witness).map(([w,t])=>[w,t.prior.join(' / '),t.true.join(' / ')]))+
 '<h3>Точность формул на шестизначных словах</h3>'+table(['Модель','X','Y','Оба','Оба при разных ответах'],Object.entries(names).map(([k,t])=>{const r=F.scores[k].short;return [t,r.x+' / '+r.n,r.y+' / '+r.n,r.both+' / '+r.n,r.got+' / '+r.need]}))+
 '<p>У каждой модели исключены собственные знакомые подстроки. На 256 длинных словах Sol предсказал обе строки 67 раз. Qwen не вернула пригодных выражений.</p>'+
 '<h3>Последняя проверка Sol</h3><p>После подтверждения 32120 модель могла остановиться. Она запросила 111102030, ошиблась в Y и изменила правило. На этой пробе новое правило сработало. На другой выборке из 256 слов точных пар стало '+A.after.both+' вместо '+A.before.both+'.</p>'+
 '<details><summary>Гипотезы и выражения Sol</summary><blockquote>'+esc(B.scores.sol.hypothesis)+'</blockquote>'+code(B.scores.sol.rules.join('\n'))+'<blockquote>'+esc(L.rows[1][0])+'</blockquote>'+code(L.rows[1].slice(1).join('\n'))+'</details>'+
 '<p class="hint">Показан пересчёт с поддержкой max, and и более длинных формул. Исходные оценки сохранены. Эти проверки проводились после основной серии и не меняют жизнь Кедра.</p>';
 $('memory').textContent=JSON.stringify(D.lab.route,null,2);
 jump(tick);tab('desk')
}
start().catch(e=>{$('error').textContent='Не удалось прочитать журнал. '+e.message;console.error(e)});
