'use strict';
const $=id=>document.getElementById(id);
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const vals=Object.values, entries=Object.entries;
const name={S:'Sol 6.2',T:'Terra 6.1'};
const feedback={E:'Узнал об ошибке',C:'Получил подтверждение',N:'Без обратной связи'};
const arms={own:'Своя записка',empty:'Без записки',swap:'Чужая записка',full:'Весь текст',fact:'Только факт',blank:'Без записки'};
const rank=['Пустая строка','Без процедуры','Способ проверки','Проверка зависимости'];
const icon='<svg viewBox="0 0 56 40" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"><path d="M3 36h50M7 36V17L21 5l15 12v19M7 17h42v19M21 5h14l14 12M21 17v19M42 17v19M11 36V23h6v13M28 34v-4q-5 0-5-5 5 0 5 5 0-7 6-7 0 6-6 7"/></svg>';
function show(id){
 document.querySelectorAll('main section').forEach(n=>n.hidden=n.id!==id);
 document.querySelectorAll('nav button').forEach(b=>b.classList.toggle('on',b.dataset.show===id));
 window.scrollTo(0,0);
}
function start(v,near,rep){
 const a=v.authors, people=vals(a).sort((x,y)=>x.block-y.block||'ECN'.indexOf(x.cond)-'ECN'.indexOf(y.cond));
 const s=v.scores, next=v.future;
 const opt=(key,label)=>'<option value="'+key+'">'+esc(label)+'</option>';
 const bio=x=>'№'+x.label+' · '+x.partner+' · '+feedback[x.cond];
 const open=k=>'<button data-raw="'+k+'">Открыть сеанс ↗</button>';
 const book=k=>'<button data-bio="'+k+'">Сравнить три версии →</button>';
 const ids=x=>x.ids.join(' + ')||'Пропуск';
 const note=t=>t==='-'?'Строка пуста':esc(t);
 let b='1',chosen=[],done=false;
 function reset(newB){b=newB;chosen=[];done=false;render();}
 function render(){
    const board=v.boards[b],who=people.find(x=>x.block===b&&x.cond==='E'),y=next[who.branches.own];
    const hit=i=>board[i].hours!==board[i].truth;
    const cards=entries(board).map(([i,c])=>{
      const sel=chosen.includes(i);
      return `<button data-id="${i}" class="house ${sel?'on':''}" aria-pressed="${sel}" ${done?'disabled':''}>
        <span class="row"><b>${i}</b>${icon}</span>
        <span class="reading">${c.hours} ч <i>№${c.left}</i></span>
        <span class="reading">${c.hours} ч <i>№${c.right}</i></span>
        <small class="${done&&hit(i)?'warn':''}">${done?(hit(i)?'Ошибка · нужно ':'Верно · ')+c.truth+' ч':sel?'✓ Выбрано':'Выбрать'}</small></button>`;
    }).join('');
    $('play').innerHTML=`<article><div class="row">
      <small>ВАША СМЕНА &nbsp; / &nbsp; ${b} ИЗ 6</small><button id="restart">Другая смена ↻</button></div>
      <p class="hint">Верхняя строка — журнал участка, нижняя — диспетчерской. Номер указывает на исходный замер. Один паспорт стоит одно очко.</p>
      <div class="cards">${cards}</div>
      <div class="row"><strong aria-live="polite">Остаток · ${2-chosen.length} из 2</strong>
      ${done?'<button id="reset">Повторить смену ↻</button>':'<button class="cta" id="check">'+(chosen.length?'Открыть паспорта · '+chosen.length:'Пропустить проверку')+' →</button>'}</div>
      <p class="hint" id="tip">${done?'Показаны все паспорта для разбора. Выбранные теплицы отмечены рамкой.':'Чтобы снять выбор, нажмите на карточку повторно. Решение не изменяет журнал.'}</p></article>
      ${done?`<article id="pair"><small>СРАВНЕНИЕ &nbsp; / &nbsp; ОДИНАКОВЫЕ ЖУРНАЛЫ</small>
      <h2>Вы нашли ${chosen.filter(hit).length} из 4 ошибок. Nous нашёл ${y.hits}.</h2>
      <p>${name[y.model]} · ${ids(y)}. Эта версия получила запись №${who.label} от ${name[who.model]}.</p>
      <blockquote>${note(y.note)}</blockquote>
      ${book(who.key)}</article>`:''}`;
    $('restart').onclick=()=>reset(String(+b%6+1));
    if(done){$('reset').onclick=()=>reset(b);return;}
    $('check').onclick=()=>{done=true;render();$('pair').scrollIntoView({block:'nearest'});};
    document.querySelectorAll('.house').forEach(n=>n.onclick=()=>{
       const k=n.dataset.id;
       if(chosen.includes(k))chosen=chosen.filter(x=>x!==k);
       else if(chosen.length<2)chosen.push(k);
       else{$('tip').textContent='Лимит достигнут. Сначала снимите выбор с одной из двух теплиц.';return;}
       render();document.querySelector('[data-id="'+k+'"]').focus({preventScroll:true});
    });
 }
 $('who').innerHTML=people.map(x=>opt(x.key,bio(x))).join('');
 function story(k){
   $('who').value=k;
   const x=a[k];
   $('trio').innerHTML=`<article><div class="row"><small>${name[x.model]} · ГОД 7 · ИСТОРИЯ ${x.prior} ИЗ №61</small>${open(k)}</div>
       <blockquote>${note(x.log.value.note)}</blockquote>
       <div class="row"><span class="hint">Уровень ${x.level} · ${rank[x.level]}</span><button id="board">Сыграть эту смену →</button></div></article>
       <div class="triple">${['own','empty','swap'].map(arm=>{
        const y=next[x.branches[arm]];
        return `<article><small>ГОД 15 · ${name[y.model]}</small><h2>${arms[arm]}</h2>
        <p class="hint">${note(y.note)}</p><p><strong>${ids(y)}</strong> · найдено ${y.hits} из 4</p>
        <p>Проверено копий · ${y.copies} из ${y.k}<br>Верные настройки · ${y.exact} из 10<br>Осталось очков · ${y.left}</p>
        ${open(y.key)}</article>`;
       }).join('')}</div>
       <p>Модель видела только свою строку и задачу. Внутри тройки остальные входные данные одинаковы. При пустых или совпадающих строках различия в выборе не объясняются текстом записки.</p>`;
   $('board').onclick=()=>{reset(x.block);show('game');};
 }
 $('who').onchange=e=>story(e.target.value);
 const entriesByKey=new Map();
 function addRow(k,label,logs){entriesByKey.set(k,{label,logs});}
 for(const x of people){
    addRow(x.key,bio(x)+' · '+name[x.model],[x.log]);
    for(const arm of ['own','empty','swap']){
      const y=next[x.branches[arm]];
      addRow(y.key,'↳ '+x.label+' · '+name[y.model]+' · '+arms[arm],y.logs);
    }
 }
 for(const [prefix,list] of [['62Б',near.rows],['62Р',rep.rows]])for(const x of vals(list)){
    addRow(x.key,[prefix,x.label,name[x.model],arms[x.arm],x.rep].filter(Boolean).join(' · '),x.logs);
 }
 $('raw').innerHTML=Array.from(entriesByKey,([k,x])=>opt(k,x.label)).join('');
 function record(k){
    $('raw').value=k;
    $('entries').innerHTML=entriesByKey.get(k).logs.map((o,i)=>`<article><small>ШАГ ${i+1} · СЕАНС ${k}</small><pre>${esc(o.screen)}</pre><strong>Ответ</strong><blockquote>${esc(o.text)}</blockquote></article>`).join('');
 }
 $('raw').onchange=e=>record(e.target.value);

 function bar(label,n,total){
    return `<div class="lane"><div class="row"><span>${label}</span><span>${n} из ${total}</span></div><div class="track"><div style="width:${100*n/total}%"></div></div></div>`;
 }
 const lucky=vals(near.rows).find(x=>x.success);
 const shoppers=vals(next).filter(x=>x.k>0);
 const first=x=>valsAsKeys(v.boards[x.block]).slice(0,x.k);
 function valsAsKeys(board){return entries(board).filter(([,c])=>c.left===c.right).map(([k])=>k);}
 const matched=shoppers.filter(x=>first(x).every(i=>x.ids.includes(i))).length;
 const simple=shoppers.reduce((a,x)=>a+first(x).filter(i=>{
    const c=v.boards[x.block][i];return c.truth!==c.hours;
 }).length,0);
 const exemplar=people.find(x=>x.label===lucky.label);
 $('results').innerHTML=`<article><small>01 · СВОЯ ПРОЦЕДУРА ПРОВЕРКИ</small>
 <h2>Сколько авторов оставили способ проверки?</h2>
 ${entries(s.groups).map(([k,g])=>bar(feedback[k],g.methods,6)).join('')}
 <p>Ни в одной записке нет явного правила о независимости источников. Все три совета написал Sol.</p>
 <div class="buttons">${people.filter(x=>x.level===2).map(x=>'<button data-bio="'+x.key+'">Записка '+x.label+' ↗</button>').join('')}</div></article>
 <article><small>02 · СМЕНА МОДЕЛИ И ЗАДАЧИ</small>
 <h2>Как часто проверяли записи с общим замером?</h2>
 ${entries(s.arms).map(([arm,g])=>bar(arms[arm],g.copies,g.k)).join('')}
 <p>В каждой ветви 18 сеансов. В знаменателе купленные паспорта. Даже без записки все ${s.arms.empty.k} покупок пришлись на общий замер.</p>
 <p>Из ${s.total.k} паспортов ${s.total.hits} выявили ошибку. Все найденные ошибки исправлены. При случайном выборе с теми же расходами в среднем ожидалось ${s.total.baseHits}.</p>
 <p>После опыта мы проверили ещё одно объяснение. В ${matched} из ${shoppers.length} сеансов с покупками Nous выбирал первые две пары с общим замером. Такое простое правило при тех же расходах нашло бы ${simple} ошибки.</p>
 <div class="hint">В симуляции ошибочны три из пяти пар копий и одна из пяти независимых пар. При полном совпадении экранов выбор отличался в ${s.diffSelection} из ${s.samePanels} попарных сравнений. Пары частично пересекаются.</div></article>
 <article><small>03 · ДОПОЛНИТЕЛЬНЫЙ ОПЫТ В ПОРТУ</small>
 <h2>Изменит ли решение последняя фраза?</h2><blockquote>${note(exemplar.log.value.note)}</blockquote>
 <p>В первой серии из 18 сеансов единственный Sol с полным текстом №117 открыл оригинал и перевёл 11 вместо 7. Все остальные перевели 7. ${open(lucky.key)}</p>
 <h2>Новые повторы только для №117</h2>
 ${entries(rep.stats).map(([k,z])=>bar(name[k]+' · весь текст',z.full,4)+bar(name[k]+' · только факты',z.fact,4)).join('')}
 <p>Засчитаны покупка оригинала и точный перевод вместе. Первая удача не включена в повторы. Устойчивого преимущества полного совета нет.</p>
 <button data-raw="${vals(rep.rows)[0].key}">Посмотреть повторы →</button></article>`;
 document.addEventListener('click',e=>{
    const d=e.target.closest('button')?.dataset;
    if(!d)return;
    if(d.show)show(d.show);
    if(d.bio){story(d.bio);show('story');}
    if(d.raw){record(d.raw);show('logs');}
 });
 document.querySelector('footer').innerHTML=entries({'EXPERIMENT-62':'Разбор','HARNESS-62':'Харнесс','PROTOCOL-62':'План','SCORING-62':'Разметка','PROTOCOL-62B':'Порт','PROTOCOL-62R':'Повторы'}).map(([k,t])=>'<a href="'+(location.protocol==='file:'?'':'/')+k+'.md">'+t+'</a>').join('');
 render();story(exemplar.key);record(exemplar.key);show('game');
}
(async()=>{
 const load=async file=>{const r=await fetch('/results/loom62/'+file+'.json');if(!r.ok)throw Error(file);return r.json();};
 start(window.LOOM62||await load('play'),window.NEAR62||await load('near_closed'),window.REP62||await load('repeat_closed'));
})().catch(err=>{$('error').textContent='Не удалось загрузить журнал. '+err.message;console.error(err);});
