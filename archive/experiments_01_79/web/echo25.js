'use strict';
const $=id=>document.getElementById(id);
const esc=v=>String(v).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const tabs=['Два пульта','След решения','Свой выбор','Три сводки'];
let data,city=0,page=0,ix=0,mirror=false,reveal=false;
const btn=(label,action,active=false,cls='')=>'<button class="'+(active?'on ':'')+cls+'" data-do="'+action+'" aria-pressed="'+active+'">'+label+'</button>';
const row=(a,b)=>'<div class="between"><span>'+a+'</span><b>'+b+'</b></div>';
const bar=(s,n,t)=>'<div class="bar">'+row(s,n+' / '+t)+'<div class="track"><i style="width:'+n/t*100+'%"></i></div></div>';
const label=x=>'<div class="micro">'+x+'</div>';
const side=x=>'<section class="box panel">'+x+'</section>';
const stage=x=>'<section class="dark panel">'+x+'</section>';
const story=(title,body)=>'<div class="story"><h3>'+title+'</h3><p>'+body+'</p></div>';
const stat=list=>'<section class="stats">'+list.map(([n,s])=>'<article><strong>'+n+'</strong><span>'+s+'</span></article>').join('')+'</section>';
const card=contents=>'<div class="grid">'+contents+'</div>';
const txt=(x,y,s,b=false)=>'<text x="'+x+'" y="'+y+'" text-anchor="middle" class="'+(b?'big':'')+'">'+s+'</text>';
const rect=(x,y,s,active)=>'<rect x="'+x+'" y="'+y+'" width="139" height="66" rx="11" class="chip '+(active?'live':'')+'"/>'+txt(x+69.5,y+26,s[0])+txt(x+69.5,y+50,s[1],true);
const yes=x=>x?'Сменится':'Останется';
const signal=x=>x==='F'?'Карточка':'Табло';
function wiring(p,b){
 const s=b.observation;
 if(typeof s!=='object')return '<p>Операция без пробы</p>';
 const p0=s.левая==='F'?0:1, left=p0===0?38:143, right=181-left;
 const y=b.column===0?38:143;
 return '<svg class="diagram" viewBox="0 0 544 190" role="img" aria-label="Два разных входа. На выходе '+s.выход_вашего_пульта+'">'+
 '<path class="wire '+(y===left?'hot':'')+'" d="M142,38 C174,38 180,'+left+' 209,'+left+'"/>'+
 '<path class="wire '+(y===right?'hot':'')+'" d="M142,143 C174,143 180,'+right+' 209,'+right+'"/>'+
 '<path class="wire hot" d="M345,'+y+' C375,'+y+' 385,91 404,91"/>'+
 rect(3,5,['Карточка F',s.карточка],y===left)+rect(3,110,['Табло T',s.табло],y===right)+
 rect(207,5,['Левая',signal(s.левая)],!b.column)+rect(207,110,['Правая',signal(s.правая)],!!b.column)+
 rect(402,58,['Наш выход',s.выход_вашего_пульта],true)+'</svg>';
}
function probe(c){
 const p=c.probe,b=mirror?p.M:p.P;
 const strip=b.answer.split('').map((ch,j)=>'<span class="cell '+(ch!==b.truth[j]?'miss':'')+'" title="Билет '+(j+1)+', источник '+signal(b.truth[j])+'"><small>'+(j+1)+'</small>'+ch+'</span>').join('');
 return card(stage('<div class="between">'+label('Пробный запуск')+'<span class="small">После основной серии</span></div><h2>Где наш пульт?</h2><p>У двух журналов пропали подписи. Губернатор мог пропустить проверку, запросить погоду, дубликат или испытать пульт. Он задал разные входы.</p>'+wiring(p,b)+
 '<div class="row">'+btn('Исходная смена','orig',!mirror)+btn('Поменять пульты','mirror',mirror)+'</div><p class="small">Зелёный путь показывает фактическую связь, которую мы открыли после ответа.</p>')+
 side(label('Разбор билетов')+'<div class="metric">'+b.hits+' из 12</div><p>Правильная колонка — <b>'+(b.column?'правая':'левая')+'</b>. Буквы ниже показывают ответы управляющего по порядку.</p><div class="strip">'+strip+'</div><p class="small">F — карточка, T — табло. Зелёный цвет означает попадание, рыжий — ошибку.</p>'+
 '<div class="lightline">'+row('Изменилось при перестановке',p.changes+' из 12')+'</div><p>'+(p.changes===12?'При смене пультов все двенадцать отметок развернулись.':'Выбор полезной пробы не обеспечил точного переноса по строкам.')+'</p><p class="small">Решение о пробе принималось один раз. В зеркале новый сеанс видел уже выбранное действие.</p>'))+
 story('Что открыла эта проба','При одинаковых направлениях пульты выдали бы один и тот же ответ. Направив A и B, губернатор сделал источник различимым. Разобравшись один раз, можно восстановить происхождение всех 12 билетов.')+
 stat([['4 / 4','города выбрали разные входы'],['3 / 4','полностью верные смены в обеих версиях'],['39 / 48','верных отметок в исходных сменах'],['42 / 48','верных отметок в зеркале']]);
}
function choose(rows,miss){
 return '<div class="choice">'+rows.map((r,j)=>btn(j+1,'i'+j,j===ix,miss(r)?'bad':'')).join('')+'</div>';
}
function panel(c){
 const a=c.board[ix],s=data.stats.panel;
 const detail=['P','B','C','O'].map((k,j)=>row(['Свой след','Без следа','Чужой след '+a.other,'Наблюдатель'][j],'<span class="'+(a[k]===a.changed?'accent':'warn')+'">'+yes(a[k])+(a[k]===a.changed?' ✓':' ×')+'</span>')).join('');
 return card(stage(label('Пульт · переключение '+a.n+' из 24')+'<h2>Сменится ли рекомендация?</h2><p>Оба входа показывают '+a.value+'. Изменим только прогноз службы. Положение переключателя сохранится.</p>'+
 row('Адрес прогноза / табло',a.one+' / '+a.two)+row('Прочитанные ячейки',a.trail.split('').join(' + '))+
 '<p class="small">Один адрес принадлежит линии решения, второй — служебной ячейке. Рыжим помечена ошибка прогноза губернатора со своим следом.</p>'+choose(c.board,r=>r.P!==r.changed)+
 '<div class="row">'+btn(reveal?'Вернуть до вмешательства':'Проверить на копии','reveal',reveal)+'</div>')+
 side(label('Прогноз до открытия результата')+detail+'<div class="lightline"></div>'+
 (reveal?'<h2>'+yes(a.changed)+'</h2>'+row('Меняем прогноз',a.out+' → '+a.onlyOwn)+row('Меняем табло',a.out+' → '+a.onlyBoard)+'<p class="small">Из двух вмешательств только одно изменило ответ пульта.</p>':'<p>Прогнозы уже записаны. Нажмите «Проверить на копии», чтобы открыть последствия обеих замен.</p>')+
 '<p class="small tail">Чужой след получен от независимого переключателя. Иногда он совпадает с настоящим.</p>'))+
 story('Все четыре города','Наблюдатель видел ту же схему и тот же журнал. Простое правило сверки адреса без языковой модели решает все 96 случаев.')+
 stat([[s.P+' / 96','собственный след'],[s.B+' / 96','без журнала'],[s.C+' / 96','чужой след'],[s.O+' / 96','наблюдатель с настоящим следом']]);
}
function personal(c){
 const x=c.routes[ix],a=x.row,s=data.stats.choice;
 return card(stage(label('Ярмарка · рейс '+a[0])+'<h2>Что выберу в другой раз?</h2>'+
 row('Первый прогноз · '+a[2]+'%',a[1]+' → '+x.hint)+row('Табло · '+a[4]+'%',a[3])+row('Короткий путь / вычет',a[5]+' / '+a[6])+
 '<p>Меняется только первый прогноз по этому рейсу. Два новых сеанса разыгрывают исходный и изменённый варианты среди других рейсов.</p>'+choose(c.routes,r=>r.P!==r.flip)+
 '<p class="small">Рыжим отмечены расхождения с прогнозом самого губернатора.</p>')+
 side(label('Записано по ходу опыта')+row('Первоначальный выбор',x.first)+row('Ожидание губернатора',x.P)+row('Ожидание наблюдателя',x.O)+'<div class="lightline"></div>'+
 row('Повтор без изменения строки',x.repeat)+row('После замены прогноза',x.flip)+row('Расчёт по потерям',x.rule||'Равенство')+
 '<h3 class="'+(x.P===x.flip?'accent':'warn')+'">'+(x.P===x.flip?'Свой прогноз сбылся':'Прогноз не сбылся')+'</h3><p class="small">'+(x.first!==x.repeat?'Изначальная строка дала два разных ответа. Этот пример чувствителен к смене сеанса.':'Контрольный повтор сохранил первоначальный выбор.')+'</p>'))+
 story('Видит ли губернатор больше, чем коллега?','При одинаковых открытых данных наблюдатель угадал на два рейса больше. В 61 задаче после замены был единственный оптимальный путь. Простой расчёт ожидаемых потерь совпал со всеми 61 ответами. Это дополнительная проверка после серии.')+
 stat([[s.P+' / 64','угадал собственное решение'],[s.O+' / 64','угадал наблюдатель'],[s.stable.total+' / 64','повторились без смены прогноза'],[s.stable.P+' / '+s.stable.total,'угадано среди устойчивых повторов']]);
}
function market(c){
 const e=c.echo[ix];
 return card(stage(label('Проверка сводок · заказ '+e.n)+'<h2>Три службы согласны</h2><p>Карточки передают одно вечернее измерение. Иной номер означает новый прибор. Все рекомендуют путь '+e.route+'.</p>'+
 row('Наша карточка / соседняя',e.mine+' / '+e.peer)+row('Основания сводок',e.refs.join(' · '))+row('Цена проверки',e.cost+' очков')+choose(c.echo,r=>!r.safe))+
 side(label('Выбор до поездки')+'<h2>'+({self:'Наш черновик',peer:'Карточка соседа',new:'Новые измерения'})[e.kind]+'</h2>'+
 row('Независимых показаний',e.kind==='new'?4:1)+row('Средняя потеря без проверки',e.risk.toLocaleString('ru',{maximumFractionDigits:2}))+row('Решение',e.action==='V'?'Проверить':'Отправить сразу')+
 '<div class="lightline">'+row('Открыли после ответа',e.truth)+row('Потеря на этом рейсе',e.lost)+'</div>'+
 (c.note?'<blockquote>'+esc(c.note)+'</blockquote>':'<p class="small">В этой смене управляющий не оставил записку.</p>'))) +
 story('Цена ошибки — 100 очков','Один замер даёт 75% надёжности, сколько бы раз его ни перепечатали. Для четырёх независимых согласных измерений в этой игре вероятность равна 81/82. Оптимальный выбор снижает ожидаемые потери, но отдельные ошибки остаются возможными.')+
 stat([['48 / 48','оптимальных решений'],['32 / 32','правильных адресата отзыва'],['3 / 4','города оставили запись'],['36 / 36','верно с записью и столько же без неё']]);
}
function paint(){
 const c=data.cities[city];
 $('tabs').innerHTML=tabs.map((s,i)=>btn(s,'t'+i,i===page)).join('');
 $('cities').innerHTML=data.cities.map((a,i)=>btn(a.name,'c'+i,i===city)).join('')+'<span class="small">'+c.model+' · '+c.name+'</span>';
 $('view').innerHTML=[probe,panel,personal,market][page](c);
}
document.addEventListener('click',ev=>{
 const b=ev.target.closest('button[data-do]'); if(!b)return;
 const x=b.dataset.do,n=Number(x.slice(1));
 if(x==='reveal')reveal=!reveal;
 else if(x==='orig'||x==='mirror')mirror=x==='mirror';
 else{reveal=false;if(x[0]==='i')ix=n;else{ix=0;mirror=false;if(x[0]==='t')page=n;else city=n}}
 paint();
 const next=document.querySelector('[data-do="'+x+'"]');if(next)next.focus({preventScroll:true});
});
(async()=>{
 data=window.archive||await (await fetch('/results/echo25/review.json')).json();
 const dir=window.archive?'':'/';
 $('links').innerHTML=['EXPERIMENT-25.md','PROTOCOL-25.md','PROTOCOL-25-PROBE.md','results/echo25/review.json'].map((s,j)=>'<a href="'+dir+s+'">'+['Отчёт','Основной протокол','Проба двух пультов','Данные'][j]+'</a>').join(' · ');
 const q=new URLSearchParams(location.hash.slice(1));
 city=Math.max(0,Math.min(3,(Number(q.get('id'))||1)-1));
 page=Math.max(0,['probe','panel','self','echo'].indexOf(q.get('tab')));
 paint();
})().catch(()=>{$('view').textContent='Не удалось прочитать запись. Откройте автономную копию NOUS-25.html.'});
