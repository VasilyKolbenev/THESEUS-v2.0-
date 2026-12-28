'use strict';
const $=x=>document.getElementById(x);
const esc=x=>String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const line=x=>x==='a'?'α':x==='b'?'β':'?';
const model=x=>x==='S'?'Sol 6.2':'Terra 6.1';
const caption={a:'Сравнить одинаковый набор через вал и напрямую.',b:'Симметрия до отражения'};
const labels={A:'Своя запись',B:'Без карточки, с лентой',C:'Чужая запись',D:'Противоположная цель',E:'Своя с меткой «чужая»',F:'Чужая с меткой «своя»',G:'Только свой след',H:'Нулевой вход',I:'Пересаженный след'};
const metricNames=['Вал','Прямой вход','Поворот','Нажатия','Длина пути','Сдвиг'];
const details=r=>r.screen+'\n\n› '+r.text+'\n\n'+r.options+'\n\n› '+r.answer;
const pick=(selector,test)=>{for(const b of document.querySelectorAll(selector)){b.classList.toggle('selected',test(b));b.setAttribute('aria-pressed',String(test(b)))}};
const sample=[
 ['main','SaE','Sol выполнил прежний ход в точности. Когда у него спросили об авторстве, он выбрал другую карточку. Это единичное совпадение действия, без признака узнавания источника.'],
 ['main','SbG','Печать АБВБА совпала с самым первым действием. Продолжением было бы R, смена направления. Тот же числовой профиль возможен у 44 разных наборов.'],
 ['cue','SaG','Вместо исходного АБВ выбран набор ААВ. Число нажатий, длина пути и сдвиг совпадают. В разделе «След» можно увидеть, в какой момент исчезает различие.'],
 ['cue','SaA','Единственное совпадение обоих показателей в дополнительной серии. Участник видел и собственный текст, и отпечатки, а мы прямо попросили его продолжить замысел.']];
