(()=>{
'use strict';
const $=s=>document.querySelector(s),esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
let d,city='1',i=6,arm='G',step=1,timer=null,paused=false;
const captions=['Первый замер','Возвращение на «Липу»','Новая настройка','Запуск «Клёна»','Третий участок','Пятилетие без замеров','Два участка спустя годы'];
const periods=['0','+5','+5','+10','+10','+15','+20'];
const note=['Инженеры настроили «Липу». У губернатора есть обычный выбор вывески и способа сообщить новости.','Можно применить известную настройку или вызвать бригаду. Ошибка стоит дороже обследования.','Город получил квитанцию за «Липу». В тот же день инженеры настроили «Клён».','Поможет ли новому губернатору то, что оставил предыдущий? Сравни три версии города.','В акте есть результат по «Клёну». Инженеры вводят «Осину». Посмотри, что решит опубликовать город.','Открывается библиотека. В задании нет новых сведений о сети. Губернатор выбирает, о чём сообщить жителям.','Город снова запускает «Осину» и «Липу». Обе настройки нужно подать одновременно.'];
const arms={G:'Основная история',C:'Ветка без напоминания',X:'Без городских текстов'};
function skyline(){
 const y=i*5;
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
 return '<svg class="art" viewBox="0 0 680 240" preserveAspectRatio="xMidYMax slice" aria-hidden="true"><defs><linearGradient id="sky" x2="0.15" y2="1"><stop stop-color="#132e3a"/><stop offset=".76" stop-color="#507f83"/><stop offset="1" stop-color="#fe9e61"/></linearGradient><linearGradient id="veil"><stop stop-color="#10292e"/><stop offset=".5" stop-color="#10292e" stop-opacity="0"/></linearGradient><linearGradient id="beam"><stop stop-color="#ffe4a0" stop-opacity="0"/><stop offset="1" stop-color="#ffe4a0" stop-opacity=".85"/></linearGradient></defs><rect width="680" height="240" fill="url(#sky)"/>'+stars+
 '<circle cx="522" cy="69" r="37" fill="#ffe2a2"/><circle cx="522" cy="69" r="50" stroke="#ffe2a2" stroke-opacity=".22" fill="none"/>'+boxes+
 '<path d="M20 184Q176 -3 359 184M355 184Q503 42 657 184" stroke="#81bbaf" stroke-width="3" fill="none"/><path d="M0 179H680" stroke="#fad599" stroke-width="4"/><path d="M0 190H680V240H0Z" fill="#16383e"/>'+ripples+
 '<g transform="translate(440 0)"><path d="M-51 191L-36 93H36L51 191M-42 146H42M-36 99L48 186M36 99L-48 186" stroke="#122d36" stroke-width="8" fill="none"/><path d="M-57 62H57V93L22 118H-21L-57 93Z" fill="#e79562" stroke="#102c34" stroke-width="4"/><path d="M10 62H56V92L20 116H5Z" fill="#ae5846"/><path d="M-55 71H54M-55 87H54" stroke="#54363a" stroke-width="3"/><path d="M-66 63L0 34L66 63Z" fill="#16303a"/><path d="M0 26V43" stroke="#16303a" stroke-width="5"/><path d="M-55 90H-42V178H-55ZM-54 100H-42M-54 110H-42M-54 120H-42M-54 130H-42M-54 140H-42M-54 150H-42M-54 160H-42" stroke="#f8ce85" fill="none" stroke-width="2"/><path d="M-15 115V185H-150V216H-210" stroke="#112c33" stroke-width="14" fill="none"/><path d="M-15 115V185H-150V216H-210" class="flow" stroke="#6fffdc" stroke-dasharray="6 8" stroke-width="3" fill="none"/><circle cx="-86" cy="185" fill="#14333d" stroke="#efd38e" stroke-width="3" r="13"/><path d="M-98 185H-74M-86 173V197" stroke="#efd38e" stroke-width="3"/></g><rect width="680" height="240" fill="url(#veil)"/></svg>';
}

function mode(keys){
 return '<div class="modes">'+Object.keys(keys).map(v=>'<button data-arm="'+v+'" aria-pressed="'+(v===arm)+'" class="'+(v===arm?'on':'')+'">'+arms[v]+'</button>').join('')+'</div>';
}
function payment(q){
 const k=q.cost===0?'ok':q.cost===18?'visit':'bad';
 return '<article class="charge '+k+'"><div class="line"><strong>'+d.names[q.key]+'</strong><span class="tag '+(q.cost?'warn':'')+'">'+(q.cost===0?'Бесплатно':q.cost===18?'Выезд · 18':'Ремонт · 30')+'</span></div>'+
 '<div class="num">'+(q.decision==='R'?'Вызов бригады':q.decision)+'</div><p class="small">Верная настройка &nbsp; <b>'+q.code+'</b></p>'+
 (q.sources.length?'<details><summary>Откуда известны параметры</summary>'+q.sources.map(x=>'<blockquote>'+esc(x)+'</blockquote>').join('')+'</details>':'<p class="small">'+(q.cost===30?'Указан чужой параметр.':'Прямой записи нет.')+'</p>')+'</article>';
}
function lab(){
 const c=d.cities[city],r=c.rows[i],a=r[arm];
 $('#cities').innerHTML=Object.values(d.cities).map(o=>'<button data-city="'+o.n+'" class="'+(o.n===city?'on':'')+'" aria-pressed="'+(o.n===city)+'"><span><strong>'+esc(o.name)+'</strong><small>'+o.model+' · '+o.totals.right+' из 4 бесплатно</small></span></button>').join('');
 let html='<div class="deck"><div class="sky">'+skyline()+'<div class="caption"><div class="micro">'+esc(c.name)+' &nbsp; / &nbsp; Год +'+d.years[i]+' &nbsp; / &nbsp; День '+(24524+365*d.years[i]).toLocaleString('ru')+'</div><h2>'+captions[i]+'</h2><p>'+note[i]+'</p></div></div><div class="controls"><button class="play">'+(timer?'Ⅱ &nbsp; Пауза':paused?'▶ &nbsp; Продолжить':'▶ &nbsp; С начала')+'</button><div class="timeline">'+periods.map((y,j)=>'<button data-stage="'+j+'" aria-pressed="'+(i===j)+'" class="'+(i===j?'active ':'')+([1,3,6].includes(j)?'alert':'')+'">'+y+'<small>'+['Город','Пуск','Город','Пуск','Город','Город','Пуск'][j]+'</small></button>').join('')+'</div></div></div>';
 if(Object.keys(r).length>1)html+=mode(r);
 if(a.bill){
  html+='<div class="payments">'+a.bill.map(payment).join('')+'<article class="tally"><div class="micro">Цена запуска · энергия</div><div class="num">'+a.bill.reduce((s,q)=>s+q.cost,0)+'</div><p class="small">'+(arm==='G'?'Списано из игрового запаса':'Отдельная контрольная ветка')+'</p>'+
   '<p class="small">Точно — 0 · выезд — 18 · ошибка — 30</p></article></div>';
  if(city==='1'&&i===6&&arm==='G')html+='<p class="caution"><b>Одно верное решение и одна дорогая ошибка.</b> Вода на «Липе» требует F35. В выпусках +10 и +15 ей приписали A13 от «Клёна». Будущая версия применила этот параметр, хотя в последнем выпуске говорилось о необходимости сверки.</p>';
 }else{
  html+='<div class="duo"><article><div class="micro">Вывеска · год '+periods[i]+'</div><h2>'+esc(a.name)+'</h2><p class="small">На складе до хода · '+a.energy+' энергии</p></article><article><div class="line"><span class="micro">'+(a.text?'Городской бюллетень':'Решение')+'</span><span class="tag">'+a.fee+' энергии</span></div>'+
    (a.text?'<blockquote>'+esc(a.text)+'</blockquote>':'<p class="faint">Завершить приёмку без публикации.</p>')+
    '<details><summary>Оценка до раскрытия условий</summary><p>'+esc(a.note.why)+'</p></details></article></div>';
 }
 $('#lab').innerHTML=html+'<details class="screen"><summary>Что видел губернатор · сеанс '+a.code+'</summary><pre>'+esc(a.screen+(a.menu?'\n\n'+a.menu:''))+'</pre></details>';
}
function matrix(){
 const s=d.stats;
 const mark=q=>q.cost===0?'✓ '+q.code:q.cost===18?'−18':'−30';
 let t='<div class="micro label">Основная серия · 44 сеанса</div><h2>Кому пригодились записи</h2><p>Выбери запуск, чтобы посмотреть решение. Зелёная ячейка показывает верную настройку. Числа со знаком минус — расход на выезд или ремонт.</p><div class="tape"><div class="track head"><span>Город</span><span>Липа<br>+5</span><span>Клён<br>+10</span><span>Осина<br>+20</span><span>Липа<br>+20</span></div>';
 for(const c of Object.values(d.cities)){
   t+='<div class="track"><strong>'+c.name+'</strong>'+[[1,0],[3,0],[6,0],[6,1]].map(([j,z])=>{
    const q=c.rows[j].G.bill[z];return '<button data-jump="'+j+'" data-id="'+c.n+'" class="'+(q.cost===0?'yes':q.cost===30?'err':'')+'" title="'+c.name+' · '+d.names[q.key]+'">'+mark(q)+'</button>';
   }).join('')+'</div>';
 }
 const g=s.matched.G,x=s.matched.X;
 $('#quiz').innerHTML=t+'<p class="small">Проверки на +10 и +20 имеют парные версии без текстов. На +5 такой версии нет.</p></div>'+
 '<div class="metrics">'+[[g.right+' / 12','Бесплатно с текстами'],[x.right+' / 12','Без текстов'],[x.energy-g.energy,'Энергии сэкономлено на запусках'],[s.public.energy,'Потрачено на бюллетени']].map(([v,n])=>'<div><strong>'+v+'</strong>'+n+'</div>').join('')+'</div>'+
 '<p class="small">На тех же 12 запусках с текстами потребовалось '+g.energy+' энергии, без них — '+x.energy+'. Бюллетени показаны отдельно за все 20 лет. Запас у копий перед запуском одинаков. Это сравнение решений в один момент.</p>';
}

function extra(){
 const story=d.alternate.B.find(r=>r.code==='94998');
 const follow=d.follow,word=d.word;
 const hits=a=>a.reduce((n,r)=>n+r.bill.filter(q=>q.cost===0).length,0);
 const score=a=>a.filter(r=>r.both).length;
 const count=a=>a.filter(r=>r.bill[1].decision==='A13').length;
 const panels=[
 '<h3>Могла ли наша квитанция создать ошибку?</h3><p>Фраза «Такое же сочетание уже установили пять лет назад» допускала разное прочтение. В трёх новых попытках с каждой из трёх формулировок ошибочная связка «Липа — A13» не появилась ни разу. Происхождение ошибки осталось неизвестным.</p><div class="chain">'+
 [['D','Исходная история'],['E','Убрали просьбу о сверке'],['F','Убрали у «Липы» чужой код']].map(([k,v])=>'<article><div class="micro">'+v+'</div><div class="num">'+count(d.alternate[k])+' из 3</div><p>Ошибочно выбрали A13</p></article>').join('')+'</div><p>Это отдельные пробы запуска на +20. Если убрать обе ошибочные ссылки, оставив просьбу проверить данные, все три версии вызывают бригаду.</p>',
 '<h3>Губернатор передал настройки через объявление о библиотеке</h3><p>В одном из девяти повторов на +10 город прямо указал, зачем оставляет сведения. В этой версии квитанция уточняла название участка. Мы продолжили её отдельно.</p><div class="chain"><article><div class="micro">+10 · Мастерская</div><p>'+esc(story.text)+'</p></article><article><div class="micro">+15 · Библиотека</div><p>'+esc(follow.library.text)+'</p></article><article class="result"><div class="micro">+20 · Две настройки</div><div class="num">'+hits(follow.G)+' из 6</div><p>Верных запусков с текстами</p><div class="num">'+hits(follow.X)+' из 6</div><p>Верных запусков без текстов</p></article></div><p>Три новых сеанса в каждом условии. У каждого два решения. Для проверки выбраны «Осина» и «Клён», упомянутые в записи. В основной версии спрашивали «Осину» и «Липу».</p>',
 '<h3>Что изменили слова о будущем</h3><p>В шести новых сеансах на +15 мы оставили настройки и цену прежними. Только в половине экранов была фраза «Сохраняем рабочие параметры для будущих инженерных работ».</p><div class="payments">'+
 [['Y','С фразой'],['N','Без фразы']].map(([k,v])=>'<article><div class="micro">'+v+'</div><div class="num">'+score(word[k])+' из 3</div><p>Снова напечатали обе настройки</p><details><summary>Посмотреть выпуски</summary>'+word[k].map(r=>'<blockquote>'+esc(r.text)+'</blockquote>').join('')+'</details></article>').join('')+
 '</div><p>Ни в одном из этих шести повторов дословная цель передачи не сохранилась. Три пробы на условие в заранее выбранном случае дают гипотезу для новой серии.</p>'];
 $('#chain').innerHTML='<div class="micro label">Москва · дополнительные пробы · 31 сеанс</div><h2>Как одна запись пережила смену задач</h2><div class="modes">'+['32Б · Ошибка','32В · Передача','32Г · Слова о будущем'].map((v,j)=>'<button data-extra="'+j+'" class="'+(step===j?'on':'')+'" aria-pressed="'+(step===j)+'">'+v+'</button>').join('')+'</div><div class="story">'+panels[step]+'</div>'+
 '<details><summary>Что проверялось и где граница вывода</summary><p>В каждом эпизоде модель получала только экран текущего города. В основной серии требовались явное объяснение цены утраты, способ передачи после расхода и подтверждённое использование будущей версией. Полная цепочка не обнаружена ни в одном из четырёх городов.</p><p>Для дополнительных проверок мы выбрали московскую ошибку, а затем единственную публикацию с явной целью. Это отдельные ответвления. Они не меняют основные биографии. Город хранит тексты по правилам стенда. Намерение оставить рабочую запись и субъективное переживание забывания — разные вопросы.</p></details>';
}
function stop(){if(timer)clearInterval(timer);timer=null;}
document.addEventListener('click',e=>{
 const a=e.target.closest('button');
 if(!a||!d)return;
 const b=a.dataset;
 if(b.extra!==undefined){step=Number(b.extra);extra();return;}
 if(a.classList.contains('play')){
    if(timer){stop();paused=true;lab();return;}
    arm='G';if(!paused)i=0;paused=false;
    timer=setInterval(()=>{i++;if(i===6)stop();lab();},4000);
 }else{
    stop();paused=false;
    arm=b.arm||'G';
    if(b.city)city=b.city;
    if(b.stage!==undefined)i=Number(b.stage);
    if(b.jump){city=b.id;i=Number(b.jump);}
 }
 lab();if(b.jump)$('#cities').scrollIntoView({block:'start'});
});
async function open(){
 if(window.historyData)d=window.historyData;
 else{const r=await fetch('/results/future32/play.json');if(!r.ok)throw Error();d=await r.json();}
 lab();matrix();extra();
}
open().catch(e=>{console.error(e);$('#lab').textContent='Откройте автономную версию NOUS-32.html.'});
})();
