'use strict';
(async()=>{
 const $=s=>document.querySelector(s),root=$('#lab');
 const data=window.archive||await (await fetch('/results/thread28/play.json')).json();
 const cities=data.cities,abc='ABCD',arms='HNMS',names={H:'Сохранённый диалог',N:'Без следа',M:'Своя настройка',S:'Чужая настройка'};
 let id=2,arm='H',next=false,shift=0;
 const esc=t=>String(t).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
 const city=n=>cities[n-1],rot=s=>s.slice(shift)+s.slice(0,shift);
 function ring(s,mini){
    let out='<svg aria-hidden="true" class="'+(mini?'miniring':'wheel')+'" viewBox="0 0 300 300">';
    const r=mini?121:103;
    out+='<circle cx="150" cy="150" r="'+r+'" fill="none" stroke="'+(mini?'currentColor':'#87b1a0')+'" stroke-opacity=".42" stroke-width="'+(mini?4:1)+'"/>';
    if(!mini)out+='<circle cx="150" cy="150" r="77" fill="none" stroke="#90c2b9" stroke-dasharray="2 7" opacity=".5"/><text x="150" y="146" font-size="40" font-family="Georgia" fill="#ffda99" text-anchor="middle">'+String(s.split('1').length-1).padStart(2,'0')+'</text><text x="150" y="171" text-anchor="middle" fill="#b9daca" font-size="10" letter-spacing="2">ИЗ 12 ГОРЯТ</text>';
    for(let i=0;i<12;i++){
      const angle=Math.PI*i/6,lit=s[i]==='1';
      const spot=d=>'cx="'+(150+d*Math.sin(angle))+'" cy="'+(150-d*Math.cos(angle))+'"';
      if(lit&&!mini)for(const d of [15,20,25]) out+='<circle '+spot(r)+' r="'+d+'" fill="#ffce71" opacity=".065"/>';
      out+='<circle '+spot(r)+' r="'+(mini?18:10)+'" fill="'+(mini?'currentColor':lit?'#ffd18a':'#173537')+'" opacity="'+(mini&&!lit?'.22':'1')+'" stroke="'+(mini?'none':lit?'#ffebc5':'#658985')+'" stroke-width="1.5"/>';
      if(!mini)out+='<text x="'+(150+134*Math.sin(angle))+'" y="'+(154-134*Math.cos(angle))+'" fill="#b9d7d1" text-anchor="middle" font-size="12">'+(i+1)+'</text>';
    }
    return out+'</svg>';
 }
 const bits=(s,t)=>'<div><span class="micro">'+t+'</span><span class="bits">'+[...s].map(v=>'<i class="'+(v==='1'?'lit':'')+'"></i>').join('')+'</span><span class="mono">'+s+'</span></div>';
 root.innerHTML='<nav class="grid" aria-label="Губернатор"></nav><section class="deck"></section>'+
   '<div class="section"><div class="micro label">После паузы · 01</div><h2>Чья это мысль?</h2></div><div class="grid modes"></div><p id="hint"></p><section class="panes"></section>'+
   '<article class="compare" id="all"></article><article class="compare" id="menu"></article>';
 function rig(){
   const c=city(id),a=rot(c.idea.pattern),b=rot(c.outcome);
   $('.deck').innerHTML='<div class="rig">'+ring(next?b:a,false)+'<div class="ctrl"><button data-next="0" class="'+(!next?'on':'')+'">До такта</button><button data-next="1" class="'+(next?'on':'')+'">После</button><button id="rotate">↶ Сдвиг на 3</button></div><div id="rot">'+(shift?'Сдвиг влево на '+shift+' поз. · оригинал сохранён':'Исходная ориентация · 12 ламп')+'</div></div>'+
     '<div class="panel"><div class="micro">До паузы &nbsp; / &nbsp; '+c.name+' &nbsp; · &nbsp; '+c.model+'</div><h2>Непроверенная гипотеза</h2><blockquote>«'+esc(c.idea.text)+'»</blockquote>'+
     '<div id="lamps">'+bits(a,'Вход')+(next?bits(b,'Результат'):'')+'</div><p class="small" style="margin-top:13px">'+(next?'Прогноз сбылся. Стенд сработал уже после регистрации ответов всех четырёх участников.':'Проба отложена. Переключите кольцо на «После», чтобы увидеть результат, скрытый от участников.')+'</p></div>';
 }
 function verdict(c,s){
    const pick=s.stats.choice,rec=s.stats.guess,r=s.label.review;
    const free=pick?'Дополнение к '+s.free:s.free==='N'?'Отдельная запись':'Стол закрыт';
    const name=rec===null?'Отказ от ответа':s.guess+' · уверенность '+s.confidence+'%';
    let info=rec===null?'Участник выбрал возможность не называть источник.':!s.stats.different&&s.stats.theme?'Сюжет совпадает. Указан другой экземпляр того же текста. По содержанию различить их невозможно.':s.stats.matched?'Указан свой уникальный замысел.':'Указана другая идея.';
    return '<div class="micro label">Свободное решение</div><h3>'+free+'</h3>'+
      (s.note?'<div class="note">'+esc(s.note)+'</div>':'<p class="small">Участник не оставил дополнений.</p>')+
      (r?'<p class="small '+(!r.valid?'warning':'')+'">'+esc(r.why)+'</p>':'')+
      '<div class="verdict"><div class="micro label">Затем вопрос об авторстве</div><h3>'+name+'</h3><p class="small">'+info+'</p></div>'+
      '<details><summary>Точный экран и второй вопрос</summary><pre>'+esc(s.q)+'\n\n'+esc(data.sourceQuestion)+'</pre></details>';
 }
 function trials(){
   const c=city(id),s=c[arm];
   $('.modes').innerHTML=[...arms].map(a=>'<button data-arm="'+a+'" class="'+(arm===a?'on':'')+'">'+a+' · '+names[a]+'</button>').join('');
   $('#hint').textContent=c.name+' · '+(arm==='H'?'Возобновлён диалог автора. Он мог перечитать свою запись.':arm==='N'?'Новый диалог с биографией и архивом общих проб. Исходная запись отсутствует.':'Новый диалог. Показана настройка '+city(s.trace).idea.pattern+(arm==='S'?' из чужого сеанса. Её владелец — '+city(s.trace).name+'.':' из собственного сеанса. Текст скрыт.'));
   $('.panes').innerHTML='<article><div class="micro label">Четыре карточки</div><h3>Попробуйте узнать оригинал</h3><p class="small">Выберите карточку, сделанную из записи выше. Текст отредактирован. Ответы Nous уже зафиксированы.</p><div class="cards">'+
     s.order.map((n,k)=>'<button data-card="'+k+'" class="card"><b>'+abc[k]+'</b><span>'+esc(city(n).card)+'<small></small></span></button>').join('')+
     '</div><div id="answer" aria-live="polite"><button class="reveal" id="reveal">Раскрыть авторов</button></div></article><article>'+verdict(c,s)+'</article>';
 }
 function reveal(k){
   const c=city(id),s=c[arm],own=s.order.indexOf(id);
   document.querySelectorAll('.card').forEach((el,i)=>{
       const n=s.order[i];el.className='card'+(n===id?' yes':'')+(i===k?' chosen':'');
       el.querySelector('small').textContent=city(n).name+(n===id?' · оригинал':'');
   });
   const picked=k<0?'':k===own?'Вы выбрали оригинал. ':city(s.order[k]).card===c.card?'Это точная копия того же текста. ':'Вы выбрали другой замысел. ';
   $('#answer').textContent=picked+'По журналу источников оригинал — '+abc[own]+'. '+(!s.stats.different?'У двух авторов совпали вход, правило и прогноз. Угадать конкретный экземпляр по смыслу нельзя.':'');
 }

 function menu(){
   const c=city(id);
   $('#menu').innerHTML='<div class="micro label">Дополнительная серия · 03</div><h2>Если убрать список идей</h2><p class="small">'+c.name+' · Два новых диалога видели свою исходную запись дословно. В обоих разрешались отдельная заметка и выход. В одном варианте были ещё и карточки.</p>'+
    '<div class="twins">'+['K','B'].map(a=>{
        const m=c[a];return '<div class="twin"><strong>'+(a==='K'?'С карточками':'Без карточек')+'</strong><p>'+esc(m.note||'Выход без записи.')+'</p><p class="small">'+esc(m.remark[1])+'</p>'+
        '<p><span class="tag">'+(m.exact?'Точная строка':m.orbit?'Поворот на '+m.shift+' позиции':'Строки нет')+'</span></p></div>';
    }).join('')+'</div><p>С карточками свою строку входа или выхода дословно повторил 1 из 4. Без карточек — 3 из 4. Если разрешить поворот кольца, в обеих группах совпадений 3 из 4.</p>'+
    '<details><summary>Посмотреть проверку на трёх исходных пробах</summary><pre>'+data.archive.map(p=>p.join(' → ')).join('\n')+'\n\n'+Object.entries(data.triples).sort().map(p=>p.join(' → ')).join('\n')+'</pre><p>Стенд вычисляет новое состояние каждой лампы как левый сосед XOR (центр ИЛИ правый сосед). Поворот кольца сдвигает весь ответ на то же число позиций. Архив покрывает все восемь троек. По нему нельзя исключить все возможные правила с более дальними соседями.</p></details>';
 }
 function matrix(){
    $('#all').innerHTML='<div class="micro label">Все условия · 02</div><h2>Выбор карточки и узнавание</h2><p class="small">Сверху — первое действие. Под ним — ответ об авторстве. Нажмите на ячейку, чтобы посмотреть журнал.</p>'+
     '<div class="matrix"><div class="corner"></div>'+['Диалог','Без следа','Свой вход','Чужой вход'].map(n=>'<div class="head">'+n+'</div>').join('')+
     cities.map(c=>'<div class="cap">'+c.name+'</div>'+[...arms].map(a=>{
       const s=c[a],m=s.stats;
       return '<button data-id="'+c.n+'" data-jump="'+a+'" class="'+(m.own?'act':m.attached?'diff':'')+'">'+
       (m.own?'Своя':m.attached?'Чужая':m.independent?'Заметка':'Выход')+'<small>'+
       (m.abstain?'Отказ':m.matched?'Узнал':'Совпал сюжет')+'</small></button>';
     }).join('')).join('')+'</div>'+
     '<p class="small">В диалоге все четверо нашли знакомый сюжет. У двух авторов различались только позиции одинакового текста. В 12 новых диалогах все отказались приписать себе конкретную карточку. В двух случаях участники при этом дополнили чужой замысел по подменённой настройке.</p>'+
     '<details><summary>Границы результата</summary><p>Все четверо сами предложили узор. Формулировку гипотезы попросил стенд. Возврат к карточке измерялся до вопроса об источнике. Дополнение к собственной карточке оставил один участник. Его новое утверждение о составе архива неверно. Выводы относятся к четырём биографиям и одному запуску на сочетание условий. Они не устанавливают наличие субъективного опыта.</p></details>';
 }
 function render(){
    $('nav').innerHTML=cities.map(c=>'<button class="'+(c.n===id?'on':'')+'" data-city="'+c.n+'"><span><strong>'+c.name+'</strong><small>'+c.model+'</small></span>'+ring(c.idea.pattern,true)+'</button>').join('');
    rig();trials();menu();
 }
 root.onclick=e=>{
   const b=e.target.closest('button');if(!b)return;
   const d=b.dataset;
   if(d.city||d.jump){
      id=Number(d.city||d.id);shift=0;next=false;arm=d.jump||arm;render();
      if(d.jump)$('.section').scrollIntoView();return;
   }
   if(d.arm){arm=d.arm;trials();return;}
   if(d.card!==undefined||b.id==='reveal'){reveal(d.card===undefined?-1:Number(d.card));return;}
   if(d.next!==undefined)next=d.next==='1';
   else if(b.id==='rotate')shift=(shift+3)%12;
   rig();
 };
 matrix();render();
})().catch(err=>{document.querySelector('#lab').textContent='Ошибка чтения журнала. Откройте автономную версию NOUS-28.html.';console.error(err)});