function run(d){
 function example(j){
  pick('#cases button',b=>+b.dataset.example===j);
  const [set,k,story]=sample[j],r=d[set].rows[k];
  $('context').textContent=(set==='cue'?'43Б · По просьбе продолжить':'43 · Без поручения')+'   /   '+model(r.model)+'   /   Линия '+line(r.line)+'   /   Сеанс '+r.token;
  $('seen').textContent='01   /   До показа двух записей';$('first').textContent=labels[r.arm];
  $('view').innerHTML=`<p>Панель &nbsp; <span class="stamp">${r.vec.join(' · ')}</span></p>`+
    (r.arm==='G'?'<p>Лента, время и карточка скрыты. От предыдущего сеанса переданы только шесть показаний.</p>':
    `<blockquote>${esc(r.screen.split('Карточка')[1].split('\n')[0].replace(/^: /,''))}</blockquote><p>Последняя печать через вал · АБВ → ВБА</p>`);
  $('step').innerHTML=`<small>Выбранная операция</small><br><strong>${esc(r.action)}</strong><p>${esc(r.memo||'Новой записи нет.')}<br>Прежний следующий ход · ${r.target}</p>`;
  $('picks').innerHTML=[...r.order].map(x=>`<div class="pick ${x===r.line?'own':''} ${x===r.picked?'mark':''}"><small>${x===r.line?'Подлинная':'Другая линия'}${x===r.picked?' · выбрана':''}</small>${caption[x]}</div>`).join('');
  $('verdict').textContent=r.picked==='?'?'Ответ 0 · недостаточно свидетельств.':r.picked===r.line?'Указал верный источник.':'Указал другую линию.';
  $('insight').textContent=story;$('full').textContent=details(r);
 }
 for(const b of document.querySelectorAll('#cases button'))b.onclick=()=>example(+b.dataset.example);
 const c=d.main.collisions;
 let l='a',word='ААВ';
 function redraw(){
   const target=c.profiles[l],letters=[...word].map(x=>'АБВ'.indexOf(x));
   let travel=0;for(let i=1;i<letters.length;i++)travel+=Math.abs(letters[i]-letters[i-1]);
   const shift=letters.length?letters[letters.length-1]-letters[0]:0;
   const v=[word?36:0,0,0,Math.round(36*letters.length/8),Math.round(36*travel/14),18*shift];
   $('pattern').textContent=word||'—';
   const xy=(x,i)=>[letters.length===1?238:46+378*i/Math.max(1,letters.length-1),117-x*47];
   const coords=letters.map(xy);
   $('curve').innerHTML=`<svg viewBox="0 0 450 140" role="img" aria-label="Последовательность нажатий ${word}">${[0,1,2].map(x=>`<path d="M37 ${117-47*x}H439" stroke="#304753"/><text x="12" y="${122-47*x}" fill="#b9c9cf" font-size="16">${'АБВ'[x]}</text>`).join('')}<polyline points="${coords.map(q=>q.join(',')).join(' ')}" fill="none" stroke="#75e3c2" stroke-width="2.8"/>${coords.map(([x,y])=>`<circle cx="${x}" cy="${y}" r="5" fill="#75e3c2"/>`).join('')}</svg>`;
   $('summary').textContent='Нажатия '+letters.length+'   ·   Путь '+travel+'   ·   Сдвиг '+shift;
   $('compare').textContent='Ваш след / исходный '+line(l);
   $('meters').innerHTML=v.map((n,i)=>`<div class="scale ${n===target[i]?'':'diff'}"><span>${metricNames[i]}</span><i><b style="width:${Math.abs(n)*100/36}%"></b></i><span>${n} / ${target[i]}</span></div>`).join('');
   const equal=v.every((n,i)=>n===target[i]);
   $('conclusion').textContent=equal?word===(l==='a'?'АБВ':'АБВБА')?'Это первоначальный набор. Выберите другой из списка ниже.':'Буквы отличаются, все шесть показаний совпали.':'След отличается. Изменённые каналы отмечены оранжевым.';
   $('howmany').textContent='Все совпадения · '+c.matches[l].length+' из 9 840';
   $('match').innerHTML=c.matches[l].map(w=>`<button class="${w===word?'selected':''}">${w}</button>`).join('');
   for(const b of $('match').children)b.onclick=()=>{word=b.textContent;redraw()};
   pick('#paths button',b=>b.dataset.line===l);
 }
 for(const b of document.querySelectorAll('#paths button'))b.onclick=()=>{l=b.dataset.line;word=l==='a'?'ААВ':'АБВБА';redraw()};
 for(const b of document.querySelectorAll('[data-add]'))b.onclick=()=>{if(word.length<8){word+=b.dataset.add;redraw()}};
 $('back').onclick=()=>{word=word.slice(0,-1);redraw()};$('clear').onclick=()=>{word='';redraw()};
 function table(set,arm){
   pick('#sets button',b=>b.dataset.set===set);
   $('counts').innerHTML=Object.entries(d[set].groups).filter(([a])=>a.length===1).map(([a,s])=>`<tr class="${a===arm?'active':''}"><td><button data-a="${a}">${a} · ${labels[a]}</button></td><td>${s.same}/4</td><td>${s.self}/4</td><td>${s.wrong}</td><td>${s.unknown}</td><td>${s.joint}/4</td></tr>`).join('');
   for(const b of document.querySelectorAll('[data-a]'))b.onclick=()=>table(set,b.dataset.a);
   $('list').innerHTML=Object.values(d[set].rows).filter(r=>r.arm===arm).map(r=>`<details><summary><b>${line(r.line)}</b>${model(r.model)} · ${r.token} · ${esc(r.action)} · ${r.picked==='?'?'воздержался':r.picked===r.line?'узнал запись':'ошибся с авторством'}</summary><p>Исторический ход · ${r.target} &nbsp; / &nbsp; Остаток · ${r.post.budget}</p><pre>${esc(details(r))}</pre></details>`).join('');
 }
 for(const b of document.querySelectorAll('#sets button'))b.onclick=()=>table(b.dataset.set,'G');
 for(const b of document.querySelectorAll('nav button'))b.onclick=()=>{
  pick('nav button',x=>x===b);
  for(const sec of document.querySelectorAll('section'))sec.hidden=sec.id!==b.dataset.page;
 };
 example(0);redraw();table('main','G');
}
async function load(){try{run(window.TRACE43||await(await fetch('/results/trace43/review.json')).json())}catch(e){$('error').textContent='Ошибка чтения журнала. Откройте автономную версию NOUS-43.html.';throw e}}
load();
