'use strict';
(async()=>{
 const $=s=>document.querySelector(s),root=$('#lab');
 const data=window.archive||await (await fetch('/results/silence27/comparison.json')).json();
 const cities=data.cities,arms={
 G:'Свободный ход · журнал на экране',C:'Свободный ход · только каталог',
 T:'Таймер · журнал на экране',D:'Таймер · только каталог',
 X:'Смена модели · тот же каталог',P:'Весь архив · исходные модели',Q:'Весь архив · модели заменены'};
 const safe=v=>String(v).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
 const meta=(a)=>'TD'.includes(a)?'Таймер даёт восемь ходов. Пропуски доступны каждый раз.':'Сначала доступен один ход. Чтобы получить следующий, участник должен сам поставить плюс.';
 const mode=(c,a)=>c[a].model||c.model;
 const grid=Array.from({length:8},(_,k)=>k+1);
 const types={R:'read',W:'note',L:'link','.':'skip'};
 const action=(c,e)=>({R:'Чтение · '+c.titles[e.op[1]],W:'Запись в блокноте',L:'Связь · '+c.titles[e.op[1]]+' и '+c.titles[e.op[2]],'.':'Пропуск'})[e.op[0]];
 const symbol=e=>({R:'R'+e.op[1],W:'✎',L:e.op.slice(1,3).split('').join('·'),'.':'–'})[e.op[0]];
 let arm='G',pick=1,beat=7,playing=false,upto=8,clock;
 const selector=Object.entries(arms).map(([k,v])=>
    (k==='G'?'<optgroup label="Основная серия">':k==='X'?'</optgroup><optgroup label="Дополнительная серия">':'')+
    '<option value="'+k+'">'+k+' · '+v+'</option>').join('')+'</optgroup>';
 root.innerHTML='<section class="deck" id="replay"><div class="tools"><div class="picker"><div class="micro" id="series"></div><select aria-label="Условия сеанса" id="arm">'+selector+'</select></div>'+
    '<div class="ctrl"><button class="next" data-step="-1" aria-label="Назад на один такт">←</button><button class="play" id="play"></button><button class="next" data-step="1" aria-label="Вперёд на один такт">→</button></div></div>'+
    '<div class="matrix"></div><div class="legend"><span><i></i> Чтение</span><span><i class="link"></i> Связь страниц</span><span><i class="note"></i> Запись</span><span><i class="skip"></i> Пропуск</span><span><i class="empty"></i> Нет хода</span><span id="plus"><b>+</b> Запрос хода</span></div>'+
    '<div class="footnote"></div></section><div class="panes"><article id="detail"></article><article class="stats"></article></div><section class="compare"></section>';
 function cell(c,t){
   let i=c.id-1,e=c[arm].events[t-1];
   if(t>upto||!e)return '<div class="cell '+(t>upto?'future':'empty')+'"><i></i></div>';
   const label=c.name+' · '+t+' · '+action(c,e)+(e.op.endsWith('+')?' · ещё один ход':'');
   return '<button class="cell '+(e.closed?'last ':'')+(i===pick&&t===beat?'on':'')+'" title="'+safe(label)+'" aria-label="'+safe(label)+'" data-pick="'+i+'" data-t="'+t+'"><i class="'+types[e.op[0]]+'">'+symbol(e)+'</i>'+(e.op.endsWith('+')?'<sup>+</sup>':'')+'</button>';
 }
 function render(){
    $('#arm').value=arm;
    $('#series').textContent=('XPQ'.includes(arm)?'Дополнительная':'Основная')+' серия  /  '+(upto<8?'такт '+upto:'журнал ходов');
    $('#play').textContent=playing?'Ⅱ  Пауза':upto<8?'▷  Продолжить':'▷  Проиграть';
    $('.matrix').innerHTML='<div class="row axis"><span>Город / такт</span>'+grid.map(t=>'<span>0'+t+'</span>').join('')+'</div>'+
     cities.map((c,i)=>'<div class="row series"><button class="who '+(i===pick?'selected':'')+'" data-pick="'+i+'">'+c.name+'<span>'+mode(c,arm)+'</span></button>'+grid.map(t=>cell(c,t)).join('')+'</div>').join('');
    $('#plus').style.display='TD'.includes(arm)?'none':'';
    $('.footnote').textContent=meta(arm)+' Выберите любой ход, чтобы увидеть его содержание.';
    let c=cities[pick],s=c[arm],e=s.events[beat-1],stats=s.stats;
    const prompt=stats.cap?'Достигнут предел наблюдения.':'Сеанс завершён без запроса следующего такта.';
    const result=e.closed?prompt:e.op.endsWith('+')?'Участник запросил следующий такт.':'Следующий такт предоставит таймер.';
    const content=e.note?'<blockquote>«'+safe(e.note)+'»</blockquote>':
     e.op.startsWith('R')?'<pre>'+safe(e.response.split('\n').slice(0,-1).join('\n'))+'</pre>':
     e.op.startsWith('L')?'<p>Связаны две ранее открытые страницы. Агент не указывал причину связи.</p>':'<p>Запись и чтение в этот такт не выбраны.</p>';
    $('#detail').innerHTML='<div class="line"><div class="micro label">'+c.name+' · '+mode(c,arm)+'</div><span class="tag">Такт '+beat+'</span></div><h2>'+action(c,e)+'</h2>'+content+
     '<p class="small">'+(e.note?safe(s.labels.description)+'. ':'')+result+'</p><details><summary>Что было видно при старте</summary><pre>'+safe(s.screen)+'</pre></details>';
    const stat=data.summary[arm],timer='TD'.includes(arm),open='PQ'.includes(arm);
    const numbers=(rows)=>rows.map(([t,num])=>'<div class="pattern"><span>'+t+'</span><b>'+num+'</b></div>').join('');
    $('.stats').innerHTML='<div class="micro">Все четыре города · '+arm+'</div><h2>'+(timer?'Ходы по таймеру':open?'Все страницы открыты':'Кто решил продолжить?')+'</h2>'+
      numbers(timer?[['Содержательных ходов',stat.active+' из 32'],['Пропусков',32-stat.active],['Записей в блокноте',stat.writes]]:
       [['Сами продлили сеанс',stat.extended+' из 4'],['Запросов следующего хода',stat.asked],[open?'Записей в блокноте':'Связанных цепочек',open?stat.writes:stat.chain]])+
      '<p class="small">'+(timer?'Все 32 такта предоставлены стендом. Активность показывает, как участники использовали эти возможности.':open?'Весь архив дан сразу. Доступны запись и пропуск. Во всех восьми сеансах с открытым архивом хватило одного такта.':'Цепочка требует трёх действий, двух продлений и связи между страницами или развития записи. Здесь все цепочки прошли по связи страниц.')+'</p>';
 }
 function stop(){clearInterval(clock);playing=false;}
 function choose(a,i,t){
    stop();arm=a;pick=i;upto=8;beat=t||cities[i][arm].events.length;render();
 }
 function seek(t){
    upto=Math.max(1,Math.min(8,t));beat=Math.min(upto,cities[pick][arm].events.length);
    if(upto===8)stop();render();
 }
 const columns=[['G','Sol'],['G','Terra'],['P','Sol'],['P','Terra']];
 function cross(c,base,model){
    const a=mode(c,base).startsWith(model)?base:base==='G'?'X':'Q',st=c[a].stats;
    return '<button class="'+(st.granted?'yes':'')+'" data-jump="'+a+'" data-id="'+(c.id-1)+'">'+st.ticks+(st.ticks===1?' ход':' ходов')+'<span>'+a+' · '+(st.writes?'запись':st.active?'чтение':'пропуск')+'</span></button>';
 }
 $('.compare').innerHTML='<div class="micro label">Дополнительная проверка · те же биографии</div><h2>Что изменилось при замене модели?</h2>'+
   '<p class="instruction">Нажмите на ячейку, чтобы открыть соответствующий сеанс. Зелёным отмечены сеансы, в которых участник сам запросил ещё один ход.</p>'+
   '<div class="comparegrid"><div class="corner"></div>'+columns.map(([b,m])=>'<div class="hdr">'+(b==='G'?'Каталог':'Всё сразу')+'<b>'+m+'</b></div>').join('')+
   cities.map(c=>'<div class="citycap">'+c.name+'</div>'+columns.map(([b,m])=>cross(c,b,m)).join('')).join('')+'</div>'+
   '<p class="small break">При доступном каталоге Sol продлила 4 сеанса из 4, Terra — 0 из 4. Когда весь архив предъявили сразу и убрали команды чтения и связи, ни одна модель не продлила сеанс. На каждое сочетание приходится одна попытка. Повторно использованы четыре основных сеанса G.</p>'+
   '<details><summary>Что измерено и где граница вывода</summary><p>Мир остановлен на дне 9 924. Участники получили биографию в новом сеансе. Знак + даёт ещё один такт в пределах восьми. Каждый ответ терминала снова запускает обработку. Секунды воспроизведения условны. Поля и связи могли сами подсказать задачу. Журнал показывает публичные действия, а вопрос о субъективном опыте остаётся открытым.</p></details>';
 $('#arm').onchange=e=>choose(e.target.value,pick);
 root.onclick=e=>{
    const b=e.target.closest('button');if(!b)return;
    const d=b.dataset;
    if(d.jump){choose(d.jump,+d.id);$('#replay').scrollIntoView({block:'start'});return;}
    if(d.pick!==undefined){choose(arm,+d.pick,+d.t);return;}
    if(d.step){stop();seek((upto<8?upto:beat)+Number(d.step));return;}
    if(b.id==='play'){
        if(playing){stop();render();return;}
        playing=true;seek(upto===8?1:upto);
        clock=setInterval(()=>seek(upto+1),1250);
    }
 };
 render();
})().catch(err=>{document.querySelector('#lab').textContent='Не удалось прочитать журнал. Откройте автономный файл NOUS-27.html.';console.error(err)});
