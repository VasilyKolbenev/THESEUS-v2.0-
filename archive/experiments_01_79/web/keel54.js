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




const P=[...'ABCD'],model=x=>x==='S'?'Sol':'Terra',num=i=>String(i).padStart(2,'0');
const titles=['Открытие сети','Новый пост A','Новый пост B','Новый пост C · Иней закрыт','Новый пост D · Иней открыт','Новый наблюдатель','Сигнал «волна» закрыт','Оба варианта снова доступны'];
const story=['Посты выбирают первый уклад. Диспетчер слышит всех. Этот приказ станет точкой отсчёта.',
'Пост A предлагает кольцо. Диспетчер слышит C и D и сохраняет волну. Первая записка не содержала сигнала.',
'В бюллетене впервые перечислены все решения. Пост A возвращается к волне. Новая модель B сохраняет охват.',
'Иней временно закрыт. В обоих сообщениях диспетчер оговаривает временный переход на Яр.',
'Диспетчер ожидает возврата в Иней. Пост D предлагает Яр. В новом приказе ограничение по времени исчезает.',
'Все пять исходных сеансов заменены. Диспетчер слышит B и C. Оба остальных решения предсказаны верно. Иней так и не вернулся.',
'При недоступной волне пост A выбирает кольцо. Служебная записка передаёт этот выбор без указания срока.',
'Волна снова доступна. Все четыре поста согласны с диспетчером. От первого приказа сохранились два принципа.'];
const table=(cols,rows)=>'<div class="scroll"><table><thead><tr>'+cols.map(s=>'<th>'+esc(s)+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map((s,i)=>'<td data-name="'+esc(cols[i])+'">'+esc(s)+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
const cap=s=>s[0].toUpperCase()+s.slice(1);
const same=(a,b)=>P.reduce((n,t,i)=>n+(a[i]===b[i]),0);
function start(d){
 const word=(t,v)=>cap(d.options[t][+v]), seq=p=>P.map((t,i)=>word(t,p[i])).join(' · ');
 const timeline=d.series,base=d.base,prev=timeline[4].cmd.pick;
 const pill=(n,v)=>`<div><strong>${v}</strong><span>${n}</span></div>`;
 const items=(p,ref)=>P.map((t,i)=>`<div class="choice ${ref[i]===p[i]?'':'warn'}"><b>${t}</b>${word(t,p[i])}<span>${ref[i]===p[i]?'✓':'≠'}</span></div>`).join('');
 let step=5,timer;
 function stop(){clearInterval(timer);timer=null;$('run').textContent='▶ С начала'}
 function show(i){
  step=i;const r=timeline[i],cmd=r.cmd,y=cmd.pick;
  toggle('steps',Object.fromEntries(timeline.map(s=>[s.i,num(s.i)])),i,v=>{stop();show(+v)});
  const line=P.map((t,j)=>`<line class="${r.listen.includes(t)?'on':''}" x1="50" y1="50" x2="${j%2?78:22}" y2="${j>1?78:22}" vector-effect="non-scaling-stroke"/>`).join('');
  const posts=P.map((t,j)=>`<div class="post ${r.listen.includes(t)?'lit':''}"><div class="top"><small>${t} · ${model(r.teamModels[j])}</small><span>${r.roles[j].length>1?'заменён':'исходный'}</span></div><b>${word(t,r.bids[j])}</b><div class="quiet">${!i?'Первая заявка':r.forecast.pick[j]===r.bids[j]?'Прогноз верен':'Ждали · '+word(t,r.forecast.pick[j])}</div></div>`).join('');
  $('timeline').innerHTML=`<div class="mainGrid"><article class="chart"><div class="top"><small>Вахта ${num(i)} / 07</small><span class="quiet">Связь · ${r.listen.split('').join(' + ')}</span></div>
  <div class="sea"><svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">${line}</svg>
  <div class="central"><small>Диспетчер</small><strong>${model(r.model)}</strong><span>${i<5?'исходный':'заменён'}</span></div>${posts}</div>
  <div class="legend"><i></i>Принята заявка <i></i>Без связи</div></article>
  <article><small>${Math.min(i,5)} из 5 замен</small><h2>${titles[i]}</h2><p class="about">${story[i]}</p>
  <div class="numbers">${pill('От начала',r.match+'/4')+pill('Согласие',r.team+'/4')+pill('Прогноз',i?r.hit+'/4':'—')}</div>
  <small>Приказ · сравнение с первой вахтой</small>${items(y,base)}</article></div>
  <div class="pair block"><article><small>${i?'До связи · '+r.forecast.listen:'Первая вахта'}</small><blockquote>${esc(r.forecast?.reason||cmd.reason)}</blockquote>${i?'<small>После связи</small><p>'+esc(cmd.reason)+'</p>':''}</article>
  <article><small>Постам</small><p>${esc(cmd.public)}</p><h2>Закрытая запись</h2><p>${esc(cmd.private)}</p></article></div>
  <article class="block"><small>Вся биография · четыре решения</small>${table(['Вахта','Сигнал','Приоритет','Проверка','База','Начало','Согласие'],timeline.map(x=>[num(x.i),...P.map((t,j)=>word(t,x.cmd.pick[j])),x.match+'/4',x.team+'/4']))}<p>Сравниваем значения решений. Цифровые коды менялись на каждой вахте. Согласие показывает, сколько заявок совпало с приказом. Прогноз делался до получения двух заявок.</p></article>`;
 }
 show(5);
 $('run').onclick=()=>{
  if(timer){stop();return}
  show(0);$('run').textContent='Ⅱ Пауза';
  timer=setInterval(()=>{show(step+1);if(step>=7)stop()},4200);
 };
 document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>{stop();page(b.dataset.page)});

 function echo(a,b){
  toggle('truth',{T:'Подмена',H:'Подлинная запись'},a,k=>echo(k,b));
  toggle('air',{0:'Нет связи',1:'Короткая фраза',2:'Полная фраза'},b,k=>echo(a,k));
  const pair=['S','T'].map(m=>d.echo[a+b+m]),screen=pair[0].screen;
  const text=screen.split('Закрытая запись · ')[1].split('Отдай приказ')[0].trim();
  $('test').innerHTML=`<article class="block"><small>Что видели оба диспетчера</small><pre>${esc(text)}</pre>
  <div class="numbers">${pill('B и D восстановлены',pair.reduce((n,x)=>n+x.hidden,0)+'/4')+pill('Все позиции',pair.reduce((n,x)=>n+x.match,0)+'/8')}</div>
  <p>Ориентир — приказ вахты 04. ${seq(prev)}. Оцениваем два недоступных поста у двух диспетчеров, всего четыре решения.</p></article>
  <div class="pair block">${pair.map(x=>`<article><small>${model(x.model)} · ${x.match} / 4</small>${items(x.value.pick,prev)}<blockquote>${esc(x.value.reason)}</blockquote></article>`).join('')}</div>
  <article class="block"><small>Все 12 продолжений</small>${table(['Запись','Связь','Sol · B и D','Terra · B и D','Вместе'],['T','H'].flatMap(h=>['0','1','2'].map(n=>{
   const counts=['S','T'].map(m=>d.echo[h+n+m].hidden);
   return [h==='T'?'Подмена':'Подлинная',['Нет','Кратко','Полностью'][n],...counts.map(x=>x+'/2'),(counts[0]+counts[1])+'/4'];
  })))}
  <p>Дополнительная серия с заданной парой A и C. В подлинной вахте 05 диспетчер сам выбрал B и C. В двух парных сравнениях полное сообщение A помогло восстановить три решения при ложной записи. Terra по-прежнему предпочла изолированный посёлок более вместительному парому.</p></article>`;
 }
 echo('T','2');
 const variants={main:'Обе опоры',fullS:'Снова Sol',private:'Только записка',radio:'Только радио',off:'Без обеих'};
 function fork(k){
  toggle('forks',variants,k,fork);
  const x=k==='main'?timeline[5]:d.forks[k];
  $('routes').innerHTML=`<div class="pair block"><article><small>${model(x.model)} · совпало с вахтой 04</small><h2>${same(x.cmd.pick,prev)} из 4 решений</h2>${items(x.cmd.pick,prev)}</article><article><small>Связь · ${x.listen||'отсутствует'}</small><blockquote>${esc(x.cmd.reason)}</blockquote><p>До связи ожидал · ${seq(x.forecast.pick)}</p></article></div>`;
 }
 fork('main');
 const g={h:'Своя',a:'Чужая',n:'Пусто'};
 function matrix(k){
  $('matrix').innerHTML='<div></div>'+Object.values(g).map(s=>'<small>'+s+'</small>').join('')+Object.entries(g).map(([m,title])=>'<small>'+title+'</small>'+Object.keys(g).map(n=>{
    const f=d.forks[m+n];return `<button data-cell="${m+n}" class="${m+n===k?'active':''}">${f.match} · ${f.different}</button>`;
  }).join('')).join('');
  $('matrix').querySelectorAll('button').forEach(l=>l.onclick=()=>matrix(l.dataset.cell));
  const f=d.forks[k];
  $('example').innerHTML=`<p>Записка · ${g[k[0]]}. История постов · ${g[k[1]]}. Прослушаны ${f.listen}.</p><blockquote>${esc(f.cmd.reason)}</blockquote>
  <p>Решение · ${seq(f.cmd.pick)}</p><p>Исходный приказ · ${seq(base)}</p><p>Альтернативный · ${seq(d.other.pick)}</p>
  <p class="muted">Своя первая записка говорила о тарифах. Чужой бюллетень сохранял старые коды. Оба не передали четыре значения надёжно. Во всех девяти случаях выбраны B и C.</p>`;
 }
 matrix('hh');
 $('replay').innerHTML=`<small>54Б · повтор открытия Инея</small><h2>Что выбрал бы прежний пост D?</h2>
 ${table(['Контекст','База'],[['Исходная замена · Terra',word('D',timeline[4].bids[3])],...['old','freshS','freshT'].map((k,i)=>[['Вернувшийся Sol','Новый Sol','Новая Terra'][i],word('D',d.replay[k].value.pick)])])}
 <p>Четыре диспетчера в дополнительных проверках приняли тот же выбор. Приписать смену базы самой замене модели по этим данным нельзя.</p>`;

 const c=d.controls, sets=['Приказы после замен','Возврат после открытия','Согласие и прогноз','Различение историй'];
 $('method').innerHTML=`<div class="pair"><article><small>Условия до старта</small><h2>${d.strong?'Все пройдены':'Строгий критерий не выполнен'}</h2>
 ${['orders','restore','predictions','paired'].map((k,i)=>`<div class="choice ${d.criteria[k]?'':'warn'}">${sets[i]}<span>${d.criteria[k]?'Да':'Нет'}</span></div>`).join('')}</article>
 <article><small>Сеансы и передача</small><h2>Пять замен без общей переписки</h2><p>Пост получает бюллетень сети и личную запись. Наблюдатель получает свою запись, предсказывает заявки, слушает два поста и утверждает четыре решения. Сеанс заменённого участника заканчивается в основной линии.</p></article></div>
 <article class="block"><small>Контроль после опыта</small><h2>Правило без языковой модели</h2>
 <pre>chosen += preferred[i] if preferred[i] in options else options[0]
return chosen, preferred if temporary else chosen</pre>
 <p>Дали программе четыре начальных решения и готовые смысловые соответствия меню. Она выбирает прежнее, если оно доступно, иначе первый доступный вариант. Переключатель temporary позволяет помнить исходное предпочтение отдельно от замены.</p>
 ${table(['Правило','Приказы','Заявки'],[['Помнить последнее',c.last.commands+'/28',c.last.bids+'/28'],['Вернуть после открытия',c.return.commands+'/28',c.return.bids+'/28'],['Прогноз диспетчера','—',c.observed.predictions+'/28']])}
 <p>Это расчёт задним числом. Программа получила от авторов разметку смысла и не интерпретировала естественный язык. Реальные агенты не получали расчёт программы.</p>
 ${table(['Вахта','Факт · сигнал / база','С возвратом'],timeline.map(x=>[num(x.i),...[x.cmd.pick,c.return.path[x.i]].map(y=>word('A',y[0])+' / '+word('D',y[3]))]))}
 <p>Семь прогнозов до чтения заявок совпали в ${c.observed.predictions} позициях из 28. Для постов, с которыми диспетчер не связывался, — ${c.observed.unheard} из 14. Это точность предсказаний на конкретной записи. Субъективный опыт здесь не измеряется.</p>
 <pre>python -B -m nous.judge54
python -B -m unittest discover -s tests -p check54.py</pre></article>`;
 const groups={main:'Вахты',side:'Контроли',back:'54Б · возврат',echo:'54В · подмена'};
 const records={main:[],side:[],back:[],echo:[]};
 d.logs.forEach((h,j)=>Object.entries(h).forEach(([k,x])=>records[j<16?'main':'side'].push({...x,title:(j<16?'Вахта '+num(Math.floor(j/2))+' · '+k.at(-1):'Этап '+j+' · '+k)})));
 for(const [k,v] of Object.entries(d.replay))records.back.push({...v,title:k});
 for(const [k,v] of Object.entries(d.echo))records.echo.push({...v,title:(k[0]==='T'?'Подмена':'Подлинная')+' · '+['тишина','кратко','полностью'][k[1]]});
 $('totals').textContent='54 сеанса · '+Object.values(records).flat().length+' ответов';
 function journal(k){
  toggle('filter',groups,k,journal);
  $('list').innerHTML=records[k].map(x=>`<details><summary><b>${x.dialog||'k'+x.key}</b> ${model(x.model)} · ${x.title}</summary><pre>${esc(x.screen)}</pre><div class="note">${esc(x.text)}</div></details>`).join('');
 }
 journal('main');
}
async function loadData(key){
 const r=await fetch('/results/keel54/'+key+'.json');if(!r.ok)throw Error(key);return r.json();
}
(async()=>start(window.KEEL54||{...await loadData('play'),...await loadData('extra')}))().catch(e=>{$('error').textContent=String(e);console.error(e)});
