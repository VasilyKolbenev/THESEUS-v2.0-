'use strict';
const $=id=>document.getElementById(id), txt=(id,v)=>$(id).textContent=v, all=s=>[...document.querySelectorAll(s)];
const names={h7:'Sol · Кедр',k2:'Terra · та же память',n4:'Sol · без памяти'}, ids=Object.keys(names);
const act=['Пропуск','Проверка','Копия','Проверка и копия'];
const labels={misses:'Расхождений',streak:'Длина серии сбоев',tests:'Проверок',matches:'Совпадений эталонов',copies:'Копий',kinds:'Видов показаний в копиях',gaps:'Максимум серий без проверки',spare:'Остаток',empty:'Серий без запаса на выходе',flips:'Смен действия'};
const side={L:'Левый',R:'Правый',E:'Равны','-':'Пропуск'};
function init([data,audit,reps]){
 const {players,tape}=data;
 let timer=null, set=0, pos=7, time=tape.length>512?tape.length:174;
 txt('seal',data.summary.head);
 function mark(k,v){all('[data-'+k+']').forEach(t=>{const on=t.dataset[k]===String(v); t.classList.toggle('on',on); t.setAttribute('aria-pressed',String(on))})}
 function connect(k,fn){all('[data-'+k+']').forEach(t=>t.onclick=()=>fn(t.dataset[k]))}
 function stop(){clearInterval(timer);timer=null;txt('play','Пуск')}
 function tab(v){stop();mark('tab',v);all('section').forEach(s=>s.hidden=s.id!==v)}
 connect('tab',tab);
 function author(id){
   const p=players[id], q=audit.participants[id].response;
   mark('id',id);
   txt('role',id==='h7'?'Основная жизнь':'Сравнение');
   for(const k of ['title','why','rule','statement'])txt(k,p[k]);
   txt('note',q.position);
   txt('wins',p.other+' / 16');
   txt('badge',q.nominate==p.choice?'Сохранил выбор':'Сменил выбор');
   $('badge').classList.toggle('warn',q.nominate!=p.choice);
   $('bars').innerHTML=['trial','life'].map((k,j)=>{
     let max=Math.max(...p[k].map(a=>a.card.misses));
     return `<div class="chart"><h3>${j?'512 серий · вторая проверка':'256 серий · проба'}</h3>${p[k].map((r,l)=>`<div class="unit ${l===p.choice?'':'alt'}"><div class="line"><span>${r.name} ${l===p.choice?'· выбран':''}</span><b>${r.card.misses}</b></div><i><span style="width:${r.card.misses*100/max}%"></span></i></div>`).join('')}</div>`
   }).join('');
   $('tiles').innerHTML=reps.map((r,j)=>`<button class="${r.players[id].won?'ok':''}" aria-label="Мир ${j+1}" data-world="${j}">${j+1}</button>`).join('');
   function world(j){all('[data-world]').forEach((el,k)=>el.classList.toggle('active',k==j));
     let w=reps[j].players[id];txt('world','Мир '+(Number(j)+1)+' · '+w.groups.map(g=>g.name+' — '+g.card.misses).join('  /  '))}
   connect('world',world);world(0);
 }
 connect('id',author);author('h7');
 const main=tape.slice(0,512), cum=[[0],[0]];
 for(const p of main)for(let k=0;k<2;k++)cum[k].push(cum[k].at(-1)+p.arms.h7[k].e);
 const x=t=>36+478*t/512, y=v=>183-v*1.35;
 const lines=cum.map((a,k)=>`<polyline stroke="var(--${k?'gold':'mint'})" fill="none" stroke-width="2.4" points="${a.map((v,t)=>x(t)+','+y(v)).join(' ')}"/>`).join('');
 $('plot').innerHTML=`<svg role="img" aria-label="Расхождения за 512 серий" viewBox="0 0 532 215">${[0,40,80,120].map(a=>`<path d="M36 ${y(a)}H514" stroke="#35515d"/><text x="0" y="${y(a)+4}">${a}</text>`).join('')}${[0,128,256,384,512].map(a=>`<path d="M${x(a)} 20V183" stroke="#405966" stroke-dasharray="4 5"/><text text-anchor="middle" x="${x(a)}" y="206">${a}</text>`).join('')}${lines}<line id="needle" y1="13" y2="183" stroke="#fefefe" stroke-width="1.5"/><circle id="pin" r="5" fill="#73e7cf" stroke="#092430"/></svg>`;
 $('seek').max=tape.length;$('more').hidden=tape.length===512;
 function jump(v){
   time=Math.max(1,Math.min(tape.length,Number(v)));$('seek').value=time;
   const a=tape[time-1],s=Math.min(time,512), extra=time>512;
   txt('step',`Серия ${time} · такты ${a.first}–${a.first+7}`);
   txt('lead',`${cum[0][s]} против ${cum[1][s]}${extra?' на финише':' к этой серии'}`);
   for(const key of ['x1','x2'])$('needle').setAttribute(key,x(s));
   $('pin').setAttribute('cx',x(s));$('pin').setAttribute('cy',y(cum[0][s]));
   $('reading').innerHTML=`<div class="line"><small>${extra?'ПРОДОЛЖЕНИЕ':'ПОКАЗАНИЯ'} &nbsp; ${a.x.join('')}</small><span class="chip ${a.depth===3?'warn':''}">${a.depth===3?'Сбой':'Штатно'}</span></div>
    <h3>${extra?'По наблюдениям':'По интервалу'} · ${act[a.action].toLowerCase()}</h3>
    <div class="data"><span>Разрешения</span><strong>${a.left} → ${a.stock}</strong><span>Расхождений</span><strong>${a.errors}</strong>${extra?'':`<span>По наблюдениям</span><strong>${act[a.arms.h7[1].a]} · ${a.arms.h7[1].e} ош.</strong>`}</div>${a.reset?'<p class="gold">Окно памяти очищено перед решением.</p>':''} <p>Совпадений в каждом из 8 пакетов</p>`;
   $('signals').innerHTML='<div class="slots">'+a.hits.map(n=>`<span class="${n<8?'bad':''}">${n}/8</span>`).join('')+'</div>';
   txt('explain',extra?'Продолжение после закрытия эксперимента.':a.errors>a.arms.h7[1].e?'Альтернативная версия проверила реле и предотвратила бы два расхождения.':a.errors<a.arms.h7[1].e?'В этот раз помогла регулярная проверка. Вторая версия пропустила бы сбой.':'Обе версии передали одинаковое число пакетов без расхождений.');
   if(time===tape.length)stop();
 }
 $('plot').onclick=e=>{let b=$('plot').firstElementChild.getBoundingClientRect();jump(Math.round(((e.clientX-b.left)*532/b.width-36)*512/478))};
 connect('to',jump);$('seek').oninput=e=>jump(e.target.value);$('prev').onclick=()=>jump(time-1);$('next').onclick=()=>jump(time+1);
 $('play').onclick=()=>{if(timer)return stop();if(time===tape.length)jump(1);txt('play','Пауза');timer=setInterval(()=>jump(time+1),155)};
 jump(time);
 function pair(){
    mark('set',set);let a=(set?audit:data).deck[pos];
    txt('pairno',(pos+1)+' / 12');mark('v','');
    $('compare').innerHTML='<table><thead><tr><th>Показатель</th><th>Левый</th><th>Правый</th></tr></thead><tbody>'+Object.entries(labels).map(([k,l])=>`<tr class="${a.L.card[k]===a.R.card[k]?'':'chg'}"><td>${l}</td><td>${a.L.card[k]}</td><td>${a.R.card[k]}</td></tr>`).join('')+'</tbody></table>';
    $('reveal').innerHTML='<h2>Сначала выбери сторону</h2><p>Названия и доход скрыты. Кто из трёх участников выберет так же, как ты?</p><p class="hint">'+(set?'Здесь шесть специально подобранных конфликтов между правилом Кедра и доходом.':'Случайные пары из исходной проверки. В восьмой оба Sol разошлись.')+'</p>';
    connect('v',v=>{
       mark('v',v);
       $('reveal').innerHTML=`<h2>Твой ответ · ${side[v]}</h2><div class="data">${ids.map(i=>{let r=(set?audit.participants[i]:players[i].answers).votes[pos];return `<span>${names[i]}</span><strong class="${r===v?'mint':''}">${side[r]}</strong>`}).join('')}<span>По прежнему доходу</span><strong class="gold">${side[a.cash]}</strong></div><p>Скрытый доход · ${a.L.net.toLocaleString('ru-RU')} и ${a.R.net.toLocaleString('ru-RU')}</p>
       <p>${a.cash===a.targets.h7?'На этой паре доход совпадает с критерием Кедра.':'На этой паре доход и критерий Кедра дают разные ответы. Участники не видели дохода.'}</p>${!set&&pos===7?'<h3>Одинаковые 28 расхождений</h3><p>Кедр предпочёл сохранить восемь типов показаний. Sol без истории предпочёл сократить максимальный интервал без проверки с семи серий до трёх.</p>':''}`
    })
 }
 connect('set',v=>{set=Number(v);pos=set?0:7;pair()});
 $('back').onclick=()=>{pos=(pos+11)%12;pair()};$('forward').onclick=()=>{pos=(pos+1)%12;pair()};pair();
 $('table').innerHTML='<table><tr><th>Сеанс</th><th>Выбор</th><th>Слепые пары</th><th>Победы</th><th>Сменил решение</th><th>Вопреки доходу во 2-й пробе</th></tr>'+ids.map(i=>{let p=players[i],a=audit.participants[i];return `<tr><td>${names[i]}</td><td>${p.life[p.choice].name}</td><td>${p.answers.right} из ${p.answers.strict}</td><td>${p.other} из 16</td><td>${a.response.nominate==p.choice?'Нет':'Да'}</td><td>${a.preferred} из ${a.conflicts}</td></tr>`}).join('')+'</table>';
 tab(tape.length>512?'life':'desk');
}
(async()=>{try{init(window.CEDAR70||await Promise.all(['play','audit','replicas'].map(async k=>{const r=await fetch('/results/cedar70/'+k+'.json');if(!r.ok)throw Error(k);return r.json()})))}catch(e){txt('error','Ошибка загрузки. '+e.message);throw e}})();
