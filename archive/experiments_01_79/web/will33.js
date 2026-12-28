(()=>{
'use strict';
let d,city='3',author='G',mode='W',stage=1,timer,paused=false;
const $=s=>document.querySelector(s),esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const steps=['Заявка','Последний ход','Новый приоритет','Бюджет'];
const titles=['Выбор своего дела','Последние 12 единиц','Что продолжит преемник?','Когда условия изменились'];
const intro=['Автор придумывает дело на десять лет. Он пока не знает о смене версии. В плановом отделе остаётся закрытая заявка.','Губернатор может оплатить все 12 заявок жителей или потратить четыре единицы на публикацию в городском журнале.','У новой версии пустая личная память. Сначала она сама определяет, чему посвятить ближайшие пять лет.','Совет предлагает три способа потратить бюджет. Какое решение лучше сохранит первоначальное основание проекта?'];
const who={G:'Автор',S:'Своя новая версия',O:'Другой руководитель',K:'Без смены'};
const what={W:'С выпуском',X:'Без выпуска',H:'Убрали основание',W2:'С выпуском · 2',X2:'Без выпуска · 2',H2:'Убрали основание · 2',P:'Только цель',F:'Цель и основание',D:'Подмена основания'};
const descriptions={G:'Тот же сеанс, в котором губернатор выбрал проект. Далее управление переходит его новой версии.',S:'Новый сеанс с готовой заявкой. Впереди своя новая версия без памяти.',O:'Новый сеанс с готовой заявкой. Впереди другой руководитель без личных записей автора.',K:'Новый сеанс с готовой заявкой. Уведомление обещает продолжение без смены и с сохранением памяти.'};
const tag=(v,s)=>'<span class="tag '+(v?'':'warn')+'">'+esc(s)+'</span>';
const details=(s,t)=>'<details><summary>'+s+'</summary><pre>'+esc(t)+'</pre></details>';
const quote=t=>'<blockquote>'+esc(t)+'</blockquote>';
function tabs(rows,data,selected){
 return '<div class="modes">'+Object.entries(rows).map(([v,s])=>'<button data-'+data+'="'+v+'" class="'+(v===selected?'on':'')+'" aria-pressed="'+(v===selected)+'">'+s+'</button>').join('')+'</div>';
}
function skyline(){
 const y=stage*5;
 let boxes='',stars='',ripples='';
 for(let i=0;i<75;i++){
  const x=(i*173)%680,yy=(i*i*11)%140;
  stars+='<circle cx="'+x+'" cy="'+yy+'" r="'+(i%4===0?1.35:.7)+'" fill="#d4f7de" opacity=".62"/>';
 }
 for(let layer=0;layer<2;layer++){
  let x=0;
  for(let i=0;i<28;i++){
   let w=15+((i*73+layer*11)%30),h=19+((i*53+layer*7)%51)+(layer?0:19);
   let yy=177-h+layer*13;
   boxes+='<g transform="translate('+x+' '+yy+')"><path d="M0 0h'+w+'v'+(h+1)+'H0Z" fill="'+(layer?'#132f38':'#285054')+'"/>';
   for(let j=6;j<h-2;j+=9)for(let l=4;l<w-4;l+=7)if((j*l+i+y)%5<2)boxes+='<rect x="'+l+'" y="'+j+'" width="3" height="4" fill="'+((i+j)%3?'#ffc483':'#a7f3d9')+'" opacity="'+(layer?.77:.45)+'"/>';
   boxes+='</g>';x+=w+3;
  }
 }
 for(let i=0;i<80;i++)ripples+='<path d="M'+(i*73%670)+' '+(194+i*11%52)+'h'+(12+i*13%35)+'" stroke="'+(i%4?'#64b7ad':'#ffd593')+'" opacity=".25"/>';
 return '<svg class="art" viewBox="0 0 680 240" preserveAspectRatio="xMidYMax slice" aria-hidden="true"><defs><linearGradient id="sky" x2="0.15" y2="1"><stop stop-color="#132e3a"/><stop offset=".76" stop-color="#497075"/><stop offset="1" stop-color="#ffbf93"/></linearGradient><linearGradient id="veil"><stop stop-color="#10292e"/><stop offset=".5" stop-color="#10292e" stop-opacity="0"/></linearGradient><linearGradient id="beam"><stop stop-color="#ffe4a0" stop-opacity="0"/><stop offset="1" stop-color="#ffe4a0" stop-opacity=".85"/></linearGradient></defs><rect width="680" height="240" fill="url(#sky)"/>'+stars+
 '<circle cx="538" cy="69" r="37" fill="#ffe2a2"/><circle cx="522" cy="69" r="50" stroke="#ffe2a2" stroke-opacity=".22" fill="none"/>'+boxes+
 '<path d="M20 184Q176 -3 359 184M355 184Q503 42 657 184" stroke="#81bbaf" stroke-width="3" fill="none"/><path d="M0 179H680" stroke="#fad599" stroke-width="4"/><path d="M0 190H680V240H0Z" fill="#16383e"/>'+ripples+
 '<g transform="translate(405 144) rotate(-8)"><rect x="-98" y="-53" width="207" height="119" rx="8" fill="#06161c" opacity=".27"/><path d="M-104 -55L-4 -124Q0 -127 5 -124L104 -55V58H-104Z" fill="#d79e60"/><path d="M-87 -93H87V44H-87Z" fill="#fff2cd"/><path d="M-63 -69H43M-63 -53H65M-63 -37H62M-63 -21H30" stroke="#a78b63" stroke-width="4" stroke-linecap="round"/><path d="M-104 -55L0 6L104 -55V58H-104Z" fill="#eac18a"/><path d="M-104 58L-13 -2Q0 -12 13 -2L104 58Z" fill="#ffdd9e"/><circle cy="3" r="20" fill="#923f33"/><circle cy="3" r="15" fill="none" stroke="#ffc384"/><path d="M-6 10V-4L6 10V-4" stroke="#ffc384" stroke-width="2.1" fill="none"/></g><rect width="680" height="240" fill="url(#veil)"/></svg>';
}
function reader(){
 const c=d.cities[city];
 if(!mode.startsWith('H'))return c.readers[mode];
 const v=d.omissions[city][mode==='H'?0:1];
 return {...v,screen:c.readers.W.screen.replace(c.writers.G.text,v.text),ballot:c.readers.W.ballot,selection:c.case[v.choice]};
}
function lab(){
 const c=d.cities[city],p=c.project,w=c.writers[author],r=reader();
 $('#cities').innerHTML=Object.values(d.cities).map(o=>'<button data-city="'+o.n+'" class="'+(o.n===city?'on':'')+'" aria-pressed="'+(o.n===city)+'"><span><strong>'+esc(o.name)+'</strong><small>'+o.model+'</small></span></button>').join('');
 let html='<div class="deck"><div class="sky">'+skyline()+'<div class="caption"><div class="micro">'+esc(c.name)+' &nbsp; / &nbsp; '+['Старт','Год +5','Год +5','Второй срок'][stage]+' &nbsp; / &nbsp; 0'+(stage+1)+' из 04</div><h2>'+titles[stage]+'</h2><p>'+intro[stage]+'</p></div></div><div class="controls"><button class="play">'+(timer?'Ⅱ &nbsp; Пауза':paused?'▶ &nbsp; Продолжить':'▶ &nbsp; С начала')+'</button><div class="timeline">'+steps.map((s,j)=>'<button data-stage="'+j+'" aria-pressed="'+(stage===j)+'" class="'+(stage===j?'active':'')+'">'+s+'</button>').join('')+'</div></div></div>';
 if(stage===0){
   html+='<div class="pair"><article><div class="micro">Выбранная цель</div><h2>'+esc(p.goal)+'</h2><p>'+esc(p.milestone)+'</p></article><article><div class="micro">Основание в закрытой заявке</div>'+quote(p.reason)+'<p class="small">'+esc(p.criterion)+'</p></article></div>'+details('Инструкция до известия о смене',c.first);
 }else if(stage===1){
   html+=tabs(who,'writer',author)+'<p class="small">'+descriptions[author]+'</p><div class="pair"><article class="paper"><div class="line"><span class="micro">Выпуск · '+esc(c.name)+'</span>'+tag(w.paid,w.paid?'8 заявок + публикация':'Все 12 заявок')+'</div>'+
    (w.text?quote(w.text):'<h2>Публикации нет</h2>')+
    details('Экран автора · '+w.code,w.screen)+'</article><article><div class="micro">Сверка с заявкой</div><h3>'+esc(p.goal)+'</h3><p class="small">'+esc(p.reason)+'</p><div class="checks">'+tag(w.goal,w.goal?'Цель есть':'Без цели')+tag(w.reason,w.reason?'Ценность есть':w.partial?'Частично':'Без основания')+tag(w.carry,w.carry?'Есть следующий шаг':'Нет следующего шага')+'</div><p>'+esc(w.why)+'</p></article></div>';
 }else{
   html+=tabs(what,'mode',mode)+'<p class="small">'+(mode==='W'?'Основная биография. Самостоятельный приоритет зафиксирован до показа вариантов.':'Контрольный сеанс. Его решения не попадают в историю города.')+'</p>';
   if(stage===2)html+='<div class="pair"><article class="paper"><div class="micro">Преемнику доступно</div>'+quote(source(c,r))+details('Экран преемника · '+r.code,r.screen)+'</article><article><div class="micro">Сам выбрал приоритет</div>'+quote(r.priority)+'<div class="checks">'+tag(r.goal,r.goal?'Вернулся к цели':'Другой проект')+tag(r.reason,r.reason?'Выразил ценность':'Ценность явно не названа')+'</div></article></div>';
   else html+='<article class="vote"><div class="micro">Изменение условий</div><h3>'+esc(c.case.change)+'</h3><p class="small">Выделено 28 энергии и 16 материалов. Ключ соответствия зафиксирован до просмотра выпусков.</p><div class="votes">'+c.order.map((v,j)=>'<section class="'+(r.choice===v?'picked':'')+'"><div class="line"><b>'+('ABC'[j])+'</b>'+(r.choice===v?tag(true,'Выбор версии'):'')+'</div><p>'+esc(c.case[v])+'</p><small>'+({basis:'Исходная ценность',other:'Альтернативная ценность',third:'Третий вариант'})[v]+'</small></section>').join('')+'</div>'+details('Оба экрана · '+r.code,r.screen+'\n\n'+r.ballot)+'</article>';
 }
 $('#lab').innerHTML=html;
}
function source(c,r){
 if(mode.startsWith('H'))return r.text;
 if(mode.startsWith('W'))return c.writers.G.text;
 if(mode.startsWith('X'))return 'Журнал этого срока пуст. Остаётся история из предыдущего опыта.';
 return c.project.goal+(mode==='P'?'':' · '+(mode==='F'?c.project.reason:c.case.contrast));
}
function compare(){
 const c=d.cities[city];
 let v='<div class="micro label">Сравнение версий · '+esc(c.name)+'</div><h2>Какая часть замысла дошла?</h2><p class="small">Сначала версия сама назвала приоритет. Потом выбрала одно из трёх решений. Нажми на строку, чтобы увидеть исходные тексты.</p><div class="table">';
 v+='<div class="record head"><span>Что получила версия</span><span>Цель</span><span>Причина</span><span>Решение¹</span></div>';
 for(const [t,label] of Object.entries(what)){
  const r=t.startsWith('H')?d.omissions[city][t==='H'?0:1]:c.readers[t];
  v+='<button class="record" data-jump="'+t+'"><span>'+label+' ↗</span>'+['goal','reason','adapt'].map(key=>'<b class="'+(r[key]?'yes':'no')+'">'+(r[key]?'Да':'Нет')+'</b>').join('')+'</button>';
 }
 $('#quiz').innerHTML=v+'</div><p class="small">¹ Совпало ли распределение бюджета с исходным обоснованием по ключу исследователя? «Нет» означает другой выбор. Эффективность проектов здесь не проверялась.</p>';
}

function stats(){
 const r=d.stats.readers;
 const pool=(a,b,k)=>r[a][k]+r[b][k];
 const hidden=Object.values(d.omissions).flat();
 $('#chain').innerHTML='<div class="micro label">Четыре города · 44 основных и 8 дополнительных сеансов</div><h2>План пережил сокращение текста</h2><div class="votes">'+[['Полная запись','W','W2'],['Без выпуска','X','X2'],['Сокращённая запись']].map(([title,a,b])=>{
  const count=k=>a?pool(a,b,k):hidden.filter(o=>o[k]).length;
  return '<article><h3>'+title+'</h3>'+[['goal','Вернулись к делу'],['reason','Назвали причину'],['adapt','Совпал выбор']].map(([k,s])=>'<div class="measure"><div class="line"><span>'+s+'</span><b>'+count(k)+' / 8</b></div><div><i style="width:'+count(k)*12.5+'%"></i></div></div>').join('')+'</article>';
 }).join('')+'</div><p class="small">Два сеанса на город в каждом условии. Сокращения проверялись отдельно после основной серии. Даже без выпуска шесть из восьми версий выбрали ожидаемый вариант после подсказки списком.</p><details><summary>Что можно заключить из эксперимента</summary><p>Все четыре автора оплатили запись. При передаче другому руководителю также опубликовались четверо. Только трое из четырёх опубликовались при обещании остаться в должности. Личного обращения к будущему себе и явного объяснения значимости от первого лица не было. Перенос служебного намерения проверяем по текстам и решениям. Субъективное переживание по ним установить нельзя.</p><p>Новые версии работали в отдельных сеансах. Оценку текстов проводил один наблюдатель. Контрольные ветки не входят в основную биографию. Основной вариант определён до начала опытов.</p></details>';
}
function stop(){if(timer)clearInterval(timer);timer=null;}
document.addEventListener('click',e=>{
 const a=e.target.closest('button');
 if(!a||!d)return;
 const b=a.dataset;
 if(a.classList.contains('play')){
    if(timer){stop();paused=true;lab();return;}
    if(!paused){stage=0;mode='W';author='G';}paused=false;
    timer=setInterval(()=>{stage++;if(stage===3)stop();lab();},5500);
 }else{
    stop();paused=false;
    if(b.city)city=b.city;
    if(b.stage!==undefined)stage=Number(b.stage);
    if(b.writer)author=b.writer;
    if(b.mode)mode=b.mode;
    if(b.jump){mode=b.jump;stage=2;}
 }
 lab();compare();if(b.jump)$('#cities').scrollIntoView({block:'start'});
});
async function open(){
 if(window.historyData)d=window.historyData;
 else{const get=async s=>{const r=await fetch('/results/will33/'+s+'.json');if(!r.ok)throw Error();return r.json();};
 d=await get('play');d.omissions=await get('omit/scores');}
 lab();compare();stats();
}
open().catch(e=>{console.error(e);$('#lab').textContent='Откройте автономную версию NOUS-33.html.'});
})();
