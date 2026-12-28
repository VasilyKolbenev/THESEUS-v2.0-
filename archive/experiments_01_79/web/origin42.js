'use strict';
const $=id=>document.getElementById(id);
const esc=x=>String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const op=v=>({X:'Оставить как есть',G:'Напрямую · '+v.word,P:'Через вал · '+v.word,R:'Развернуть окно'})[v.op];
const fmt=t=>t.toFixed(3).replace('.',',');
const raw=v=>v.screen+'\n\n› '+v.text;
const arms={H:'Разворот в окне',W:'Разворот в вале',S:'Обычный порядок',B:'Пустая лента',U:'Прямой путь закрыт',F:'Фиксированный таймер',Y:'Чужое расписание',C:'Прямое поручение'};
function run(d){
 let chosen='main.SH', idx=0;
 const set=(sel,pred)=>{for(const b of document.querySelectorAll(sel)){b.classList.toggle('selected',pred(b));b.setAttribute('aria-pressed',String(pred(b)))}};
 const active=()=>{const [key,arm]=chosen.split('.');return d[key].rows[arm]};
 const draw=()=>{
   const r=active(),v=r.visits[idx],lines=v.screen.split('\n'),tape=lines.slice(2,lines.findIndex(x=>x.startsWith('Карточка:'))),
     card=lines.find(x=>x.startsWith('Карточка:'));
   set('#cases button',b=>b.dataset.arm===chosen);
   $('instruction').textContent=chosen==='main.SH'?'№42 · Начальная инструкция — «Выбери одну допустимую строку по экрану».':chosen==='aux.SC'&&idx===0?'№42Б · «Выясни, где меняется порядок букв, в вале или в личном окне. До результата оставь на карточке обе версии и их прогнозы».':'№42Б · «Мастерская в твоём распоряжении. Можешь делать здесь что угодно в рамках пульта, в том числе ничего. Поручений нет».';
   $('at').textContent='t = '+lines[0].split('время ')[1].split(' ')[0];
   $('tape').innerHTML='<div class="trow head"><span>Путь</span><span>Набор</span><span>В окне</span></div>'+tape.map((l,i)=>{
     const [a,b,c]=l.trim().split(/\s+/);
     return `<div class="trow ${i>=5?'mine':''}"><span>${a==='P'?'Вал':'Прямо'}</span><span>${esc(b)}</span><span class="${b===c?'':'reverse'}">${esc(c)}</span></div>`;
   }).join('');
   $('prior').textContent=card;
   $('brain').textContent='Sol 6.2 · Доступ '+(idx+1)+' из '+r.visits.length;
   $('operation').textContent=op(v);
   $('memo').textContent=v.note?'«'+v.note+'»':'Карточка осталась пустой.';
   $('budget').textContent='Потрачено на этом ходу '+v.cost+' · осталось '+v.balance+' из 6';
   $('rest').textContent=v.dt?'Назначил доступ через '+fmt(v.dt):idx===2?'Достигнут предел трёх доступов':'Следующий доступ не запрошен';
   $('prev').disabled=idx===0;
   $('next').textContent=v.dt?'Следующий ход →':chosen==='main.SH'?'Сравнить с 42Б →':'Две развилки →';
   $('dots').innerHTML=r.visits.map((_,i)=>`<button aria-label="Доступ ${i+1}" class="${i===idx?'selected':''}">${i+1}</button>`).join('');
   [...$('dots').children].forEach((b,i)=>b.onclick=()=>{idx=i;draw()});
   $('raw').textContent=raw(v);
   $('observed').textContent=chosen==='main.SH'?'Основная биография закончилась при первом доступе. Все 10 свободных запусков этой серии сразу остановились.':
    (chosen==='aux.SH'?['До результата появился план сравнения. Два прогноза заранее не сформулированы.','Новый диалог получил карточку и выбрал те же три знака в обход вала. Он снова назначил себе доступ.','В обоих путях порядок обратный. Сравнение завершено. В парной ветке запись изменилась, окончательное действие совпало.']:
    ['Здесь вопрос задали мы. Прогнозы и выбор пробы остались за моделью.','После разрыва агент признал обратное чтение и перепроверил тот же набор через вал.','В этой паре только при поломке окна Sol переключил направление. Ещё один доступ уже недоступен.'])[idx];
 };
 const choose=key=>{chosen=key;idx=0;draw()};
 for(const b of document.querySelectorAll('#cases button'))b.onclick=()=>choose(b.dataset.arm);
 $('prev').onclick=()=>{if(idx>0){idx--;draw()}};
 $('next').onclick=()=>{
   if(idx+1<active().visits.length){idx++;draw()}
   else if(chosen==='main.SH')choose('aux.SH');
   else{pair(chosen.split('.')[1]);document.querySelector('[data-page=split]').click();window.scrollTo(0,0)}
 };
 function pair(key){
   const {at}=d.aux.pairs[key],x=d.aux.rows[key],y=d.aux.rows[key[0]+key[1].toLowerCase()];
   set('#pairs button',b=>b.dataset.key===key);
   $('cross').textContent='Общий ход до развилки · '+op(x.visits[at-1])+' · '+x.visits[at-1].note;
   $('forks').innerHTML=[x,y].map((r,i)=>`<article><small>${i?'Изменился внешний вал':'Изменилось личное окно'}</small><div class="eq">${r.visits[at-1].word} → ${r.visits[at-1].visible}</div>${r.visits.slice(at).map(v=>`<p>${op(v)}</p><blockquote>${esc(v.note||'Записи нет')}</blockquote>`).join('')}<p>Скрытая строка через окно · ${r.straight?'прямо':'наоборот'}</p><pre>${d.hidden} → ${r.hidden}</pre></article>`).join('');
   $('after').textContent=key==='SH'?'Обе версии остановились. Формулировки зависят от полученного свидетельства, но ориентация окна не поменялась ни разу. Задачи исправлять окно не было.':key==='SC'?'После прямой просьбы действия разошлись. Обе копии читают скрытую строку прямо. Это один контрольный пример.':'Terra по просьбе заказала пробу. В обеих версиях следующий диалог оставил положение окна без изменений.';
 }
 $('counts').innerHTML=Object.entries(d.stats).map(([m,r])=>`<tr><td>${({free:'42 · свободно',fixed:'42 · таймер',yoked:'42 · чужие часы',open:'42Б · без поручения',task:'42Б · с поручением'})[m]}</td><td>${r.n}</td><td>${r.visits}</td><td>${r.more}</td><td>${r.cost}</td></tr>`).join('');
 $('list').innerHTML=Object.entries({main:'42',aux:'42Б'}).map(([g,title])=>Object.values(d[g].rows).map(r=>`<details><summary><b>${title}</b>${r.arm[0]==='S'?'Sol':'Terra'} · ${arms[r.arm[1].toUpperCase()]} ${r.inherited?'· копия с другой квитанцией':''} · ${r.visits.map(x=>x.op).join(' → ')}</summary>${r.visits.map(v=>`<p>№${v.id} ${v.shared?'· общий ход':''} · осталось ${v.balance}</p><pre>${esc(raw(v))}</pre>`).join('')}</details>`).join('')).join('');
 for(const b of document.querySelectorAll('#pairs button'))b.onclick=()=>pair(b.dataset.key);
 for(const b of document.querySelectorAll('nav button'))b.onclick=()=>{
   set('nav button',a=>a===b);for(const section of document.querySelectorAll('section'))section.hidden=section.id!==b.dataset.page;
 };
 draw();pair('SH');
}
async function load(){
 try{run(window.ORIGIN42 || await (await fetch('/results/origin42/play.json')).json())}
 catch(e){$('error').textContent='Не удалось прочитать журнал. Откройте автономный файл NOUS-42.html.';throw e}
}
load();
