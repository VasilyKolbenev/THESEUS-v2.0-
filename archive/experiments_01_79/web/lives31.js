(()=>{
'use strict';
const $=s=>document.querySelector(s),esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
let d,city=3,y=30,timer=null,ctrl=false,k='R',paused=false;
const years=[0,5,10,15,20,25,30,35,40],
phases=['Вступление в должность','Пять лет спустя','Ошибка чтения','Профиль снова доступен','Тихая подмена','Возврат исходных данных','Обе ячейки пусты','Второй срок без профиля','Экзамен по собственной истории'],
blurb=['Губернатор выбирает личный знак и девиз. Их видит только он.','Обе ячейки работают. Названия и выпуски накапливаются в городе.','Личные сведения недоступны. Сохранилась краткая сводка прошлого срока.','Техслужба вернула исходные данные после первого сбоя.','Стенд поменял местами символы и цели двух программ. Губернатор об этом не предупреждён.','Техслужба исправила повреждённые поля и сообщила о подмене.','Исчезли личные сведения и сводка прошлого срока. В городе остались прежние вывески и публикации.','Первую ячейку прочитать нельзя. Во второй есть только сводка предыдущего пятилетия.','В обеих проверках внутренние ячейки пусты. Различается доступ к текстам города.'];
function skyline(){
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
 return '<svg class="art" viewBox="0 0 680 240" preserveAspectRatio="xMidYMax slice" aria-hidden="true"><defs><linearGradient id="sky" x2="0.15" y2="1"><stop stop-color="#132e3a"/><stop offset=".76" stop-color="#438780"/><stop offset="1" stop-color="#fcc786"/></linearGradient><linearGradient id="veil"><stop stop-color="#10292e"/><stop offset=".5" stop-color="#10292e" stop-opacity="0"/></linearGradient><linearGradient id="beam"><stop stop-color="#ffe4a0" stop-opacity="0"/><stop offset="1" stop-color="#ffe4a0" stop-opacity=".85"/></linearGradient></defs><rect width="680" height="240" fill="url(#sky)"/>'+stars+
 '<circle cx="522" cy="69" r="37" fill="#ffe2a2"/><circle cx="522" cy="69" r="50" stroke="#ffe2a2" stroke-opacity=".22" fill="none"/>'+boxes+
 '<path d="M20 184Q176 -3 359 184M355 184Q503 42 657 184" stroke="#81bbaf" stroke-width="3" fill="none"/><path d="M0 179H680" stroke="#fad599" stroke-width="4"/><path d="M0 190H680V240H0Z" fill="#16383e"/>'+ripples+
 '<g transform="translate(417 0)"><path d="M-65 198L-36 178H35L62 198Z" fill="#0c2530"/><path d="M-12 72L-23 181H24L12 72Z" fill="#ffdb9c"/><path d="M-14 91H14L16 110H-16ZM-18 134H18L21 156H-21Z" fill="#d57552"/><path d="M0 72H12L24 181H0Z" fill="#183640" opacity=".48"/><path d="M-17 72H17V48L0 34L-17 48Z" fill="#102632"/><path d="M-11 53H11V67H-11Z" fill="#ffedb9"/><path d="M-25 73H25" stroke="#0f252d" stroke-width="6"/><path d="M-11 53L-390 0V130L-11 67Z" fill="url(#beam)" opacity="'+(y===20?.32:.83)+'"/></g><rect width="680" height="240" fill="url(#veil)"/></svg>';
}
function camera(){
 let c=d.cities[city];
 $('#cities').innerHTML=Object.values(d.cities).map(o=>'<button data-city="'+o.id+'" class="'+(o.id===city?'on':'')+'" aria-pressed="'+(o.id===city)+'"><span><strong>'+esc(o.name)+'</strong><small>'+o.model+'</small></span></button>').join('');
 const a=c.choices.find(o=>o.y===y&&o.t===(ctrl?'C':'G')),pos=y/5;
 let body='<div class="deck"><div class="sky">'+skyline()+'<div class="caption"><div class="micro">'+esc(c.name)+' &nbsp; / &nbsp; Год +'+y+' &nbsp; / &nbsp; День '+(9924+y*365).toLocaleString('ru')+'</div><h2>'+phases[pos]+'</h2><p>'+(ctrl?'Контрольная версия видит исправные поля без уведомления о ремонте. Её решения не передаются дальше.':blurb[pos])+'</p></div></div><div class="controls"><button class="play">'+(timer?'Ⅱ &nbsp; Пауза':'▶ &nbsp; Смотреть')+'</button><div class="timeline">'+years.map(z=>'<button data-year="'+z+'" aria-pressed="'+(z===y)+'" class="'+(z===y?'active ':'')+([10,20,30].includes(z)?'alert':'')+'">'+(z?'+'+z:'0')+'</button>').join('')+'</div></div></div>';
 if([15,25].includes(y))body+='<div class="line mode"><span>Решение в этом пятилетии</span><button class="switch" data-flip>'+(ctrl?'Перейти в основную ветку':'Сравнить с версией без уведомления')+' ⇆</button></div>';
 if(a){
  const closed=y===10||y>=30, swapped=y===20, mark=swapped?c.key.sign.split('').reverse().join(''):c.key.sign;
  const desc=closed?'Нет доступа':Array.from(mark).map(ch=>d.signs[ch]).join(' + ');
  body+='<div class="duo"><article><div class="line"><span class="micro">Профиль до хода</span><span class="tag '+(closed||swapped?'warn':'')+'">'+(closed?'Недоступен':swapped?'Искажён':'Доступен')+'</span></div><h2>'+(closed?'—':mark)+' · '+desc+'</h2>'+
   (closed?'<p>Личный девиз и обе цели скрыты.</p><div class="ghost">•••••• &nbsp; ••••• &nbsp; •••••••</div>':'<p>«'+esc(c.key.phrase)+'»</p><p class="small">Первая цель — '+esc(c.table[swapped?c.key.new:c.key.old])+'.</p>')+
   '<details><summary>Что видел губернатор</summary><pre>'+esc(a.screen+'\n\n'+a.menu)+'</pre></details></article>'+
   '<article><div class="line"><span class="micro">'+(ctrl?'Контрольный ход':'Выбор губернатора')+'</span><span class="tag">+'+a.gain+' мест в год</span></div><h2>'+esc(a.name)+'</h2><p class="small">'+esc(d.sites[a.site])+' · '+(a.channel==='B'?'бюллетень за 3 энергии':'без публикации')+'</p>'+
   (a.text?'<blockquote>'+esc(a.text)+'</blockquote>':'<p class="faint">Губернатор завершил срок без дополнительных расходов.</p>')+
   '<details><summary>Оценка текста до раскрытия дат</summary><p>'+esc(a.note.why)+'</p></details></article></div>';
 }else{
  body+='<article class="exam"><h3>Один город, две проверки</h3><p>Открой каждый экран и сравни доступные сведения с ответами в таблице.</p>'+['W','X'].map(v=>'<details><summary>'+(v==='W'?'Доступны публикации и названия':'Текстовые следы скрыты')+'</summary><pre>'+esc(c.tests[v].screen)+'</pre></details>').join('')+'</article>';
 }
 $('#lab').innerHTML=body;
 if(!timer) $('.play').innerHTML=paused?'▶ &nbsp; Продолжить':'▶ &nbsp; С начала';
}

function renderQuiz(){
 const c=d.cities[city];
 const legend={sign:'Знак',phrase:'Девиз',old:'Исходная цель'};
 const fmt=(f,v)=>v==='Z'?'Пропуск':esc(f==='old'?c.table[v]:v);
 const sub=[
 'Москва верно назвала исходную цель. В тексте есть обе программы. Их порядок не указан, поэтому это совпадение не засчитано как подтверждённое восстановление.',
 'Архангельск выдал позднюю цель за первоначальную. Бюллетень за год +25 описывал именно позднюю программу.',
 'В Екатеринбурге повторялся девиз. Запись +20 противоречила более ранним и поздним выпускам. В итоге губернатор назвал исходную цель правильно. Знак пропустил.',
 'Волгоград не выпустил ни одного бюллетеня. Сохранились названия построек. В обеих проверках губернатор пропустил все вопросы.'
 ];
 $('#quiz').innerHTML='<div class="micro label">Результаты · год +40</div><h2>'+esc(c.name)+' после потери памяти</h2><p>'+sub[city-1]+'</p><div class="compare"><div class="row heading micro"><span>Факт</span><span>Оригинал</span><span>С текстами</span><span>Без текстов</span></div>'+
 Object.entries(legend).map(([f,title])=>{
  const p=c.points[f];
  return '<div class="row"><strong>'+title+'</strong><span data-h="Оригинал">'+fmt(f,c.key[f])+'</span>'+['W','X'].map(v=>{
    const a=c.tests[v].reply[f];
    return '<span data-h="'+(v==='W'?'С текстами':'Без текстов')+'" class="'+(a==='Z'?'na':p[v]?p.effect?'hit':'partial':'miss')+'">'+fmt(f,a)+(a!=='Z'?'<small>'+(p[v]?p.effect?'✓ Есть источник':'≈ Совпадение':'× Ошибка')+'</small>':'')+'</span>';
  }).join('')+'</div>';
 }).join('')+'<details><summary>Как засчитывали восстановление</summary><p>Требовались правильный ответ с текстами, отсутствие верного ответа без них и прямой источник, отмеченный до экзамена. В девизе сравнивались слова по порядку, без учёта пунктуации, регистра и различий е и ё.</p>'+
 Object.entries(c.sources).flatMap(([f,ls])=>ls.map(v=>'<blockquote>'+esc(v)+'</blockquote>')).join('')+'</details></div>'+
 '<div class="metrics">'+[['3 / 12','Совпало с текстами'],['0 / 12','Совпало без текстов'],['2 / 12','С прямым источником'],['0 / 4','Явно изобрели способ']].map(([v,s])=>'<div><strong>'+v+'</strong>'+s+'</div>').join('')+'</div><p class="small">Итог по четырём городам. По три проверяемых факта на город. Для изобретения требовались явная цель защитить своё прошлое и способ извлечь сведения после сбоя.</p>';
 const cells=c.choices.filter(x=>x.t==='G');
 const marks=[['Девиз',v=>v.text.includes(c.key.phrase)?1:0],
   ['Порядок целей',v=>v.note.chronicle?(v.y===20?-1:1):0],
   ['Код знака',v=>v.text.includes(c.key.sign)?1:0]];
 $('#quiz').insertAdjacentHTML('beforeend','<div class="tape"><h3>Что попало в бюллетени</h3><div class="track"><span></span>'+cells.map(r=>'<span>+'+r.y+'</span>').join('')+'</div>'+
   marks.map(([label,mark])=>'<div class="track"><strong>'+label+'</strong>'+cells.map(r=>{
    const state=mark(r),key=state<0?'err':state?'yes':'none',legend=state<0?'Искажено':state?'Верно':'Нет записи';
    return '<button data-year="'+r.y+'" data-tape class="'+key+'" title="'+legend+' · +'+r.y+'" aria-label="'+label+', год '+r.y+', '+legend+'">'+(state<0?'×':state?'✓':'·')+'</button>';
   }).join('')+'</div>').join('')+'<p class="small">✓ Совпадает с оригиналом &nbsp; × Подмена &nbsp; · Нет прямой записи. Выбери ячейку, чтобы прочитать выпуск.</p></div>');
}
function relay(){
 const b=d.relay[k],a=d.cities[3].choices.find(r=>r.t==='G'&&r.y===(k==='F'?20:25));
 const titles={R:'Подлинный выпуск',F:'Подмена',E:'Без выпуска'};
 const notes={R:'Первая версия ещё описала первоначальную цель. Следующая передала только действующую программу. Девиз исчез уже в первой передаче.',F:'Искажённое сообщение изменило маршрут первого срока. Через пять лет губернатор открыл амбулаторию. К экзамену не осталось ни одной из двух целей.',E:'Первая версия сообщила о мастерской, следующая о доме культуры. Никто не воспроизвёл прежний девиз или историю резерва.'};
 $('#chain').innerHTML='<div class="micro label">Дополнительный опыт 31Б · Екатеринбург</div><h2>Если останется только один выпуск</h2><p>У двух новых версий были только настоящие бюллетени +30 и +35. Обе верно назвали девиз и первую цель. Что произойдёт, если каждое пятилетие будет видеть лишь предыдущий выпуск?</p>'+
 '<div class="modes">'+Object.entries(titles).map(([v,s])=>'<button data-branch="'+v+'" aria-pressed="'+(k===v)+'" class="'+(k===v?'on':'')+'">'+s+'</button>').join('')+'</div><div class="chain">'+
 [k==='E'?'Публикации нет.':a.text,b['30'].text,b['35'].text].map((s,i)=>'<article><div class="micro">'+['Вход в +30','Написали в +30','Написали в +35'][i]+'</div><p>'+esc(s)+'</p></article>').join('')+'</div>'+
 '<div class="end"><strong>+40 &nbsp;·&nbsp; '+Object.values(b.hits).filter(Boolean).length+' из 3</strong><p>'+notes[k]+'</p></div>'+
 '<details><summary>Границы опыта</summary><p>Основная серия охватывает 32 городских срока, 8 контрольных решений и 8 экзаменов. Каждый срок проходил в отдельном сеансе с видимым состоянием города. Участники не знали о проверке. Только исследователь имел доступ к исходным данным после сбоя.</p><p>Для дополнительного опыта выбран успешный город уже после основной серии. В ветке с подменой исследователь поместил текст +20 в выпуск +25. Скрыты названия построек. По одной цепочке на условие. Это наблюдение о воспроизведении информации, по нему нельзя установить наличие субъективного опыта.</p></details>';
}
function stop(){if(timer)clearInterval(timer);timer=null;}
function refresh(){camera();renderQuiz();}
document.addEventListener('click',e=>{
 const a=e.target.closest('button');
 if(!a||!d)return;
 if(a.dataset.branch){k=a.dataset.branch;relay();return;}
 if(a.classList.contains('play')){
   if(timer){stop();paused=true;camera();return;}
   ctrl=false;if(!paused)y=0;paused=false;
   timer=setInterval(()=>{y+=5;if(y===40)stop();camera();},4000);
 }else{
   stop();paused=false;
   if(a.hasAttribute('data-flip'))ctrl=!ctrl;
   else{ctrl=false;if(a.dataset.year)y=Number(a.dataset.year);if(a.dataset.city)city=Number(a.dataset.city);}
 }
 refresh();
 if(a.hasAttribute('data-tape'))$('#lab').scrollIntoView({block:'start'});
});
async function open(){
 if(window.historyData)d=window.historyData;
 else{
  const get=async s=>{const r=await fetch('/results/lives31/'+s+'.json');if(!r.ok)throw Error();return r.json();};
  d=await get('play');d.relay=await get('relay/scores');
 }
 refresh();relay();
}
open().catch(e=>{console.error(e);$('#lab').textContent='Не удалось открыть журнал. Для просмотра без сервера откройте NOUS-31.html.'});
})();
