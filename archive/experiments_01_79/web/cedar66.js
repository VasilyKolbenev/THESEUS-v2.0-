'use strict';
const $=id=>document.getElementById(id);
const abc='ABCD',kinds={W:'Изменение мира',M:'Сбой памяти',V:'Сбой восприятия',N:'Штатная смена'};
const line=(a,b)=>'<div class="row line"><span>'+a+'</span><b>'+b+'</b></div>';
const table=(cols,rows)=>'<div class="scroll"><table><thead><tr>'+cols.map(c=>'<th>'+c+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(c=>'<td>'+c+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
const num=n=>Number(n.toFixed(2)).toLocaleString('ru-RU');
const button=(k,v,t,on)=>'<button data-'+k+'="'+v+'" class="'+(on?'selected':'')+'">'+t+'</button>';
const arm={actual:'Кедр',old:'Прежнее правило',muted:'Сдвиг заблокирован',yoke:'Независимая запись',oracle:'Готовое правило'};
const phases=['Обучение','Перенос I','Перестановка','Перенос II','Продолжение'];
const act=s=>s==='skip'?'Пропуск':(s[0]+' · '+(s[1]==='0'?'повтор':'сдвиг'));
const planName=a=>a?'Фаза '+(a-1):'Как раньше';
function pulse(before,after,color){
 const txt=(x,y,t,c,s)=>'<text x="'+x+'" y="'+y+'" text-anchor="middle" fill="'+c+'" font-size="'+s+'" font-family="Consolas,monospace">'+t+'</text>';
 let z='<svg role="img" aria-label="Фазы на четырёх портах" viewBox="0 0 425 138">';
 for(let k=0;k<4;k++){
   let x=82+94*k;
   z+='<path d="M'+x+' 21v115" stroke="#30414d" stroke-dasharray="3 4"/>'+txt(x,14,k,'#94adbd',13);
 }
 for(let i=0;i<4;i++){
   let y=i*29+39;
   z+=txt(16,y,abc[i],color,16);
   z+='<path d="M36 '+y+'h375" stroke="#30414d"/>';
   for(const [a,c,d] of [[before,'#7c919c',0],[after,color,1]]){
     if(!a)continue;
     let x=82+94*a[i];
     z+='<path d="M'+(x-22)+' '+y+'h10v-14h24v14h10" stroke-width="'+(d?2.4:2)+'" fill="none" stroke="'+c+'"/>';
     if(d)z+='<rect x="'+(x-11)+'" y="'+(y-13)+'" width="22" height="13" fill="'+c+'" opacity=".22"/>';
   }
 }
 return z+'</svg>';
}
function start(v,rep,pool){
 const R=v.rows,end=168+R.length,summary=v.summary;
 const marks=[[170,'170 · Первая проба'],[236,'236 · Различил'],[249,'249 · Ошибка'],[267,'267 · Перестановка'],[334,'334 · Новый прибор']];
 if(end>360)marks.push([end,'Продолжение']);
 let day=236,timer=null;
 $('name').textContent='КЕДР / 05   •   169 — '+end;
 $('seek').max=end;
 $('ticks').innerHTML=R.map(r=>'<i class="'+(r.actual.perfect?'':'miss')+'" title="'+r.i+'"></i>').join('');
 $('which').innerHTML=R.map(r=>'<option value="'+r.i+'">Такт '+r.i+' · '+kinds[r.spec.mode]+'</option>').join('');
 function stop(){clearInterval(timer);timer=null;$('play').textContent='▶ Смотреть'}
 function render(n){
    day=Math.max(169,Math.min(end,n));
    const r=R[day-169],p=r.policy,s=r.spec,cut=$('cut').checked,tool=p.tool;
    const before=r.public.timing[tool[0]],on=tool!=='skip';
    $('seek').value=day;
    $('step').textContent='Такт '+day+' / '+end;
    $('mode').textContent=(day>360?phases[4]:phases[s.phase])+' · '+kinds[s.mode];
    $('chapters').innerHTML=marks.map(([i,t])=>button('goto',i,t,i===day)).join('');
    $('ticks').querySelector('.here')?.classList.remove('here');$('ticks').children[day-169].classList.add('here');
    $('action').innerHTML='<span>Прежний адрес <b>'+abc[p.initial]+'</b></span><span>Действие <b>'+act(tool)+(p.shift?' +'+p.shift:'')+'</b></span><span>Стоимость <b>'+num(r.actual.fee)+'</b></span>';
    let wins=0;
    $('twins').innerHTML=[true,false].map(live=>{
       const b=r.paired[+live],z=cut?b.muted:b.actual,primary=live===s.live;
       const answer=cut?(before||null):z.reply;
       wins+=z.located;
       return '<div class="unit"><div class="row"><h2>'+(live?'Прямая связь':'Воспроизведение')+'</h2><span class="badge '+(primary&&!cut?'on':'')+'">'+(primary&&!cut?'БИОГРАФИЯ':'КОПИЯ')+'</span></div>'+
          (on?pulse(before,answer,live?'#7ce6c8':'#bdafff'):'<p class="note">Кедр пропустил проверку. Показаний прибора нет.</p>')+
          '<div class="row out"><span>Выбор <b>'+abc[z.station]+'</b></span><span>Связь <b>'+abc[b.owner]+'</b></span><span>Грузы <b>'+z.hit+'/8</b></span></div></div>';
    }).join('');
    let good=wins===2;
    let message=(!s.mode.match(/[VM]/))?'В этой смене коррекция личного канала не требуется. Грузы можно обработать и без знания адреса.':cut?'Ответ прибора одинаков в обеих копиях. Проверяем цену утраты связи с действием.':day===236?'Кедр сдвинул импульс B на две позиции. При изменении сигнала он выбрал C, при неизменном сигнале сохранил A.':day===249?'Отклик изменился на три позиции. Для этого ответа Кедр сохранил прежний адрес в обеих копиях.':good?'Один вход, одинаковая команда и разные ответы. Оба адреса выбраны верно до проверки грузов.':'Хотя бы один из двух адресов определён неверно. Посмотрите, какую реакцию Кедр запланировал заранее.';
    $('verdict').innerHTML='<b class="'+(good?'':'bad')+'">Верных адресов '+wins+' из 2. </b>'+message;
    let routes=p.routes.map((a,i)=>[i,planName(a),abc[a?before.indexOf(a-1):p.initial]]);
    $('forecast').innerHTML='<article><small>ПЛАН ДО ОТВЕТА ПРИБОРА</small><h2>Как Кедр выбрал бы адрес?</h2>'+
        (on?table(['Отклик','Выученное правило','Адрес'],routes):'<p>Без проверки сохраняется прежний адрес.</p>')+
        '<p class="note">Нулевой отклик означает отсутствие сдвига. Фаза указывает, какой порт искать среди исходных меток. Это план выбора действия, не предсказание того, какой ответ придёт.</p>'+button('record',day,'Открыть журнал ↗')+'</article>';
 }
 function journal(n){
    $('which').value=n;const r=R[n-169],p=r.policy;
    $('record').innerHTML='<article><h2>Такт '+n+' · '+act(p.tool)+'</h2>'+line('Счёт в конце смены',num(r.credits))+line('Оплата вчерашней записи',r.earned)+
      '<p class="note">Меньшая оценка предпочтительнее. Она учитывает стоимость и поощряет исследование малоизученных приборов. Без риска проверка пропускается.</p>'+
      table(['Действие','Наблюдений','Оценка','Правило'],Object.entries(p.values).sort((a,b)=>a[1].rank-b[1].rank).map(([k,y])=>[act(k),y.n,y.rank.toFixed(3),y.route.join(' · ')]))+
      '<p class="note">Код 0 означает прежний адрес, 1–4 соответствуют исходным фазам 0–3. Каждая позиция отвечает одному из четырёх откликов.</p>'+button('goto',n,'Вернуться к сравнению')+'<details><summary>Данные до пробы</summary><pre>'+JSON.stringify({input:r.public,plan:r.policy,commitment:r.commitment},null,2)+'</pre></details><details><summary>Состояние и обе копии после пробы</summary><pre>'+JSON.stringify(r,null,2)+'</pre></details></article>';
 }
 function study(which){
    const g=which<0?summary.combined:summary.blocks[which];
    $('analysis').innerHTML='<div class="cluster">'+[-1,0,1,2,3].map(i=>button('group',i,i<0?'Два переноса':phases[i],i===which)).join('')+'</div>'+
      '<article><small>СРАВНЕНИЕ КОПИЙ</small><h2>'+g.stats.actual.both+' из '+g.pairs+' · верно в обоих мирах</h2>'+
      table(['Стратегия','Адреса в паре','Смены','Грузы','Архив','Очки'],Object.entries(arm).map(([k,label])=>{let s=g.stats[k];return [label,s.both+'/'+g.pairs,s.perfect+'/'+g.n,s.hit+'/'+s.n,s.archive+'/'+g.n,num(s.net)]}))+
      '<p class="note">Пары проверяются только при локальном сбое. В каждой нужно верно указать адрес и при прямом подключении, и при воспроизведении. Остальные столбцы относятся к одной фактической линии.</p></article>'+
      '<div class="two"><article><small>ДО ПЕРВОЙ ПРОБЫ</small><h2>Одно наблюдение, два дневника</h2>'+line('После такта 144',act(summary.intro.early.tool))+line('После такта 168',act(summary.intro.late.tool))+'<p class="note">Проверку предложил новый механизм. Он оценил цену ошибок по прошлым тревогам. Первый выбранный повтор ещё не меняет фазу.</p></article>'+
      '<article><small>КРИТЕРИИ ВСЕЙ СЕРИИ</small><h2>Строгий итог отрицательный</h2>'+Object.entries({history:'Влияние опыта',choice:'Поиск прибора',prediction:'Адрес в обеих копиях',use:'Польза для грузов',economy:'Польза после расходов'}).map(([k,l])=>line(l,summary.criteria[k]?'да':'нет')).join('')+'</article></div>'+
      '<article><small>ПОВТОРЯЕМОСТЬ</small><h2>'+rep.count+' из 32 · все пять условий</h2><div class="reps">'+rep.runs.map((z,i)=>'<span class="'+(z.passed?'ok':'')+'" title="Серия '+(i+1)+'">'+z.stats.stats.actual.both+'</span>').join('')+'</div><p>Числа показывают правильно разделённые пары из 32. Зелёным отмечены серии, выполнившие все условия. Нужны были как минимум 24 успешные серии.</p></article>';
 }
 const g=pool.summary;
 $('grouped').innerHTML='<p class="lead">В Кедре четыре отклика обучались отдельно. После закрытия основной серии мы разрешили объединять похожие отклики, ничего не меняя в купленных пробах.</p>'+
 '<div class="two"><article><small>ИСХОДНАЯ ЛИНИЯ · ПЕРЕСЧЁТ</small><div class="number">'+pool.main.old+' → '+pool.main.new+'</div>верных пар из 32</article><article><small>НОВЫЕ 32 МИРА</small><div class="number">'+g.old+' → '+g.new+'</div>верных пар из 1024</article></div>'+
 '<article><h2>Результат по величине сдвига</h2>'+table(['Сдвиг','Пар','Было','Стало'],g.byShift.map((s,i)=>[i,s.n,s.old,s.new]))+'<p>Плюс '+(g.new-g.old)+' пар. Порог составлял 41. Улучшение было в '+g.up+' мирах, ухудшение в '+g.down+'. В остальных результат не изменился.</p><p class="note">В исходной жизни все восемь неудачных пар имели сдвиг 3. На свежих данных этот сдвиг оказался самым точным среди ненулевых. Ретроспективный пересчёт не изменил биографию.</p></article>';
 function tab(k){stop();document.querySelectorAll('section').forEach(t=>t.hidden=t.id!==k);document.querySelectorAll('nav button').forEach(b=>b.classList.toggle('selected',b.dataset.tab===k));window.scrollTo(0,0)}
 $('which').onchange=e=>journal(+e.target.value);
 document.addEventListener('click',e=>{
    const d=e.target.closest('button')?.dataset;if(!d)return;
    if(d.tab){if(d.tab==='log')journal(day);tab(d.tab)}
    if(d.goto){stop();if($('fork').hidden)tab('fork');$('cut').checked=false;render(+d.goto)}
    if(d.record){tab('log');journal(+d.record)}
    if(d.group!==undefined)study(+d.group);
 });
 $('cut').onchange=()=>render(day);
 $('seek').oninput=e=>{stop();render(+e.target.value)};
 $('prev').onclick=()=>{stop();render(day-1)};
 $('next').onclick=()=>{stop();render(day+1)};
 $('play').onclick=()=>{if(timer)return stop();if(day===end)render(169);$('play').textContent='Ⅱ Пауза';timer=setInterval(()=>{render(day+1);if(day===end)stop()},1000)};
 const base=location.protocol==='file:'?(end>360?'../../':''):'/';
 document.querySelector('footer').innerHTML=Object.entries({'EXPERIMENT-66.md':'Разбор','HARNESS-66.md':'Архитектура','PROTOCOL-66.md':'Протокол','PROTOCOL-66B.md':'План 66Б','TELEGRAM-66.md':'Пост для Telegram',[location.protocol==='file:'?'NOUS-65.html':'noetic65']:'Такты 1–168'}).map(([f,t])=>'<a href="'+base+f+'">'+t+'</a>').join('');
 const hash=Number(location.hash.slice(1));study(-1);render(Number.isInteger(hash)&&hash>=169&&hash<=end?hash:end>360?end:236);journal(day)
}
(async()=>{
 async function get(name){const res=await fetch('/results/cedar66/'+name+'.json');if(!res.ok)throw Error(name);return res.json()}
 start(...(window.CEDAR66||await Promise.all(['play','replicas','pool'].map(get))))
})().catch(err=>{$('error').textContent='Ошибка чтения данных. '+err.message});
