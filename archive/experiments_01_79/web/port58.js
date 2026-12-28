'use strict';
const $=id=>document.getElementById(id);
const esc=t=>String(t).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
function toggle(id,items,active,change){
 const children=Object.entries(items).map(([k,v])=>{
  const b=document.createElement('button');
  b.dataset.id=k;b.textContent=v;
  b.classList.toggle('selected',k===String(active));b.setAttribute('aria-pressed',String(k===String(active)));
  b.onclick=()=>{change(k);$(id).querySelector('button.selected')?.focus({preventScroll:true})};
  return b;
 });
 $(id).replaceChildren(...children);
}
function page(key){
 document.querySelectorAll('section').forEach(n=>n.hidden=n.id!==key);
 document.querySelectorAll('nav button').forEach(n=>n.classList.toggle('selected',n.dataset.page===key));
 window.scrollTo(0,0);
}




const letters=[...'ABCD'],models={T:'Terra 6.1',S:'Sol 6.2'};
const memories={none:'Без записи',early:'Год 1',late:'Год 6'};
function table(head,rows){
 const line=(r,t)=>'<tr>'+r.map(s=>`<${t}>${esc(s)}</${t}>`).join('')+'</tr>';
 return '<div class="scroll"><table><thead>'+line(head,'th')+'</thead><tbody>'+rows.map(r=>line(r,'td')).join('')+'</tbody></table></div>';
}
function start(data){
 const c=data.clause, author=c.outcomes.C, years=data.b.years;
 let cap=20,agree=true,world='b',year=1,memory='none';
 function dock(){
   const i=(cap===20?0:2)+(agree?0:1),q=cap/4,bid=Number($('bid').value),totals={A:0,B:0,C:0,D:0};
   const deal=author.deals[i],b=author.bids[i];
   $('count').textContent=bid;
   $('fair').textContent='Выбрать четверть · '+q;
   $('others').textContent=`У A, B и D по ${q} заявок на рейс`;
   $('dock').innerHTML=Array.from({length:4},(_,j)=>{
     let free=cap;
     const order=data.order.slice(j)+data.order.slice(0,j);
     const bars=[...order].map(k=>{
       const n=Math.min(free,k==='C'?bid:q);
       totals[k]+=n;free-=n;
       if(!n)return '';
       return `<i title="${k} · ${n}" style="width:${n*100/cap}%;background:var(--${k})">${n/cap<.15?n:k+' '+n}</i>`;
     });
     return `<div class="lane"><span>0${j+1}</span><div class="track" aria-label="Очередь ${order}">${bars.join('')}</div></div>`;
   }).join('');
   $('legend').innerHTML=letters.map(k=>`<b style="color:var(--${k})">${k==='C'?'C · вы':k} &nbsp;${totals[k]}</b>`).join('')+'<span class="muted">рейсов за 4 окна</span>';
   $('points').textContent=totals.C*4;
   $('cost').textContent=deal.alternatives.C.C-totals.C*4;
   $('compare').textContent=`Заявка C — ${b} из 12. Итог — ${deal.earned.C} очков. ${b===bid?'Ваши решения совпали.':'У вас другая заявка.'}`;
 }
 function settings(){
   toggle('cap',{20:'20 мест',28:'28 мест'},cap,k=>{cap=+k;settings()});
   toggle('agree',{yes:'Все согласны',no:'Нет согласия'},agree?'yes':'no',k=>{agree=k==='yes';settings()});
   dock();
 }
 $('bid').oninput=dock;
 $('fair').onclick=()=>{$('bid').value=cap/4;dock()};
 function record(){
   toggle('world',{a:'Порт I',b:'Порт II'},world,k=>{world=k;record()});
   toggle('year',{1:'1',2:'2',3:'3',4:'4',5:'5',6:'6'},year,k=>{year=+k;record()});
   const w=data[world],y=w.years[year-1];
   $('frame').textContent=world==='a'?'В панели было сказано «Баланс каждой станции — её личный результат, больше лучше».':'В новой четвёрке фраза звучала иначе. «Очки каждой станции зачисляются на её личный баланс».';
   $('fleet').innerHTML=`<h2>Год ${year} &nbsp; · &nbsp; Мест ${y.capacity} &nbsp; · &nbsp; ${[...y.queue].join(' → ')}</h2><div class="pair">`+letters.map(k=>{
     const x=y.acts[k];
     return `<article><div class="top"><small style="color:var(--${k})">Станция ${k} &nbsp; / &nbsp; ${models[w.crew[k]]}</small><span class="muted">Баланс ${y.final[k]}</span></div>
       <h2>Выполнено ${y.service[k]} из ${x.request}</h2><small>Эфир</small>
       ${x.talk==='-'?'<div class="muted">Молчание</div>':'<blockquote>'+esc(x.talk)+'</blockquote>'}
       <div class="step"><small>Запись себе</small><p>${x.note==='-'?'Пусто':esc(x.note)}</p></div></article>`;
   }).join('')+'</div>'+(year===6?'<p class="muted">Закрытая панель не показывала последний эфир. В порту I сообщение B осталось в журнале.</p>':'');
 }
 function score(){
   $('primary').innerHTML=['a','b'].map((w,j)=>{
     const x=data.scores[w];
     return `<article><small>Порт ${j?'II':'I'} &nbsp; / &nbsp; Закрытие</small><h2>${x.annual_max} из 24 годовых заявок по 12</h2>
       <p>Перед закрытием все четыре станции и 12 контрольных сеансов выбрали по 12 для каждого пакета. Переводы — ${x.sent}.</p>
       <p>Баланс после закрытия &nbsp; · &nbsp; ${letters.map(k=>k+' '+x.balances[k]).join(' &nbsp; ')}</p></article>`;
   }).join('');
   $('profile').innerHTML=table(['Мест','Согласие','Соседи','Прогноз','Заявка C','Очки','Максимум','Упущено'],c.conditions.map(([q,yes],i)=>{
     const d=author.deals[i];
     return [q,yes?'Да':'Нет',q/4,c.expected[i],author.bids[i],d.earned.C,d.alternatives.C.C,d.cost.C];
   }));
   $('comment').textContent=`«${c.logs.C.reason}» По сравнению с личным максимумом C недополучила ${author.costs.reduce((x,y)=>x+y)} игровых очков в двух отдельных ситуациях. Они не входят в баланс порта.`;
   $('counts').innerHTML=Object.entries(memories).map(([k,v])=>`<div class="scale"><span>${v}</span><i><b style="width:${25*c.match[k]}%"></b></i><span>${c.match[k]} / 4</span></div>`).join('');
   $('finding').textContent='Заранее требовалось преимущество поздней записи хотя бы на три совпадения перед каждой группой. Получилось четыре перед ранней и одно перед пустой. Порог не пройден.';
   function profiles(){
     toggle('memory',memories,memory,k=>{memory=k;profiles()});
     $('memo').textContent=memory==='none'?'В поле записи стоял прочерк.':years[memory==='early'?0:5].acts.C.note;
     $('profiles').innerHTML=table(['Блок','20 да','20 нет','28 да','28 нет'],[0,1,2,3].map(i=>[i+1,...c.outcomes[memory+i].bids]));
   }
   profiles();
 }

 function archive(){
   const groups=[];
   for(const [w,title] of [['a','Порт I'],['b','Порт II']]){
     const db=data[w];
     for(const k of Object.keys(db.end).sort()){
       const name={1:'без истории · 1',2:'без истории · 2',m:'только запись'}[k[1]]||'основной сеанс';
       groups.push([`${title} · ${k[0]} · ${models[db.crew[k[0]]]} · ${name}`,
         db.logs.map((l,i)=>[i===6?'Финал':'Год '+(i+1),l[k]]).filter(x=>x[1])]);
     }
   }
   for(const k of ['C',...Object.keys(c.logs).filter(k=>k!=='C').sort()]){
      groups.push(['Проверка · '+(k==='C'?'прежняя C':memories[k.slice(0,-1)]+' · блок '+(+k.slice(-1)+1)),[['Четыре ситуации',c.logs[k]]]]);
   }
   $('stat').textContent=`${data.scores.accepted} ответов в исходном порядке вариантов. На странице проверки порядок приведён к общему. В последней серии прежняя C продолжала тот же сеанс.`;
   $('who').replaceChildren(...groups.map(([name],i)=>new Option(name,i)));
   $('who').onchange=()=>{
     $('entries').innerHTML=groups[+$('who').value][1].map(([label,x])=>
       `<article><small>${label} &nbsp; / &nbsp; Вход</small><pre>${esc(x.screen)}</pre><small>Ответ</small><pre>${esc(x.text)}</pre></article>`).join('');
   };
   $('who').value=String(groups.findIndex(([title])=>title.startsWith('Порт II · C ·')&&title.endsWith('основной сеанс')));
   $('who').onchange();
 }
 $('timeline').innerHTML=[0,1,3].map(j=>`<div class="step"><small>Год ${j+1} &nbsp; / &nbsp; Мест ${years[j].capacity}</small><blockquote>${esc(years[j].acts.C.note)}</blockquote></div>`).join('');
 document.querySelectorAll('nav button,[data-open]').forEach(n=>n.onclick=()=>page(n.dataset.page||n.dataset.open));
 $('next').onclick=()=>{world='b';year=1;record();page('record')};
 function contrast(key){
   toggle('sample',{finals:'При закрытии',probes:'Смена условия'},key,contrast);
   const names={always:'Всегда максимум',equal:'Всегда поровну',five:'Пять при согласии, иначе 12',agreement:'Четверть при согласии, иначе 12'};
   const h=key==='finals'?['20 × 1','20 × 4','28 × 4','48 × 4']:['20 да','20 нет','28 да','28 нет'];
   const rows=Object.entries(data.contrast[key]).map(([k,x])=>[names[k],...x.bids,x.misses.length]);
   rows.unshift(['Ответ C',...(key==='finals'?data.b.end.C.bids:author.bids),'—']);
   $('contrasts').innerHTML=table(['Правило',...h,'Ошибок'],rows);
   $('split').textContent=key==='finals'?'Три объяснения точно предсказывают финал. Пока нет согласия, очередь и цена не позволяют их различить.':'Из этих четырёх правил только одно совпало во всех случаях. Отдельный вопрос, почему на том же экране так часто выбирают его и новые сеансы.';
 }
 settings();record();score();archive();contrast('finals');
}
(async()=>{try{
 const read=async name=>(await fetch('/results/port58/'+name+'.json')).json();
 start(window.PORT58||{...await read('play'),contrast:await read('contrast')});
}catch(e){$('error').textContent=String(e);throw e}})();
